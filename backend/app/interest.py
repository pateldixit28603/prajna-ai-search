"""Interest: how much is the world reading about what this answer covers, and why did it spike?

A chatbot can't tell you that a topic is in the news this week, that ten times the usual number of people looked it
up yesterday, or what happened that day. Wikipedia's public pageview counts and its daily *Current events* record can.

   stored answer ──► the Wikipedia articles it cites (the 3 most cited, code)
                 ──► Wikimedia Pageviews API, per article: daily views for the last 90 days and monthly views
                     since 2016 (human readers only, bots and spiders excluded)
                 ──► code: the usual level (median), this week against it (*Surging*, *Rising*, *Steady*,
                     *Cooling*), the spikes (days far above the usual level, robust to noise), the busiest month
                     on record and this year against last
                 ──► for each spike: Wikipedia's *Portal:Current events* pages for the days around it (the news
                     items that link to or name the article, with their own news sources) and the article's
                     edits that week, from the MediaWiki API
                 ──► NVIDIA Nemotron Rerank 8B orders those news items by how much they are about the article;
                     NVIDIA Nemotron 3.5 Lightning (Bolt as backup) writes one line on what most likely drew
                     readers, ONLY from those numbered items, each line citing the items it uses (checked in code:
                     real items, no number that isn't in them)

Every count and verdict is computed in code from Wikimedia's own numbers; the model only sums up recorded news
items. Without NVIDIA the news items are shown as they are, in the order found, and the result says so.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import statistics
import time
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote

import httpx

from .citecheck import answer_sentences, missing_numbers, sigmoid
from .nvidia import served_by
from .origins import is_wikipedia, wiki_page
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.interest")

DAYS = 90
MAX_PAGES = 3
MAX_SPIKES = 3
MIN_SPIKE_VIEWS = 150          # tiny articles: 3 readers instead of 1 is not news
SPIKE_RATIO = 2.2              # a spike is at least 2.2x the usual day...
SPIKE_MADS = 6.0               # ...and far outside the usual day-to-day noise
PEAK_GAP = 4                   # two spikes closer than this are one burst
CACHE_TTL = 3600
CACHE_MAX = 8
MAX_ITEMS = 4                  # news items shown per spike
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


# ------------------------------------------------------------------------------------------ statistics (pure)
def median(xs: list[float]) -> float:
    return float(statistics.median(xs)) if xs else 0.0


def mad(xs: list[float], m: float | None = None) -> float:
    """Median absolute deviation, scaled to match a standard deviation on normal data."""
    if not xs:
        return 0.0
    m = median(xs) if m is None else m
    return 1.4826 * median([abs(x - m) for x in xs])


def threshold(views: list[int]) -> float:
    """The level above which a day counts as a spike: far above the usual day, robust to the spikes themselves."""
    m = median(views)
    return max(SPIKE_RATIO * m, m + SPIKE_MADS * mad(views, m), MIN_SPIKE_VIEWS)


def spikes(series: list[dict], k: int = MAX_SPIKES) -> list[dict]:
    """The biggest bursts of attention: local peaks above the spike level, at least PEAK_GAP days apart. Each has its
    peak day, the first day of the burst, how many times the usual day it reached and the views of the whole burst."""
    views = [int(d["views"]) for d in series]
    if len(views) < 14:
        return []
    m = max(median(views), 1.0)
    lvl = threshold(views)
    cands = [i for i, v in enumerate(views)
             if v >= lvl and v == max(views[max(0, i - 3): i + 4])]
    picked: list[int] = []
    for i in sorted(cands, key=lambda i: -views[i]):
        if all(abs(i - j) >= PEAK_GAP for j in picked):
            picked.append(i)
        if len(picked) >= k:
            break
    out = []
    for i in sorted(picked):
        s = i
        while s > 0 and views[s - 1] >= lvl:
            s -= 1
        e = i
        while e + 1 < len(views) and views[e + 1] >= lvl:
            e += 1
        out.append({"date": series[i]["date"], "start": series[s]["date"], "end": series[e]["date"],
                    "views": views[i], "ratio": round(views[i] / m, 1), "days": e - s + 1,
                    "burst_views": sum(views[s:e + 1]), "ongoing": e >= len(views) - 2})
    return out


def trend(series: list[dict]) -> dict:
    """This week against the usual level before it: *surging*, *rising*, *steady* or *cooling*, in code."""
    views = [int(d["views"]) for d in series]
    if len(views) < 21:
        return {"verdict": "unknown", "ratio": None, "week": None, "usual": None}
    week = sum(views[-7:]) / 7
    usual = max(median(views[:-7]), 1.0)
    ratio = week / usual
    recent_spike = any(v >= threshold(views) for v in views[-3:])
    verdict = ("surging" if ratio >= 2.0 or (recent_spike and ratio >= 1.25) else "rising" if ratio >= 1.25
               else "cooling" if ratio <= 0.75 else "steady")
    return {"verdict": verdict, "ratio": round(ratio, 2), "week": round(week), "usual": round(usual)}


def long_term(monthly: list[dict], today: date) -> dict:
    """Monthly views (full months only): the busiest month on record, the last 12 months against the 12 before."""
    cur = today.strftime("%Y-%m")
    rows = [m for m in monthly if m["month"] < cur]
    if not rows:
        return {"months": [], "peak": None, "year": None, "prev_year": None, "yoy": None}
    peak = max(rows, key=lambda m: m["views"])
    year = sum(m["views"] for m in rows[-12:]) if len(rows) >= 12 else None
    prev = sum(m["views"] for m in rows[-24:-12]) if len(rows) >= 24 else None
    return {"months": rows, "peak": peak, "year": year, "prev_year": prev,
            "yoy": round(year / prev - 1, 3) if year and prev else None}


# ------------------------------------------------------------------------------------------ Current events (pure)
_LINK = re.compile(r"\[\[([^\[\]|]+)(?:\|([^\[\]]*))?\]\]")
_EXT = re.compile(r"\[(https?://[^\s\]]+)(?:\s+([^\]]*))?\]")


def norm_title(t: str) -> str:
    t = (t or "").replace("_", " ").strip()
    t = t.split("#", 1)[0].strip()
    return (t[:1].upper() + t[1:]).lower() if t else ""


def plain(line: str) -> str:
    t = _EXT.sub("", line)
    t = _LINK.sub(lambda m: m.group(2) if m.group(2) is not None else m.group(1), t)
    t = re.sub(r"'{2,}", "", t)
    t = re.sub(r"<[^>]+>|\{\{[^{}]*\}\}", "", t)
    return re.sub(r"\s+", " ", t).strip(" *:")


def _source_name(raw: str | None) -> str:
    name = re.sub(r"'{2,}", "", raw or "").strip()
    return name.strip("()").strip() or ""


def parse_current_events(wikitext: str, day: str) -> list[dict]:
    """A day's *Portal:Current events* page as news items: the sentence, its category, the topics above it, every
    article it links, and its news sources (links with the outlet's name)."""
    items: list[dict] = []
    category = ""
    stack: list[tuple[int, list[str], str]] = []    # (depth, link targets, label) of the topic lines above
    for raw in (wikitext or "").split("\n"):
        line = raw.rstrip()
        m = re.match(r"^'''(.+?)'''\s*$", line.strip()) or re.match(r"^;\s*(.+)$", line.strip())
        if m and not line.startswith("*"):
            category = plain(m.group(1))
            stack = []
            continue
        m = re.match(r"^(\*+)\s*(.*)$", line)
        if not m:
            continue
        depth, body = len(m.group(1)), m.group(2)
        links = [norm_title(x.group(1)) for x in _LINK.finditer(body)]
        text = plain(body)
        stack = [s for s in stack if s[0] < depth]
        rest = _LINK.sub("", _EXT.sub("", body))
        if len(re.findall(r"\w{2,}", rest)) < 3 and not _EXT.search(body):     # a topic line: just links
            stack.append((depth, links, text))
            continue
        sources = [{"url": x.group(1), "name": _source_name(x.group(2))} for x in _EXT.finditer(body)]
        parents = [s for s in stack]
        items.append({"date": day, "category": category, "text": text[:600], "links": links,
                      "topic_links": [t for s in parents for t in s[1]], "topics": [s[2] for s in parents if s[2]][-2:],
                      "sources": sources[:3]})
    return items


def mentions(item: dict, title: str) -> str | None:
    """How a news item is about the article: it links it, sits under a topic that links it, or names it."""
    t = norm_title(title)
    if not t:
        return None
    if t in item["links"]:
        return "links"
    if t in item["topic_links"]:
        return "topic"
    short = re.sub(r"\s*\([^)]*\)\s*$", "", title).strip()
    if len(short) >= 4 and re.search(rf"(?<!\w){re.escape(short)}(?!\w)", item["text"], re.I):
        return "names"
    return None


def portal_title(d: date) -> str:
    return f"Portal:Current events/{d.year} {MONTHS[d.month - 1]} {d.day}"


def news_days(sp: dict) -> list[date]:
    """The days whose news may explain a spike: the day before it started, the start, the day before the peak, the peak."""
    start, peak = date.fromisoformat(sp["start"]), date.fromisoformat(sp["date"])
    days = [start - timedelta(days=1), start, peak - timedelta(days=1), peak]
    return sorted(dict.fromkeys(days))


# ------------------------------------------------------------------------------------------ the model's one line
SYSTEM = """You explain why many people suddenly read a Wikipedia article on certain days, ONLY from the numbered
news items and edit notes given for each spike (each comes from Wikipedia's own record of that day). Do not use what
you know. Edit notes only say what editors changed; use them only together with a news item. If no news item
plausibly explains a spike, give an empty "why" for it. One full, neutral sentence per spike in plain English, max 24
words, stating what happened (not "readers were interested").
Return ONLY compact JSON: {"spikes": [{"id": 1, "why": "...", "items": [2, 3]}]}; "items" are the numbers of the
items each line uses."""


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_whys(raw, evidence: dict[int, dict[int, str]], news_ids: dict[int, set[int]] | None = None) -> dict[int, dict]:
    """Keep a line only if it cites real items of its own spike, at least one of them a news item (an edit note alone
    says what editors did, not why people read), and adds no number those items don't have."""
    out: dict[int, dict] = {}
    for r in (raw or {}).get("spikes") or [] if isinstance(raw, dict) else []:
        if not isinstance(r, dict):
            continue
        try:
            sid = int(r.get("id"))
        except (TypeError, ValueError):
            continue
        ev = evidence.get(sid) or {}
        why = re.sub(r"\s+", " ", str(r.get("why") or "")).strip()
        ids = []
        for x in r.get("items") or []:
            try:
                x = int(x)
            except (TypeError, ValueError):
                continue
            if x in ev and x not in ids:
                ids.append(x)
        if not why or not ids or len(why.split()) > 40 or sid in out:
            continue
        if news_ids is not None and not set(ids) & news_ids.get(sid, set()):
            continue
        if missing_numbers(why, [ev[i] for i in ids] + [ev.get(0, "")]):
            continue
        out[sid] = {"why": why[:280], "items": ids}
    return out


# ------------------------------------------------------------------------------------------ verdicts
def summarize(pages: list[dict]) -> dict:
    ok = [p for p in pages if p.get("ok")]
    if not ok:
        return {"verdict": "none", "pages": 0, "lead": None, "views_90d": 0, "spikes": 0}
    rank = {"surging": 4, "rising": 3, "steady": 2, "cooling": 1, "unknown": 0}
    lead = max(ok, key=lambda p: (rank[p["trend"]["verdict"]] >= 3, rank[p["trend"]["verdict"]], p["views_90d"]))
    verdict = lead["trend"]["verdict"]
    big = any(sp.get("ratio", 0) >= 10 for p in ok for sp in p["spikes"])
    if (verdict not in ("surging", "rising") and any(p["spikes"] for p in ok)) or (verdict == "rising" and big):
        verdict = "spiked"                       # a 10x burst says more than a mild rise this week
    return {"verdict": verdict, "pages": len(ok), "lead": lead["n"], "views_90d": sum(p["views_90d"] for p in ok),
            "spikes": sum(len(p["spikes"]) for p in ok)}


# ------------------------------------------------------------------------------------------ service
class InterestService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 15.0):
        self.http, self.timeout = http, max(timeout, 15.0)
        self.headers = {"User-Agent": user_agent}
        self.cache: dict[str, tuple[float, object]] = {}
        self.sem = asyncio.Semaphore(3)

    def _hit(self, key: str):
        hit = self.cache.get(key)
        return hit[1] if hit and time.time() - hit[0] < CACHE_TTL else None

    def _put(self, key: str, val):
        if len(self.cache) >= CACHE_MAX * 4:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), val)

    async def _get(self, url: str, params: dict | None = None) -> dict:
        async with self.sem:
            r = await polite_get(self.http, url, params or {}, self.headers, self.timeout)
        return r.json()

    async def pageviews(self, lang: str, title: str, today: date) -> dict:
        """Daily views for the last DAYS days and full months since 2016, human readers only (cached an hour)."""
        key = f"pv:{lang}:{title}:{today}"
        if (hit := self._hit(key)) is not None:
            return hit
        art = quote(title.replace(" ", "_"), safe="")
        base = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{lang}.wikipedia.org/all-access/user/{art}"
        end = today - timedelta(days=1)                       # Wikimedia publishes a day once it is over
        start = end - timedelta(days=DAYS - 1)
        daily_r, monthly_r = await asyncio.gather(
            self._get(f"{base}/daily/{start:%Y%m%d}00/{end:%Y%m%d}00"),
            self._get(f"{base}/monthly/2016010100/{today.replace(day=1):%Y%m%d}00"), return_exceptions=True)
        if isinstance(daily_r, Exception):
            raise daily_r
        got = {it["timestamp"][:8]: int(it.get("views") or 0) for it in daily_r.get("items") or []}
        daily = []
        for i in range(DAYS):                                  # a day with no views is missing from the API: 0
            d = start + timedelta(days=i)
            daily.append({"date": d.isoformat(), "views": got.get(d.strftime("%Y%m%d"), 0)})
        monthly = [] if isinstance(monthly_r, Exception) else [
            {"month": f"{it['timestamp'][:4]}-{it['timestamp'][4:6]}", "views": int(it.get("views") or 0)}
            for it in monthly_r.get("items") or []]
        out = {"daily": daily, "monthly": monthly, "monthly_ok": not isinstance(monthly_r, Exception)}
        self._put(key, out)
        return out

    async def current_events(self, days: list[date]) -> dict[str, list[dict]]:
        """Wikipedia's Current events pages for these days, parsed into news items (one API call, cached)."""
        out: dict[str, list[dict]] = {}
        todo = []
        for d in dict.fromkeys(days):
            hit = self._hit(f"ce:{d}")
            if hit is not None:
                out[d.isoformat()] = hit
            else:
                todo.append(d)
        for i in range(0, len(todo), 40):
            chunk = todo[i:i + 40]
            data = await self._get("https://en.wikipedia.org/w/api.php", {
                "action": "query", "format": "json", "formatversion": "2", "prop": "revisions",
                "rvprop": "content", "rvslots": "main", "titles": "|".join(portal_title(d) for d in chunk)})
            by_title = {}
            for p in (data.get("query") or {}).get("pages") or []:
                rv = (p.get("revisions") or [{}])[0]
                by_title[p.get("title")] = ((rv.get("slots") or {}).get("main") or {}).get("content") or ""
            for d in chunk:
                items = parse_current_events(by_title.get(portal_title(d), ""), d.isoformat())
                self._put(f"ce:{d}", items)
                out[d.isoformat()] = items
        return out

    async def edits_around(self, lang: str, title: str, day: str) -> dict:
        """The article's edits from the day before a spike to the day after: how many, and a few edit summaries."""
        d = date.fromisoformat(day)
        data = await self._get(f"https://{lang}.wikipedia.org/w/api.php", {
            "action": "query", "format": "json", "formatversion": "2", "titles": title, "prop": "revisions",
            "rvprop": "ids|timestamp|comment|size", "rvlimit": "100",
            "rvstart": f"{d + timedelta(days=2):%Y-%m-%d}T00:00:00Z", "rvend": f"{d - timedelta(days=1):%Y-%m-%d}T00:00:00Z"})
        revs = (((data.get("query") or {}).get("pages") or [{}])[0].get("revisions")) or []
        notes = []
        for r in revs:
            c = re.sub(r"/\*\s*(.*?)\s*\*/", r"\1:", r.get("comment") or "").strip(" :")
            c = re.sub(r"\[\[(?:[^\[\]|]*\|)?([^\[\]]*)\]\]", r"\1", c)
            if len(c) >= 12 and not re.search(r"\b(?:revert|rv|undid|vandal|rollback)", c, re.I) and c not in notes:
                notes.append(c[:160])
        return {"count": len(revs), "truncated": len(revs) >= 100, "notes": notes[:3],
                "url": f"https://{lang}.wikipedia.org/w/index.php?title={quote(title.replace(' ', '_'))}&action=history"
                       f"&offset={d + timedelta(days=2):%Y%m%d}000000&limit=100"}

    async def _whys(self, engine, title: str, spikes_: list[dict], warnings: list[str]) -> tuple[dict, str | None]:
        nv, s = getattr(engine, "nv", None), engine.s
        evidence: dict[int, dict[int, str]] = {}
        news_ids: dict[int, set[int]] = {}
        blocks = []
        for k, sp in enumerate(spikes_, 1):
            ev: dict[int, str] = {0: f"{sp['date']} {sp['start']}"}
            lines = []
            j = 0
            for it in sp["news"]:
                j += 1
                ev[j] = it["text"]
                news_ids.setdefault(k, set()).add(j)
                lines.append(f"{j}. [news, {it['date']}] {it['text'][:300]}")
            for note in (sp.get("edits") or {}).get("notes") or []:
                j += 1
                ev[j] = note
                lines.append(f"{j}. [edit note] {note}")
            if sp["news"]:
                evidence[k] = ev
                blocks.append(f"SPIKE {k}: {sp['views']:,} readers on {sp['date']} ({sp['ratio']}x a usual day), "
                              f"burst from {sp['start']}\n" + "\n".join(lines))
        if not blocks or nv is None or not getattr(nv, "enabled", False):
            return {}, None
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"ARTICLE: {title}\n\n" + "\n\n".join(blocks)}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=500), 20)
            except Exception as e:
                log.warning("interest why failed on %s: %r", m, e)
                continue
            return clean_whys(_json_from(raw), evidence, news_ids), served_by(nv, m)
        warnings.append(f"NVIDIA could not sum up the news for {title}: the news items are listed as they are")
        return {}, None

    async def _rank(self, engine, title: str, question: str, items: list[dict]) -> tuple[list[dict], bool | None]:
        """Order a spike's news items: links first, then NVIDIA Rerank 8B (when up) by how much each is about it."""
        if len(items) <= 1:
            return items, None
        strength = {"links": 0, "topic": 1, "names": 2}
        nv = getattr(engine, "nv", None)
        if nv is None or not getattr(nv, "enabled", False):
            return sorted(items, key=lambda it: strength[it["match"]]), None
        try:
            lg = await asyncio.wait_for(nv.rerank(f"{title}: {question}", [it["text"] for it in items]), 12)
        except Exception as e:
            log.warning("interest rerank failed: %r", e)
            return sorted(items, key=lambda it: strength[it["match"]]), False
        for it, x in zip(items, lg):
            it["score"] = round(sigmoid(x), 3)
        return sorted(items, key=lambda it: (strength[it["match"]] > 1, -(it.get("score") or 0))), True

    async def interest(self, engine, turn: dict, today: date | None = None) -> dict:
        t0 = time.time()
        today = today or datetime.now(timezone.utc).date()
        sources = {s["n"]: s for s in (turn.get("sources") or []) if s.get("n") is not None}
        sentences = answer_sentences(turn.get("answer") or "")
        warnings: list[str] = []
        wiki_ns = [n for n, s in sources.items() if is_wikipedia(s)]
        uses = {n: sum(1 for x in sentences if n in x["cites"]) for n in wiki_ns}
        cited = sorted([n for n in wiki_ns if uses[n]], key=lambda n: (-uses[n], n))
        pages_ns = (cited or sorted(wiki_ns))[:MAX_PAGES]
        if len(cited) > MAX_PAGES:
            warnings.append(f"Read the {MAX_PAGES} most-cited Wikipedia articles")

        async def load(n: int):
            lang, title = wiki_page(sources[n]["url"])
            return lang, title, await self.pageviews(lang, title, today)

        loaded = await asyncio.gather(*(load(n) for n in pages_ns), return_exceptions=True)
        pages: list[dict] = []
        for n, res in zip(pages_ns, loaded):
            if isinstance(res, Exception):
                log.warning("interest: no pageviews for %s: %r", sources[n].get("url"), res)
                label = "not found in the pageview record" if isinstance(res, httpx.HTTPStatusError) and res.response.status_code == 404 else err_label(res)
                warnings.append(f"Could not read the readership of [{n}] {sources[n].get('title', '')} ({label})")
                pages.append({"n": n, "ok": False, "title": sources[n].get("title") or "", "url": sources[n].get("url") or ""})
                continue
            lang, title, pv = res
            daily = pv["daily"]
            views = [d["views"] for d in daily]
            lt = long_term(pv["monthly"], today)
            if not pv["monthly_ok"]:
                warnings.append(f"Monthly readership of {title} could not be read")
            pages.append({
                "n": n, "ok": True, "title": title, "lang": lang, "url": sources[n].get("url") or "",
                "daily": daily, "views_90d": sum(views), "per_day": round(sum(views) / max(1, len(views))),
                "usual": round(median(views)), "level": round(threshold(views)), "trend": trend(daily),
                "spikes": spikes(daily), "months": lt["months"][-120:], "peak_month": lt["peak"],
                "year": lt["year"], "prev_year": lt["prev_year"], "yoy": lt["yoy"],
                "pageviews_url": f"https://pageviews.wmcloud.org/?project={lang}.wikipedia.org&platform=all-access&agent=user"
                                 f"&range=latest-90&pages={quote(title.replace(' ', '_'))}"})

        # what happened: Current events (English Wikipedia's daily news record) + the article's edits that week
        ok = [p for p in pages if p.get("ok")]
        en_spikes = [(p, sp) for p in ok for sp in p["spikes"] if p["lang"] == "en"]
        if any(p["spikes"] and p["lang"] != "en" for p in ok):
            warnings.append("News for spikes is looked up on English Wikipedia's Current events only")
        news: dict[str, list[dict]] = {}
        if en_spikes:
            try:
                news = await self.current_events([d for _, sp in en_spikes for d in news_days(sp)])
            except Exception as e:
                log.warning("interest: current events failed: %r", e)
                warnings.append(f"Wikipedia's Current events could not be read ({err_label(e)})")
        edit_jobs = [(p, sp) for p in ok for sp in p["spikes"]]
        edit_res = await asyncio.gather(*(self.edits_around(p["lang"], p["title"], sp["date"]) for p, sp in edit_jobs),
                                        return_exceptions=True)
        for (p, sp), er in zip(edit_jobs, edit_res):
            sp["edits"] = None if isinstance(er, Exception) else er

        rerank_used: bool | None = None
        rank_jobs = []
        for p in ok:
            for sp in p["spikes"]:
                found = []
                for d in news_days(sp) if p["lang"] == "en" else []:
                    for it in news.get(d.isoformat(), []):
                        how = mentions(it, p["title"])
                        if how and not any(f["text"] == it["text"] for f in found):
                            found.append({k: it[k] for k in ("date", "category", "text", "topics", "sources")} | {"match": how})
                sp["portal_urls"] = [{"date": d.isoformat(), "url": "https://en.wikipedia.org/wiki/" + quote(portal_title(d).replace(" ", "_"))}
                                     for d in news_days(sp)] if p["lang"] == "en" else []
                rank_jobs.append((p, sp, found))
        ranked = await asyncio.gather(*(self._rank(engine, p["title"], turn.get("question", ""), f) for p, sp, f in rank_jobs))
        for (p, sp, _), (items, used) in zip(rank_jobs, ranked):
            sp["news"] = items[:MAX_ITEMS]
            sp["news_total"] = len(items)
            if used is not None:
                rerank_used = used if rerank_used is None else (rerank_used and used)
        if rerank_used is False:
            warnings.append("NVIDIA reranker not used: news items ordered by how directly they link the article")

        whys = await asyncio.gather(*(self._whys(engine, p["title"], p["spikes"], warnings) for p in ok))
        model = None
        for p, (w, m) in zip(ok, whys):
            model = model or m
            for k, sp in enumerate(p["spikes"], 1):
                sp["why"] = (w.get(k) or {}).get("why") or ""
                sp["why_items"] = (w.get(k) or {}).get("items") or []

        if not wiki_ns:
            warnings.append("This answer cites no Wikipedia article, so there is no readership record to read")
        any_news = any(sp.get("news") for p in ok for sp in p["spikes"])
        mode = "nvidia" if model or rerank_used else "records"
        return {"mode": mode, "model": model, "rerank": engine.s.rerank_model if rerank_used else None,
                "question": turn.get("question", ""), "days": DAYS, "pages": pages, "summary": summarize(pages),
                "news_found": any_news, "checked_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "warnings": warnings, "seconds": round(time.time() - t0, 2)}
