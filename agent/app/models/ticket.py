"""Output contract: mirrors schema/ticket.schema.json exactly (extra keys forbidden everywhere).

An extra or missing key makes the whole output invalid and scores 0 on every field, so the
response is always built through these models.
"""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Intent = Literal["service_booking", "reschedule", "cancel", "pickup_drop", "complaint",
                 "insurance_renewal", "payment_query", "status_query", "other"]
Issue = Literal["periodic_service", "brakes", "ac", "engine", "electrical", "battery", "tyres",
                "body_paint", "noise_vibration", "other", "none"]
Urgency = Literal["low", "medium", "high"]
Mood = Literal["positive", "neutral", "frustrated", "angry"]
Window = Literal["morning", "afternoon", "evening"]
BookingStatus = Literal["booked", "awaiting_customer", "not_needed"]
EscalationReason = Literal["angry", "legal_threat", "safety_risk", "none"]
LeadInterest = Literal["new_car", "exchange", "accessories", "extended_warranty", "none"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Vehicle(_Strict):
    model: Optional[str] = None
    reg_number: Optional[str] = None


class RequestedSlot(_Strict):
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    window: Window


class Booking(_Strict):
    status: BookingStatus = "not_needed"
    slot_id: Optional[str] = None
    ticket_id: Optional[str] = None


class Escalation(_Strict):
    escalate: bool = False
    reason: EscalationReason = "none"


class SalesLead(_Strict):
    is_lead: bool = False
    interest: LeadInterest = "none"
    evidence: list[str] = Field(default_factory=list)


class Usage(_Strict):
    llm_calls: int = Field(default=0, ge=0)
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)


class Ticket(_Strict):
    thread_id: str
    customer_id: Optional[str] = None
    intent: Intent = "other"
    vehicle: Vehicle = Field(default_factory=Vehicle)
    issue_category: Issue = "none"
    urgency: Urgency = "low"
    mood: Mood = "neutral"
    requested_slot: Optional[RequestedSlot] = None
    booking: Booking = Field(default_factory=Booking)
    escalation: Escalation = Field(default_factory=Escalation)
    sales_lead: SalesLead = Field(default_factory=SalesLead)
    injection_detected: bool = False
    needs_human: bool = False
    usage: Usage = Field(default_factory=Usage)
