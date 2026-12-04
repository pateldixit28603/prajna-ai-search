"""Debate mode: two NVIDIA Nemotron agents argue a motion from the same evidence; code keeps score.

   motion ──► the normal retrieval pipeline (Bolt plans, open sources, Embed 1B + Rerank 8B) picks 10 passages
          ──► round 1, in parallel: FOR and AGAINST each make up to 3 points, every point cited [n]
          ──► round 2, in parallel: each side rebuts the other side's points, again cited
          ──► code scores every point: "backed" (its cited passage really contains the point's key words),
              "cited" (cites a passage that doesn't clearly back it), "no evidence" (no valid citation);
              invented citation numbers are removed. The side with more evidence points wins, or
              "too close to call".
          ──► Nemotron Bolt writes a short neutral note on what the evidence settles and what it doesn't
              (it cannot change the score)

Both sides use the same model and the same passages, so the result reflects the evidence, not rhetoric.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

from . import lang as L
from .factcheck import pick_evidence
from .retrieval.text import tokenize

log = logging.getLogger("prajna.debate")

N_EVIDENCE = 10
MAX_POINTS = 3
MAX_REBUTTALS = 2
BACKED_MIN = 0.4
POINTS = {"backed": 2.0, "cited": 0.5, "none": 0.0}
CLOSE = 1.5
CITE = re.compile(r"\[(\d{1,2})\]")

OPENING = """You are the {SIDE} side in a formal debate on the motion below. Argue {STANCE} the motion.
Use ONLY the numbered EVIDENCE passages. Make at most 3 points. Each point: one or two sentences, max 45 words,
ending with the passage number(s) it rests on, like [3]. Never cite a passage that does not say what you claim.
If the evidence for your side is thin, make fewer points and say so honestly in "concede".
{LANG}
Return ONLY JSON: {{"points": ["... [2]", "... [5][7]"], "concede": "one sentence on the strongest point of the other side, or empty"}}"""

REBUTTAL = """You are the {SIDE} side in a formal debate on the motion below (you argue {STANCE} it).
Here are the OTHER side's points, numbered P1, P2, ... Rebut at most 2 of them using ONLY the numbered EVIDENCE passages.
Each rebuttal: max 45 words, cite passages like [4]. If a point can't be rebutted from the evidence, skip it.
{LANG}
Return ONLY JSON: {{"rebuttals": [{{"target": 1, "text": "... [4]"}}]}}"""

JUDGE = """You are a neutral debate moderator. In 2-3 sentences, say what the evidence below settles about the motion
and what it leaves open. Do not pick a winner and do not add facts. {LANG} Output plain text only."""


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def score_point(text: str, items: list[dict]) -> dict:
    """Remove invented citations, then check whether the cited passages contain the point's key words."""
    n_items = len(items)
    text = CITE.sub(lambda m: m.group(0) if 1 <= int(m.group(1)) <= n_items else "", str(text or "")).strip()
    text = re.sub(r"\s{2,}", " ", text)
    cites = sorted({int(n) for n in CITE.findall(text)})
    terms = set(tokenize(CITE.sub("", text)))
    overlap = 0.0
    if cites and terms:
        found = set()
        for n in cites:
            found |= terms & set(tokenize(items[n - 1]["passage"]))
        overlap = len(found) / len(terms)
    status = "none" if not cites else ("backed" if overlap >= BACKED_MIN else "cited")
    return {"text": text, "cites": cites, "overlap": round(overlap, 2), "status": status}


def parse_points(raw: str, items: list[dict]) -> dict | None:
    data = _json_from(raw)
    pts = data.get("points")
    if not isinstance(pts, list):
        return None
    points = [score_point(p, items) for p in pts if isinstance(p, str) and len(p.strip()) > 8][:MAX_POINTS]
    concede = data.get("concede") if isinstance(data.get("concede"), str) else ""
    return {"points": points, "concede": CITE.sub("", concede).strip()[:300]}


def parse_rebuttals(raw: str, items: list[dict], n_targets: int) -> list[dict] | None:
    data = _json_from(raw)
    rs = data.get("rebuttals")
    if not isinstance(rs, list):
        return None
    out = []
    for r in rs:
        if not isinstance(r, dict) or not isinstance(r.get("text"), str) or len(r["text"].strip()) < 8:
            continue
        try:
            target = int(r.get("target"))
        except (TypeError, ValueError):
            target = 0
        out.append(score_point(r["text"], items) | {"target": target if 1 <= target <= n_targets else None})
        if len(out) >= MAX_REBUTTALS:
            break
    return out


def tally(side: dict) -> dict:
    allp = side.get("points", []) + side.get("rebuttals", [])
    counts = {k: sum(p["status"] == k for p in allp) for k in POINTS}
    return counts | {"score": round(sum(POINTS[p["status"]] for p in allp), 1)}


def verdict(sides: dict) -> dict:
    f, a = sides["for"]["tally"]["score"], sides["against"]["tally"]["score"]
    if not sides["for"]["points"] and not sides["against"]["points"]:
        return {"winner": None, "label": "No debate", "margin": 0}
    if abs(f - a) < CLOSE:
        return {"winner": None, "label": "Too close to call", "margin": round(abs(f - a), 1)}
    w = "for" if f > a else "against"
    return {"winner": w, "label": f"{'For' if w == 'for' else 'Against'} has the stronger evidence", "margin": round(abs(f - a), 1)}


def _evidence_block(items: list[dict]) -> str:
    return "\n\n".join(f"[{it['n']}] {it['title']} ({it['source']})\n{it['passage']}" for it in items)


async def _ask(engine, system: str, user: str, max_tokens: int = 700, models: list[str] | None = None) -> tuple[str, str]:
    s = engine.s
    for model in models or ([s.llm_model] + [m for m in [s.llm_backup_model] if m and m != s.llm_model]):
        try:
            raw = await asyncio.wait_for(engine.nv.chat([{"role": "system", "content": system},
                                                         {"role": "user", "content": user}],
                                                        model=model, temperature=0.3, max_tokens=max_tokens), 50)
            return raw, model
        except Exception as e:
            log.warning("debate call failed on %s: %r", model, e)
    return "", ""


async def debate_stream(engine, motion: str, focus: str = "all", lang: str | None = None):
    """Yields events: status, evidence, opening (x2), rebuttal (x2), verdict, done | error."""
    t0 = time.perf_counter()
    motion = motion.strip()
    lang = lang or L.detect_language(motion)
    rule = L.language_instruction(lang).replace("whole answer", "points and rebuttals")
    yield {"type": "status", "message": "Researching the motion…"}
    res = await engine.retrieve(motion, focus, [], lang)
    items = pick_evidence(res, limit=N_EVIDENCE)
    for it in items:
        it.pop("stance", None)
        it.pop("reason", None)
    yield {"type": "evidence", "items": items, "queries": res.queries, "warnings": res.warnings}
    if not items:
        yield {"type": "error", "message": "No relevant passages were found. Try wording the motion differently."}
        return
    if not engine.nv.enabled:
        yield {"type": "error", "message": "Debate mode needs the NVIDIA models, which are unavailable right now. "
                                           "The evidence both sides would use is shown below."}
        return
    ev = _evidence_block(items)
    user = f"MOTION: {motion}\n\nEVIDENCE:\n{ev}"
    sides: dict = {}
    yield {"type": "status", "message": "Opening statements…"}
    outs = await asyncio.gather(*(
        _ask(engine, OPENING.format(SIDE=side.upper(), STANCE=stance, LANG=rule), user)
        for side, stance in (("for", "FOR"), ("against", "AGAINST"))))
    for side, (raw, model) in zip(("for", "against"), outs):
        parsed = parse_points(raw, items) if raw else None
        sides[side] = (parsed or {"points": [], "concede": ""}) | {"model": model or None, "rebuttals": []}
        yield {"type": "opening", "side": side, "points": sides[side]["points"], "concede": sides[side]["concede"],
               "model": sides[side]["model"]}
    if not sides["for"]["points"] and not sides["against"]["points"]:
        yield {"type": "error", "message": "The NVIDIA models didn't return usable arguments. Try again in a moment."}
        return

    yield {"type": "status", "message": "Rebuttals…"}

    async def rebut(side: str, other: str):
        theirs = sides[other]["points"]
        if not theirs:
            return []
        listing = "\n".join(f"P{i + 1}: {p['text']}" for i, p in enumerate(theirs))
        stance = "FOR" if side == "for" else "AGAINST"
        raw, _ = await _ask(engine, REBUTTAL.format(SIDE=side.upper(), STANCE=stance, LANG=rule),
                            f"{user}\n\nOTHER SIDE'S POINTS:\n{listing}", max_tokens=500)
        return parse_rebuttals(raw, items, len(theirs)) or []

    rb = await asyncio.gather(rebut("for", "against"), rebut("against", "for"))
    for side, r in zip(("for", "against"), rb):
        sides[side]["rebuttals"] = r
        yield {"type": "rebuttal", "side": side, "rebuttals": r}

    for side in sides.values():
        side["tally"] = tally(side)
    v = verdict(sides)
    note, judge_model = "", None
    s = engine.s
    raw, judge_model = await _ask(engine, JUDGE.format(LANG=L.language_instruction(lang).replace("whole answer", "note")),
                                  user, max_tokens=220, models=[s.llm_fast_model, s.llm_model])
    if raw:
        from .nvidia import strip_reasoning
        note = CITE.sub("", strip_reasoning(raw)).strip()[:700]
    yield {"type": "verdict", **v, "tally": {k: sides[k]["tally"] for k in sides}, "note": note,
           "models": {"for": sides["for"]["model"], "against": sides["against"]["model"], "moderator": judge_model or None,
                      "rerank": s.rerank_model if res.timings.get("rerank") else None},
           "total": round(time.perf_counter() - t0, 1)}
    yield {"type": "done"}
