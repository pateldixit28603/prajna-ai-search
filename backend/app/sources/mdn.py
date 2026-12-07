"""MDN Web Docs (CC BY-SA): the official reference for HTML, CSS, JavaScript and Web APIs.

Search API for the best pages, then each page's JSON (index.json) for its prose and code examples.
"""
from __future__ import annotations

import asyncio
import html
import re

from .base import Document, HttpSource, clean_text

BASE = "https://developer.mozilla.org"


def page_text(doc: dict, max_chars: int = 3000) -> str:
    """index.json -> plain text of the prose sections (code samples kept inline)."""
    parts = []
    for sec in (doc.get("doc") or {}).get("body") or []:
        v = sec.get("value") or {}
        if sec.get("type") == "prose" and v.get("content"):
            head = clean_text(v.get("title") or "")
            body = re.sub(r"<pre[^>]*>(.*?)</pre>", lambda m: " code: " + re.sub(r"<[^>]+>", "", m.group(1)).replace("\n", " ⏎ ") + " end code. ",
                          v["content"], flags=re.S)
            parts.append((f"{head}: " if head else "") + clean_text(html.unescape(body)))
        if sum(map(len, parts)) > max_chars:
            break
    return " ".join(parts)[:max_chars]


def parse_search(data: dict) -> list[dict]:
    out = []
    for d in data.get("documents") or []:
        if d.get("mdn_url") and d.get("title"):
            out.append({"title": clean_text(d["title"]), "path": d["mdn_url"], "summary": clean_text(d.get("summary") or "")})
    return out


class MDNSource(HttpSource):
    name = "mdn"
    label = "MDN Web Docs"

    async def search(self, query: str, limit: int) -> list[Document]:
        r = await self.get(f"{BASE}/api/v1/search", q=query, locale="en-US", size=str(min(limit, 10)))
        hits = parse_search(r.json())[:limit]

        async def full(h: dict) -> tuple[str, str | None]:
            try:
                p = await self.get(f"{BASE}{h['path'].rstrip('/')}/index.json")
                if p.status_code != 200:
                    return "", None
                data = p.json()
                return page_text(data), ((data.get("doc") or {}).get("modified") or None)
            except Exception:
                return "", None    # the summary alone is still a useful passage

        bodies = await asyncio.gather(*(full(h) for h in hits[:4]))
        docs = []
        for i, h in enumerate(hits):
            body, modified = bodies[i] if i < len(bodies) else ("", None)
            docs.append(Document(title=h["title"], url=f"{BASE}{h['path']}", source="mdn",
                                 content=f"{h['title']}. {h['summary']} {body}".strip(), snippet=h["summary"][:280],
                                 extra={"license": "CC BY-SA", **({"edited": modified} if modified else {})}))
        return docs
