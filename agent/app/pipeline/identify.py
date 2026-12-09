"""Step 4: who is the customer, and which of their cars is this about.

Round 1 (parallel): customer_lookup for every phone in the thread (dealer messages included) and for
every registration number found in the text. Round 2 (phase B): a reg number spoken in a voice note,
extracted by the LLM. Round 3, last resort: nobody found by phone or reg, and the customer states their
OWN name -> customer_lookup(name=...). Accepted only if exactly one customer is left, narrowed by the car
model they mention; a bare first name with no model is never enough (16 full names are shared by two
customers, and first names by many more).
"""
from __future__ import annotations

import re
import asyncio
from dataclasses import dataclass, field
from typing import Optional

from app.pipeline.preprocess import Prepared
from app.pipeline.rules import vehicle as vrules
from app.tools.client import CallLog, Deadline, ToolsClient


@dataclass
class Identity:
    customer: Optional[dict] = None
    conflict: bool = False  # two lookups resolved to different customers
    found_ids: list[str] = field(default_factory=list)
    lookups: list[dict] = field(default_factory=list)

    @property
    def customer_id(self) -> Optional[str]:
        return self.customer.get("customer_id") if self.customer else None


async def lookup_all(tools: ToolsClient, deadline: Deadline, log: CallLog,
                     phones: list[str], regs: list[str]) -> Identity:
    jobs = [("phone", p) for p in phones] + [("reg_number", r) for r in regs]
    results = await asyncio.gather(*[
        tools.customer_lookup(deadline, log, **{kind: value}) for kind, value in jobs])

    ident = Identity()
    by_id: dict[str, dict] = {}
    order: list[str] = []
    for (kind, value), res in zip(jobs, results):
        ident.lookups.append({"by": kind, "value": value, "status": res.status})
        if res.ok and isinstance(res.data, dict) and res.data.get("customer_id"):
            cid = res.data["customer_id"]
            if cid not in by_id:
                by_id[cid] = res.data
                order.append(cid)
    ident.found_ids = order
    if order:
        ident.customer = by_id[order[0]]  # customer-message phones were looked up first
        ident.conflict = len(order) > 1
    return ident


@dataclass
class VehicleChoice:
    model: Optional[str] = None
    reg_number: Optional[str] = None
    ambiguous: bool = False  # several cars on file and the customer named none of them
    insurance_expiry: Optional[str] = None


def choose_vehicle(customer: Optional[dict], customer_text: str, regs_in_text: list[str],
                   llm_model: Optional[str] = None) -> VehicleChoice:
    """llm_model: the car the LLM says the customer talks about (phase B). Used only when the rules
    find no named car, and only if it matches a car on file (or, for unknown customers, a known model)."""
    if customer:
        vehicles = customer.get("vehicles") or []
        by_reg = {vrules.normalise_reg(v.get("reg_number")): v for v in vehicles}
        for reg in regs_in_text:
            if reg in by_reg:
                return _from_db(by_reg[reg])
        owned_models = [v.get("model") for v in vehicles]
        named = vrules.pick_named_model(customer_text, owned_models)
        if not named and llm_model:
            named = vrules.pick_named_model(llm_model, owned_models) or next(
                (m for m in owned_models if m and m.lower() == llm_model.strip().lower()), None)
        if named:
            return _from_db(next(v for v in vehicles if v.get("model") == named))
        if len(vehicles) == 1:
            return _from_db(vehicles[0])
        if vehicles:
            return VehicleChoice(ambiguous=True)
    # Unknown customer (or no cars on file): take what the customer wrote.
    model = vrules.pick_named_model(customer_text)
    if model is None and llm_model:
        model = vrules.pick_named_model(llm_model) or _model_as_written(llm_model, customer_text)
    return VehicleChoice(model=model, reg_number=regs_in_text[0] if regs_in_text else None)


def _model_as_written(llm_model: str, customer_text: str) -> Optional[str]:
    """A model outside our model list (the plate is not in the DB either): keep it only if the customer
    really wrote it, i.e. its model word appears in their own text."""
    words = [w for w in llm_model.split() if len(w) >= 3]
    if words and words[-1].lower() in customer_text.lower():
        return " ".join(w if w.isupper() else w[:1].upper() + w[1:] for w in llm_model.split())
    return None


# The customer's own name, stated in their own message. Capitalised words only (names), 1-3 of them.
_NAME = r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})"
_STATED_NAME = [
    re.compile(r"\b(?:[Mm]y name is|[Mm]y name'?s|[Nn]ame'?s|[Nn]ame is)\s+" + _NAME),
    re.compile(r"\b(?:[Mm]era|[Mm]eraa)\s+naam\s+" + _NAME),
    re.compile(r"(?:^|[.!?,]\s*|\b(?:[Hh]i|[Hh]ello|[Hh]ey|[Nn]amaste)\W+)" + _NAME + r"\s+here\b"),
    re.compile(r"(?:^|[.!?]\s*|\b(?:[Hh]i|[Hh]ello|[Hh]ey|[Nn]amaste)\W+)[Tt]his is\s+" + _NAME + r"\b"),
]
_NOT_A_NAME = {"Sir", "Madam", "Here", "The", "Your", "Customer", "Service", "Team", "Bhai", "Ji", "Not", "Very"}


def stated_name(customer_text: str) -> Optional[str]:
    """The name the customer gives for themselves ("my name is ...", "... here"), else None."""
    for rx in _STATED_NAME:
        m = rx.search(customer_text)
        if m:
            words = [w for w in m.group(1).split() if w not in _NOT_A_NAME]
            if words:
                return " ".join(words)
    return None


def pick_by_name(matches: list[dict], name: str, customer_text: str, llm_model: Optional[str]) -> Optional[dict]:
    """Exactly one customer, narrowed by the car model the customer mentions; otherwise None."""
    if not matches or not name:
        return None
    all_models = sorted({v.get("model") for c in matches for v in c.get("vehicles") or [] if v.get("model")})
    model = vrules.pick_named_model(customer_text, all_models)
    if model is None and llm_model:
        model = vrules.pick_named_model(llm_model, all_models) or next(
            (m for m in all_models if m.lower() == llm_model.strip().lower()), None)
    if model:
        left = [c for c in matches if any(v.get("model") == model for v in c.get("vehicles") or [])]
        return left[0] if len(left) == 1 else None
    full = [c for c in matches if c.get("name", "").lower() == name.lower()]
    return full[0] if len(name.split()) >= 2 and len(full) == 1 and len(matches) == 1 else None


async def lookup_by_name(tools: ToolsClient, deadline: Deadline, log: CallLog, ident: Identity, name: str,
                         customer_text: str, llm_model: Optional[str]) -> None:
    res = await tools.customer_lookup(deadline, log, name=name)
    matches = res.data.get("matches", []) if res.ok and isinstance(res.data, dict) else []
    chosen = pick_by_name(matches, name, customer_text, llm_model)
    ident.lookups.append({"by": "name", "value": name, "status": res.status, "matches": len(matches),
                          "accepted": chosen.get("customer_id") if chosen else None})
    if chosen:
        ident.customer, ident.found_ids = chosen, [chosen["customer_id"]]


def _from_db(v: dict) -> VehicleChoice:
    return VehicleChoice(model=v.get("model"), reg_number=vrules.normalise_reg(v.get("reg_number")),
                         insurance_expiry=v.get("insurance_expiry"))


async def identify(prep: Prepared, tools: ToolsClient, deadline: Deadline, log: CallLog,
                   regs: list[str]) -> Identity:
    return await lookup_all(tools, deadline, log, prep.phones, regs)
