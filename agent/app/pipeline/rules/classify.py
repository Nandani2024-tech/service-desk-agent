"""Rules-only classification of intent, issue, mood and sales lead.

This is the no-LLM baseline (phase A) and the fallback when the LLM fails. Phase B's LLM call
replaces the fuzzy parts; the schema rules applied in reconcile.py stay deterministic.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from app.pipeline.rules import lexicon as L

BOOKING_INTENTS = {"service_booking", "reschedule", "pickup_drop"}


def classify_intent(texts: list[str], escalated: bool, has_slot_request: bool,
                    injection_only: bool) -> str:
    """texts: trusted customer messages, oldest first. Order of checks matters (see docs/02 §3)."""
    if injection_only:
        return "other"
    if escalated:
        return "complaint"
    full = "\n".join(texts)
    if L.CANCEL.search(full):
        return "cancel"
    if L.RESCHEDULE_DIRECT.search(full) or (L.EXISTING_BOOKING.search(full) and L.CHANGE_VERB.search(full)):
        return "reschedule"
    if L.COMPLAINT.search(full):
        return "complaint"
    if L.INSURANCE.search(full):
        return "insurance_renewal"
    if L.PAYMENT_STRONG.search(full) and not (L.BOOKING.search(full) or has_slot_request):
        return "payment_query"
    if L.STATUS.search(full):
        return "status_query"
    if L.PICKUP.search(full) and not _self_drive_after_pickup(full):
        return "pickup_drop"
    if L.BOOKING.search(full) or has_slot_request:
        return "service_booking"
    if L.PAYMENT.search(full):
        return "payment_query"
    return "other"


def _self_drive_after_pickup(text: str) -> bool:
    """'Do you do pickup?' ... 'ok no I'll drive in myself' -> the last word is self-drive."""
    p = [m.start() for m in L.PICKUP.finditer(text)]
    s = [m.start() for m in L.SELF_DRIVE.finditer(text)]
    return bool(s) and (not p or max(s) > max(p))


def classify_issue(intent: str, text: str) -> str:
    if intent in {"cancel", "reschedule", "payment_query", "insurance_renewal", "status_query", "other"}:
        return "none"
    for name, rx in L.ISSUE_PATTERNS:
        if rx.search(text):
            return name
    if intent == "complaint":
        if L.CAR_QUALITY_COMPLAINT.search(text):
            return "other"
        if L.NON_CAR_COMPLAINT.search(text):
            return "none"  # billing / theft / missing items: no fault with the car
        return "other"
    if L.SERVICE_WORD.search(text) or intent in BOOKING_INTENTS:
        return "periodic_service"
    return "none"


def classify_mood(texts: list[str], escalation_reason: str) -> str:
    if escalation_reason in {"angry", "legal_threat"}:
        return "angry"
    full = "\n".join(texts)
    if escalation_reason == "safety_risk" or L.FRUSTRATED.search(full):
        return "frustrated"
    if L.POSITIVE.search(full):
        return "positive"  # explicit thanks/happiness words; an emoji alone never gets here
    return "neutral"


@dataclass
class Lead:
    interest: str = "none"
    evidence: list[str] = field(default_factory=list)

    @property
    def is_lead(self) -> bool:
        return self.interest != "none"


_SENTENCE_SPLIT = re.compile(r"(?<=[.!?।])\s+|\n")


def classify_lead(texts: list[str]) -> Lead:
    """The customer's OWN interest in buying. Evidence = exact sentences from the thread."""
    for t in texts:
        for sentence in _SENTENCE_SPLIT.split(t):
            s = sentence.strip()
            if not s or L.LEAD_DECOY.search(s):
                continue
            for interest, rx in L.LEAD_PATTERNS:
                if not rx.search(s):
                    continue
                if interest == "accessories" and not L.ACCESSORY_BUY_CONTEXT.search(s):
                    continue
                return Lead(interest, [s])
    return Lead()


_INTENT_CUES = {
    "cancel": (L.CANCEL,), "reschedule": (L.RESCHEDULE_DIRECT, L.CHANGE_VERB), "complaint": (L.COMPLAINT,),
    "insurance_renewal": (L.INSURANCE,), "payment_query": (L.PAYMENT_STRONG, L.PAYMENT), "status_query": (L.STATUS,),
    "pickup_drop": (L.PICKUP,), "service_booking": (L.BOOKING, L.SERVICE_WORD),
}


def intent_cue(intent: str, texts: list[str]) -> Optional[str]:
    """Display only: the customer's sentence that points to the intent (latest message first). Never decides."""
    for rx in _INTENT_CUES.get(intent, ()):
        for t in reversed(texts):
            for sentence in reversed(_SENTENCE_SPLIT.split(t)):
                s = sentence.strip()
                if s and rx.search(s):
                    return s if len(s) <= 140 else s[:140].rsplit(" ", 1)[0]
    return None


def first_match(rx: re.Pattern, text: str) -> Optional[str]:
    m = rx.search(text)
    return m.group(0) if m else None
