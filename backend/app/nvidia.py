"""NVIDIA NIM client: LLM chat (streaming), NeMo Retriever embeddings, and reranking.

All three talk plain HTTP so the exact same code works with:
  - hosted NVIDIA API catalog  (https://integrate.api.nvidia.com/v1  + nvapi-... key)
  - self-hosted NIM containers  (http://localhost:8000/v1 etc, running on your own GPU)
"""
from __future__ import annotations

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


class ModelUnavailable(NvidiaError):
    """NVIDIA says this hosted model can't be used right now (DEGRADED, retired, function not found)."""


# NVIDIA answers 400 "Function id '...': DEGRADED function cannot be invoked" while a hosted model is being
# repaired, and 404/410 once it is retired. Those are about the model, not the request, so another model can
# take over. A plain 400 (bad parameter) or 429 (rate limit) is NOT treated as "model down".
_DOWN_TEXT = re.compile(r"DEGRADED|cannot be invoked|function[^\n]{0,80}not found|not found for account|"
                        r"model[^\n]{0,40}(?:not found|does not exist|deprecated|retired|unavailable)|end of life", re.I)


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

    def mark_down(self, model: str, reason: str) -> None:
        secs = float(getattr(self.s, "llm_down_seconds", 600) or 600)
        self.down[model] = (time.monotonic() + secs, reason[:160])
        log.warning("model %s unavailable for %.0fs: %s", model, secs, reason[:160])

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
                   temperature: float = 0.2, max_tokens: int = 512, fallback: bool = True) -> str:
        """Non-streaming completion. If NVIDIA reports the model unavailable (DEGRADED/retired), another
        model from the chain answers instead (fallback=False: raise, e.g. for the daily health check)."""
        asked = model or self.s.llm_model
        tried: set[str] = set()
        current = self._pick(asked, fallback)
        while True:
            tried.add(current)
            try:
                out = await self._chat_once(messages, current, temperature, max_tokens)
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
            return out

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
        r = await self._client.post(f"{self.s.llm_base_url}/chat/completions", headers=self._headers(), json=payload)
        if r.status_code >= 400:
            err = ModelUnavailable if unavailable(r.status_code, r.text) else NvidiaError
            raise err(f"LLM HTTP {r.status_code}: {r.text[:300]}")
        data = r.json()
        return strip_reasoning(data["choices"][0]["message"].get("content") or "")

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
        async with self._client.stream("POST", f"{self.s.llm_base_url}/chat/completions",
                                       headers=headers, json=payload) as r:
            if r.status_code >= 400:
                body = (await r.aread()).decode(errors="ignore")
                err = ModelUnavailable if unavailable(r.status_code, body) else NvidiaError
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
        tail = filt.flush()
        if tail:
            yield tail

    # ------------------------------------------------------------- embeddings
    async def embed(self, texts: Sequence[str], input_type: str = "passage") -> list[list[float]]:
        """NeMo Retriever embeddings. input_type must be 'query' or 'passage' (asymmetric model)."""
        out: list[list[float]] = []
        for i in range(0, len(texts), 32):
            batch = [t[:6000] for t in texts[i:i + 32]]
            payload = {
                "model": self.s.embed_model,
                "input": batch,
                "input_type": input_type,
                "encoding_format": "float",
                "truncate": "END",
            }
            if "embed" in self.dead:
                raise NvidiaError("embedding endpoint unavailable (retired/missing)")
            r = await self._client.post(f"{self.s.embed_base_url}/embeddings", headers=self._headers(), json=payload)
            if r.status_code in (404, 410):
                self.dead.add("embed")
            if r.status_code >= 400:
                raise NvidiaError(f"Embed HTTP {r.status_code}: {r.text[:300]}")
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
        if "rerank" in self.dead:
            raise NvidiaError("rerank endpoint unavailable (retired/missing)")
        r = await self._client.post(self.s.rerank_url, headers=self._headers(), json=payload)
        if r.status_code in (404, 410):
            self.dead.add("rerank")
        if r.status_code >= 400:
            raise NvidiaError(f"Rerank HTTP {r.status_code}: {r.text[:300]}")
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
