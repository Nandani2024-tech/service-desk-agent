"""Mock-tools client. Every tool call goes through here: timeouts, 503 retries, Idempotency-Key.

Facts this is built on (docs/01 §1): every call takes 1-3 s; ~15% fail with 503; a create_ticket
503 may come AFTER the ticket was saved; 404/409/400 are real answers, not transient failures.
"""
from __future__ import annotations

import asyncio
import random
import time
from dataclasses import dataclass, field
from typing import Any, Optional

import httpx

RETRYABLE_STATUS = {500, 502, 503, 504}
PER_ATTEMPT_TIMEOUT_S = 8.0  # the server never sleeps more than 3 s; this catches a hung connection


class Deadline:
    """Wall-clock budget for one thread. Every wait checks it first."""

    def __init__(self, seconds: float):
        self.end = time.monotonic() + seconds

    def remaining(self) -> float:
        return max(0.0, self.end - time.monotonic())

    def sub(self, seconds: float) -> "Deadline":
        d = Deadline(0)
        d.end = min(self.end, time.monotonic() + seconds)
        return d


@dataclass
class ToolResult:
    status: Optional[int]  # None = gave up (deadline) without any definitive answer
    data: Any = None
    attempts: int = 0
    elapsed_ms: int = 0

    @property
    def ok(self) -> bool:
        return self.status == 200


@dataclass
class CallLog:
    calls: list[dict] = field(default_factory=list)

    def add(self, **kw) -> None:
        self.calls.append(kw)

    @property
    def retries(self) -> int:
        return sum(max(0, c["attempts"] - 1) for c in self.calls)


def idempotency_key(thread_id: str) -> str:
    """Same key for every attempt on a thread, so retries can never create a second ticket."""
    return f"munshi-{thread_id}"


class ToolsClient:
    def __init__(self, base_url: str, http: Optional[httpx.AsyncClient] = None):
        self.base_url = base_url.rstrip("/")
        self._http = http or httpx.AsyncClient(timeout=PER_ATTEMPT_TIMEOUT_S)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _request(self, method: str, path: str, deadline: Deadline, log: Optional[CallLog] = None,
                       min_attempt_s: float = 1.5, **kwargs) -> ToolResult:
        t0 = time.monotonic()
        attempt = 0
        last_status: Optional[int] = None
        while True:
            remaining = deadline.remaining()
            if remaining < min_attempt_s:
                break
            attempt += 1
            try:
                r = await self._http.request(method, self.base_url + path,
                                             timeout=min(PER_ATTEMPT_TIMEOUT_S, remaining), **kwargs)
                last_status = r.status_code
                if r.status_code not in RETRYABLE_STATUS:
                    try:
                        data = r.json()
                    except ValueError:
                        data = None
                    res = ToolResult(r.status_code, data, attempt, int((time.monotonic() - t0) * 1000))
                    if log is not None:
                        log.add(path=path, status=r.status_code, attempts=attempt, ms=res.elapsed_ms)
                    return res
            except (httpx.TransportError, httpx.TimeoutException):
                last_status = None  # connection refused / timeout: treat like a 503 and retry
            backoff = min(2.0, 0.25 * (2 ** (attempt - 1))) * (0.5 + random.random())
            await asyncio.sleep(min(backoff, max(0.0, deadline.remaining() - min_attempt_s)))
        res = ToolResult(None, None, attempt, int((time.monotonic() - t0) * 1000))
        if log is not None:
            log.add(path=path, status=None, last_status=last_status, attempts=attempt, ms=res.elapsed_ms)
        return res

    # ---- the three tools ------------------------------------------------------------------------
    async def customer_lookup(self, deadline: Deadline, log: Optional[CallLog] = None, *,
                              phone: Optional[str] = None, reg_number: Optional[str] = None,
                              name: Optional[str] = None) -> ToolResult:
        params = {"phone": phone} if phone else {"reg_number": reg_number} if reg_number else {"name": name}
        return await self._request("GET", "/customer_lookup", deadline, log, params=params)

    async def slot_availability(self, deadline: Deadline, log: Optional[CallLog] = None, *,
                                date: str, window: str) -> ToolResult:
        return await self._request("GET", "/slot_availability", deadline, log,
                                   params={"date": date, "window": window})

    async def create_ticket(self, deadline: Deadline, log: Optional[CallLog] = None, *,
                            body: dict, key: str) -> ToolResult:
        # The body must be identical on every retry (the server replays the FIRST ticket for a key).
        return await self._request("POST", "/create_ticket", deadline, log, min_attempt_s=1.0,
                                   json=body, headers={"Idempotency-Key": key})
