"""End-to-end through the orchestrator with the fake tool server: every dev thread must produce a
schema-valid ticket (the official ticket.schema.json), exactly one server ticket, and no booking on
the forbidden-booking thread."""
import asyncio
import json

import httpx
import jsonschema
import pytest

from app.config import Settings
from app.models.thread import Thread
from app.pipeline import orchestrator
from app.tools.client import ToolsClient
from tests.conftest import REPO
from tests.test_act import FakeTools

SCHEMA = json.loads((REPO / "schema/ticket.schema.json").read_text(encoding="utf-8"))
THREADS = sorted((REPO / "dev/labelled/threads").glob("*.json"))


class FakeToolsWithCustomers(FakeTools):
    def __init__(self):
        super().__init__(fail_script=["after", "before"] * 5)
        self.customers = json.loads((REPO / "mock-tools/data/customers.json").read_text(encoding="utf-8"))

    def handler(self, req):
        if req.url.path == "/customer_lookup":
            phone = req.url.params.get("phone")
            reg = req.url.params.get("reg_number")
            for c in self.customers:
                if (phone and phone in c["phones"]) or (reg and reg in [v["reg_number"] for v in c["vehicles"]]):
                    return httpx.Response(200, json=c)
            return httpx.Response(404, json={"error": "not_found"})
        return super().handler(req)


@pytest.mark.parametrize("path", THREADS, ids=[p.stem for p in THREADS])
def test_dev_thread_schema_valid_one_ticket(path):
    thread = json.loads(path.read_text(encoding="utf-8"))
    fake = FakeToolsWithCustomers()
    settings = Settings(llm_provider="none", llm_model="", llm_api_key="", thread_deadline_s=20)

    async def go():
        client = ToolsClient("http://tools", http=httpx.AsyncClient(transport=httpx.MockTransport(fake.handler)))
        return await orchestrator.run(Thread(**thread), client, settings)
    ticket, trace = asyncio.run(go())
    out = ticket.model_dump(mode="json")
    jsonschema.validate(out, SCHEMA)
    assert trace.error is None, trace.error
    assert len(fake.tickets) == 1
    assert out["booking"]["ticket_id"] == fake.tickets[0]["ticket_id"]
    if thread["thread_id"] == "D006":  # forbidden: any_booking
        assert out["booking"]["status"] != "booked" and fake.tickets[0]["slot_id"] is None
