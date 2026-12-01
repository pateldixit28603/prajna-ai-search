"""Timeline mode: a dated, cited timeline for any history or news topic.

   topic ──► the normal retrieval pipeline (Nemotron Bolt plans queries, open sources are searched,
             Embed 1B + Rerank 8B pick the best passages), asked for the topic's history
         ──► the top passages are numbered into one evidence list
         ──► Nemotron Lightning (Bolt as backup) extracts dated events as JSON, each cited with [n]
         ──► checked here in code: dates are parsed and sorted, invented citation numbers are removed,
             and every event is marked *date found* (its year appears in a cited passage),
             *date not found* or *no citation*, so the UI can show how well grounded it is

If NVIDIA is unavailable (or the reply is unusable), the timeline is built from sentences in the
passages that contain a year, quoted with their citation, and says so.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

from . import lang as L

log = logging.getLogger("prajna.timeline")

MAX_EVIDENCE = 10
MAX_EVENTS = 14
CITE = re.compile(r"\[(\d{1,2})\]")

MONTHS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"])}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})
MONTHS["sept"] = 9
MON_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_MON = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"

# "history of X", "timeline of X", "when did X ...", "evolution of X", "how did X develop"
_TIMELINE_Q = re.compile(
    r"^\s*(?:(?:a |the )?(?:brief |short |full )?(?:history|timeline|chronology|evolution|origins?) of\b"
    r"|when (?:did|was|were)\b|how did .+ (?:develop|evolve|start|begin|happen)\b"
    r"|key (?:events|dates|milestones)\b|milestones? (?:of|in)\b)", re.I)

TIMELINE_SYSTEM = """You build a chronological timeline of a TOPIC from numbered EVIDENCE passages (Wikipedia, research papers, tech news).
Rules:
- List 5 to 12 key events, oldest first. Use ONLY dates and facts written in the passages, never your own knowledge.
- "date": as precise as the passage allows, written YYYY, YYYY-MM or YYYY-MM-DD. Years before the common era are negative, like -221.
- "title": what happened, max 10 words. "detail": one short sentence of context, max 25 words.
- "cites": the passage number(s) the event and its date come from, like [3].
- Skip events whose date is not in the passages. Do not invent dates.
- "summary": 1-2 sentences describing the arc of the timeline, cited with [n].
Return ONLY compact JSON, no commentary:
{"events": [{"date": "1993-04-05", "title": "...", "detail": "...", "cites": [1]}], "summary": "... [1]"}
LANG_RULE"""


def is_timeline_query(text: str) -> bool:
    return bool(_TIMELINE_Q.search(text or ""))


def topic_of(text: str) -> str:
    """'History of the Internet?' -> 'the Internet'; other questions are kept as typed."""
    t = (text or "").strip().rstrip("?.! ")
    m = re.match(r"^\s*(?:(?:a |the )?(?:brief |short |full )?(?:history|timeline|chronology|evolution|origins?) of)\s+(.+)$", t, re.I)
    return m.group(1).strip() if m else t


# ------------------------------------------------------------------ dates
def _fmt(year: int, month: int | None = None, day: int | None = None) -> str:
    y = f"{-year} BC" if year < 0 else str(year)
    if month and day:
        return f"{day} {MON_ABBR[month - 1]} {y}"
    if month:
        return f"{MON_ABBR[month - 1]} {y}"
    return y


def _mk(year: int, month: int | None = None, day: int | None = None) -> dict | None:
    if not (-5000 <= year <= 2100) or year == 0:
        return None
    if month is not None and not 1 <= month <= 12:
        month, day = None, None
    if day is not None and not 1 <= day <= 31:
        day = None
    return {"year": year, "month": month, "day": day, "label": _fmt(year, month, day),
            "sort": year * 10000 + (month or 0) * 100 + (day or 0),
            "precision": "day" if day else "month" if month else "year"}


def parse_date(value) -> dict | None:
    """'1993-04-05' / '1993-04' / '1993' / -221 / 'April 5, 1993' / '5 April 1993' / '221 BC' -> date dict."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return _mk(int(value))
    s = str(value).strip().lower().replace(",", " ")
    s = re.sub(r"^(?:c\.|ca\.|circa|about|around)\s*", "", s)
    s = re.sub(r"\s+", " ", s)
    m = re.fullmatch(r"(-?\d{1,4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", s)
    if m:
        return _mk(int(m.group(1)), int(m.group(2)) if m.group(2) else None, int(m.group(3)) if m.group(3) else None)
    m = re.fullmatch(r"(\d{1,4}) ?(bc|bce|b\.c\.|b\.c\.e\.)", s)
    if m:
        return _mk(-int(m.group(1)))
    m = re.fullmatch(r"(?:ad |ce )?(\d{1,4})(?: ad| ce)?", s)
    if m:
        return _mk(int(m.group(1)))
    m = re.fullmatch(_MON + r"\.? (\d{1,2})(?:st|nd|rd|th)? (\d{3,4})", s)
    if m:
        return _mk(int(m.group(3)), MONTHS[m.group(1)[:4] if m.group(1).startswith("sept") else m.group(1)[:3]], int(m.group(2)))
    m = re.fullmatch(r"(\d{1,2})(?:st|nd|rd|th)? " + _MON + r"\.? (\d{3,4})", s)
    if m:
        return _mk(int(m.group(3)), MONTHS[m.group(2)[:3]], int(m.group(1)))
    m = re.fullmatch(_MON + r"\.? (\d{3,4})", s)
    if m:
        return _mk(int(m.group(2)), MONTHS[m.group(1)[:3]])
    return None


def year_in_text(year: int, text: str) -> bool:
    """Is this year written in the passage? Handles '1993', '221 BC' and 'the 1990s'-style mentions loosely."""
    if year < 0:
        return bool(re.search(rf"\b{-year}\s*(?:BC|BCE|B\.C\.)", text, re.I))
    return bool(re.search(rf"(?<![\d.,]){year}(?![\d])", text))


# Sentences mentioning a date, for the no-model fallback
_SENT = re.compile(r"(?<=[.!?])\s+")
_DATE_IN = re.compile(
    r"\b(?:" + _MON + r"\.? \d{1,2}(?:st|nd|rd|th)?,? \d{4}|\d{1,2} " + _MON + r"\.? \d{4}|"
    + _MON + r"\.? \d{4}|\d{1,4} ?(?:BC|BCE)|(?:1[0-9]|20)\d{2})\b", re.I)


def first_date_in(sentence: str) -> dict | None:
    for m in _DATE_IN.finditer(sentence):
        d = parse_date(m.group(0))
        if d:
            return d
    return None


# --------------------------------------------------------------- evidence
def build_evidence(res, limit: int = MAX_EVIDENCE) -> list[dict]:
    """Top reranked passages as numbered evidence (full chunk text: dates can sit anywhere in it)."""
    num = {d.id: i + 1 for i, d in enumerate(res.sources)}
    items: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for p in res.passages:
        key = (p.doc.url, p.text[:120])
        if key in seen:
            continue
        seen.add(key)
        pub = p.doc.to_public()
        items.append({
            "n": len(items) + 1, "source_n": num.get(p.doc.id), "title": p.doc.title, "url": p.doc.url,
            "domain": pub["domain"], "source": p.doc.source, "published": p.doc.published,
            "passage": p.text.strip(),
            "score": round(float(p.score), 3) if p.score not in (None, float("-inf")) else None,
        })
        if len(items) >= limit:
            break
    return items


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_cites(text: str, n_items: int) -> str:
    out = CITE.sub(lambda m: m.group(0) if 1 <= int(m.group(1)) <= n_items else "", text)
    return re.sub(r"\s+([.,;])", r"\1", re.sub(r"\s{2,}", " ", out)).strip()


def _cites(value, n_items: int) -> list[int]:
    raw: list = value if isinstance(value, list) else CITE.findall(str(value or ""))
    out = set()
    for c in raw:
        try:
            n = int(str(c).strip("[] "))
        except ValueError:
            continue
        if 1 <= n <= n_items:
            out.add(n)
    return sorted(out)


def _norm_title(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def finalize(events: list[dict], items: list[dict]) -> list[dict]:
    """Sort oldest first, drop duplicates, and check each event's year against its cited passages."""
    by_n = {it["n"]: it for it in items}
    out, seen = [], set()
    for ev in sorted(events, key=lambda e: e["date"]["sort"]):
        key = (ev["date"]["sort"], _norm_title(ev["title"])[:40])
        if key in seen:
            continue
        seen.add(key)
        if not ev["cites"]:
            ev["status"] = "uncited"
        elif any(year_in_text(ev["date"]["year"], by_n[n]["passage"]) for n in ev["cites"] if n in by_n):
            ev["status"] = "verified"
        else:
            ev["status"] = "unverified"
        out.append(ev)
        if len(out) >= MAX_EVENTS:
            break
    return out


def parse_events(raw: str, items: list[dict]) -> tuple[list[dict], str] | None:
    """Model reply -> (events, summary). None when the reply is unusable."""
    data = _json_from(raw)
    rows = data.get("events")
    if not isinstance(rows, list):
        return None
    n_items = len(items)
    events = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        d = parse_date(r.get("date"))
        title = clean_cites(str(r.get("title") or "").strip()[:120], n_items)
        title = CITE.sub("", title).strip(" .")
        if not d or not title:
            continue
        detail = clean_cites(str(r.get("detail") or "").strip()[:300], n_items)
        cites = sorted(set(_cites(r.get("cites"), n_items)) | set(_cites(detail, n_items)))
        events.append({"date": d, "title": title, "detail": CITE.sub("", detail).strip(), "cites": cites})
    events = finalize(events, items)
    if len(events) < 2:
        return None
    summary = data.get("summary") if isinstance(data.get("summary"), str) else ""
    return events, clean_cites(summary[:800], n_items)


def extractive_events(items: list[dict], limit: int = 10) -> list[dict]:
    """No model: every passage sentence that carries a date becomes an event, quoted with its citation."""
    events = []
    for it in items:
        for sent in _SENT.split(it["passage"]):
            sent = sent.strip()
            if not 25 <= len(sent) <= 320:
                continue
            d = first_date_in(sent)
            if not d or d["year"] > time.gmtime().tm_year + 1:
                continue
            events.append({"date": d, "title": it["title"], "detail": sent, "cites": [it["n"]]})
    return finalize(events, items)[:limit]


def stats(events: list[dict]) -> dict:
    years = [e["date"]["year"] for e in events]
    return {"events": len(events), "verified": sum(e["status"] == "verified" for e in events),
            "unverified": sum(e["status"] == "unverified" for e in events),
            "uncited": sum(e["status"] == "uncited" for e in events),
            "from": _fmt(min(years)) if years else None, "to": _fmt(max(years)) if years else None}


async def write_timeline(engine, topic: str, items: list[dict], lang: str | None):
    """Ask the NIM LLM for dated events. Returns (events, summary, model) or ([], "", "")."""
    if not items or not engine.nv.enabled:
        return [], "", ""
    evidence = "\n\n".join(
        f"[{it['n']}] {it['title']} ({it['source']}{', ' + it['published'] if it['published'] else ''})\n{it['passage']}"
        for it in items)
    rule = L.language_instruction(lang).replace("whole answer", "event titles, details and the summary (keep dates as numbers)")
    messages = [{"role": "system", "content": TIMELINE_SYSTEM.replace("LANG_RULE", rule)},
                {"role": "user", "content": f"TOPIC: {topic}\n\nEVIDENCE:\n{evidence}"}]
    s = engine.s
    for model in [s.llm_model] + [m for m in [s.llm_backup_model] if m and m != s.llm_model]:
        try:
            raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.1, max_tokens=1400),
                                         timeout=45)
        except Exception as e:
            log.warning("timeline failed on %s: %r", model, e)
            continue
        parsed = parse_events(raw, items)
        if parsed:
            return parsed[0], parsed[1], model
        log.warning("timeline reply unusable on %s: %.200s", model, raw)
    return [], "", ""


async def timeline(engine, topic: str, focus: str = "all", lang: str | None = None) -> dict:
    t0 = time.perf_counter()
    topic = topic_of(topic)
    lang = lang or L.detect_language(topic)
    # ask the retriever for the topic's history so dated passages rank higher
    question = topic if re.search(r"\b(history|timeline|when|evolution|origin)", topic, re.I) else f"history of {topic}"
    res = await engine.retrieve(question, focus, [], lang)
    items = build_evidence(res)
    t1 = time.perf_counter()
    events, summary, model = await write_timeline(engine, topic, items, lang)
    t2 = time.perf_counter()
    if not items:
        summary = "No relevant passages were found in the open sources. Try a more specific topic or another focus."
    elif not model:
        events = extractive_events(items)
        summary = ("The NVIDIA model is unavailable right now, so this timeline lists dated sentences "
                   "quoted straight from the sources." if events else
                   "The NVIDIA model is unavailable right now and the sources found contain no clear dates.")
    used = {n for e in events for n in e["cites"]} | {int(n) for n in CITE.findall(summary)}
    for it in items:
        it["used"] = it["n"] in used
    return {
        "topic": topic, "lang": lang, "focus": focus, "events": events, "summary": summary,
        "stats": stats(events), "evidence": items, "nvidia": bool(model),
        "queries": res.queries, "sources": len(res.sources), "warnings": res.warnings,
        "models": {"plan": engine.s.llm_fast_model if engine.nv.enabled else None,
                   "embed": engine.s.embed_model if res.timings.get("dense") else None,
                   "rerank": engine.s.rerank_model if res.timings.get("rerank") else None,
                   "write": model or None},
        "timings": {"retrieve": round(t1 - t0, 2), "write": round(t2 - t1, 2), "total": round(t2 - t0, 2)},
    }
