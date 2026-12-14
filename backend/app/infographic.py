"""Answer -> infographic: a shareable, cited one-page card built from a stored answer.

   stored answer + its passages ──► NVIDIA Nemotron Bolt (Lightning as backup) picks a title, 2-4 headline
                                    numbers and 3-5 key points, each tied to a source [n]
                                ──► code checks every number: its digits must appear in the passage of
                                    the source it cites, otherwise it is dropped (and counted)
                                ──► the browser draws the card (SVG -> PNG) with the sources printed on it

Without NVIDIA the card is built in code from the answer's own cited sentences and numbers.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re

from .nvidia import served_by
from .agreement import source_texts
from .codeblocks import prose

log = logging.getLogger("prajna.infographic")

CITE = re.compile(r"\[(\d{1,2})\]")
NUMBER = re.compile(r"\d[\d,.]*\d|\d")
MAX_STATS = 4
MAX_POINTS = 5

SYSTEM = """You turn an answer into a one-page infographic. Use ONLY facts in the answer and the numbered SOURCES.
Return ONLY compact JSON:
{"title": "max 8 words", "subtitle": "max 16 words",
 "stats": [{"value": "a short number exactly as written in the source, e.g. 1993, 8,849 m, 1.4 billion", "label": "what it is, max 5 words", "cite": 2}],
 "points": [{"text": "one key fact, max 18 words", "cite": 1}],
 "takeaway": "one sentence, max 20 words"}
2-4 stats (only real numbers, dates or amounts; fewer if the sources have fewer). 3-5 points. Every stat and point cites ONE source number it comes from. Write in the answer's language."""


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def digits(s: str) -> list[str]:
    """Significant digit groups of a value: '8,849 m' -> ['8849']; '1.4 billion' -> ['1.4']."""
    return [d.replace(",", "") for d in NUMBER.findall(s or "")]


def number_in(value: str, text: str) -> bool:
    ds = digits(value)
    if not ds:
        return False
    hay = (text or "").replace(",", "").replace(" ", " ").replace(" ", "")
    hay2 = (text or "").replace(",", "")
    return all(d in hay or d in hay2 for d in ds)


def uncite(text: str) -> str:
    """Remove [n] markers and the stray spaces they leave before punctuation."""
    return re.sub(r"\s+([.,;:!?])", r"\1", re.sub(r"\s{2,}", " ", CITE.sub("", text or ""))).strip()


def _cite(v, valid: set[int]) -> int | None:
    try:
        n = int(v)
    except (TypeError, ValueError):
        return None
    return n if n in valid else None


def check_card(data: dict, texts: dict[int, str]) -> dict | None:
    """Validate a model card against the passages. None if unusable."""
    if not isinstance(data, dict) or not isinstance(data.get("points"), list):
        return None
    valid = set(texts)
    stats, dropped = [], 0
    for s in data.get("stats") or []:
        if not isinstance(s, dict):
            continue
        value, label = str(s.get("value") or "").strip()[:28], str(s.get("label") or "").strip()[:48]
        n = _cite(s.get("cite"), valid)
        if not value or not label:
            continue
        if n is None or not number_in(value, texts[n]):
            dropped += 1
            continue
        stats.append({"value": value, "label": label, "cite": n})
        if len(stats) >= MAX_STATS:
            break
    points = []
    for p in data.get("points") or []:
        if not isinstance(p, dict) or not str(p.get("text") or "").strip():
            continue
        points.append({"text": uncite(str(p["text"]))[:180], "cite": _cite(p.get("cite"), valid)})
        if len(points) >= MAX_POINTS:
            break
    if not points:
        return None
    return {"title": str(data.get("title") or "").strip()[:70], "subtitle": str(data.get("subtitle") or "").strip()[:140],
            "stats": stats, "points": points, "takeaway": uncite(str(data.get("takeaway") or ""))[:180],
            "dropped": dropped}


def extractive_card(question: str, answer: str, texts: dict[int, str]) -> dict:
    """No model: cited sentences become points; numbers that also appear in the cited passage become stats."""
    text = prose(answer)
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 20]
    points, stats = [], []
    for s in sents:
        cites = [int(n) for n in CITE.findall(s) if int(n) in texts]
        plain = re.sub(r"^[#>*\-\s]+", "", uncite(s)).replace("**", "").strip()
        if not cites or not plain:
            continue
        if len(points) < MAX_POINTS:
            points.append({"text": plain[:180], "cite": cites[0]})
        for m in re.finditer(r"\b(\d{1,3}(?:,\d{3})+|\d{4}|\d+(?:\.\d+)?)(\s*(?:million|billion|%|km|m\b|kg))?", plain):
            val = (m.group(1) + (m.group(2) or "")).strip()
            if len(stats) < 3 and number_in(val, texts[cites[0]]) and all(x["value"] != val for x in stats):
                before = plain[max(0, m.start() - 40):m.start()].split()
                stats.append({"value": val, "label": " ".join(before[-4:])[:48] or "From the sources", "cite": cites[0]})
    first = points[0]["text"] if points else ""
    return {"title": question.strip().rstrip("?")[:70], "subtitle": "", "stats": stats, "points": points[1:] or points,
            "takeaway": first[:180] if len(points) > 1 else "", "dropped": 0}


async def infographic(engine, turn: dict) -> dict:
    srcs = source_texts(turn, limit=12)
    texts = {s["n"]: s["text"] for s in srcs}
    sources = [{"n": s["n"], "title": s["title"], "domain": s["domain"], "url": s["url"]} for s in srcs]
    card, model = None, None
    if engine.nv.enabled and texts and turn.get("answer"):
        block = "\n\n".join(f"[{s['n']}] {s['title']}\n{s['text']}" for s in srcs)
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"QUESTION: {turn['question']}\n\nANSWER:\n{turn['answer'][:3000]}\n\nSOURCES:\n{block}"}]
        s = engine.s
        for m in dict.fromkeys([s.llm_fast_model, s.llm_model]):
            try:
                raw = await asyncio.wait_for(engine.nv.chat(msgs, model=m, temperature=0.2, max_tokens=700), 40)
            except Exception as e:
                log.warning("infographic failed on %s: %r", m, e)
                continue
            card = check_card(_json_from(raw), texts)
            if card:
                model = served_by(engine.nv, m)
                break
    mode = "nvidia" if card else "extractive"
    if not card:
        card = extractive_card(turn.get("question", ""), turn.get("answer", ""), texts)
    if not card["title"]:
        card["title"] = turn.get("question", "")[:70]
    used = sorted({x["cite"] for x in card["stats"] + card["points"] if x.get("cite")})
    return card | {"question": turn.get("question", ""), "sources": [s for s in sources if s["n"] in used] or sources[:4],
                   "mode": mode, "model": model,
                   "verified_stats": len(card["stats"]),
                   "note": "" if mode == "nvidia" else "Built from the answer's own cited sentences (NVIDIA model unavailable)."}
