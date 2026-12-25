"""Quote check: did they really say it? A quote and (optionally) who supposedly said it are looked up
on Wikiquote, the open, sourced collection of quotations, and the verdict says what Wikiquote's own
record shows: a sourced quote, a disputed or unsourced one, a known misattribution, something said
ABOUT the person, or no record at all.

   quote (+ speaker) ──► Wikiquote search (exact phrase + words) and the speaker's own page
                    ──► NVIDIA Nemotron Lightning (Bolt as backup) suggests who the quote is usually
                        credited to and where it really comes from: only page names to look up,
                        never a fact that is shown
                    ──► each page's wikitext is split into its sections (Quotes, Disputed,
                        Misattributed, Quotes about ...) and quote entries with their source lines
                    ──► code matches the quote against every entry (word runs in common), NVIDIA
                        Rerank 8B reorders the closest ones when NVIDIA has it up, and Nemotron
                        says whether a close entry is the same quote reworded
                    ──► the verdict comes from the SECTION the matching entry sits in, in code

Without NVIDIA, matching is done on words only and only close wordings count.
"""
from __future__ import annotations

import asyncio
import html
import json
import logging
import math
import re
import time
from difflib import SequenceMatcher
from urllib.parse import quote as urlquote

import httpx

from .nvidia import served_by
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.quotecheck")

WQ_API = "https://en.wikiquote.org/w/api.php"
WQ_PAGE = "https://en.wikiquote.org/wiki/"
MAX_QUOTE = 600
MAX_AUTHOR = 80
MAX_PAGES = 6
MAX_WIKITEXT = 1_500_000

EXACT, CLOSE, LOOSE = 0.9, 0.6, 0.45          # share of the quote's words found in runs in the entry

HINT_SYSTEM = """You help look up a QUOTE on Wikiquote. List the Wikiquote pages to check: the person or
work the quote is usually credited to, and its real origin if it is a known misattribution.
Give page titles only (a person's full name, or a book / film / speech title), at most 3, most likely first.
Return ONLY compact JSON, no commentary: {"pages": ["..."]}"""

JUDGE_SYSTEM = """Compare a QUOTE someone gave with an ENTRY recorded on Wikiquote.
- "same": the entry is this quote, word for word or with tiny differences.
- "reworded": the entry is clearly the same saying, worded differently (the quote is a paraphrase or popular version of it).
- "different": the entry says something else, even if some words are shared.
Return ONLY compact JSON: {"relation": "same" | "reworded" | "different", "note": "<one short sentence on what differs, or empty>"}"""

KINDS = ("sourced", "disputed", "misattributed", "about")
KIND_LABEL = {"sourced": "Sourced", "disputed": "Disputed or unsourced", "misattributed": "Misattributed",
              "about": "Said about them"}

_WORD = re.compile(r"[\w]+(?:['’][\w]+)*", re.UNICODE)
_HEAD = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$")


# ------------------------------------------------------------------------------------------ text
def norm_tokens(text: str) -> list[str]:
    return [w.replace("’", "'").lower() for w in _WORD.findall(text or "")]


def strip_markup(s: str) -> str:
    """Wikitext -> plain text: refs, comments, templates, links, bold/italic and tags removed."""
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for _ in range(4):
        # {{w|Page|Text}} / {{w|Page}} keep the text; {{lang|xx|text}} keeps the text; other templates go
        s = re.sub(r"\{\{\s*w\s*\|\s*([^{}|]*)\|\s*([^{}|]*)\}\}", r"\2", s)
        s = re.sub(r"\{\{\s*w\s*\|\s*([^{}|]*)\}\}", r"\1", s)
        s = re.sub(r"\{\{\s*lang\s*\|[^{}|]*\|([^{}|]*)\}\}", r"\1", s, flags=re.I)
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:File|Image|Category):[^\]]*\]\]", "", s, flags=re.I)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\]", "", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def section_kind(path: list[str]) -> str | None:
    """What a section says about the quotes in it, from its heading and its parents' headings.
    None = not a quote section (See also, External links, ...)."""
    for h in reversed(path):
        t = h.lower()
        if "misattribut" in t or "wrongly attributed" in t:
            return "misattributed"
        if "disputed" in t or "unsourced" in t or "unverified" in t or re.match(r"^attributed\b", t) \
                or "attributed in" in t:
            return "disputed"
        if re.match(r"^(quotes?|quotations?|sayings?)\s+(about|on|regarding)\b", t) or t.startswith("about ") \
                or t == "about" or "said about" in t:
            return "about"
        if t in ("see also", "external links", "references", "notes", "sources", "further reading", "bibliography"):
            return None
    return "sourced"


def parse_entries(wikitext: str) -> list[dict]:
    """Quote entries of a Wikiquote page: each top-level bullet with its section and the source /
    note lines under it (the deeper bullets)."""
    path: list[tuple[int, str]] = []
    entries: list[dict] = []
    cur: dict | None = None
    for raw in (wikitext or "")[:MAX_WIKITEXT].splitlines():
        line = raw.rstrip()
        m = _HEAD.match(line)
        if m:
            level, title = len(m.group(1)), strip_markup(m.group(2))
            path = [p for p in path if p[0] < level] + [(level, title)]
            cur = None
            continue
        if line.startswith("*") and not line.startswith("**") and not line.startswith("*:"):
            kind = section_kind([p[1] for p in path])
            text = strip_markup(line.lstrip("*").strip())
            if kind is None or len(text) < 8:
                cur = None
                continue
            section = path[-1][1] if path else ""
            cur = {"text": text, "section": section, "kind": kind, "notes": [],
                   "anchor": section.replace(" ", "_")}
            entries.append(cur)
        elif cur is not None and (line.startswith("**") or line.startswith("*:") or line.startswith(":")):
            note = strip_markup(line.lstrip("*:").strip())
            if note and len(cur["notes"]) < 4:
                cur["notes"].append(note[:300])
        elif line.strip() and cur is not None and not line.startswith(("{", "|", "[[")):
            cur = None if not line.startswith(" ") else cur
    return entries


def similarity(quote_toks: list[str], entry_toks: list[str]) -> float:
    """Share of the quote's words found in runs (2+ words in a row, or the whole quote if it is very
    short) inside the entry, in the same order."""
    if not quote_toks or not entry_toks:
        return 0.0
    sm = SequenceMatcher(None, quote_toks, entry_toks, autojunk=False)
    run = 2 if len(quote_toks) > 3 else 1
    hit = sum(b.size for b in sm.get_matching_blocks() if b.size >= run)
    return hit / len(quote_toks)


_STOP = {"the", "and", "that", "this", "with", "for", "are", "was", "but", "not", "you", "your", "his", "her",
         "its", "our", "they", "them", "who", "what", "from", "have", "has", "had", "all", "can", "will", "one"}


def overlap(quote_toks: list[str], entry_toks: list[str]) -> float:
    """Share of the quote's content words (compared by their first 5 letters) found anywhere in the
    entry: catches reworded versions that share few runs of words."""
    q = {t[:5] for t in quote_toks if len(t) > 2 and t not in _STOP}
    if not q:
        return 0.0
    e = {t[:5] for t in entry_toks}
    return len(q & e) / len(q)


def diff_segments(a: str, b_toks: list[str], window: bool) -> list[dict]:
    """`a` split into segments marked same / different against the tokens of the other text.
    With window=True, only the part of `a` around the matched words is kept (with … at cut ends)."""
    spans = [(m.start(), m.end(), m.group(0).replace("’", "'").lower()) for m in _WORD.finditer(a)]
    if not spans:
        return [{"t": a, "same": False}]
    sm = SequenceMatcher(None, [s[2] for s in spans], b_toks, autojunk=False)
    same = [False] * len(spans)
    for blk in sm.get_matching_blocks():
        if blk.size >= (2 if len(b_toks) > 3 else 1):
            for i in range(blk.a, blk.a + blk.size):
                same[i] = True
    lo, hi = 0, len(spans) - 1
    if window and any(same):
        first = same.index(True)
        last = len(same) - 1 - same[::-1].index(True)
        lo, hi = max(0, first - 12), min(len(spans) - 1, last + 12)
        for i in list(range(0, first)) + list(range(last + 1, len(spans))):
            same[i] = True          # context around the quote is not a difference
    start = 0 if lo == 0 else spans[lo][0]
    end = len(a) if hi == len(spans) - 1 else spans[hi][1]
    segs: list[dict] = []
    if start > 0:
        segs.append({"t": "… ", "same": True})
    pos = start
    for i in range(lo, hi + 1):
        s, e, _ = spans[i]
        if s > pos:
            _push(segs, a[pos:s], not (i > lo and not same[i - 1] and not same[i]))
        _push(segs, a[s:e], same[i])
        pos = e
    if end > pos:
        _push(segs, a[pos:end], True)
    if end < len(a):
        segs.append({"t": " …", "same": True})
    return segs


def _push(segs: list[dict], t: str, same: bool) -> None:
    if segs and segs[-1]["same"] == same:
        segs[-1]["t"] += t
    else:
        segs.append({"t": t, "same": same})


_SPLIT = re.compile(r"^\s*(.{8,})\s*(?:—|–|―|~|\s-{1,2}\s)\s*([^\s\d].{1,70})$", re.S)
_QMARKS = "\"'“”‘’«»„"


def split_input(quote: str, author: str | None) -> tuple[str, str | None]:
    """Clean the quote; when no speaker is given, take one from a trailing "— Name"."""
    q = re.sub(r"\s+", " ", (quote or "").strip())[:MAX_QUOTE]
    a = re.sub(r"\s+", " ", (author or "").strip())[:MAX_AUTHOR] or None
    if not a:
        m = _SPLIT.match(q)
        if m and len(m.group(2).split()) <= 6 and m.group(2)[:1].isupper():
            q, a = m.group(1).strip(), m.group(2).strip().rstrip(".")
    q = q.strip().strip(_QMARKS).strip()
    if a:
        a = a.strip(_QMARKS + " ,.")
    return q, a or None


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def page_url(title: str, anchor: str = "") -> str:
    url = WQ_PAGE + urlquote(title.replace(" ", "_"))
    return url + ("#" + urlquote(anchor) if anchor else "")


def same_page(a: str | None, b: str | None) -> bool:
    return bool(a and b) and a.replace("_", " ").casefold() == b.replace("_", " ").casefold()


# ------------------------------------------------------------------------------------------ verdict
_YEAR = re.compile(r"\b(1[0-9]{3}|20[0-2][0-9])\b")


def year_of(m: dict) -> int | None:
    """Earliest year named in an entry's source lines or section heading (e.g. "Sudden Death (1983)")."""
    years = [int(y) for y in _YEAR.findall(" ".join([m.get("section") or ""] + list(m.get("notes") or [])))]
    return min(years) if years else None


def origin_order(ms: list[dict], hints: list[str] | None = None) -> list[dict]:
    """Entries on other pages, the most likely real origin first: earliest dated source, then the
    pages Nemotron suggested, then the closest wording."""
    hinted = {h.casefold() for h in (hints or [])}
    return sorted(ms, key=lambda m: (year_of(m) or 9999, m["page"].casefold() not in hinted, -m["similarity"]))


def decide(matches: list[dict], author: str | None, author_page: str | None, hints: list[str] | None = None) -> dict:
    """The verdict, in code, from where the best matching entries sit."""
    on_author = [m for m in matches if author_page and same_page(m["page"], author_page)]
    others = [m for m in matches if not (author_page and same_page(m["page"], author_page))]
    best = None
    if author:
        if on_author:
            # the strongest signal on the speaker's own page; a misattribution entry wins a tie
            prio = {"misattributed": 3, "disputed": 2, "about": 1, "sourced": 0}
            best = max(on_author, key=lambda m: (round(m["similarity"], 1), prio[m["kind"]]))
            verdict = best["kind"]
        else:
            verdict = "elsewhere" if others else "not_found"
            best = others[0] if others else None
    else:
        best = matches[0] if matches else None
        verdict = best["kind"] if best else "not_found"
    speaker = author or (best["page"] if best else None)
    page = (best or {}).get("page")
    sourced_elsewhere = origin_order([m for m in others if m["kind"] == "sourced"], hints)
    wording = (best or {}).get("wording")
    differs = " The wording Wikiquote records is a little different." if wording in ("close", "reworded") else ""
    if verdict == "sourced":
        label = "Sourced quote"
        headline = (f"Wikiquote records this quote on {page}'s page, with a source." if author or not best
                    else f"Wikiquote records this quote on the page \u201c{page}\u201d, with a source.") + differs
    elif verdict == "misattributed":
        label = "Misattributed"
        headline = f"Wikiquote lists this quote as misattributed to {speaker}."
        if sourced_elsewhere:
            first = sourced_elsewhere[0]
            yr = year_of(first)
            headline += (f" The earliest source Wikiquote records for it is on the page \u201c{first['page']}\u201d ({yr})."
                         if yr else f" It is recorded on the page \u201c{first['page']}\u201d.")
    elif verdict == "disputed":
        label = "Unverified attribution"
        headline = (f"Wikiquote lists this under \u201c{best['section']}\u201d on {page}'s page: "
                    f"no reliable source ties it to {speaker}.")
    elif verdict == "about":
        label = "Said about them"
        headline = f"Wikiquote lists this among quotes about {page}: it was said about them, not by them."
    elif verdict == "elsewhere":
        label = f"Not found under {author}"
        where = ", ".join(dict.fromkeys(f"\u201c{m['page']}\u201d" for m in others[:3]))
        headline = (f"{author}'s Wikiquote page doesn't have this quote" if author_page
                    else f"Wikiquote has no page for {author}") + f". It appears on: {where}."
    else:
        label = "No record found"
        headline = ("Wikiquote has no record of this quote. That doesn't prove it is fake, "
                    "but no source on Wikiquote backs it.")
    return {"verdict": verdict, "label": label, "headline": headline, "speaker": speaker, "best": best}


# ------------------------------------------------------------------------------------------ service
class QuoteService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.http, self.timeout = http, timeout
        self.headers = {"User-Agent": user_agent}
        self.sem = asyncio.Semaphore(4)

    async def _api(self, **params) -> dict:
        params = {"format": "json", "formatversion": "2"} | params
        async with self.sem:
            r = await polite_get(self.http, WQ_API, params, self.headers, self.timeout)
        return r.json()

    async def search(self, text: str, limit: int = 4) -> list[str]:
        data = await self._api(action="query", list="search", srsearch=text[:250], srlimit=str(limit),
                               srnamespace="0", srprop="")
        return [h["title"] for h in (data.get("query") or {}).get("search", []) if h.get("title")]

    async def page(self, title: str) -> tuple[str, str] | None:
        """(resolved title, wikitext), or None when Wikiquote has no such page."""
        data = await self._api(action="parse", page=title[:200], prop="wikitext", redirects="1")
        p = data.get("parse")
        if not p:
            return None
        text = p.get("wikitext")
        if isinstance(text, dict):                 # formatversion 1 shape
            text = text.get("*", "")
        return p.get("title") or title, text or ""

    async def find_author_page(self, author: str) -> tuple[str, str] | None:
        try:
            got = await self.page(author)
        except Exception:
            got = None
        if got and not re.search(r"\{\{\s*disambig", got[1][:3000], re.I):
            return got
        last = norm_tokens(author)[-1:] or [""]
        for t in await self.search(author, 3):
            if last[0] and last[0] in norm_tokens(t):
                got = await self.page(t)
                if got:
                    return got
        return None

    async def _hints(self, nv, s, quote: str, author: str | None, warnings: list[str]) -> tuple[list[str], str | None]:
        if nv is None or not nv.enabled:
            return [], None
        msgs = [{"role": "system", "content": HINT_SYSTEM},
                {"role": "user", "content": f"QUOTE: {quote}\nCREDITED TO: {author or 'not given'}"}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=200), 15)
            except Exception as e:
                log.warning("quote hints failed on %s: %r", m, e)
                continue
            pages = _json_from(raw).get("pages")
            if isinstance(pages, list):
                return [str(p).strip()[:100] for p in pages if str(p).strip()][:3], served_by(nv, m)
        warnings.append("NVIDIA Nemotron could not suggest pages to look up, so only Wikiquote's search was used.")
        return [], None

    async def _judge(self, nv, s, quote: str, entry: str) -> tuple[dict | None, str | None]:
        msgs = [{"role": "system", "content": JUDGE_SYSTEM},
                {"role": "user", "content": f"QUOTE: {quote}\n\nENTRY: {entry[:900]}"}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.0, max_tokens=150), 15)
            except Exception as e:
                log.warning("quote judge failed on %s: %r", m, e)
                continue
            d = _json_from(raw)
            if d.get("relation") in ("same", "reworded", "different"):
                return {"relation": d["relation"], "note": str(d.get("note") or "")[:240]}, served_by(nv, m)
        return None, None

    async def check(self, engine, quote: str, author: str | None = None) -> dict:
        t0 = time.perf_counter()
        quote, author = split_input(quote, author)
        nv = getattr(engine, "nv", None)
        s = getattr(engine, "s", None)
        warnings: list[str] = []
        timings: dict[str, float] = {}
        qt = norm_tokens(quote)
        if len(qt) < 3:
            raise ValueError("Give a quote of at least three words.")

        phrase = " ".join(_WORD.findall(quote)[:12])
        jobs = [self.search(f'"{phrase}"'), self.search(" ".join(_WORD.findall(quote)[:10]))]
        jobs.append(self.find_author_page(author) if author else asyncio.sleep(0, result=None))
        jobs.append(self._hints(nv, s, quote, author, warnings))
        r_phrase, r_words, r_author, r_hints = await asyncio.gather(*jobs, return_exceptions=True)
        timings["lookup"] = time.perf_counter() - t0
        errors = [e for e in (r_phrase, r_words, r_author) if isinstance(e, Exception)]
        if errors and all(isinstance(e, Exception) for e in (r_phrase, r_words)):
            raise RuntimeError(f"Wikiquote did not answer ({err_label(errors[0])})")
        hints, hint_model = r_hints if not isinstance(r_hints, Exception) else ([], None)

        pages: dict[str, str] = {}
        author_page = None
        if author and not isinstance(r_author, Exception) and r_author:
            author_page = r_author[0]
            pages[author_page] = r_author[1]
        titles = []
        for res in (r_phrase, r_words):
            if not isinstance(res, Exception):
                titles += res
        titles += hints
        todo = [t for t in dict.fromkeys(titles) if not any(same_page(t, p) for p in pages)]
        todo = todo[:max(0, MAX_PAGES - len(pages))]
        got = await asyncio.gather(*(self.page(t) for t in todo), return_exceptions=True)
        for res in got:
            if isinstance(res, tuple) and not any(same_page(res[0], p) for p in pages):
                pages[res[0]] = res[1]
        timings["pages"] = time.perf_counter() - t0

        # every entry of every page, scored on words in common
        cands: list[dict] = []
        compared = 0
        for title, text in pages.items():
            entries = parse_entries(text)
            compared += len(entries)
            for e in entries:
                et = norm_tokens(e["text"])
                sim = similarity(qt, et)
                ov = overlap(qt, et)
                if sim >= LOOSE - 0.1 or ov >= 0.6:
                    cands.append(e | {"page": title, "similarity": sim, "overlap": ov})
        cands.sort(key=lambda c: -(c["similarity"] + 0.5 * c["overlap"]))
        cands = cands[:16]

        rerank_used = False
        if cands and nv is not None and nv.enabled:
            try:
                scores = await nv.rerank(quote, [c["text"][:1200] for c in cands])
                for c, sc in zip(cands, scores):
                    c["rerank"] = None if sc == float("-inf") else round(1 / (1 + math.exp(-sc)), 3)
                rerank_used = True
                cands.sort(key=lambda c: -(c["similarity"] + 0.5 * c["overlap"] + 0.15 * (c.get("rerank") or 0)))
            except Exception as e:
                warnings.append(f"NVIDIA reranker not used ({str(e)[:140] or type(e).__name__}); entries were matched on their words.")
        timings["match"] = time.perf_counter() - t0

        matches: list[dict] = []
        judge_model = None
        judged = 0
        for c in cands:
            sim = c["similarity"]
            if sim >= EXACT:
                c["wording"] = "exact"
            elif sim >= CLOSE:
                c["wording"] = "close"
            elif (sim >= LOOSE or c["overlap"] >= 0.7) and nv is not None and nv.enabled and judged < 3:
                judged += 1
                j, jm = await self._judge(nv, s, quote, c["text"])
                judge_model = judge_model or jm
                if not j or j["relation"] == "different":
                    continue
                c["wording"] = "close" if j["relation"] == "same" else "reworded"
                c["note"] = j["note"] or None
            else:
                continue
            matches.append(c)
            if len(matches) >= 5:
                break
        timings["judge"] = time.perf_counter() - t0

        d = decide(matches, author, author_page, hints)
        if d["best"] is not None:
            rest = [m for m in matches if m is not d["best"]]
            matches = [d["best"]] + origin_order([m for m in rest if m["kind"] == "sourced"], hints) \
                + [m for m in rest if m["kind"] != "sourced"]
        out_matches = []
        for m in matches[:4]:
            out_matches.append({
                "page": m["page"], "url": page_url(m["page"], m["anchor"]), "section": m["section"],
                "kind": m["kind"], "kind_label": KIND_LABEL[m["kind"]], "text": m["text"][:700],
                "notes": m["notes"][:3], "similarity": round(m["similarity"], 2), "wording": m["wording"],
                "rerank": m.get("rerank"), "note": m.get("note"),
                "on_author_page": bool(author_page and same_page(m["page"], author_page)),
                "diff": diff_segments(m["text"][:700], qt, window=True),
                "quote_diff": diff_segments(quote, norm_tokens(m["text"]), window=False),
                "best": m is d["best"],
            })
        out_matches.sort(key=lambda m: not m["best"])
        if not pages:
            warnings.append("No Wikiquote page was found to check.")
        timings["total"] = time.perf_counter() - t0
        return {
            "quote": quote, "author": author,
            "author_page": {"title": author_page, "url": page_url(author_page)} if author_page else None,
            "verdict": d["verdict"], "label": d["label"], "headline": d["headline"], "speaker": d["speaker"],
            "matches": out_matches,
            "pages_checked": [{"title": t, "url": page_url(t)} for t in pages],
            "entries_compared": compared,
            "mode": "nvidia" if (hint_model or rerank_used or judge_model) else "code",
            "models": {"hints": hint_model, "rerank": getattr(s, "rerank_model", "nvidia/nemotron-3.5-rerank-8b") if rerank_used else None,
                       "judge": judge_model},
            "hints": hints, "warnings": warnings,
            "timings": {k: round(v, 2) for k, v in timings.items()},
        }
