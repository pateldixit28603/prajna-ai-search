"""Second opinion: a second NVIDIA model answers the same question from the same sources, on its own, and Prajna
shows point by point where the two answers agree, where they differ and what only one of them says.

   stored answer + the passages it was written from
      ──► a different, independent NVIDIA model (Nemotron 3 Ultra first, then the Nemotron model that did NOT write
          the answer) writes its own cited answer from the same numbered passages, without seeing the first answer
      ──► both answers are split into sentences (each with the [n] it carries); citations to sources that don't
          exist are removed from the second answer
      ──► NVIDIA Nemotron Rerank 8B reads every sentence of the first answer against every sentence of the second
          (one small rerank call per sentence); code adds the share of words in common:
              match = 60 % rerank strength + 40 % shared words
      ──► every point gets a status, computed in code:
              agree        the other answer says the same thing (and no number in it contradicts)
              differs      the other answer talks about the same thing (shared words or the same cited source) but
                           every number/date in it is different
              only one     the other answer doesn't say it
      ──► a consensus score (share of the first answer's points the second confirms) sums it up

Two models agreeing is not proof, but two independent models reading the same passages and still disagreeing is a
strong signal to check that point, and that is the point of this panel. Without NVIDIA there is no second model:
the "second opinion" is then the sentences of the sources themselves, matched on shared words, and the result says so.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import logging
import re
import time

from .citecheck import answer_sentences, sigmoid, source_passages
from .pipeline import retrieval_reason
from .easyread import lex_share, numbers
from .fallback import extractive_answer
from .glassbox import model_name
from .infographic import CITE
from .lang import LANGUAGES, detect_language, language_instruction
from .prompts import ANSWER_SYSTEM, ANSWER_USER

log = logging.getLogger("prajna.secondopinion")

AGREE = 0.5          # match score from which two sentences say the same thing
RELATED = 0.33       # ... from which they talk about the same thing (a number conflict then counts as "differs")
MIN_SHARED = 0.15    # a reranker match alone is not enough to agree: the two sentences must share some words
ABS_SHIFT = 2.5      # Rerank 8B logit -2.5 -> strength 0.5 (as in the citation check)
TIMEOUTS = {"nvidia/nemotron-3-ultra-550b-a55b": 60, "nvidia/nemotron-3.5-super-vl-120b-a12b": 45}
DEFAULT_TIMEOUT = 35
MAX_TOKENS = 1100


def candidates(s, first: str | None) -> list[str]:
    """Models to ask for the second answer, in order, never the one that wrote the first answer."""
    wanted = list(getattr(s, "second_opinion_models", None) or [])
    wanted += [s.llm_fast_model, s.llm_model, s.llm_backup_model]
    out = []
    for m in dict.fromkeys(m for m in wanted if m):
        if first and model_name(m) == first:
            continue
        out.append(m)
    return out


def first_writer(turn: dict) -> str | None:
    """Readable name of the model that wrote the stored answer (from its Glass-box trace)."""
    trace = (turn.get("meta") or {}).get("trace") or {}
    for st in trace.get("stages") or []:
        if st.get("id") == "answer":
            return st.get("model")
    return None


def context_of(turn: dict) -> tuple[str, list[tuple[int, str]]]:
    """The numbered search results as the first model saw them (same [n] numbering)."""
    titles = {s.get("n"): s.get("title") or "" for s in turn.get("sources") or []}
    parts, flat = [], []
    for n, ps in source_passages(turn).items():
        parts.append(f"[{n}] {titles.get(n, '')}\n" + "\n".join(ps))
        flat += [(n, p) for p in ps]
    return "\n\n".join(parts), flat


def clean_citations(text: str, valid: set[int]) -> tuple[str, int]:
    """Drop [n] markers that point at no source. Returns (text, how many were removed)."""
    bad = 0

    def sub(m: re.Match) -> str:
        nonlocal bad
        if int(m.group(1)) in valid:
            return m.group(0)
        bad += 1
        return ""
    return CITE.sub(sub, text or ""), bad


def pair_score(a: str, b: str, logit: float | None) -> float:
    lx = (lex_share(a, b) + lex_share(b, a)) / 2
    if logit is None:
        return round(lx, 3)
    return round(0.6 * sigmoid(logit + ABS_SHIFT) + 0.4 * lx, 3)


def _year(x: str) -> bool:
    return x.isdigit() and 1800 <= int(x) <= 2100


def conflict(a: str, b: str) -> tuple[list[str], list[str]] | None:
    """Both sentences give numbers (years, amounts, counts) and none of them is the same: the numbers to show as
    differing (a's, b's), else None. A year on one side only ("36,000 employees in 2025") is context, not shown."""
    na, nb = numbers(a), numbers(b)
    if not (na and nb) or (na & nb):
        return None
    show_a = {x for x in na if not _year(x)} if not any(_year(x) for x in nb) else na
    show_b = {x for x in nb if not _year(x)} if not any(_year(x) for x in na) else nb
    return sorted(show_a or na), sorted(show_b or nb)


def compare(first: list[dict], second: list[dict], logits: list[list[float] | None] | None = None) -> tuple[list[dict], list[dict]]:
    """Point-by-point statuses. logits[i][j] = Rerank 8B logit of first sentence i against second sentence j."""
    pts, sec = [], []
    best_for: dict[int, list[int]] = {}
    for i, a in enumerate(first):
        row = logits[i] if logits and i < len(logits) and logits[i] else None
        scores = [pair_score(a["text"], b["text"], row[j] if row and j < len(row) else None) for j, b in enumerate(second)]
        j = max(range(len(second)), key=lambda k: scores[k]) if second else None
        sc = scores[j] if j is not None else 0.0
        status, nums = "only_first", None
        if j is not None:
            c = conflict(a["text"], second[j]["text"])
            if sc >= AGREE and (c or lex_share(a["text"], second[j]["text"]) >= MIN_SHARED):
                status = "differs" if c else "agree"
            elif sc >= RELATED and c and (lex_share(a["text"], second[j]["text"]) >= 0.3
                                          or set(a["cites"]) & set(second[j]["cites"])):
                status = "differs"          # same topic, same cited source, different figures (2026-12-18 probe)
            nums = {"first": c[0], "second": c[1]} if c and status == "differs" else None
        if status != "only_first":
            best_for.setdefault(j, []).append(i)
        pts.append({"i": i, "text": a["text"], "cites": a["cites"], "status": status,
                    "match": j if status != "only_first" else None, "score": sc,
                    "rerank": round(row[j], 2) if row and j is not None and j < len(row) else None, "numbers": nums})
    for j, b in enumerate(second):
        mine = best_for.get(j, [])
        if mine:
            st = "differs" if any(pts[i]["status"] == "differs" for i in mine) else "agree"
            sec.append({"j": j, "text": b["text"], "cites": b["cites"], "status": st, "match": mine[0],
                        "score": max(pts[i]["score"] for i in mine)})
            continue
        col = [pair_score(a["text"], b["text"], logits[i][j] if logits and i < len(logits) and logits[i] and j < len(logits[i]) else None)
               for i, a in enumerate(first)]
        i = max(range(len(first)), key=lambda k: col[k]) if first else None
        if (i is not None and col[i] >= AGREE and not conflict(first[i]["text"], b["text"])
                and lex_share(first[i]["text"], b["text"]) >= MIN_SHARED):
            sec.append({"j": j, "text": b["text"], "cites": b["cites"], "status": "agree", "match": i, "score": col[i]})
        else:
            sec.append({"j": j, "text": b["text"], "cites": b["cites"], "status": "only_second", "match": None,
                        "score": col[i] if i is not None else 0.0})
    return pts, sec


def summarize(pts: list[dict], sec: list[dict]) -> dict:
    agree = sum(1 for p in pts if p["status"] == "agree")
    differs = sum(1 for p in pts if p["status"] == "differs")
    only_first = sum(1 for p in pts if p["status"] == "only_first")
    only_second = sum(1 for s in sec if s["status"] == "only_second")
    consensus = round(100 * agree / len(pts)) if pts else 0
    verdict = ("No second answer" if not sec else
               f"They differ on {differs} point{'s' if differs != 1 else ''}" if differs else
               "Strong agreement" if consensus >= 75 else "Mostly agree" if consensus >= 50 else "Low agreement")
    return {"points": len(pts), "second_points": len(sec), "agree": agree, "differs": differs,
            "only_first": only_first, "only_second": only_second, "consensus": consensus, "verdict": verdict}


async def _write(engine, turn: dict, context: str, lang: str, first: str | None, warnings: list[str]) -> tuple[str, str | None, float | None]:
    nv, s = engine.nv, engine.s
    system = ANSWER_SYSTEM.format(today=dt.date.today().isoformat(), lang_rule=language_instruction(lang))
    msgs = [{"role": "system", "content": system},
            {"role": "user", "content": ANSWER_USER.format(context=context, question=turn.get("question") or "")}]
    failed = []
    for m in candidates(s, first):
        t0 = time.perf_counter()
        try:
            raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.3, max_tokens=MAX_TOKENS, fallback=False),
                                         TIMEOUTS.get(m, DEFAULT_TIMEOUT))
        except asyncio.TimeoutError:
            log.warning("second opinion: %s timed out", m)
            failed.append(f"{model_name(m)} did not answer in time")
            continue
        except Exception as e:
            log.warning("second opinion failed on %s: %r", m, e)
            failed.append(f"{model_name(m)} unavailable ({type(e).__name__})")
            continue
        if raw and len(answer_sentences(raw)) >= 1:
            if failed:
                warnings.append("; ".join(failed) + f", so {model_name(m)} gave the second opinion")
            return raw.strip(), m, round(time.perf_counter() - t0, 1)
        failed.append(f"{model_name(m)} gave an empty answer")
    warnings.append("No second NVIDIA model could answer right now (" + "; ".join(failed) + "), so the second opinion "
                    "is the sources' own sentences" if failed else "")
    return "", None, None


async def _rerank(nv, first: list[dict], second: list[dict]) -> tuple[list | None, str]:
    docs = [b["text"] for b in second]
    sem = asyncio.Semaphore(6)

    async def one(t: str):
        async with sem:
            return await asyncio.wait_for(nv.rerank(t, docs), 15)

    res = await asyncio.gather(*(one(a["text"]) for a in first), return_exceptions=True)
    errs = [r for r in res if isinstance(r, Exception)]
    if len(errs) * 2 > len(res):
        e = errs[0]
        return None, retrieval_reason(e)
    return [None if isinstance(r, Exception) else list(r) for r in res], (f"{len(errs)} point(s) matched by shared words only" if errs else "")


async def second_opinion(engine, turn: dict) -> dict:
    nv, s = engine.nv, engine.s
    t0 = time.perf_counter()
    answer = turn.get("answer") or ""
    first = answer_sentences(answer)
    meta = turn.get("meta") or {}
    lang = meta.get("lang") if meta.get("lang") in LANGUAGES else (detect_language(answer[:2000]) if answer else "en")
    writer = first_writer(turn)
    context, flat = context_of(turn)
    valid = {x.get("n") for x in turn.get("sources") or [] if x.get("n") is not None}
    warnings: list[str] = []
    model, seconds, text = None, None, ""
    if not flat:
        warnings.append("This answer has no stored source passages, so no second opinion can be written")
    elif getattr(nv, "enabled", False):
        text, model, seconds = await _write(engine, turn, context, lang, writer, warnings)
        warnings = [w for w in warnings if w]
    else:
        warnings.append("NVIDIA not configured: the second opinion is the sources' own sentences")
    if flat and not text:
        text = extractive_answer(turn.get("question") or "", flat)
    text, bad = clean_citations(text, valid)
    if bad:
        warnings.append(f"Removed {bad} citation{'s' if bad != 1 else ''} to sources that don't exist from the second answer")
    second = answer_sentences(text)
    logits, rerank_used = None, False
    if first and second and getattr(nv, "enabled", False):
        try:
            logits, note = await _rerank(nv, first, second)
            rerank_used = logits is not None
            if not rerank_used:
                warnings.append(f"NVIDIA reranker not used ({note}): matched by shared words only")
            elif note:
                warnings.append(note)
        except Exception as e:                         # never fail the panel over the reranker
            log.warning("second opinion rerank failed: %s", e)
            warnings.append(f"NVIDIA reranker not used ({retrieval_reason(e)}): matched by shared words only")
    pts, sec = compare(first, second, logits)
    sources = [{"n": x["n"], "title": x.get("title") or "", "url": x.get("url") or "", "domain": x.get("domain") or ""}
               for x in (turn.get("sources") or []) if x.get("n") is not None]
    mode = "nvidia" if model and rerank_used else "partial" if model else "code"
    return {
        "mode": mode, "first_model": writer, "model": model, "model_name": model_name(model) if model else None,
        "rerank": s.rerank_model if rerank_used else None, "lang": lang,
        "answer": text, "points": pts, "second": sec, "summary": summarize(pts, sec),
        "agree_at": AGREE, "seconds": seconds, "total_seconds": round(time.perf_counter() - t0, 1),
        "sources": sources, "warnings": warnings,
    }
