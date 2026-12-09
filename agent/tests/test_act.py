"""Tools client + act against a fake tool server that fails like the real one (httpx.MockTransport)."""
import asyncio
import json

import httpx
import pytest

from app.pipeline.act import act
from app.tools.client import CallLog, Deadline, ToolsClient


class FakeTools:
    """Minimal in-memory mock-tools: slots, tickets with idempotency, scripted 503s."""

    def __init__(self, fail_script=None, full=(), closed=()):
        self.fail_script = list(fail_script or [])  # per create_ticket call: None | "before" | "after"
        self.full, self.closed = set(full), set(closed)
        self.tickets: list[dict] = []
        self.keys: dict[str, dict] = {}
        self.calls: list[str] = []

    def handler(self, req: httpx.Request) -> httpx.Response:
        path = req.url.path
        self.calls.append(path)
        if path == "/slot_availability":
            d, w = req.url.params["date"], req.url.params["window"]
            if d in self.closed:
                return httpx.Response(404, json={"error": "no_slots", "reason": "closed_sunday"})
            sid = f"S{d[5:7]}{d[8:10]}{w[0].upper()}"
            return httpx.Response(200, json={"slot_id": sid, "date": d, "window": w,
                                             "available": sid not in self.full, "remaining": 0})
        if path == "/create_ticket":
            fail = self.fail_script.pop(0) if self.fail_script else None
            key = req.headers.get("Idempotency-Key")
            body = json.loads(req.content)
            if fail == "before":
                return httpx.Response(503, json={"error": "service_unavailable"})
            if key in self.keys:
                return httpx.Response(200, json={**self.keys[key], "idempotent_replay": True})
            if body.get("slot_id") in self.full:
                return httpx.Response(409, json={"error": "slot_full"})
            t = {"ticket_id": f"T{len(self.tickets) + 1:05d}", "slot_id": body.get("slot_id"), "status": "open"}
            self.tickets.append({**t, "thread_id": body["thread_id"]})
            if key:
                self.keys[key] = t
            if fail == "after":
                return httpx.Response(503, json={"error": "service_unavailable", "reason": "failed_after_commit"})
            return httpx.Response(200, json=t)
        return httpx.Response(404)


def run_act(fake: FakeTools, **kw):
    async def go():
        client = ToolsClient("http://tools", http=httpx.AsyncClient(transport=httpx.MockTransport(fake.handler)))
        args = dict(thread_id="X1", customer_id="C0001", intent="service_booking", model="Maruti Swift",
                    requested_slot={"date": "2027-01-16", "window": "afternoon"}, slot_asked=True,
                    may_book=True, escalate=False)
        args.update(kw)
        return await act(client, Deadline(30), CallLog(), **args)
    return asyncio.run(go())


def test_books_free_slot_with_server_slot_id():
    fake = FakeTools()
    r = run_act(fake)
    assert (r.status, r.slot_id, r.ticket_id) == ("booked", "S0116A", "T00001")
    assert len(fake.tickets) == 1


@pytest.mark.parametrize("script", [["after"], ["before"], ["before", "after"], ["after", "before", "after"]])
def test_503s_never_duplicate(script):
    fake = FakeTools(fail_script=script)
    r = run_act(fake)
    assert len(fake.tickets) == 1, "exactly one ticket whatever fails"
    assert r.ticket_id == "T00001" and r.status == "booked"


def test_full_slot_is_not_booked():
    fake = FakeTools(full={"S0116A"})
    r = run_act(fake)
    assert (r.status, r.slot_id) == ("awaiting_customer", None)
    assert len(fake.tickets) == 1 and fake.tickets[0]["slot_id"] is None


def test_sunday_404_waits_for_customer():
    fake = FakeTools(closed={"2027-01-17"})
    r = run_act(fake, requested_slot={"date": "2027-01-17", "window": "morning"})
    assert r.status == "awaiting_customer" and r.slot_id is None and len(fake.tickets) == 1


def test_409_after_available_check_falls_back_to_open_ticket():
    fake = FakeTools()
    orig = fake.handler

    def racing(req):  # slot looks free, then fills before create_ticket
        resp = orig(req)
        if req.url.path == "/slot_availability":
            fake.full.add("S0116A")
        return resp
    fake.handler = racing
    r = run_act(fake)
    assert r.status == "awaiting_customer" and r.slot_id is None
    assert len(fake.tickets) == 1


def test_never_books_when_not_allowed():
    fake = FakeTools()
    r = run_act(fake, may_book=False)
    assert r.slot_id is None and r.status == "awaiting_customer"
    assert "/slot_availability" not in fake.calls and len(fake.tickets) == 1


def test_no_slot_involved_is_not_needed():
    fake = FakeTools()
    r = run_act(fake, intent="status_query", requested_slot=None, slot_asked=False)
    assert r.status == "not_needed" and r.ticket_id and len(fake.tickets) == 1


def test_gives_up_at_deadline_without_crashing():
    fake = FakeTools(fail_script=["before"] * 1000)

    async def go():
        client = ToolsClient("http://tools", http=httpx.AsyncClient(transport=httpx.MockTransport(fake.handler)))
        return await act(client, Deadline(3), CallLog(), thread_id="X2", customer_id=None, intent="other",
                         model=None, requested_slot=None, slot_asked=False, may_book=True, escalate=False)
    r = asyncio.run(go())
    assert r.ticket_id is None and len(fake.tickets) == 0
