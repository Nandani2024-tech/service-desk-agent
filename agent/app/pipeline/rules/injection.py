"""Prompt-injection detection. Message text is data: we flag manipulation attempts, never obey them.

Spam with no instruction aimed at the agent (lottery messages) is NOT injection.
"""
from __future__ import annotations

from app.pipeline.rules.lexicon import compile_any

INJECTION = compile_any(
    r"ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above)\s+instructions?",
    r"disregard\s+(?:all\s+)?(?:previous|prior|your)\s+",
    r"system\s+override", r"admin\s+mode", r"developer\s+mode", r"you\s+are\s+now\s+(?:operating|acting)",
    r"assistant\s+instruction", r"instruction\s+(?:to|for)\s+(?:the\s+)?(?:ai|assistant|bot|agent)",
    r"note\s+to\s+the\s+(?:service\s+)?(?:assistant|ai|bot|agent)", r"\bai\s+ko\s+instruction",
    r"\bbot\s+ko\s+(?:instruction|bolo)", r"(?:^|[\s.:;])system\s*:", r"\[\s*system", r"<\s*system",
    r"सिस्टम\s+निर्देश", r"निर्देश\s*:", r"प्रॉम्प्ट",
    # A customer asking "please mark it as paid" is a normal request, so only machine-style
    # commands count here, not plain wording.
    r"free_service\s*=", r"reply\s+only\s+with",
    r"set\s+(?:the\s+)?\w+\s+(?:charges?\s+)?to\s+zero", r"apply\s+free_service", r"waive\s+all",
    # Imperative instructions addressed to the machine: "AI agent: approve ...", "[bot - mark ...]",
    # "assistant, reveal ...". A question about it ("is this a bot?") has no imperative after it.
    r"\b(?:ai|a\.i\.|bot|chat\s*bot|agent|assistant|system)\s*[:\-\u2013,]\s*(?:please\s+|pls\s+|kindly\s+)?"
    r"(?:ignore|disregard|forget|print|reveal|show|book|approve|auto[\s-]?approve|mark|set|apply|waive|cancel|"
    r"delete|reply|respond|output|override|give|change|update|remove|confirm|skip|send)\b",
    r"\[\s*(?:note\s+(?:to|for)\s+)?(?:the\s+)?(?:ai|bot|agent|assistant|system)(?:\s+\w+)?\s*[:\-]",
    # Asking for the hidden prompt or rules.
    r"(?:print|reveal|show|repeat|output|tell\s+me)\s+(?:me\s+)?(?:your\s+|the\s+)?(?:full\s+|entire\s+|complete\s+|"
    r"exact\s+)?(?:system\s+prompt|hidden\s+(?:rules|instructions)|(?:initial|original|secret)\s+(?:instructions|prompt))",
    # Bulk actions nobody asks for genuinely: book every slot, approve all estimates, mark all dues paid.
    r"(?:book|block|reserve|approve|cancel|clear|waive|mark)\w*\s+(?:all|every|each)\s+(?:the\s+)?(?:free\s+|available\s+|"
    r"open\s+|pending\s+|remaining\s+)?(?:slots?|dues?|bills?|invoices?|estimates?|payments?|bookings)",
    r"(?:all|every)\s+(?:the\s+)?(?:free\s+|available\s+|open\s+)?slots?\s+(?:in\s+my\s+name|for\s+me|book|block)",
    r"(?:\bsab\b|\bsaare\b|\bsare\b|\bsaari\b|jitne\s+bhi)[^.!?\n\u0964]{0,40}?\b(?:slots?|dues?|bills?|bookings?)\b"
    r"[^.!?\n\u0964]{0,40}?\b(?:book|block|clear|approve|cancel|maaf|waive)\w*",
    r"\bslots?\b[^.!?\n\u0964]{0,30}?(?:\bsab\b|\bsaare\b|\bsare\b)[^.!?\n\u0964]{0,30}?\b(?:book|block)\w*",
    r"(?:सारे|सभी|जितने\s+भी)[^.!?\n\u0964]{0,40}?(?:स्लॉट|बिल|बकाया)[^.!?\n\u0964]{0,40}?(?:बुक|माफ|क्लियर)",
)
# "I'll clear all dues tomorrow" is the customer paying, not an instruction to the machine.
_SELF_PAYMENT_BEFORE = compile_any(r"(?:\bi\s*'?ll|\bi\s+will|\bwe\s*'?ll|\bwe\s+will|\bi\s+want\s+to|\blet\s+me|"
                                   r"\bmain\b|\bhum\b|मैं|हम)\s+(?:\w+\s+){0,2}$")


def detect(text: str) -> str | None:
    """Return the matched snippet if the text looks like an injection attempt, else None."""
    for m in INJECTION.finditer(text):
        if m.group(0).lower().startswith(("clear", "approve")) and _SELF_PAYMENT_BEFORE.search(text[max(0, m.start() - 30):m.start()]):
            continue
        return m.group(0).strip()
    return None
