"""NVIDIA NIM client: LLM chat (streaming), NeMo Retriever embeddings, and reranking.

All three talk plain HTTP so the exact same code works with:
  - hosted NVIDIA API catalog  (https://integrate.api.nvidia.com/v1  + nvapi-... key)
  - self-hosted NIM containers  (http://localhost:8000/v1 etc, running on your own GPU)
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from typing import AsyncIterator, Sequence

import httpx

from .config import Settings

log = logging.getLogger("prajna.nvidia")


class NvidiaError(RuntimeError):
    pass


class _Retry(Exception):
    """Internal: the streaming request hit a busy endpoint before any token; ask once more after `wait` s."""
    def __init__(self, why: str, wait: float):
        super().__init__(why)
        self.why, self.wait = why, wait


class ModelUnavailable(NvidiaError):
    """NVIDIA says this hosted model can't be used right now (DEGRADED, retired, function not found)."""


# NVIDIA answers 400 "Function id '...': DEGRADED function cannot be invoked" while a hosted model is being
# repaired, and 404/410 once it is retired. Those are about the model, not the request, so another model can
# take over. A plain 400 (bad parameter) or 429 (rate limit) is NOT treated as "model down".
_DOWN_TEXT = re.compile(r"DEGRADED|cannot be invoked|function[^\n]{0,80}not found|not found for account|"
                        r"model[^\n]{0,40}(?:not found|does not exist|deprecated|retired|unavailable)|end of life", re.I)


# Busy, not broken: NVIDIA's gateway answers 429 when the key is over its rate limit for a moment and 502/503/504 when
# an upstream replica hiccups. In the 2026-12-21 benchmark one 429 turned a whole answer into quoted sentences, because
# the backup model was the same Lightning stand-in. These get one more try after a short pause.
TRANSIENT = (429, 502, 503, 504)


def retry_after(r: httpx.Response, default: float) -> float:
    """Seconds to wait before the one retry: NVIDIA's Retry-After for a 429 (capped at 4 s), else `default`."""
    try:
        ra = float(r.headers.get("retry-after", ""))
    except ValueError:
        ra = None
    if r.status_code == 429 and ra is not None and ra >= 0:
        return min(ra, 4.0)
    return default


def unavailable(status: int, body: str) -> bool:
    if status in (404, 410):
        return True
    return status in (400, 422, 500, 502, 503) and bool(_DOWN_TEXT.search(body or ""))


class NvidiaClient:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None):
        self.s = settings
        self._client = client or httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0))
        # circuit breaker: a retired/missing endpoint (404/410) is skipped for the rest of the process
        self.dead: set[str] = set()
        # chat models NVIDIA reported unavailable -> (monotonic time they may be tried again, reason)
        self.down: dict[str, tuple[float, str]] = {}
        # how often each model stood in for another: "bolt -> lightning" -> count (for /api/health)
        self.stand_ins: dict[str, int] = {}
        # chat models that recently timed out: model -> monotonic times of the timeouts (see note_timeout)
        self.strikes: dict[str, list[float]] = {}
        # which model really answered the last request for each asked model (a hedge can switch it per call)
        self.last_served: dict[str, str] = {}
        # Embed / Rerank: kind -> (monotonic time they may be tried again, "unavailable" | "slow"), and recent
        # timeouts per kind (see _ret_post)
        self.ret_down: dict[str, tuple[float, str]] = {}
        self.ret_strikes: dict[str, list[float]] = {}

    # ------------------------------------------------------------ stand-ins
    def chain(self) -> list[str]:
        """Every chat model Prajna may use for text, in order of preference."""
        s = self.s
        spares = getattr(s, "llm_spare_models", []) or []
        return [m for m in dict.fromkeys([s.llm_model, s.llm_fast_model, s.llm_backup_model, *spares]) if m]

    def is_down(self, model: str) -> bool:
        until = self.down.get(model)
        if until and until[0] <= time.monotonic():
            self.down.pop(model, None)          # cool-down over: give it another try
            return False
        return bool(until)

    def mark_down(self, model: str, reason: str, secs: float | None = None) -> None:
        if secs is None:
            secs = float(getattr(self.s, "llm_down_seconds", 600) or 600)
        self.down[model] = (time.monotonic() + secs, reason[:160])
        log.warning("model %s unavailable for %.0fs: %s", model, secs, reason[:160])

    def why_down(self, model: str) -> str:
        """'slow' when the model was skipped for timing out, 'unavailable' when NVIDIA reported it down."""
        reason = (self.down.get(model) or (0, ""))[1]
        return "slow" if reason.startswith("slow:") else "unavailable"

    def note_timeout(self, model: str) -> None:
        """A request to `model` timed out (or lost a hedge race). NVIDIA sometimes leaves a hosted model
        'up' but answering in 10-60 s instead of 1 s; every request then waits for its timeout. After
        `llm_slow_strikes` timeouts within `llm_slow_window` seconds the model is skipped like a down one
        (for `llm_slow_seconds`), so the next requests go straight to its stand-in."""
        if model not in self.chain() or self.is_down(model):
            return
        now = time.monotonic()
        window = float(getattr(self.s, "llm_slow_window", 300) or 300)
        hits = [t for t in self.strikes.get(model, []) if now - t < window] + [now]
        self.strikes[model] = hits
        need = int(getattr(self.s, "llm_slow_strikes", 2) or 2)
        if len(hits) >= need:
            self.strikes.pop(model, None)
            self.mark_down(model, f"slow: timed out {len(hits)} times in {window / 60:.0f} min",
                           float(getattr(self.s, "llm_slow_seconds", 300) or 300))

    def note_ok(self, model: str) -> None:
        self.strikes.pop(model, None)

    def stand_in(self, model: str) -> str | None:
        """The model that answers in place of `model` while it is down (None if it isn't in the chain).
        The main and fast models stand in for each other first; spares come last."""
        chain = self.chain()
        if model not in chain:
            return None
        pref = [m for m in chain if m != model]
        if model == self.s.llm_fast_model or model == self.s.llm_backup_model:
            pref.sort(key=lambda m: 0 if m == self.s.llm_model else 1)
        return next((m for m in pref if not self.is_down(m)), None)

    def serving(self, model: str | None = None) -> str:
        """Which model actually answers a request for `model` right now."""
        model = model or self.s.llm_model
        if self.is_down(model):
            return self.stand_in(model) or model
        return model

    def status(self) -> dict:
        now = time.monotonic()
        down = {m: {"retry_in_s": max(0, round(t - now)), "reason": why, "stand_in": self.stand_in(m)}
                for m, (t, why) in list(self.down.items()) if t > now}
        down.update(self.retrieval_status())
        return {"down": down, "stand_ins": dict(self.stand_ins)}

    def _note_stand_in(self, asked: str, used: str) -> None:
        key = f"{asked} -> {used}"
        self.stand_ins[key] = self.stand_ins.get(key, 0) + 1

    # ------------------------------------------------------------------ utils
    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.s.nvidia_api_key:
            h["Authorization"] = f"Bearer {self.s.nvidia_api_key}"
        return h

    @property
    def enabled(self) -> bool:
        return self.s.nvidia_enabled

    async def aclose(self) -> None:
        await self._client.aclose()

    # ------------------------------------------------------------------- chat
    async def chat(self, messages: list[dict], *, model: str | None = None,
                   temperature: float = 0.2, max_tokens: int = 512, fallback: bool = True,
                   hedge: float | None = None) -> str:
        """Non-streaming completion. If NVIDIA reports the model unavailable (DEGRADED/retired), another
        model from the chain answers instead (fallback=False: raise, e.g. for the daily health check).
        hedge=N: if the model has not answered after N seconds, its stand-in is asked too and the first
        good reply wins (for short, latency-critical calls such as query planning)."""
        asked = model or self.s.llm_model
        tried: set[str] = set()
        current = self._pick(asked, fallback)
        while True:
            tried.add(current)
            try:
                if hedge and fallback:
                    out, current = await self._hedged(messages, current, temperature, max_tokens, hedge, tried)
                else:
                    out = await self._attempt(messages, current, temperature, max_tokens)
            except ModelUnavailable as e:
                if not fallback or current not in self.chain():
                    raise
                self.mark_down(current, str(e))
                nxt = self.stand_in(asked)
                if not nxt or nxt in tried:
                    raise
                current = nxt
                continue
            if current != asked:
                self._note_stand_in(asked, current)
            self.last_served[asked] = current
            return out

    async def _attempt(self, messages: list[dict], model: str, temperature: float, max_tokens: int,
                       strike: bool = True) -> str:
        """One request; a timeout (the caller's wait_for cancelling us, or httpx giving up) is a strike."""
        try:
            out = await self._chat_once(messages, model, temperature, max_tokens)
        except asyncio.CancelledError:
            if strike:
                self.note_timeout(model)
            raise
        except httpx.TimeoutException as e:
            if strike:
                self.note_timeout(model)
            raise NvidiaError(f"LLM timeout: {type(e).__name__}") from e
        self.note_ok(model)
        return out

    async def _hedged(self, messages: list[dict], model: str, temperature: float, max_tokens: int,
                      after: float, tried: set[str]) -> tuple[str, str]:
        """Ask `model`; if it is still silent after `after` seconds, ask its stand-in as well and return
        (reply, model that gave it) for the first good reply. The slow model gets a strike."""
        first = asyncio.ensure_future(self._attempt(messages, model, temperature, max_tokens, strike=False))
        try:
            done, _ = await asyncio.wait({first}, timeout=after)
        except asyncio.CancelledError:
            first.cancel()
            self.note_timeout(model)
            raise
        alt = None if done else self.stand_in(model)
        if done or not alt or alt in tried:
            try:
                return await first, model           # cancelling us cancels the task too
            except asyncio.CancelledError:
                self.note_timeout(model)
                raise
        tried.add(alt)
        second = asyncio.ensure_future(self._attempt(messages, alt, temperature, max_tokens, strike=False))
        pending = {first, second}
        try:
            while pending:
                done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                for t in done:
                    if t.exception() is None:
                        for p in pending:
                            p.cancel()
                        if t is second:
                            self.note_timeout(model)   # the stand-in had to answer: the asked model was slow
                            log.info("hedge: %s answered for slow %s", alt, model)
                            return t.result(), alt
                        return t.result(), model
        except asyncio.CancelledError:
            for t in (first, second):
                t.cancel()
            self.note_timeout(model)
            raise
        # both failed: report the asked model's error (the caller decides whether it is "down")
        raise first.exception()

    def _pick(self, asked: str, fallback: bool) -> str:
        if fallback and self.is_down(asked):
            return self.stand_in(asked) or asked
        return asked

    async def _chat_once(self, messages: list[dict], model: str, temperature: float, max_tokens: int) -> str:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False,
            **self.s.llm_extra_body,
        }
        r = await self._post_retry(f"{self.s.llm_base_url}/chat/completions", payload)
        if r.status_code >= 400:
            err = ModelUnavailable if unavailable(r.status_code, r.text) else NvidiaError
            raise err(f"LLM HTTP {r.status_code}: {r.text[:300]}")
        data = r.json()
        return strip_reasoning(data["choices"][0]["message"].get("content") or "")

    def _retry_delay(self) -> float:
        return float(getattr(self.s, "llm_retry_delay", 1.2) or 0.0)

    async def _post_retry(self, url: str, payload: dict) -> httpx.Response:
        """POST, and once more after a short pause if NVIDIA is busy (429/502/503/504) or the connection dropped
        before an answer. A model reported down (DEGRADED, 404) is not retried here: it gets a stand-in."""
        for attempt in (0, 1):
            try:
                r = await self._client.post(url, headers=self._headers(), json=payload)
            except (httpx.ConnectError, httpx.RemoteProtocolError) as e:
                if attempt:
                    raise NvidiaError(f"LLM connection failed: {type(e).__name__}") from e
                log.info("NVIDIA connection failed (%s), retrying once", type(e).__name__)
                await asyncio.sleep(self._retry_delay())
                continue
            if attempt or r.status_code not in TRANSIENT or unavailable(r.status_code, r.text):
                return r
            log.info("NVIDIA HTTP %s for %s, retrying once", r.status_code, payload.get("model"))
            await asyncio.sleep(retry_after(r, self._retry_delay()))
        return r  # pragma: no cover

    async def chat_stream(self, messages: list[dict], *, model: str | None = None,
                          temperature: float = 0.2, max_tokens: int = 1400) -> AsyncIterator[str]:
        """Streams answer tokens via Server-Sent Events from the NIM endpoint. A model NVIDIA reports as
        unavailable is replaced before the first token (never mid-answer)."""
        asked = model or self.s.llm_model
        tried: set[str] = set()
        current = self._pick(asked, True)
        while True:
            tried.add(current)
            try:
                async for piece in self._stream_once(messages, current, temperature, max_tokens):
                    yield piece
                if current != asked:
                    self._note_stand_in(asked, current)
                return
            except ModelUnavailable as e:
                if current not in self.chain():
                    raise
                self.mark_down(current, str(e))
                nxt = self.stand_in(asked)
                if not nxt or nxt in tried:
                    raise
                current = nxt

    async def _stream_once(self, messages: list[dict], model: str, temperature: float,
                           max_tokens: int) -> AsyncIterator[str]:
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "top_p": 0.9,
            "max_tokens": max_tokens,
            "stream": True,
            **self.s.llm_extra_body,
        }
        headers = self._headers() | {"Accept": "text/event-stream"}
        filt = ReasoningFilter()
        for attempt in (0, 1):
            # nothing has been yielded before the status check, so a busy endpoint can be asked once more
            try:
                async for piece in self._stream_lines(payload, headers, filt, last=bool(attempt)):
                    yield piece
                break
            except _Retry as e:
                log.info("NVIDIA %s for %s, retrying once", e.why, model)
                await asyncio.sleep(e.wait)
        tail = filt.flush()
        if tail:
            yield tail

    async def _stream_lines(self, payload: dict, headers: dict, filt: "ReasoningFilter",
                            last: bool) -> AsyncIterator[str]:
        try:
            cm = self._client.stream("POST", f"{self.s.llm_base_url}/chat/completions", headers=headers, json=payload)
            r = await cm.__aenter__()
        except (httpx.ConnectError, httpx.RemoteProtocolError) as e:
            if last:
                raise NvidiaError(f"LLM connection failed: {type(e).__name__}") from e
            raise _Retry(type(e).__name__, self._retry_delay()) from e
        try:
            if r.status_code >= 400:
                body = (await r.aread()).decode(errors="ignore")
                down = unavailable(r.status_code, body)
                if not last and not down and r.status_code in TRANSIENT:
                    raise _Retry(f"HTTP {r.status_code}", retry_after(r, self._retry_delay()))
                err = ModelUnavailable if down else NvidiaError
                raise err(f"LLM HTTP {r.status_code}: {body[:300]}")
            async for line in r.aiter_lines():
                if not line.startswith("data:"):
                    continue
                chunk = line[5:].strip()
                if chunk == "[DONE]":
                    break
                try:
                    choices = json.loads(chunk).get("choices") or []
                    if not choices:          # e.g. trailing usage-only chunk
                        continue
                    delta = choices[0].get("delta", {})
                except (json.JSONDecodeError, KeyError, IndexError):
                    continue
                # Reasoning models may send `reasoning_content`; we only surface the final answer.
                text = delta.get("content")
                if text:
                    out = filt.feed(text)
                    if out:
                        yield out
        finally:
            await cm.__aexit__(None, None, None)

    # ------------------------------------------------- retrieval models guard
    # Embed 1B and Rerank 8B have no stand-in, but they must never make an answer wait. NVIDIA sometimes
    # reports them DEGRADED (fast 400) and sometimes leaves them hanging for a minute; before this guard
    # every answer then waited up to 60 s per call. Now each call has a short timeout, a model NVIDIA
    # reports down is skipped for `llm_down_seconds`, and one that times out twice within
    # `llm_slow_window` is skipped for `llm_slow_seconds`. While skipped, calls fail at once with a
    # readable reason, and every caller already falls back to keyword ranking / shared words.
    RETRIEVAL_NAMES = {"embed": "Embed", "rerank": "Rerank"}

    def _ret_key(self, kind: str) -> str:
        return self.s.embed_model if kind == "embed" else self.s.rerank_model

    def retrieval_label(self, kind: str) -> str:
        try:
            from .glassbox import model_name  # imported here: glassbox imports this module's users
            return model_name(self._ret_key(kind))
        except Exception:
            return self._ret_key(kind).split("/")[-1]

    def retrieval_down(self, kind: str) -> str | None:
        """The reason `kind` ('embed' | 'rerank') is being skipped right now, or None if it may be called."""
        until = self.ret_down.get(kind)
        if not until:
            return None
        if until[0] <= time.monotonic():
            self.ret_down.pop(kind, None)
            return None
        return until[1]

    def _ret_mark(self, kind: str, why: str, secs: float) -> None:
        self.ret_down[kind] = (time.monotonic() + secs, why)
        log.warning("%s model %s skipped for %.0fs: %s", kind, self._ret_key(kind), secs, why)

    def _ret_timeout(self, kind: str) -> None:
        now = time.monotonic()
        window = float(getattr(self.s, "llm_slow_window", 300) or 300)
        hits = [t for t in self.ret_strikes.get(kind, []) if now - t < window] + [now]
        self.ret_strikes[kind] = hits
        if len(hits) >= int(getattr(self.s, "llm_slow_strikes", 2) or 2):
            self.ret_strikes.pop(kind, None)
            self._ret_mark(kind, "slow", float(getattr(self.s, "llm_slow_seconds", 300) or 300))

    def _ret_error(self, kind: str) -> NvidiaError:
        why = self.ret_down.get(kind, (0, "unavailable"))[1]
        left = max(1, round((self.ret_down.get(kind, (time.monotonic(), ""))[0] - time.monotonic()) / 60))
        name = self.retrieval_label(kind)
        if why == "slow":
            return NvidiaError(f"{name} is too slow at NVIDIA right now (tried again in {left} min)")
        return ModelUnavailable(f"{name} is unavailable at NVIDIA right now (tried again in {left} min)")

    async def _ret_post(self, kind: str, url: str, payload: dict, timeout: float) -> httpx.Response:
        if kind in self.dead:
            raise NvidiaError(f"{self.retrieval_label(kind)} endpoint unavailable (retired/missing)")
        if self.retrieval_down(kind):
            raise self._ret_error(kind)
        try:
            r = await asyncio.wait_for(self._client.post(url, headers=self._headers(), json=payload), timeout)
        except (asyncio.TimeoutError, httpx.TimeoutException) as e:
            self._ret_timeout(kind)
            raise NvidiaError(f"{self.retrieval_label(kind)} did not answer within {timeout:.0f} s") from e
        except asyncio.CancelledError:
            self._ret_timeout(kind)       # the caller gave up waiting: also a sign the model is slow
            raise
        if r.status_code in (404, 410):
            self.dead.add(kind)
        if r.status_code >= 400:
            if unavailable(r.status_code, r.text):
                self._ret_mark(kind, "unavailable", float(getattr(self.s, "llm_down_seconds", 600) or 600))
                raise self._ret_error(kind)
            raise NvidiaError(f"{self.RETRIEVAL_NAMES[kind]} HTTP {r.status_code}: {r.text[:300]}")
        self.ret_strikes.pop(kind, None)
        return r

    def retrieval_status(self) -> dict:
        now = time.monotonic()
        out = {}
        for kind, (t, why) in list(self.ret_down.items()):
            if t > now:
                out[self._ret_key(kind)] = {"retry_in_s": round(t - now), "reason": why, "stand_in": None,
                                            "fallback": "keyword ranking" if kind == "embed"
                                            else "keyword + embedding order"}
        return out

    # ------------------------------------------------------------- embeddings
    async def embed(self, texts: Sequence[str], input_type: str = "passage") -> list[list[float]]:
        """NeMo Retriever embeddings. input_type must be 'query' or 'passage' (asymmetric model)."""
        out: list[list[float]] = []
        timeout = float(getattr(self.s, "embed_timeout", 10) or 10)
        for i in range(0, len(texts), 32):
            batch = [t[:6000] for t in texts[i:i + 32]]
            payload = {
                "model": self.s.embed_model,
                "input": batch,
                "input_type": input_type,
                "encoding_format": "float",
                "truncate": "END",
            }
            r = await self._ret_post("embed", f"{self.s.embed_base_url}/embeddings", payload, timeout)
            data = sorted(r.json()["data"], key=lambda d: d["index"])
            out.extend(d["embedding"] for d in data)
        return out

    # ---------------------------------------------------------------- rerank
    async def rerank(self, query: str, passages: Sequence[str]) -> list[float]:
        """Returns one relevance logit per passage (same order as input)."""
        if not passages:
            return []
        payload = {
            "model": self.s.rerank_model,
            "query": {"text": query},
            "passages": [{"text": p[:4000]} for p in passages],
            "truncate": "END",
        }
        r = await self._ret_post("rerank", self.s.rerank_url, payload,
                                 float(getattr(self.s, "rerank_timeout", 10) or 10))
        scores = [float("-inf")] * len(passages)
        for item in r.json().get("rankings", []):
            scores[item["index"]] = float(item["logit"])
        return scores


def served_by(nv, model: str) -> str:
    """The model that really answers a request for `model` (a stand-in while NVIDIA reports it down)."""
    fn = getattr(nv, "serving", None)
    try:
        return fn(model) if callable(fn) else model
    except Exception:
        return model


def strip_reasoning(text: str) -> str:
    """Remove <think>...</think> blocks some reasoning models emit."""
    while "<think>" in text and "</think>" in text:
        a = text.index("<think>")
        b = text.index("</think>") + len("</think>")
        text = text[:a] + text[b:]
    return text.strip()


class ReasoningFilter:
    """Streaming filter that hides <think>...</think> spans across token boundaries."""

    OPEN, CLOSE = "<think>", "</think>"

    def __init__(self) -> None:
        self.buf = ""
        self.inside = False

    def feed(self, text: str) -> str:
        self.buf += text
        out = []
        while True:
            if self.inside:
                i = self.buf.find(self.CLOSE)
                if i == -1:
                    # keep only a possible partial close tag
                    self.buf = self.buf[-(len(self.CLOSE) - 1):]
                    break
                self.buf = self.buf[i + len(self.CLOSE):].lstrip("\n")
                self.inside = False
            else:
                i = self.buf.find(self.OPEN)
                if i == -1:
                    # emit everything except a possible partial open tag at the end
                    keep = 0
                    for k in range(1, len(self.OPEN)):
                        if self.buf.endswith(self.OPEN[:k]):
                            keep = k
                    out.append(self.buf[:len(self.buf) - keep])
                    self.buf = self.buf[len(self.buf) - keep:]
                    break
                out.append(self.buf[:i])
                self.buf = self.buf[i + len(self.OPEN):]
                self.inside = True
        return "".join(out)

    def flush(self) -> str:
        rest = "" if self.inside else self.buf
        self.buf = ""
        return rest
