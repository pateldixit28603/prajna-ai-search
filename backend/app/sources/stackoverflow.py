"""Stack Overflow questions with their accepted answers, via the public Stack Exchange API (CC BY-SA).

Only questions that have an accepted answer are used, so every passage is a solution the asker confirmed.
Two calls per query: search (questions) + answers by id (accepted answer bodies), no key needed.
"""
from __future__ import annotations

import datetime as dt
import html
import re

from .base import Document, HttpSource, clean_text

API = "https://api.stackexchange.com/2.3"
_PRE = re.compile(r"<pre[^>]*>(.*?)</pre>", re.S | re.I)


def so_text(body: str | None, max_chars: int = 2400) -> str:
    """HTML body -> plain text that keeps code readable: <pre> blocks become `code: ...` runs."""
    if not body:
        return ""
    body = _PRE.sub(lambda m: " code: " + html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).replace("\n", " ⏎ ") + " end code. ", body)
    return clean_text(html.unescape(body))[:max_chars]


def parse_so(questions: dict, answers: dict) -> list[Document]:
    by_id = {a.get("answer_id"): a for a in answers.get("items", [])}
    docs = []
    for q in questions.get("items", []):
        title = clean_text(html.unescape(q.get("title") or ""))
        ans = by_id.get(q.get("accepted_answer_id"))
        if not title or not q.get("link") or not ans:
            continue
        qtext = so_text(q.get("body"), 700)
        atext = so_text(ans.get("body"))
        published = dt.datetime.fromtimestamp(ans.get("creation_date") or q.get("creation_date") or 0, dt.timezone.utc)
        docs.append(Document(
            title=title, url=q["link"], source="stackoverflow",
            content=f"Question: {title}. {qtext} Accepted answer (score {ans.get('score', 0)}): {atext}",
            snippet=atext[:280], published=published.date().isoformat() if published.year > 2000 else None,
            extra={"score": q.get("score", 0), "answer_score": ans.get("score", 0), "tags": q.get("tags", [])[:5],
                   "license": "CC BY-SA"},
        ))
    return docs


class StackOverflowSource(HttpSource):
    name = "stackoverflow"
    label = "Stack Overflow"

    async def search(self, query: str, limit: int) -> list[Document]:
        r = await self.get(f"{API}/search/advanced", q=query, site="stackoverflow", order="desc", sort="relevance",
                           accepted="True", filter="withbody", pagesize=str(min(limit, 10)))
        questions = r.json()
        ids = [str(q["accepted_answer_id"]) for q in questions.get("items", []) if q.get("accepted_answer_id")]
        if not ids:
            return []
        a = await self.get(f"{API}/answers/{';'.join(ids)}", site="stackoverflow", filter="withbody")
        return parse_so(questions, a.json())[:limit]
