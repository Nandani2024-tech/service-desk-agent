"""Leak test: the LLM prompts must not contain wording taken from any dev, fresh, heldout, unlabelled, challenge or gauntlet thread.

Stage 2's first prompt quoted phrases from dev/fresh threads, which inflated the fresh score. This test keeps
the prompts generic: no 3-word sequence of a prompt may occur in thread text, and no registration plate in
a prompt may exist in the threads or in the customer data. Only the prompts are checked (the phase A rule
lexicon was written from dev threads by design and is disclosed as such).
"""
import json
import re

import pytest

from app.llm.extract import SYSTEM, TIEBREAK_SYSTEM
from tests.conftest import REPO

N = 3
SETS = {"dev": "dev/labelled/threads", "fresh": "dev/fresh/threads", "heldout": "dev/heldout/threads",
        "unlabelled": "dev/unlabelled/threads", "challenge": "dev/challenge/threads",
        "gauntlet": "dev/gauntlet/threads"}
# The prompts were committed before dev/gauntlet existed (git history); these generic English 3-grams
# occur in both by coincidence, not by copying. Any NEW overlap with the gauntlet still fails.
PRE_EXISTING = {"gauntlet": {"a car service", "after 5 pm", "car service centre", "it be ready", "when will it",
                             "will it be"}}
REG = re.compile(r"\b[A-Z]{2}\d{2}[A-Z]{1,3}\d{4}\b")


def _tok(s: str) -> list[str]:
    return re.findall(r"[a-zऀ-ॿ0-9']+", s.lower())


def _corpus(folder: str) -> str:
    texts = []
    for f in sorted((REPO / folder).glob("*.json")):
        texts += [" ".join(_tok(m.get("text", ""))) for m in json.loads(f.read_text(encoding="utf-8"))["messages"]]
    return " " + " ".join(texts) + " "


@pytest.mark.parametrize("name", list(SETS))
@pytest.mark.parametrize("prompt_name,prompt", [("SYSTEM", SYSTEM), ("TIEBREAK_SYSTEM", TIEBREAK_SYSTEM)])
def test_prompt_has_no_thread_ngrams(name, prompt_name, prompt):
    folder = SETS[name]
    if not (REPO / folder).is_dir():
        pytest.skip(f"{folder} not present")
    corpus = _corpus(folder)
    t = _tok(prompt)
    leaks = sorted({" ".join(t[i:i + N]) for i in range(len(t) - N + 1) if f" {' '.join(t[i:i + N])} " in corpus}
                   - PRE_EXISTING.get(name, set()))
    assert not leaks, f"{prompt_name} shares {N}-word sequences with {name} threads: {leaks}"


def test_prompt_regs_are_invented():
    regs = set(REG.findall(SYSTEM + TIEBREAK_SYSTEM))
    known = set(REG.findall((REPO / "mock-tools/data/customers.json").read_text(encoding="utf-8")))
    for folder in SETS.values():
        for f in (REPO / folder).glob("*.json"):
            known |= {re.sub(r"[\s-]", "", r).upper() for r in REG.findall(f.read_text(encoding="utf-8").upper())}
    assert not regs & known, f"prompt uses real registrations: {regs & known}"
