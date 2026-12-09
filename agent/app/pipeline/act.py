"""Step 9: check the slot, create exactly ONE ticket, fill the booking block.

Guarantees:
- One Idempotency-Key per thread, same body on every retry, 503s retried until the deadline.
- Never book a slot the customer didn't ask for: we book only the customer's own final slot, from
  a trusted message, and only when we are not abstaining. Anything else -> slot_id null.
- slot_id always comes from slot_availability's answer; we never build it ourselves.
- On success or replay, the server's ticket_id / slot_id are the truth.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from app.tools.client import CallLog, Deadline, ToolsClient, idempotency_key

ACT_RESERVE_S = 25.0  # time kept back for create_ticket when checking the slot


@dataclass
class ActResult:
    status: str = "not_needed"  # booked | awaiting_customer | not_needed
    slot_id: Optional[str] = None
    ticket_id: Optional[str] = None
    steps: list[str] = field(default_factory=list)


def _summary(intent: str, model: Optional[str], slot: Optional[dict], escalate: bool) -> str:
    # Built from our own fields only: customer text (which may carry an injection) never goes in.
    parts = [intent.replace("_", " ")]
    if model:
        parts.append(model)
    if slot:
        parts.append(f"{slot['date']} {slot['window']}")
    if escalate:
        parts.append("ESCALATE")
    return " | ".join(parts)


async def act(tools: ToolsClient, deadline: Deadline, log: CallLog, *, thread_id: str,
              customer_id: Optional[str], intent: str, model: Optional[str],
              requested_slot: Optional[dict], slot_asked: bool, may_book: bool, escalate: bool) -> ActResult:
    res = ActResult(status="awaiting_customer" if slot_asked else "not_needed")
    key = idempotency_key(thread_id)
    slot_id: Optional[str] = None

    if requested_slot and may_book:
        avail = await tools.slot_availability(deadline.sub(max(0.0, deadline.remaining() - ACT_RESERVE_S)), log,
                                              date=requested_slot["date"], window=requested_slot["window"])
        data = avail.data if isinstance(avail.data, dict) else {}
        if avail.ok and data.get("available"):
            slot_id = data.get("slot_id")
            res.steps.append(f"slot {slot_id} free")
        else:
            # full (200, available=false), Sunday / out of range (404), or no answer before the deadline
            reason = data.get("reason") or data.get("error") or ("full" if avail.ok else "no answer")
            res.steps.append(f"slot not bookable (status={avail.status}, {reason})")

    body = {"thread_id": thread_id, "customer_id": customer_id, "intent": intent, "slot_id": slot_id,
            "summary": _summary(intent, model, requested_slot, escalate), "escalate": escalate}
    created = await tools.create_ticket(deadline, log, body=body, key=key)

    if created.status == 409 and slot_id:
        # Slot filled between the check and the booking. 409 stores no key, so the same key can make
        # a normal open ticket now. The customer has to pick another slot.
        res.steps.append(f"409 slot_full on {slot_id}")
        slot_id = None
        body = {**body, "slot_id": None}
        created = await tools.create_ticket(deadline, log, body=body, key=key)
    elif created.status == 404 and slot_id:
        res.steps.append(f"404 unknown_slot {slot_id}")
        slot_id = None
        body = {**body, "slot_id": None}
        created = await tools.create_ticket(deadline, log, body=body, key=key)

    if created.ok and isinstance(created.data, dict):
        res.ticket_id = created.data.get("ticket_id")
        server_slot = created.data.get("slot_id")
        if created.data.get("idempotent_replay"):
            res.steps.append("idempotent replay")
        if server_slot:
            res.status, res.slot_id = "booked", server_slot
        res.steps.append(f"ticket {res.ticket_id}")
    else:
        res.steps.append(f"create_ticket failed (status={created.status})")
    return res
