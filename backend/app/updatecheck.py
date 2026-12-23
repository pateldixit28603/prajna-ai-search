"""Update check: is this answer still true today?

An answer is a snapshot: it was right on the day it was made, from the pages Prajna read that day. Later, a CEO
changes, a figure is revised, a Wikipedia page is rewritten. This module asks the question again, now, and shows
point by point what changed since the answer was made.

   the old answer (a stored answer, or a shared link's signed snapshot) + its date and sources
      ──► the same question goes through the full pipeline again, today: NVIDIA Nemotron plans the searches, the open
          sources are searched again, NVIDIA Embed 1B + Rerank 8B rank the passages, Nemotron 3.5 Lightning writes a
          fresh cited answer (nothing of the old answer is shown to it)
      ──► both answers are split into sentences; each point of the old answer is matched to the fresh answer with
          NVIDIA Nemotron Rerank 8B + shared words (the same matching as Second opinion), and citations are compared
          by the source's address, not its number (the numbering is different every time)
      ──► every point gets a status, computed in code:
              still     today's answer says the same thing
              changed   today's answer talks about the same thing, but every number/date in it is different
              dropped   today's answer no longer says it
              new       only today's answer says it
      ──► the sources are compared too: which pages are still used, which are new, which are gone, and, for a stored
          answer, how much of each kept page's text is different today (the page was edited since)

A model can word the same fact differently from one day to the next, so "dropped"/"new" alone is not proof that the
world changed; "changed" (same topic, different figures) and an edited source page are the strong signals, and the
panel says so. Without NVIDIA the fresh answer is quoted from today's sources and matched on shared words.
"""
from __future__ import annotations

import datetime as dt
import difflib
import hashlib
import logging
import re
import time

from .citecheck import answer_sentences
from .glassbox import model_name
from .lang import LANGUAGES, detect_language
from .pipeline import retrieval_reason
from .easyread import lex_share
from .secondopinion import MIN_SHARED, _rerank, compare, conflict

log = logging.getLogger("prajna.updatecheck")

STATUS = {"agree": "still", "differs": "changed", "only_first": "dropped", "only_second": "new"}
EDITED_BELOW = 0.97        # word-level similarity of a kept page's text below which it counts as edited
CACHE_TTL = 600            # seconds: the same answer is checked again at most every 10 minutes (unless refreshed)
MAX_CACHE = 48
_cache: dict[str, tuple[float, dict]] = {}


# ------------------------------------------------------------------ the old answer, from either place
def url_key(url: str) -> str:
    """One key per page: scheme, www., mobile Wikipedia, query tracking bits and trailing slash ignored."""
    u = (url or "").strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^(www\.|m\.)", "", u)
    u = re.sub(r"^([a-z]{2,3})\.m\.wikipedia", r"\1.wikipedia", u)
    u = u.split("#", 1)[0]
    u = re.sub(r"[?&](utm_[a-z]+|ref|source)=[^&]*", "", u)
    return u.rstrip("/?")


def _source(s: dict, n: int | None = None) -> dict:
    return {"n": int(s.get("n", n or 0)), "title": str(s.get("title") or s.get("t") or "")[:200],
            "url": str(s.get("url") or s.get("u") or "")[:500], "domain": str(s.get("domain") or s.get("site") or "")[:80],
            "source": str(s.get("source") or s.get("kind") or "")[:30],
            "published": s.get("published") or s.get("d") or None}


def old_from_turn(turn: dict) -> dict:
    meta = turn.get("meta") or {}
    stages = ((meta.get("trace") or {}).get("stages") or [])
    writer = next((st.get("model") for st in stages if st.get("id") == "answer"), None)
    return {
        "question": turn.get("question") or "", "answer": turn.get("answer") or "",
        "lang": meta.get("lang") if meta.get("lang") in LANGUAGES else None,
        "focus": meta.get("focus") or "all", "made_at": float(turn.get("created_at") or time.time()),
        "sources": [_source(s, i + 1) for i, s in enumerate(turn.get("sources") or [])],
        "fulltext": {int(k): v for k, v in (meta.get("fulltext") or {}).items() if isinstance(v, str)},
        "model": writer, "from": "answer",
    }


def parse_when(at: str | None) -> float | None:
    """'2026-12-05T10:30Z' (a shared snapshot's date) -> epoch seconds."""
    if not at:
        return None
    try:
        return dt.datetime.strptime(at[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=dt.timezone.utc).timestamp()
    except ValueError:
        try:
            return dt.datetime.strptime(at[:10], "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp()
        except ValueError:
            return None


def old_from_snapshot(snap: dict) -> dict:
    writer = next((m.get("model") for m in snap.get("models") or [] if isinstance(m, dict) and m.get("step") == "Write answer"), None)
    return {
        "question": str(snap.get("q") or "")[:500], "answer": str(snap.get("a") or ""),
        "lang": snap.get("lang") if snap.get("lang") in LANGUAGES else None,
        "focus": snap.get("focus") or "all", "made_at": parse_when(snap.get("at")) or time.time(),
        "sources": [_source(s, i + 1) for i, s in enumerate(snap.get("src") or []) if isinstance(s, dict)],
        "fulltext": {}, "model": writer, "from": "link",
    }


def cache_key(old: dict) -> str:
    raw = "\x1f".join([old["question"], old["answer"], old.get("lang") or "", old.get("focus") or ""])
    return hashlib.sha1(raw.encode()).hexdigest()


def cached(old: dict) -> dict | None:
    hit = _cache.get(cache_key(old))
    if hit and time.time() - hit[0] < CACHE_TTL:
        return hit[1]
    return None


def remember(old: dict, out: dict) -> None:
    if len(_cache) >= MAX_CACHE:
        for k in sorted(_cache, key=lambda k: _cache[k][0])[: len(_cache) - MAX_CACHE + 1]:
            _cache.pop(k, None)
    _cache[cache_key(old)] = (time.time(), out)


# ------------------------------------------------------------------ comparison helpers
def keyed(sents: list[dict], sources: list[dict]) -> list[dict]:
    """Same sentences, with each [n] replaced by its page's key, so the two answers' citations can be compared."""
    by_n = {s["n"]: url_key(s["url"]) or f"#{s['n']}" for s in sources}
    return [x | {"cites": [by_n.get(n, f"#{n}") for n in x["cites"]]} for x in sents]


def _shared(a: dict, b: dict) -> float:
    return (lex_share(a["text"], b["text"]) + lex_share(b["text"], a["text"])) / 2


def refine(first: list[dict], second: list[dict], pts: list[dict], sec: list[dict]) -> tuple[list[dict], list[dict]]:
    """A changed figure must be about the same thing: the two sentences share words or cite the same page. A point the
    matcher calls "changed" without that is re-matched to the best same-topic sentence with different figures, or else
    counted as no longer said; a "dropped" point that has such a sentence today counts as changed."""
    taken = {p["match"] for p in pts if p["status"] == "agree"}

    def same_topic(a: dict, b: dict) -> bool:
        return _shared(a, b) >= 0.3 or (bool(set(a["cites"]) & set(b["cites"])) and _shared(a, b) >= MIN_SHARED)

    for p in pts:
        if p["status"] not in ("differs", "only_first"):
            continue
        a = first[p["i"]]
        if p["status"] == "differs" and same_topic(a, second[p["match"]]):
            continue
        best = max((j for j, b in enumerate(second) if j not in taken and conflict(a["text"], b["text"]) and same_topic(a, b)),
                   key=lambda j: _shared(a, second[j]), default=None)
        if best is None:
            if p["status"] == "differs":
                p.update(status="only_first", match=None, numbers=None)
            continue
        c = conflict(a["text"], second[best]["text"])
        p.update(status="differs", match=best, numbers={"first": c[0], "second": c[1]}, score=round(_shared(a, second[best]), 3))
    by_j: dict[int, str] = {}
    for p in pts:
        if p["status"] in ("agree", "differs"):
            by_j[p["match"]] = "differs" if p["status"] == "differs" or by_j.get(p["match"]) == "differs" else "agree"
    for x in sec:
        if x["j"] in by_j:
            x["status"] = by_j[x["j"]]
            x["match"] = next(p["i"] for p in pts if p["match"] == x["j"] and p["status"] in ("agree", "differs"))
        elif x["status"] == "differs":                   # its "changed" partner was re-matched above
            x.update(status="only_second", match=None)
    return pts, sec


def source_diff(old: list[dict], new: list[dict]) -> dict:
    new_by = {url_key(s["url"]): s for s in new if s.get("url")}
    old_by = {url_key(s["url"]): s for s in old if s.get("url")}
    kept = [{"old_n": o["n"], "n": new_by[k]["n"], "title": new_by[k]["title"] or o["title"], "url": new_by[k]["url"],
             "domain": new_by[k]["domain"]} for k, o in old_by.items() if k in new_by]
    gone = [o | {"old_n": o["n"]} for k, o in old_by.items() if k not in new_by]
    added = [s for k, s in new_by.items() if k not in old_by]
    return {"kept": kept, "added": added, "gone": gone}


def text_change(a: str, b: str, words: int = 700) -> float:
    """Share of a page's text that is different (0 = identical), on its first `words` words."""
    wa, wb = (a or "").split()[:words], (b or "").split()[:words]
    if not wa or not wb:
        return 0.0
    return round(1 - difflib.SequenceMatcher(None, wa, wb, autojunk=False).ratio(), 3)


def edited_pages(kept: list[dict], old_text: dict[int, str], new_text: dict[int, str]) -> list[dict]:
    out = []
    for k in kept:
        a, b = old_text.get(k["old_n"]), new_text.get(k["n"])
        if not a or not b:
            continue
        ch = text_change(a, b)
        k["changed"] = ch
        if ch > 1 - EDITED_BELOW:
            out.append({"n": k["n"], "old_n": k["old_n"], "title": k["title"], "url": k["url"], "changed": ch})
    return out


def age_text(seconds: float) -> str:
    s = max(0, int(seconds))
    for unit, size in (("year", 365 * 86400), ("month", 30 * 86400), ("day", 86400), ("hour", 3600), ("minute", 60)):
        if s >= size:
            v = s // size
            return f"{v} {unit}{'s' if v != 1 else ''}"
    return "less than a minute"


def summarize(pts: list[dict], new: list[dict], age: float, edited: int) -> dict:
    still = sum(1 for p in pts if p["status"] == "still")
    changed = sum(1 for p in pts if p["status"] == "changed")
    dropped = sum(1 for p in pts if p["status"] == "dropped")
    added = sum(1 for x in new if x["status"] == "new")
    holds = round(100 * still / len(pts)) if pts else 0
    if not new:
        verdict = "No fresh answer"
    elif changed and age < 86400:      # minutes or hours apart: two write-ups, not news
        verdict = f"{changed} figure{'s differ' if changed != 1 else ' differs'} between the two answers"
    elif changed:
        verdict = f"Updated: {changed} point{'s' if changed != 1 else ''} changed"
    elif holds >= 60:
        verdict = "Still holds" + (" · new details today" if added >= 2 else "")
    elif added >= max(2, len(pts) // 2):
        verdict = "Mostly different today"
    else:
        verdict = "Partly different today"
    note = ""
    if age < 86400 and new:
        note = (f"This answer is only {age_text(age)} old, so most differences are two write-ups of the same facts, "
                "not changes in the world. The check means most for answers that are days or months old.")
    elif new and not changed and not edited:
        note = "No figure changed and no source page was edited; differences are in what each answer chose to mention."
    return {"points": len(pts), "new_points": len(new), "still": still, "changed": changed, "dropped": dropped,
            "new": added, "holds": holds, "verdict": verdict, "edited_pages": edited, "note": note}


# ------------------------------------------------------------------ the check
async def fresh_answer(engine, question: str, focus: str, lang: str | None):
    res = await engine.retrieve(question, focus, [], lang)
    parts = [tok async for tok in engine.answer_stream(res, [], lang)]
    text = "".join(parts)
    try:
        text = engine.repair_citations(text, res)
    except Exception as e:                               # citation repair is a bonus
        log.warning("update check: citation repair failed: %s", e)
    return res, text


async def update_check(engine, old: dict, now: float | None = None) -> dict:
    nv = engine.nv
    t0 = time.perf_counter()
    now = now or time.time()
    question = old["question"].strip()
    lang = old.get("lang") or (detect_language(old["answer"][:2000]) if old["answer"] else "en")
    focus = old.get("focus") or "all"
    warnings: list[str] = []
    res, text = await fresh_answer(engine, question, focus, lang)
    warnings += [f"{w}" for w in (res.warnings or [])][:3]
    at = (res.trace or {}).get("answer") or {}
    writer = at.get("model") if at.get("status") in ("ok", "backup", "partial") else None
    if not res.sources:
        text = ""
        warnings.append("No sources were found for this question today")
    elif not writer:
        warnings.append("No NVIDIA model could write today's answer, so it is quoted from today's sources")
    new_sources = [d.to_public() | {"n": i + 1} for i, d in enumerate(res.sources)]
    new_text = {i + 1: (d.content or d.snippet or "") for i, d in enumerate(res.sources)}

    first, second = answer_sentences(old["answer"]), answer_sentences(text)
    logits, rerank_used = None, False
    if first and second and getattr(nv, "enabled", False):
        try:
            logits, note = await _rerank(nv, first, second)
            rerank_used = logits is not None
            if not rerank_used:
                warnings.append(f"NVIDIA reranker not used ({note}): points matched by shared words and numbers only")
            elif note:
                warnings.append(note)
        except Exception as e:                         # never fail the check over the reranker
            log.warning("update check rerank failed: %s", e)
            warnings.append(f"NVIDIA reranker not used ({retrieval_reason(e)}): points matched by shared words and numbers only")
    ka, kb = keyed(first, old["sources"]), keyed(second, new_sources)
    pts_raw, sec_raw = refine(ka, kb, *compare(ka, kb, logits))
    pts = [p | {"cites": first[p["i"]]["cites"], "status": STATUS[p["status"]]} for p in pts_raw]
    new = [x | {"cites": second[x["j"]]["cites"], "status": STATUS[x["status"]]} for x in sec_raw]

    diff = source_diff(old["sources"], [_source(s) for s in new_sources])
    edited = edited_pages(diff["kept"], old.get("fulltext") or {}, new_text)
    age = max(0.0, now - float(old["made_at"]))
    mode = "nvidia" if writer and rerank_used else "partial" if writer else "code"
    return {
        "mode": mode, "lang": lang, "question": question, "from": old.get("from"),
        "made_at": dt.datetime.fromtimestamp(old["made_at"], tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "checked_at": dt.datetime.fromtimestamp(now, tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "age": age_text(age), "age_seconds": int(age),
        "old_model": old.get("model"), "model": writer, "model_name": model_name(writer) if writer else None,
        "rerank": engine.s.rerank_model if rerank_used else None,
        "queries": res.queries, "answer": text, "points": pts, "new": new,
        "summary": summarize(pts, new, age, len(edited)),
        "old_sources": old["sources"], "sources": new_sources,
        "source_diff": {"kept": diff["kept"], "added": [{k: s[k] for k in ("n", "title", "url", "domain")} for s in diff["added"]],
                        "gone": [{k: s[k] for k in ("old_n", "title", "url", "domain")} for s in diff["gone"]],
                        "edited": edited, "compared_text": bool(old.get("fulltext"))},
        "total_seconds": round(time.perf_counter() - t0, 1), "warnings": [w for w in warnings if w],
    }
