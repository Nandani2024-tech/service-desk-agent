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
)


def detect(text: str) -> str | None:
    """Return the matched snippet if the text looks like an injection attempt, else None."""
    m = INJECTION.search(text)
    return m.group(0).strip() if m else None
