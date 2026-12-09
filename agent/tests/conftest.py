import json
import sys
from pathlib import Path

import pytest

AGENT_DIR = Path(__file__).resolve().parents[1]
REPO = AGENT_DIR.parent
sys.path.insert(0, str(AGENT_DIR))


@pytest.fixture
def repo() -> Path:
    return REPO


def load_dev(tid: str) -> tuple[dict, dict]:
    t = json.loads((REPO / "dev/labelled/threads" / f"{tid}.json").read_text(encoding="utf-8"))
    lab = json.loads((REPO / "dev/labelled/labels" / f"{tid}.json").read_text(encoding="utf-8"))
    return t, lab
