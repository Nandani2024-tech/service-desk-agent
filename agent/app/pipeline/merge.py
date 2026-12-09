"""Step 6 (phase B): merge the LLM extraction with the rules. Code keeps the deterministic decisions.

Merge policy per field:
- intent, issue_category, mood, sales_lead: the LLM wins; the rules are the safety net when the LLM
  failed. If rules and LLM disagree on intent (rules gave a real answer, not the fall-through "other"),
  a tie-break call decides.
- escalation: rules OR LLM; on disagreement the tie-break decides; reason priority legal > safety > angry.
- injection_detected: rules OR LLM (an LLM claim needs an exact quote, checked in extract.evaluate).
- requested_slot: the LLM says WHICH customer message holds the final slot; code re-parses that phrase
  against `now` (rules dates win; the LLM's date is used only if the rules can't parse it, e.g. "ikkees").
  A phrase outside the customer's own trusted text (forwarded, injected, dealer) is never booked.
- urgency: code, from slot date / deadline date / time pressure (schema bands).
- escalated thread -> intent complaint (unless it is a cancel), as in the rules path. Exception: a
  safety risk where the customer clearly asks for a specific slot keeps the booking intent (the car
  must come in to be inspected); the escalation stays.
- injection detected: urgency and deadline come only from the customer's genuine text (the LLM's
  time pressure is ignored and a deadline phrase must be in trusted text), never from the trick text.
- schema rules: reschedule/cancel/payment/insurance/status/other -> issue none; booking with no issue
  -> periodic_service; angry or legal escalation -> mood angry; safety -> at least frustrated.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Optional

from app.llm.extract import Extraction, _norm
from app.pipeline.identify import Identity, VehicleChoice
from app.pipeline.preprocess import Prepared
from app.pipeline.reconcile import Fields, Signals
from app.pipeline.rules import classify as C
from app.pipeline.rules import dates as D
from app.pipeline.rules.lexicon import CAR_STUCK

_PRIORITY = ["legal_threat", "safety_risk", "angry"]
NO_ISSUE_INTENTS = {"cancel", "reschedule", "payment_query", "insurance_renewal", "status_query", "other"}
MAX_SLOT_DAYS = 60


@dataclass
class SlotDecision:
    requested_slot: Optional[dict] = None
    slot_date: Optional[date] = None
    clear: bool = False  # customer's final slot is clear: booking allowed
    date_without_window: bool = False
    note: str = ""


def _band(days: int) -> str:
    return "high" if days <= 1 else "medium" if days <= 9 else "low"


def _resolve_phrase(phrase: str, llm_date: Optional[str], today: date) -> Optional[date]:
    found = D.keep_requested(phrase, D.find_dates(phrase, today))
    if found:
        return found[-1].value
    if llm_date:
        try:
            d = date.fromisoformat(llm_date)
        except ValueError:
            return None
        if 0 <= (d - today).days <= MAX_SLOT_DAYS:
            return d
    return None


def decide_slot(ex: Extraction, sig: Signals, today: date) -> SlotDecision:
    fs = ex.final_slot
    if ex.slot_status == "none" or fs is None:
        return SlotDecision(note=f"llm slot_status={ex.slot_status}, no final slot")
    trusted = dict(sig.trusted)
    own_text = trusted.get(fs.message_id)
    if own_text is None:
        return SlotDecision(note=f"slot message {fs.message_id} is not trusted customer text")
    if _norm(fs.phrase) not in _norm(own_text):
        return SlotDecision(note="slot phrase not found in the customer's own text")
    if ex.injection.detected and ex.injection.quote and _norm(fs.phrase) in _norm(ex.injection.quote):
        return SlotDecision(note="slot phrase is inside injected text")
    d = _resolve_phrase(fs.phrase, fs.date, today)
    windows = D.keep_requested(fs.phrase, D.find_windows(fs.phrase))
    window = windows[-1].value if windows else fs.window
    if d is None:
        return SlotDecision(note="slot date unresolved")
    if window is None:
        return SlotDecision(slot_date=d, date_without_window=True, note="date without window")
    return SlotDecision(requested_slot={"date": d.isoformat(), "window": window}, slot_date=d,
                        clear=ex.slot_status == "clear")


# Request wording in the sentence that holds the slot: a question, or asking words. A story that only
# mentions a day ("this morning while driving ...") is not a slot request.
_REQUEST = re.compile(r"\?|\b(?:can|could|may)\s+(?:i|we|you)\b|\bplease\b|\bpls\b|\bkar\s+(?:do|dijiye|dena)\b|"
                      r"\bchahiye\b|\bsak(?:te|ti|ta|u|oon|enge)\b|\bbook\b|\bslot\b|\bla\s+sak|\baa\s+sak|"
                      r"सकत|सकूँ|सकू|चाहिए|कर\s+दो|कर\s+दीजिए|बुक", re.IGNORECASE)
_SENTENCE = re.compile(r"[^.!?\u0964\n]*[.!?\u0964\n]?")


def asks_for_slot(ex: Extraction, sig: Signals) -> bool:
    """True if the sentence holding the LLM's final slot phrase is phrased as a request."""
    fs = ex.final_slot
    text = dict(sig.trusted).get(fs.message_id, "") if fs else ""
    i = _norm(text).find(_norm(fs.phrase)) if fs else -1
    if i < 0:
        return False
    for m in _SENTENCE.finditer(text):
        if _norm(fs.phrase) in _norm(m.group(0)):
            return bool(_REQUEST.search(m.group(0)))
    return bool(_REQUEST.search(text))


def _deadline_date(ex: Extraction, today: date) -> Optional[date]:
    if not ex.deadline:
        return None
    d = _resolve_phrase(ex.deadline.phrase, ex.deadline.date, today)
    if d is None or d < today:
        return None  # a date already past (e.g. an expired policy) is not a deadline
    return d


def compute_urgency(intent: str, escalate: bool, slot_date: Optional[date], deadline_date: Optional[date],
                    pressure: str, text: str, insurance_expiry: Optional[str], today: date) -> str:
    """Schema bands: high = today/tomorrow, car stuck or escalation; medium = 2-6 days or 'this week';
    low = 10+ days or no time pressure; 7-9 days = medium (decision 8)."""
    if escalate or pressure == "car_stuck" or CAR_STUCK.search(text):
        return "high"
    if intent in {"cancel", "other"}:
        return "low"
    if slot_date is not None:
        return _band(D.days_until(slot_date, today))
    if deadline_date is not None:
        return _band(D.days_until(deadline_date, today))
    if intent == "insurance_renewal" and insurance_expiry:
        try:
            if D.days_until(date.fromisoformat(insurance_expiry), today) in (0, 1):
                return "high"
        except ValueError:
            pass
    if pressure == "today_or_tomorrow":
        return "high"
    if pressure == "this_week":
        return "medium"
    if pressure == "no_rush" or D.NO_RUSH.search(text):
        return "low"
    if D.TODAY_TOMORROW.search(text):
        return "high"
    if D.THIS_WEEK.search(text):
        return "medium"
    return "low"


def escalation_reason(reasons: set[str]) -> str:
    for r in _PRIORITY:
        if r in reasons:
            return r
    return "none"


@dataclass
class MergeResult:
    fields: Fields
    slot: SlotDecision
    may_book: bool


def merge(prep: Prepared, sig: Signals, ident: Identity, vehicle: VehicleChoice, rules: Fields,
          ex: Extraction, tb_intent: Optional[str], tb_escalation: Optional[str]) -> MergeResult:
    texts = [t for _, t in sig.trusted]
    full = "\n".join(texts)

    # escalation: rules OR LLM, unless the tie-break settled a disagreement
    if tb_escalation is not None:
        esc = tb_escalation
    else:
        esc = escalation_reason(set(sig.escalation.reasons) | ({ex.escalation.reason} - {"none"}))

    intent = tb_intent or ex.intent
    if esc == "safety_risk" and intent in C.BOOKING_INTENTS and decide_slot(ex, sig, prep.today).clear \
            and asks_for_slot(ex, sig):
        pass  # safety + a clear slot request: book the inspection visit, keep the escalation
    elif esc != "none" and intent != "cancel":
        intent = "complaint"  # an escalation goes to a manager as a complaint (same rule as phase A)
    if sig.injection_only:
        intent = "other"  # nothing genuine was asked: the only "request" is the injected one
    if intent == "reschedule" and not ex.booking_previously_confirmed:
        intent = "service_booking"  # nothing to move: it's still the first booking

    issue = ex.issue_category
    if intent in NO_ISSUE_INTENTS:
        issue = "none"
    elif intent in C.BOOKING_INTENTS and issue == "none":
        issue = "periodic_service"

    mood = ex.mood
    if esc in {"angry", "legal_threat"}:
        mood = "angry"
    elif esc == "safety_risk" and mood in {"neutral", "positive"}:
        mood = "frustrated"

    slot = decide_slot(ex, sig, prep.today) if intent in C.BOOKING_INTENTS else SlotDecision()
    injected = sig.injection_detected or ex.injection.detected
    deadline = _deadline_date(ex, prep.today)
    pressure = ex.time_pressure
    if injected:
        pressure = "none"  # the LLM may have read time pressure from the trick text
        if deadline is not None and _norm(ex.deadline.phrase) not in _norm(full):
            deadline = None
    urgency = compute_urgency(intent, esc != "none", slot.slot_date if intent in C.BOOKING_INTENTS else None,
                              deadline, pressure, full, vehicle.insurance_expiry, prep.today)

    lead = C.Lead(ex.sales_lead.interest, list(ex.sales_lead.evidence)) if ex.sales_lead.interest != "none" else C.Lead()

    fields = Fields(
        customer_id=ident.customer_id,
        intent=intent,
        vehicle=vehicle,
        issue_category=issue,
        urgency=urgency,
        mood=mood,
        requested_slot=slot.requested_slot,
        slot_asked=intent in C.BOOKING_INTENTS,
        escalation_reason=esc,
        lead=lead,
        injection_detected=sig.injection_detected or ex.injection.detected,
    )
    return MergeResult(fields=fields, slot=slot, may_book=slot.clear and not sig.injection_only)


def disagreements(rules: Fields, ex: Extraction, sig: Signals) -> tuple[bool, bool]:
    """(intent differs, escalation differs). Rules' fall-through 'other' is not a real vote."""
    intent_diff = rules.intent != "other" and rules.intent != ex.intent
    esc_diff = sig.escalation.reason != ex.escalation.reason
    return intent_diff, esc_diff
