"""Step 2: sort messages, split customer/dealer, collect every phone in the thread."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from app.models.thread import Thread


@dataclass
class Msg:
    id: str
    sender: str
    phone: str
    ts: datetime
    type: str
    channel: str
    text: str

    @property
    def is_customer(self) -> bool:
        return self.sender != "dealer"

    @property
    def is_forwarded(self) -> bool:
        return self.type == "forwarded"


@dataclass
class Prepared:
    thread_id: str
    now: datetime
    messages: list[Msg]
    phones: list[str] = field(default_factory=list)  # customer phones first, then dealer-message phones

    @property
    def today(self) -> date:
        return self.now.date()

    @property
    def customer_msgs(self) -> list[Msg]:
        return [m for m in self.messages if m.is_customer]

    @property
    def customer_text(self) -> str:
        return "\n".join(m.text for m in self.customer_msgs)


def preprocess(thread: Thread) -> Prepared:
    msgs = [Msg(m.id, m.sender.strip().lower(), m.phone.strip(), m.ts, m.type, m.channel, m.text or "")
            for m in thread.messages]
    msgs.sort(key=lambda m: m.ts)  # stable: equal timestamps keep input order

    phones: list[str] = []
    # Customer phones first (most reliable), then phones on dealer messages: the dealer writes to a
    # customer number too, which may be the only registered one (D044).
    for m in [m for m in msgs if m.is_customer] + [m for m in msgs if not m.is_customer]:
        if m.phone and m.phone not in phones:
            phones.append(m.phone)
    return Prepared(thread.thread_id, thread.now, msgs, phones)
