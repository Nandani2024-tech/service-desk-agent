"""Runs one thread through the pipeline. Owns the deadline, timings and trace. Never crashes:
whatever goes wrong, the thread still gets a schema-valid ticket and (at most) one server ticket.
"""
from __future__ import annotations

import time
import traceback
from dataclasses import asdict, dataclass, field
from typing import Any

from app.config import Settings
from app.models.thread import Thread
from app.models.ticket import (Booking, Escalation, RequestedSlot, SalesLead, Ticket, Usage, Vehicle)
from app.pipeline import act as act_mod
from app.pipeline import confidence, identify, reconcile
from app.pipeline.preprocess import preprocess
from app.tools.client import CallLog, Deadline, ToolsClient

IDENTIFY_BUDGET_S = 45.0  # lookups must leave time for slot check + create_ticket


@dataclass
class Trace:
    thread_id: str
    steps: list[dict] = field(default_factory=list)
    tool_calls: list[dict] = field(default_factory=list)
    signals: dict[str, Any] = field(default_factory=dict)
    needs_human_reasons: list[str] = field(default_factory=list)
    error: str | None = None
    latency_ms: int = 0
    llm_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def step(self, name: str, t0: float, **info) -> None:
        self.steps.append({"step": name, "ms": int((time.monotonic() - t0) * 1000), **info})


async def run(thread: Thread, tools: ToolsClient, settings: Settings) -> tuple[Ticket, Trace]:
    t_start = time.monotonic()
    deadline = Deadline(settings.thread_deadline_s)
    trace = Trace(thread.thread_id)
    log = CallLog()
    try:
        ticket = await _run(thread, tools, deadline, trace, log)
    except Exception as exc:  # last line of defence: still one ticket, still schema-valid
        trace.error = f"{type(exc).__name__}: {exc}"
        trace.steps.append({"step": "error", "detail": traceback.format_exc(limit=5)})
        ticket = await _fallback(thread, tools, deadline, log)
    trace.tool_calls = log.calls
    trace.latency_ms = int((time.monotonic() - t_start) * 1000)
    return ticket, trace


async def _run(thread: Thread, tools: ToolsClient, deadline: Deadline, trace: Trace, log: CallLog) -> Ticket:
    t0 = time.monotonic()
    prep = preprocess(thread)
    sig = reconcile.collect_signals(prep)
    trace.step("rules", t0, regs=sig.regs, injected=sig.injected, trusted=[i for i, _ in sig.trusted],
               slot={"date": sig.slot.date.isoformat() if sig.slot.date else None, "window": sig.slot.window,
                     "vague": sig.slot.vague, "source": sig.slot.source_msg},
               escalation=sorted(sig.escalation.reasons))

    t0 = time.monotonic()
    ident = await identify.identify(prep, tools, deadline.sub(IDENTIFY_BUDGET_S), log, sig.regs)
    customer_text = "\n".join(t for _, t in sig.trusted)
    vehicle = identify.choose_vehicle(ident.customer, customer_text, sig.regs)
    trace.step("identify", t0, lookups=ident.lookups, customer_id=ident.customer_id,
               conflict=ident.conflict, vehicle=asdict(vehicle))

    fields = reconcile.reconcile_rules(prep, sig, ident, vehicle)
    reasons = confidence.needs_human(fields, sig, ident)
    trace.needs_human_reasons = reasons
    escalate = fields.escalation_reason != "none"

    t0 = time.monotonic()
    booked = await act_mod.act(
        tools, deadline, log, thread_id=thread.thread_id, customer_id=fields.customer_id, intent=fields.intent,
        model=vehicle.model, requested_slot=fields.requested_slot, slot_asked=fields.slot_asked,
        may_book=not reasons and not sig.injection_only, escalate=escalate)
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
