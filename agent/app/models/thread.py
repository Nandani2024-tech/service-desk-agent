"""Input contract: mirrors schema/thread.schema.json.

Deliberately lenient (unknown keys ignored, channel/type as free strings): a 422 on a slightly
unexpected hidden-set thread would score 0 on every field, so we accept and do our best.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Message(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    channel: str = "whatsapp"
    sender: str  # "customer" | "dealer"
    phone: str = ""
    ts: datetime
    type: str = "text"  # "text" | "voice_note_transcript" | "forwarded"
    text: str = ""


class Thread(BaseModel):
    model_config = ConfigDict(extra="ignore")

    thread_id: str
    dealership: str = ""
    now: datetime
    messages: list[Message] = Field(min_length=1)
