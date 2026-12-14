"""Freshness check: how current are the sources behind an answer, and how fast does this kind of answer go stale?

   sources ─► one date per source: last edited (Wikipedia, MDN), published (papers, Hacker News,
              Stack Overflow answers). Wikipedia dates come with the search; older answers are
              backfilled with one MediaWiki request per language edition.
   question + answer ─► NVIDIA Nemotron Bolt rates the topic's shelf life (stable / years / months / days)
              and marks the answer's statements that describe something that changes over time.
              Without NVIDIA, keyword rules do the same, and the panel says so.
   code ─► for every time-sensitive statement: the newest source it cites vs the shelf life
           -> Current / Check for updates / Undated / No citation; an "as of" stamp; age bands;
           and a one-line verdict.

No other assistant tells you how old the information behind each sentence is. It is cheap: one small
model call and at most a few tiny Wikipedia requests, cached on the stored answer.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import json
import logging
import re
import time
from urllib.parse import unquote, urlparse

import httpx

from .nvidia import served_by
from .agreement import extract_claims
from .sources.base import polite_get

log = logging.getLogger("prajna.freshness")

MAX_CLAIMS = 8
VOLATILITY = {
    # key: (label, shelf life in days or None, plain explanation)
    "live": ("Changes daily", 7, "a week"),
    "fast": ("Changes within months", 180, "six months"),
    "slow": ("Changes over years", 3 * 365, "three years"),
    "stable": ("Stable", None, ""),
}
BANDS = [(30, "fresh", "This month"), (365, "recent", "This year"), (3 * 365, "aging", "1-3 years"),
         (None, "old", "Over 3 years")]

FRESHNESS_SYSTEM = """You judge how quickly the answer to a question goes out of date.
Pick ONE volatility for the question:
- "live": changes daily or faster (prices, scores, weather, today's news)
- "fast": changes within months (who holds a job or office, latest versions or releases, rankings, ongoing events)
- "slow": changes over years (population, statistics, records, laws, company size)
- "stable": settled facts (history, science, definitions, how things work)
Then list the numbered STATEMENTS that state something that can change over time (a current office holder,
a latest version, a figure, a ranking, "currently", "now"). Historical events and fixed facts are NOT time-sensitive.
Return ONLY compact JSON: {"volatility": "fast", "why": "<max 15 words>", "sensitive": [{"s": 2, "why": "<max 12 words>"}]}"""

_LIVE = re.compile(r"\b(today|tonight|right now|live|this week|price of|stock price|share price|exchange rate|"
                   r"weather|forecast|score|breaking)\b", re.I)
_FAST = re.compile(r"\b(current(ly)?|latest|newest|recent(ly)?|nowadays|now|this year|upcoming|ongoing|"
                   r"ceo|president|prime minister|chancellor|chairman|chairperson|head of|leader of|minister|"
                   r"governor|mayor|champion|ranking|ranked|top \d+|version|release[sd]?|state of the art|"
                   r"best (?:\w+ ){0,3}(?:in|of) 20\d\d)\b", re.I)
_SLOW = re.compile(r"\b(population|gdp|inflation|unemployment|employees|revenue|market (?:cap|share)|"
                   r"how many (?:people|users|employees|members)|record|largest|tallest|richest|biggest|"
                   r"statistics?|per capita|users|subscribers)\b", re.I)
_SENT_RE = {"live": _LIVE, "fast": _FAST, "slow": _SLOW}
_AS_OF = re.compile(r"\bas of\b|\bin 20[12]\d\b", re.I)


# ------------------------------------------------------------------ dates
def parse_date(value) -> tuple[dt.date, str] | None:
    """'2026-12-04T10:00:00Z' / '2026-12-04' / '2023-05' / '2023' -> (date, precision). Year-only dates use 31 Dec
    (the most generous reading) so a 2023 paper is never called older than it can be."""
    if not value:
        return None
    s = str(value).strip()
    m = re.match(r"^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", s)
    if not m:
        return None
    y, mo, d = int(m.group(1)), m.group(2), m.group(3)
    try:
        if d:
            return dt.date(y, int(mo), int(d)), "day"
        if mo:
            nxt = dt.date(y + (int(mo) == 12), int(mo) % 12 + 1, 1)
            return nxt - dt.timedelta(days=1), "month"
        return dt.date(y, 12, 31), "year"
    except ValueError:
        return None


def age_label(days: int) -> str:
    if days <= 0:
        return "today"
    if days == 1:
        return "yesterday"
    if days < 14:
        return f"{days} days ago"
    if days < 60:
        return f"{days // 7} weeks ago"
    if days < 365:
        return f"{days // 30} months ago"
    years = days // 365
    return "1 year ago" if years == 1 else f"{years} years ago"


def band_of(days: int) -> tuple[str, str]:
    for limit, key, label in BANDS:
        if limit is None or days <= limit:
            return key, label
    return BANDS[-1][1], BANDS[-1][2]  # pragma: no cover


def fmt_date(d: dt.date, precision: str) -> str:
    if precision == "year":
        return str(d.year)
    if precision == "month":
        return d.strftime("%b %Y")
    return f"{d.day} {d.strftime('%b %Y')}"


def source_date(s: dict) -> tuple[str, str] | None:
    """(raw date, kind) for a public source dict, or None. kind: 'edited' or 'published'."""
    extra = s.get("extra") or {}
    if extra.get("edited"):
        return extra["edited"], "edited"
    if s.get("published"):
        return s["published"], "published"
    return None


def date_sources(sources: list[dict], today: dt.date) -> list[dict]:
    out = []
    for s in sources:
        if s.get("n") is None:
            continue
        row = {"n": s["n"], "title": s.get("title") or "", "url": s.get("url") or "", "domain": s.get("domain") or "",
               "source": s.get("source") or "", "date": None, "kind": None, "display": None, "days": None,
               "age": None, "band": None, "band_label": None}
        got = source_date(s)
        parsed = parse_date(got[0]) if got else None
        if parsed:
            d, prec = parsed
            days = max(0, (today - min(d, today)).days)
            band, blabel = band_of(days)
            row |= {"date": d.isoformat(), "precision": prec, "kind": got[1], "display": fmt_date(d, prec),
                    "days": days, "age": age_label(days) if prec == "day" else f"in {d.year}" if prec == "year"
                    else f"in {fmt_date(d, prec)}", "band": band, "band_label": blabel}
        out.append(row)
    return out


# ------------------------------------------------- Wikipedia last-edit backfill
def wiki_title(url: str) -> tuple[str, str] | None:
    """'https://en.wikipedia.org/wiki/Taj_Mahal' -> ('en.wikipedia.org', 'Taj Mahal')."""
    p = urlparse(url or "")
    if not p.netloc.endswith("wikipedia.org") or not p.path.startswith("/wiki/"):
        return None
    return p.netloc, unquote(p.path[len("/wiki/"):]).replace("_", " ")


async def wiki_edits(client: httpx.AsyncClient, sources: list[dict], ua: str, timeout: float = 8.0) -> dict[int, str]:
    """Last-edit timestamps for Wikipedia sources that lack one: {n: '2026-12-04T10:00:00Z'}. One request per edition."""
    by_host: dict[str, dict[str, list[int]]] = {}
    for s in sources:
        if (s.get("extra") or {}).get("edited") or s.get("source") != "wikipedia":
            continue
        wt = wiki_title(s.get("url") or "")
        if wt:
            by_host.setdefault(wt[0], {}).setdefault(wt[1], []).append(s["n"])

    async def one(host: str, titles: dict[str, list[int]]) -> dict[int, str]:
        try:
            r = await polite_get(client, f"https://{host}/w/api.php",
                                 {"action": "query", "format": "json", "formatversion": "2", "prop": "revisions",
                                  "rvprop": "timestamp", "redirects": "1", "titles": "|".join(list(titles)[:50])},
                                 {"User-Agent": ua}, timeout)
            q = r.json().get("query") or {}
        except Exception as e:
            log.warning("wiki edits failed on %s: %r", host, e)
            return {}
        alias = {}
        for kind in ("normalized", "redirects"):
            for x in q.get(kind) or []:
                alias[x.get("to")] = alias.get(x.get("from"), x.get("from"))
        out = {}
        for p in q.get("pages") or []:
            ts = ((p.get("revisions") or [{}])[0]).get("timestamp")
            if not ts:
                continue
            original = alias.get(p.get("title"), p.get("title"))
            for t in {p.get("title"), original}:
                for n in titles.get(t, []):
                    out[n] = ts
        return out

    results = await asyncio.gather(*(one(h, t) for h, t in by_host.items()))
    merged: dict[int, str] = {}
    for r in results:
        merged |= r
    return merged


# ------------------------------------------------------------- volatility
def rule_volatility(question: str) -> str:
    for key in ("live", "fast", "slow"):
        if _SENT_RE[key].search(question or ""):
            return key
    return "stable"


def rule_sensitive(claims: list[dict], volatility: str) -> dict[int, str]:
    """Statements that mention something that changes over time, by keywords."""
    if volatility == "stable":
        return {}
    out = {}
    for c in claims:
        t = c["text"]
        if _LIVE.search(t) or _FAST.search(t):
            out[c["c"]] = "Mentions something current"
        elif _SLOW.search(t) or _AS_OF.search(t):
            out[c["c"]] = "States a figure that changes over time"
    return out


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        v = json.loads(m.group(0))
        return v if isinstance(v, dict) else {}
    except json.JSONDecodeError:
        return {}


def parse_rating(raw: str, n_claims: int) -> dict | None:
    """Model reply -> {"volatility", "why", "sensitive": {c: why}}. None when unusable."""
    d = _json_from(raw)
    vol = str(d.get("volatility") or "").strip().lower()
    if vol not in VOLATILITY:
        return None
    sens: dict[int, str] = {}
    for x in d.get("sensitive") or []:
        s, why = (x.get("s"), x.get("why")) if isinstance(x, dict) else (x, "")
        try:
            s = int(s)
        except (TypeError, ValueError):
            continue
        if 1 <= s <= n_claims:
            sens[s] = str(why or "").strip()[:120]
    if vol == "stable":
        sens = {}
    return {"volatility": vol, "why": str(d.get("why") or "").strip()[:160], "sensitive": sens}


async def rate(engine, question: str, claims: list[dict]) -> tuple[dict | None, str]:
    if not engine.nv.enabled:
        return None, ""
    block = "\n".join(f"S{c['c']}: {c['text']}" for c in claims) or "(none)"
    messages = [{"role": "system", "content": FRESHNESS_SYSTEM},
                {"role": "user", "content": f"QUESTION: {question}\n\nSTATEMENTS:\n{block}"}]
    s = engine.s
    for model in dict.fromkeys([s.llm_fast_model, s.llm_model]):
        try:
            raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.0, max_tokens=400),
                                         timeout=20)
        except Exception as e:
            log.warning("freshness rating failed on %s: %r", model, e)
            continue
        parsed = parse_rating(raw, len(claims))
        if parsed:
            return parsed, served_by(engine.nv, model)
        log.warning("freshness reply unusable on %s: %.200s", model, raw)
    return None, ""


# ---------------------------------------------------------------- report
def judge_statements(claims: list[dict], sensitive: dict[int, str], dated: list[dict], shelf: int | None) -> list[dict]:
    by_n = {r["n"]: r for r in dated}
    rows = []
    for c in claims:
        if c["c"] not in sensitive:
            continue
        cited = [by_n[n] for n in c["cited"] if n in by_n]
        with_date = [r for r in cited if r["days"] is not None]
        newest = min(with_date, key=lambda r: r["days"]) if with_date else None
        if not c["cited"]:
            status = "uncited"
        elif not newest:
            status = "undated"
        elif shelf is None or newest["days"] <= shelf:
            status = "current"
        else:
            status = "stale"
        rows.append({"c": c["c"], "text": c["text"], "cited": c["cited"], "why": sensitive[c["c"]], "status": status,
                     "newest": {k: newest[k] for k in ("n", "display", "kind", "age", "days")} if newest else None})
    return rows


STATUS_LABEL = {"current": "Current", "stale": "Check for updates", "undated": "Undated source",
                "uncited": "No citation"}


def summarize(volatility: str, statements: list[dict], dated: list[dict], answered: dt.date | None,
              today: dt.date) -> dict:
    label, shelf, shelf_text = VOLATILITY[volatility]
    with_date = [r for r in dated if r["days"] is not None]
    newest = min(with_date, key=lambda r: r["days"]) if with_date else None
    oldest = max(with_date, key=lambda r: r["days"]) if with_date else None
    bands = {key: sum(r["band"] == key for r in with_date) for _, key, _ in BANDS}
    stale = sum(s["status"] == "stale" for s in statements)
    answer_days = (today - answered).days if answered else 0
    if volatility == "stable":
        tone, headline = "good", "Stable topic: this answer won't go out of date quickly"
    elif answered and shelf and answer_days > shelf:
        tone, headline = "warn", f"This answer is {age_label(answer_days).replace(' ago', '')} old. Ask again for a fresh one"
    elif stale:
        tone, headline = "warn", f"{stale} statement{'s' if stale > 1 else ''} may be out of date"
    elif statements and all(s["status"] == "current" for s in statements):
        tone, headline = "good", f"Up to date: every time-sensitive statement has a source from the last {shelf_text}"
    elif statements:
        tone, headline = "info", "Time-sensitive topic: some statements have no dated source"
    else:
        tone, headline = "info", f"Time-sensitive topic ({label.lower()}): check the dates below"
    return {
        "headline": headline, "tone": tone, "label": label, "shelf_days": shelf, "shelf_text": shelf_text,
        "newest": {k: newest[k] for k in ("n", "display", "kind", "age")} if newest else None,
        "oldest": {k: oldest[k] for k in ("n", "display", "kind", "age")} if oldest else None,
        "bands": bands, "dated": len(with_date), "total": len(dated),
        "counts": {k: sum(s["status"] == k for s in statements) for k in STATUS_LABEL},
    }


async def freshness(engine, turn: dict, client: httpx.AsyncClient | None = None, ua: str = "Prajna",
                    today: dt.date | None = None) -> dict:
    t0 = time.perf_counter()
    today = today or dt.datetime.now(dt.timezone.utc).date()
    sources = [dict(s) for s in turn.get("sources") or []]
    warnings = []
    if client is not None:
        edits = await wiki_edits(client, sources, ua)
        for s in sources:
            if s.get("n") in edits:
                s["extra"] = dict(s.get("extra") or {}) | {"edited": edits[s["n"]]}
        missing = [s["n"] for s in sources if s.get("source") == "wikipedia" and not (s.get("extra") or {}).get("edited")]
        if missing:
            warnings.append(f"Edit date unavailable for {len(missing)} Wikipedia source(s)")
    dated = date_sources(sources, today)

    claims = extract_claims(turn.get("answer") or "", limit=MAX_CLAIMS)
    question = turn.get("question") or ""
    rating, model = await rate(engine, question, claims)
    mode = "nvidia" if rating else "rules"
    if not rating:
        vol = rule_volatility(question)
        rating = {"volatility": vol, "why": "", "sensitive": rule_sensitive(claims, vol)}
    shelf = VOLATILITY[rating["volatility"]][1]
    statements = judge_statements(claims, rating["sensitive"], dated, shelf)
    for s in statements:
        s["label"] = STATUS_LABEL[s["status"]]

    created = turn.get("created_at")
    answered = dt.datetime.fromtimestamp(created, dt.timezone.utc).date() if created else None
    summary = summarize(rating["volatility"], statements, dated, answered, today)
    note = ("" if mode == "nvidia" else
            "The NVIDIA model is unavailable right now, so keyword rules judged how fast this topic changes.")
    return {
        "volatility": rating["volatility"], "why": rating["why"], **summary,
        "statements": statements, "sources": dated,
        "answered": answered.isoformat() if answered else None, "today": today.isoformat(),
        "mode": mode, "model": model or None, "note": note, "warnings": warnings,
        "ms": round((time.perf_counter() - t0) * 1000),
    }
