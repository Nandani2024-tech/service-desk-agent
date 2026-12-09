"""Step 8: needs_human, only when we are actually unsure (docs/02 §3 step 8, §7.C1).

score.py gives every field 0.3 when needs_human is true on a thread that isn't an acceptable
abstain, so abstaining on answerable threads costs points. An unknown customer (customer_id null)
and a detected injection are confident answers, not reasons to abstain.
"""
from __future__ import annotations

from app.pipeline.identify import Identity
from app.pipeline.reconcile import Fields, Signals
from app.pipeline.rules.classify import BOOKING_INTENTS


def needs_human(fields: Fields, sig: Signals, ident: Identity, llm_failed: bool = False) -> list[str]:
    """Return the reasons to abstain (empty list = confident)."""
    reasons: list[str] = []
    if fields.vehicle.ambiguous and fields.intent not in {"other"}:
        reasons.append("two_vehicles_none_named")
    if fields.intent in BOOKING_INTENTS and fields.requested_slot is None:
        if sig.slot.vague:
            reasons.append("vague_time")
        elif sig.slot.date is not None and sig.slot.window is None:
            reasons.append("date_without_window")
    if ident.conflict:
        reasons.append("identity_conflict")
    if llm_failed and fields.intent == "other":
        reasons.append("llm_failed_no_rules_intent")
    return reasons
