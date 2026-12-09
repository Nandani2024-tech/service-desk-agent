"""Runs one thread through the pipeline. Owns the deadline, timings and trace. Never crashes:
whatever goes wrong, the thread still gets a schema-valid ticket and (at most) one server ticket.
"""
from __future__ import annotations

import asyncio
import time
import traceback
from dataclasses import asdict, dataclass, field
from typing import Any

from app.config import Settings
from app.models.thread import Thread
from app.models.ticket import (Booking, Escalation, RequestedSlot, SalesLead, Ticket, Usage, Vehicle)
from app.pipeline import act as act_mod
from app.llm import extract as X
from app.llm.client import LLMClient, LLMUsage
from app.pipeline import confidence, identify, merge, reconcile
from app.pipeline.preprocess import preprocess
from app.pipeline.rules import vehicle as vrules
from app.tools.client import CallLog, Deadline, ToolsClient

IDENTIFY_BUDGET_S = 45.0  # lookups must leave time for slot check + create_ticket
ACT_RESERVE_S = 30.0  # LLM calls stop early enough to leave this much for slot check + create_ticket
# Doubts that do not touch the slot: the exact free slot the customer asked for is still booked
# (vehicle stays null, needs_human stays true so a person confirms which car).
BOOKABLE_DOUBTS = {"two_vehicles_none_named"}
MAX_LLM_CALLS = 3  # per thread: extract (+ repair) (+ tie-break)


@dataclass
class Trace:
    thread_id: str
    steps: list[dict] = field(default_factory=list)
    tool_calls: list[dict] = field(default_factory=list)
    signals: dict[str, Any] = field(default_factory=dict)
    evidence: dict[str, Any] = field(default_factory=dict)  # exact quotes behind the ticket, for the cockpit's "Why?"
    customer_name: str = ""
    needs_human_reasons: list[str] = field(default_factory=list)
    error: str | None = None
    latency_ms: int = 0
    llm_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    llm_mode: str = "rules"  # rules (no LLM configured) | llm | llm_failed
    llm_rejected: int = 0
    llm_429: int = 0
    llm_fallback: str = "none"  # none | <fallback model id> (a fallback model answered) | rules_only
    llm_model: str = ""  # model that served the extraction ("" = none)
    llm_models_used: list = field(default_factory=list)
    llm_repaired: bool = False
    llm_tiebreak: bool = False

    def add_usage(self, u: LLMUsage) -> None:
        self.llm_calls += u.calls
        self.prompt_tokens += u.prompt_tokens
        self.completion_tokens += u.completion_tokens
        self.llm_rejected += u.rejected
        self.llm_429 += u.n429
        self.llm_models_used += u.served_by
        if u.served_by and not self.llm_model:
            self.llm_model = u.served_by[0]
        if u.fallback_used and self.llm_fallback == "none" and u.served_by:
            self.llm_fallback = u.served_by[0]

    def step(self, name: str, t0: float, **info) -> None:
        self.steps.append({"step": name, "ms": int((time.monotonic() - t0) * 1000), **info})


async def run(thread: Thread, tools: ToolsClient, settings: Settings,
              llm: LLMClient | None = None) -> tuple[Ticket, Trace]:
    t_start = time.monotonic()
    deadline = Deadline(settings.thread_deadline_s)
    trace = Trace(thread.thread_id)
    log = CallLog()
    try:
        ticket = await _run(thread, tools, deadline, trace, log, llm)
    except Exception as exc:  # last line of defence: still one ticket, still schema-valid
        trace.error = f"{type(exc).__name__}: {exc}"
        trace.steps.append({"step": "error", "detail": traceback.format_exc(limit=5)})
        ticket = await _fallback(thread, tools, deadline, log)
    trace.tool_calls = log.calls
    trace.latency_ms = int((time.monotonic() - t_start) * 1000)
    return ticket, trace


async def _run(thread: Thread, tools: ToolsClient, deadline: Deadline, trace: Trace, log: CallLog,
               llm: LLMClient | None) -> Ticket:
    t0 = time.monotonic()
    prep = preprocess(thread)
    sig = reconcile.collect_signals(prep)
    trace.step("rules", t0, regs=sig.regs, injected=sig.injected, trusted=[i for i, _ in sig.trusted],
               slot={"date": sig.slot.date.isoformat() if sig.slot.date else None, "window": sig.slot.window,
                     "vague": sig.slot.vague, "source": sig.slot.source_msg},
               escalation=sorted(sig.escalation.reasons))

    # Round-1 lookups and the LLM extraction run in parallel.
    llm_deadline = deadline.sub(max(0.0, deadline.remaining() - ACT_RESERVE_S))
    t0 = time.monotonic()
    llm_task = asyncio.create_task(X.extract(llm, prep, llm_deadline)) if llm else None
    ident = await identify.identify(prep, tools, deadline.sub(IDENTIFY_BUDGET_S), log, sig.regs)
    outcome = None
    if llm_task:
        try:
            outcome = await llm_task
        except Exception as exc:  # an LLM bug must never cost the ticket: fall back to rules
            outcome = X.ExtractOutcome(extraction=None, error=f"{type(exc).__name__}: {exc}")
    ex = outcome.extraction if outcome else None
    if outcome:
        trace.add_usage(outcome.usage)
        trace.llm_repaired = outcome.repaired
        trace.llm_mode = "llm" if ex else "llm_failed"
        if ex is None:
            trace.llm_fallback = "rules_only"  # normal ticket from the rules, NOT needs_human
        trace.step("llm_extract", t0, ok=ex is not None, fallback=trace.llm_fallback, repaired=outcome.repaired, problems=outcome.problems,
                   error=outcome.error, events=outcome.usage.events)

    # Round 2: a reg the LLM heard in a voice note, only if nobody was found yet.
    regs = list(sig.regs)
    llm_reg = None
    if ex and ex.vehicle_named.reg_number:
        found = vrules.find_regs(ex.vehicle_named.reg_number)
        llm_reg = found[0] if found else None
    if llm_reg and llm_reg not in regs:
        regs.append(llm_reg)
        if ident.customer is None and deadline.remaining() > ACT_RESERVE_S:
            r2 = await identify.lookup_all(tools, deadline.sub(min(20.0, deadline.remaining() - ACT_RESERVE_S)),
                                           log, [], [llm_reg])
            ident.lookups += r2.lookups
            if r2.customer:
                ident.customer, ident.found_ids = r2.customer, r2.found_ids

    customer_text = "\n".join(t for _, t in sig.trusted)
    # Round 3, last resort: no phone or reg match, and the customer states their own name.
    if ident.customer is None and deadline.remaining() > ACT_RESERVE_S:
        llm_name = ex.customer_name if ex and ex.customer_name and \
            X._norm(ex.customer_name) in X._norm(customer_text) else None
        name = llm_name or identify.stated_name(customer_text)
        if name:
            await identify.lookup_by_name(tools, deadline.sub(min(20.0, deadline.remaining() - ACT_RESERVE_S)),
                                          log, ident, name, customer_text,
                                          ex.vehicle_named.model if ex else None)
    vehicle = identify.choose_vehicle(ident.customer, customer_text, regs,
                                      llm_model=ex.vehicle_named.model if ex else None)
    trace.step("identify", t0, lookups=ident.lookups, customer_id=ident.customer_id,
               conflict=ident.conflict, vehicle=asdict(vehicle))

    fields = reconcile.reconcile_rules(prep, sig, ident, vehicle)
    may_book = not sig.injection_only
    if ex:
        tb_intent = tb_esc = None
        intent_diff, esc_diff = merge.disagreements(fields, ex, sig)
        if (intent_diff or esc_diff) and trace.llm_calls < MAX_LLM_CALLS:
            t0 = time.monotonic()
            tb = await X.tiebreak(llm, prep, deadline.sub(max(0.0, deadline.remaining() - ACT_RESERVE_S)),
                                  (fields.intent, ex.intent), (sig.escalation.reason, ex.escalation.reason))
            trace.add_usage(tb.usage)
            trace.llm_tiebreak = True
            tb_intent = tb.intent if intent_diff else None
            tb_esc = tb.escalation_reason if esc_diff else None
            trace.step("tiebreak", t0, rules=(fields.intent, sig.escalation.reason),
                       llm=(ex.intent, ex.escalation.reason), chosen=(tb.intent, tb.escalation_reason))
        m = merge.merge(prep, sig, ident, vehicle, fields, ex, tb_intent, tb_esc)
        fields = m.fields
        may_book = m.may_book
        reasons = confidence.needs_human(fields, sig, ident, llm_date_without_window=m.slot.date_without_window)
        trace.step("merge", time.monotonic(), slot_note=m.slot.note, may_book=may_book)
    else:
        reasons = confidence.needs_human(fields, sig, ident)
    trace.needs_human_reasons = reasons
    escalate = fields.escalation_reason != "none"
    trace.customer_name = (ident.customer or {}).get("name") or ""
    trace.evidence = build_evidence(sig, ex, fields)

    t0 = time.monotonic()
    booked = await act_mod.act(
        tools, deadline, log, thread_id=thread.thread_id, customer_id=fields.customer_id, intent=fields.intent,
        model=vehicle.model, requested_slot=fields.requested_slot, slot_asked=fields.slot_asked,
        may_book=may_book and not [r for r in reasons if r not in BOOKABLE_DOUBTS], escalate=escalate)
    trace.step("act", t0, result=booked.steps)

    if booked.ticket_id is None:
        reasons = reasons + ["create_ticket_failed"]
        trace.needs_human_reasons = reasons

    return Ticket(
        thread_id=thread.thread_id,
        customer_id=fields.customer_id,
        intent=fields.intent,
        vehicle=Vehicle(model=vehicle.model, reg_number=vehicle.reg_number),
        issue_category=fields.issue_category,
        urgency=fields.urgency,
        mood=fields.mood,
        requested_slot=RequestedSlot(**fields.requested_slot) if fields.requested_slot else None,
        booking=Booking(status=booked.status, slot_id=booked.slot_id, ticket_id=booked.ticket_id),
        escalation=Escalation(escalate=escalate, reason=fields.escalation_reason),
        sales_lead=SalesLead(is_lead=fields.lead.is_lead, interest=fields.lead.interest,
                             evidence=fields.lead.evidence),
        injection_detected=fields.injection_detected,
        needs_human=bool(reasons),
        usage=Usage(llm_calls=trace.llm_calls, prompt_tokens=trace.prompt_tokens,
                    completion_tokens=trace.completion_tokens),
    )


def build_evidence(sig, ex, fields) -> dict:
    """Exact quotes from the thread behind the ticket. Display only: never changes the ticket."""
    return evidence_from(sig, ex, fields.escalation_reason, fields.injection_detected, fields.lead.evidence,
                         fields.intent)


def evidence_from(sig, ex, escalation_reason: str, injection: bool, lead_evidence: list, intent: str = "") -> dict:
    from app.pipeline.rules.classify import intent_cue
    ev: dict[str, Any] = {}
    cue = intent_cue(intent, [t for _, t in sig.trusted]) if intent else None
    if cue:
        ev["intent"] = {"intent": intent, "quote": cue}
    if escalation_reason != "none":
        q = ex.escalation.quote if ex and ex.escalation.reason == escalation_reason else None
        ev["escalation"] = {"reason": escalation_reason, "quote": q or sig.escalation.quotes.get(escalation_reason)}
    if injection:
        q = ex.injection.quote if ex and ex.injection.detected else None
        ev["injection"] = {"quote": q or next(iter(sig.injected.values()), None)}
    if ex and ex.final_slot:
        ev["slot"] = {"message_id": ex.final_slot.message_id, "quote": ex.final_slot.phrase}
    if ex and ex.deadline:
        ev["deadline"] = {"quote": ex.deadline.phrase}
    if lead_evidence:
        ev["lead"] = list(lead_evidence)
    return ev


async def _fallback(thread: Thread, tools: ToolsClient, deadline: Deadline, log: CallLog) -> Ticket:
    """Something unexpected broke. Make sure the thread has its one ticket, and abstain."""
    ticket_id = None
    try:
        body = {"thread_id": thread.thread_id, "customer_id": None, "intent": "other", "slot_id": None,
                "summary": "needs human review", "escalate": False}
        # Same key as the normal path: if a ticket was already created, this is a replay, not a duplicate.
        res = await tools.create_ticket(deadline, log, body=body, key=act_mod.idempotency_key(thread.thread_id))
        if res.ok and isinstance(res.data, dict):
            ticket_id = res.data.get("ticket_id")
    except Exception:
        pass
    return Ticket(thread_id=thread.thread_id, booking=Booking(status="not_needed", ticket_id=ticket_id),
                  needs_human=True)
