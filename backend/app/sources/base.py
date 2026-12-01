from __future__ import annotations

import asyncio
import hashlib
import re
from dataclasses import dataclass, field, asdict
from typing import Protocol

import httpx


@dataclass
class Document:
    title: str
    url: str
    content: str
    source: str                      # "wikipedia", "arxiv", "openalex", "hackernews", "local"
    snippet: str = ""
    published: str | None = None
    authors: list[str] = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        return hashlib.sha1(self.url.encode()).hexdigest()[:12]

    def to_public(self) -> dict:
        d = asdict(self)
        d["id"] = self.id
        d.pop("content", None)
        d["snippet"] = self.snippet or self.content[:280]
        d["domain"] = domain_of(self.url)
        return d


class SearchSource(Protocol):
    name: str
    label: str

    async def search(self, query: str, limit: int) -> list[Document]: ...


_TAG = re.compile(r"<[^>]+>")
_WS = re.compile(r"\s+")


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = _TAG.sub(" ", text)
    text = (text.replace("&quot;", '"').replace("&#x27;", "'").replace("&#39;", "'")
                .replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&#x2F;", "/"))
    return _WS.sub(" ", text).strip()


def domain_of(url: str) -> str:
    if (url or "").startswith("file:"):
        return "local file"
    m = re.match(r"https?://([^/]+)", url or "")
    return (m.group(1) if m else "").removeprefix("www.")


class HttpSource:
    """Base class giving every source a shared, polite HTTP client."""

    name = "base"
    label = "Base"

    def __init__(self, client: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.client = client
        self.headers = {"User-Agent": user_agent}
        self.timeout = timeout

    async def get(self, url: str, **params) -> httpx.Response:
        return await polite_get(self.client, url, params, self.headers, self.timeout)


RETRY_STATUS = {429, 502, 503, 504}


async def polite_get(client: httpx.AsyncClient, url: str, params: dict, headers: dict,
                     timeout: float, retries: int = 1, max_wait: float = 2.0) -> httpx.Response:
    """GET that retries once on rate limits / brief outages (429, 502-504), honouring a short Retry-After."""
    for attempt in range(retries + 1):
        r = await client.get(url, params=params, headers=headers, timeout=timeout)
        if r.status_code in RETRY_STATUS and attempt < retries:
            try:
                wait = float(r.headers.get("Retry-After", "1"))
            except ValueError:
                wait = 1.0
            await asyncio.sleep(max(0.2, min(wait, max_wait)))
            continue
        r.raise_for_status()
        return r
    raise RuntimeError("unreachable")  # pragma: no cover


def err_label(e: BaseException) -> str:
    """Short, useful error label for warnings: 'HTTP 429' beats 'HTTPStatusError'."""
    if isinstance(e, httpx.HTTPStatusError):
        return f"HTTP {e.response.status_code}"
    if isinstance(e, (asyncio.TimeoutError, httpx.TimeoutException)):
        return "timeout"
    return type(e).__name__
