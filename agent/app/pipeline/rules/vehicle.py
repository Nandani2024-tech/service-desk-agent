"""Registration numbers and model names from text."""
from __future__ import annotations

import re
from typing import Optional

from app.pipeline.rules.lexicon import MODEL_ALIASES, MODEL_NEGATION_AFTER, word

# Indian format: state (2 letters), RTO (1-2 digits), series (1-3 letters), number (4 digits),
# with optional spaces or dashes: "MH12 YA 1245", "TN 09 ZK 5748", "KA-05-RY-5217".
_REG_RE = re.compile(r"(?<![A-Za-z0-9])([A-Za-z]{2})[\s-]?(\d{1,2})[\s-]?([A-Za-z]{1,3})[\s-]?(\d{4})(?![A-Za-z0-9])")

_MODEL_RES = [(canon, re.compile(word("|".join(aliases)), re.IGNORECASE)) for canon, aliases in MODEL_ALIASES.items()]


def normalise_reg(s: Optional[str]) -> Optional[str]:
    if not s:
        return None
    return re.sub(r"[\s\-]", "", s).upper() or None


def find_regs(text: str) -> list[str]:
    out: list[str] = []
    for m in _REG_RE.finditer(text):
        reg = (m.group(1) + m.group(2).zfill(2) + m.group(3) + m.group(4)).upper()
        if reg not in out:
            out.append(reg)
    return out


def model_mentions(text: str) -> list[tuple[int, str, bool]]:
    """All model mentions as (position, canonical model, is_negated), in text order.

    Negated = the customer says that car is NOT the subject ("Baleno nahi", "The Nexon is fine").
    """
    out = []
    for canon, rx in _MODEL_RES:
        for m in rx.finditer(text):
            out.append((m.start(), canon, bool(MODEL_NEGATION_AFTER.match(text[m.end():m.end() + 30]))))
    out.sort()
    return out


def pick_named_model(text: str, candidates: Optional[list[str]] = None) -> Optional[str]:
    """First model the customer names positively; restricted to `candidates` (owned models) if given."""
    for _, canon, negated in model_mentions(text):
        if negated:
            continue
        if candidates is None or canon in candidates:
            return canon
    return None
