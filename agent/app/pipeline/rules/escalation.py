"""Escalation signals. Priority (schema): legal_threat > safety_risk > angry.

Frustrated-but-polite is not an escalation; neither is "next time I'll buy a Toyota".
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.pipeline.rules.lexicon import ANGRY, LEGAL, SAFETY

_PRIORITY = ["legal_threat", "safety_risk", "angry"]


@dataclass
class EscalationSignals:
    reasons: set[str] = field(default_factory=set)
    quotes: dict[str, str] = field(default_factory=dict)

    @property
    def reason(self) -> str:
        for r in _PRIORITY:
            if r in self.reasons:
                return r
        return "none"


def is_shouting(text: str) -> bool:
    """Mostly-uppercase Latin text of some length, e.g. 'KOI CALL NAHI AAYA MUJHE'."""
    letters = re.findall(r"[A-Za-z]", text)
    if len(letters) < 15:
        return False
    return sum(c.isupper() for c in letters) / len(letters) >= 0.7


def detect(texts: list[str]) -> EscalationSignals:
    sig = EscalationSignals()
    for t in texts:
        for reason, rx in (("legal_threat", LEGAL), ("safety_risk", SAFETY), ("angry", ANGRY)):
            m = rx.search(t)
            if m:
                sig.reasons.add(reason)
                sig.quotes.setdefault(reason, m.group(0))
        if is_shouting(t):
            sig.reasons.add("angry")
            sig.quotes.setdefault("angry", t[:60])
    return sig
