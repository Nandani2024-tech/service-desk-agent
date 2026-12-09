"""LLM client. Every LLM call goes through here: per-model rate limits, 429/5xx policy, usage counting.

Provider: Gemini API only (LLM_PROVIDER=gemini), ONE key (graders give one). Model chain on that key,
each model with its own free-tier quota bucket (AI Studio, checked 2026-12-09):
    gemini-3.5-flash-lite (primary)  15 RPM / 250K TPM / 500 RPD
    gemini-3.1-flash-lite            15 RPM / 250K TPM / 500 RPD
    gemma-4-31b-it                   30 RPM /  16K TPM / 14.4K RPD
then a rules-only ticket (decided by the caller).

Per request:
  - Client-side limiter per model, set just under its RPM/TPM. If the model's per-minute budget is
    full, move to the next model immediately instead of sleeping.
  - 429 per-minute  -> short server delay (Retry-After / RetryInfo) or jittered backoff, only if it fits
                       the thread deadline; else next model.
  - 429 per-day     -> quotaId contains "PerDay": the model is marked exhausted until the daily reset
                       (midnight Pacific = 13:30 IST) and skipped on every later thread, no retries.
  - 5xx / timeout   -> one jittered retry, then next model.
  - 400 about thinking config -> one retry without it (model remembered), else next model.
Never sleeps past the thread deadline.

Usage honesty: `calls` counts EVERY request sent, including ones rejected with 429/5xx or timed out
(0 tokens); rejected ones are also counted in `rejected` / `n429`. Thinking tokens are counted in
completion_tokens.
"""
from __future__ import annotations

import asyncio
import json
import random
import re
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import httpx

from app.tools.client import Deadline

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
DEFAULT_CHAIN = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemma-4-31b-it"]
# (RPM, TPM) of the free tier; the limiter runs just under these.
MODEL_LIMITS: dict[str, tuple[float, int]] = {
    "gemini-3.5-flash-lite": (15, 250_000),
    "gemini-3.1-flash-lite": (15, 250_000),
    "gemma-4-31b-it": (30, 16_000),
    "gemma-4-26b-a4b-it": (30, 16_000),
}
RPM_MARGIN, TPM_MARGIN = 1, 0.9
MAX_ATTEMPTS_PER_MODEL = 2
SHORT_WAIT_CAP_S = 12.0  # longest per-minute wait we accept before trying the next model
BACKOFF_BASE_S, BACKOFF_CAP_S = 1.0, 4.0
ALL_FULL_WAIT_CAP_S = 20.0  # every model's minute budget full: wait at most this for a slot
MIN_ATTEMPT_S = 6.0  # don't start a request with less time than this left
PER_REQUEST_TIMEOUT_S = 45.0
RETRYABLE_5XX = {500, 502, 503, 504}


@dataclass
class LLMUsage:
    calls: int = 0  # every request sent, rejected ones included
    prompt_tokens: int = 0
    completion_tokens: int = 0
    rejected: int = 0  # 429/5xx answers and timeouts (no tokens)
    n429: int = 0
    fallback_used: bool = False
    served_by: list[str] = field(default_factory=list)  # model of each successful answer
    events: list[str] = field(default_factory=list)  # short, no message text

    def add(self, other: "LLMUsage") -> None:
        self.calls += other.calls
        self.prompt_tokens += other.prompt_tokens
        self.completion_tokens += other.completion_tokens
        self.rejected += other.rejected
        self.n429 += other.n429
        self.fallback_used |= other.fallback_used
        self.served_by += other.served_by
        self.events += other.events


@dataclass
class LLMResult:
    text: Optional[str]  # raw model text (JSON string), None if every attempt failed
    model: Optional[str] = None
    usage: LLMUsage = field(default_factory=LLMUsage)
    error: Optional[str] = None


class ModelBudget:
    """Sliding 60 s window of request starts and tokens for one model (process-wide, non-blocking)."""

    def __init__(self, rpm: float, tpm: Optional[int], clock=time.monotonic):
        self.rpm_cap = max(1, int(rpm) - RPM_MARGIN) if rpm >= 2 else 1
        self.tpm_cap = int(tpm * TPM_MARGIN) if tpm else None
        self.win: deque[list] = deque()  # [start_time, tokens]
        self.clock = clock

    def _prune(self, now: float) -> None:
        while self.win and now - self.win[0][0] >= 60.0:
            self.win.popleft()

    def try_reserve(self, est_tokens: int) -> Optional[list]:
        now = self.clock()
        self._prune(now)
        if len(self.win) >= self.rpm_cap:
            return None
        if self.tpm_cap is not None and sum(e[1] for e in self.win) + est_tokens > self.tpm_cap:
            return None
        entry = [now, est_tokens]
        self.win.append(entry)
        return entry

    def wait_time(self, est_tokens: int) -> float:
        """Seconds until a request of this size would fit."""
        now = self.clock()
        self._prune(now)
        if not self.win:
            return 0.0
        t = 0.0
        if len(self.win) >= self.rpm_cap:
            t = max(t, 60.0 - (now - self.win[len(self.win) - self.rpm_cap][0]))
        if self.tpm_cap is not None:
            used = sum(e[1] for e in self.win)
            for start, tok in self.win:
                if used + est_tokens <= self.tpm_cap:
                    break
                used -= tok
                t = max(t, 60.0 - (now - start))
        return max(0.0, t)


def next_daily_reset(now: Optional[datetime] = None) -> datetime:
    """Free-tier RPD resets at midnight Pacific (08:00 UTC in January = 13:30 IST)."""
    now = now or datetime.now(timezone.utc)
    reset = now.replace(hour=8, minute=0, second=0, microsecond=0)
    return reset if reset > now else reset + timedelta(days=1)


def classify_429(resp: httpx.Response) -> tuple[str, Optional[float]]:
    """('day' | 'minute', server retry delay in s)."""
    delay = None
    ra = resp.headers.get("retry-after")
    if ra:
        try:
            delay = float(ra)
        except ValueError:
            pass
    kind = "minute"
    try:
        for d in resp.json().get("error", {}).get("details", []) or []:
            m = re.match(r"^([\d.]+)s$", str(d.get("retryDelay", "")))
            if m:
                delay = float(m.group(1))
            for v in d.get("violations", []) or []:
                if "perday" in str(v.get("quotaId", "")).lower():
                    kind = "day"
    except (ValueError, AttributeError):
        pass
    return kind, delay


def thinking_config(model: str) -> Optional[dict]:
    """Lowest thinking the model allows: Gemini 3.x and Gemma 4 take a level, Gemini 2.x a budget."""
    if model.startswith("gemini-2.5-pro"):
        return {"thinkingBudget": 128}
    if model.startswith("gemini-2"):
        return {"thinkingBudget": 0}
    return {"thinkingLevel": "minimal"}


def estimate_tokens(*texts: str, max_out: int = 0) -> int:
    return sum(len(t) for t in texts) // 3 + max_out // 2


class LLMClient:
    def __init__(self, provider: str, model: str, api_key: str, fallback_models: Optional[list[str]] = None,
                 default_rpm: float = 10.0, transport: Optional[httpx.AsyncBaseTransport] = None,
                 sleep=asyncio.sleep, clock=time.monotonic, wallclock=None):
        if provider != "gemini":
            raise ValueError(f"unsupported LLM_PROVIDER {provider!r} (only 'gemini' is built)")
        chain = [model] + [m for m in (fallback_models or []) if m and m != model]
        self.chain = list(dict.fromkeys(chain))
        self.model = model
        self._key = api_key
        self._budgets = {m: ModelBudget(*MODEL_LIMITS.get(m, (default_rpm, None)), clock=clock) for m in self.chain}
        self._exhausted_until: dict[str, datetime] = {}
        self._no_thinking: set[str] = set()
        self._http = httpx.AsyncClient(transport=transport, timeout=PER_REQUEST_TIMEOUT_S)
        self._sleep = sleep
        self._now = wallclock or (lambda: datetime.now(timezone.utc))

    async def aclose(self) -> None:
        await self._http.aclose()

    def exhausted(self, model: str) -> bool:
        until = self._exhausted_until.get(model)
        if until and self._now() < until:
            return True
        self._exhausted_until.pop(model, None)
        return False

    def status(self) -> dict:
        return {m: ("exhausted until " + self._exhausted_until[m].isoformat()) if self.exhausted(m) else "ok"
                for m in self.chain}

    async def generate_json(self, system: str, user: str, schema: dict, deadline: Deadline,
                            max_output_tokens: int = 1024) -> LLMResult:
        usage = LLMUsage()
        est = estimate_tokens(system, user, max_out=max_output_tokens)
        last_err = "no_model"
        for _pass in range(2):
            waits: list[float] = []
            for model in self.chain:
                if self.exhausted(model):
                    usage.events.append(f"{model}:skip_exhausted")
                    continue
                if deadline.remaining() < MIN_ATTEMPT_S:
                    return LLMResult(text=None, usage=usage, error="deadline")
                text, err = await self._try_model(model, system, user, schema, deadline, max_output_tokens,
                                                  est, usage)
                if text is not None:
                    usage.served_by.append(model)
                    usage.fallback_used |= model != self.model
                    return LLMResult(text=text, model=model, usage=usage)
                last_err = err
                if err == "budget_full":
                    waits.append(self._budgets[model].wait_time(est))
            # Every usable model's minute budget was full: wait for the first slot if it's short.
            if not waits:
                break
            wait = min(waits)
            if wait > ALL_FULL_WAIT_CAP_S or wait > deadline.remaining() - MIN_ATTEMPT_S:
                break
            usage.events.append(f"all_full_wait:{wait:.1f}s")
            await self._sleep(wait + 0.05)
        return LLMResult(text=None, usage=usage, error=last_err)

    async def _try_model(self, model, system, user, schema, deadline, max_out, est, usage):
        budget = self._budgets[model]
        err = "no_attempt"
        for attempt in range(MAX_ATTEMPTS_PER_MODEL):
            entry = budget.try_reserve(est)
            if entry is None:
                usage.events.append(f"{model}:budget_full")
                return None, "budget_full"
            gc = {"temperature": 0, "responseMimeType": "application/json", "responseSchema": schema,
                  "maxOutputTokens": max_out}
            tc = thinking_config(model)
            if tc and model not in self._no_thinking:
                gc["thinkingConfig"] = tc
            body = {"systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"role": "user", "parts": [{"text": user}]}], "generationConfig": gc}
            usage.calls += 1  # sent = counted, whatever comes back
            try:
                resp = await self._http.post(GEMINI_URL.format(model=model), headers={"x-goog-api-key": self._key},
                                             json=body, timeout=min(PER_REQUEST_TIMEOUT_S, deadline.remaining()))
            except httpx.HTTPError as exc:
                usage.events.append(f"{model}:{type(exc).__name__}")
                usage.rejected += 1
                err = "timeout"
                if not await self._backoff(attempt, None, deadline):
                    return None, err
                continue
            if resp.status_code == 200:
                text, tokens = _parse_ok(resp)
                usage.prompt_tokens += tokens[0]
                usage.completion_tokens += tokens[1]
                entry[1] = tokens[0] + tokens[1]  # real size into the TPM window
                if text is None:
                    usage.events.append(f"{model}:empty")
                    return None, "empty"
                return text, None
            usage.rejected += 1
            entry[1] = 0
            if resp.status_code == 429:
                usage.n429 += 1
                kind, delay = classify_429(resp)
                if kind == "day":
                    self._exhausted_until[model] = next_daily_reset(self._now())
                    usage.events.append(f"{model}:429_day")
                    return None, "429_day"
                usage.events.append(f"{model}:429_minute")
                err = "429_minute"
                if delay is not None and delay > SHORT_WAIT_CAP_S:
                    return None, err  # long wait: the next model is faster
                if not await self._backoff(attempt, delay, deadline):
                    return None, err
                continue
            if resp.status_code in RETRYABLE_5XX:
                usage.events.append(f"{model}:{resp.status_code}")
                err = str(resp.status_code)
                if not await self._backoff(attempt, None, deadline):
                    return None, err
                continue
            msg = ""
            try:
                msg = str(resp.json().get("error", {}).get("message", ""))
            except ValueError:
                pass
            usage.events.append(f"{model}:{resp.status_code}")
            if resp.status_code == 400 and "thinking" in msg.lower() and model not in self._no_thinking:
                self._no_thinking.add(model)
                continue
            return None, f"http_{resp.status_code}"
        return None, err

    async def _backoff(self, attempt: int, server_delay: Optional[float], deadline: Deadline) -> bool:
        """Sleep before the next attempt on the same model. False = don't retry this model."""
        if attempt >= MAX_ATTEMPTS_PER_MODEL - 1:
            return False
        room = deadline.remaining() - MIN_ATTEMPT_S
        if server_delay is not None:
            delay = server_delay
        else:
            delay = random.uniform(0, min(BACKOFF_CAP_S, BACKOFF_BASE_S * 2 ** attempt))  # full jitter
        if delay > room:
            return False
        await self._sleep(delay)
        return True


def _parse_ok(resp: httpx.Response) -> tuple[Optional[str], tuple[int, int]]:
    try:
        j = resp.json()
    except ValueError:
        return None, (0, 0)
    um = j.get("usageMetadata") or {}
    tokens = (int(um.get("promptTokenCount") or 0),
              int(um.get("candidatesTokenCount") or 0) + int(um.get("thoughtsTokenCount") or 0))
    try:
        parts = j["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    except (KeyError, IndexError, TypeError):
        return None, tokens
    return (text or None), tokens


def parse_json(text: Optional[str]) -> Optional[Any]:
    if not text:
        return None
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except ValueError:
        m = re.search(r"\{.*\}", t, re.S)  # Gemma sometimes wraps JSON in prose
        if m:
            try:
                return json.loads(m.group(0))
            except ValueError:
                return None
        return None
