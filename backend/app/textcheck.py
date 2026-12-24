"""Check a text: paste a paragraph (a chatbot answer, a news snippet, an essay) and every checkable
claim in it is fact-checked against open sources.

   text ──► NVIDIA Nemotron Lightning (Bolt as backup) lists the checkable factual claims, each with
            the exact words it comes from in the text and a self-contained restatement
        ──► code keeps a claim only if its quote is really in the text (exact, or a sentence that
            shares most of its words), so nothing is checked that the text doesn't say
        ──► each claim goes through Fact-check (Rerank 8B picks passages, Nemotron labels each one
            for / against, the verdict is counted in code), a few at a time
        ──► the report (how many claims hold up, which ones don't) is computed here, in code

Without NVIDIA, the claims are the text's sentences with numbers, dates or names, and each verdict
says it could not be judged (the evidence is still shown).
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

from .factcheck import fact_check
from .retrieval.text import tokenize

log = logging.getLogger("prajna.textcheck")

MAX_TEXT = 4000
MAX_CLAIMS = 6
PARALLEL = 3

EXTRACT_SYSTEM = """You pull CHECKABLE FACTUAL CLAIMS out of a TEXT so each can be fact-checked.
A checkable claim states a fact that sources can confirm or refute: a date, number, name, place,
record, cause, "first" or "largest", who did what. Skip opinions, advice, predictions, questions,
jokes and vague statements.
For each claim give:
- "quote": the exact words from the TEXT the claim comes from, copied character for character (one sentence or part of one).
- "claim": the claim as one short self-contained sentence (replace "it", "he", "the company" with the name).
List at most MAX claims, the most important and most checkable first, without duplicates.
Return ONLY compact JSON, no commentary:
{"claims": [{"quote": "...", "claim": "..."}]}"""

_SENT = re.compile(r"(?<=[.!?。！？])\s+|\n+")
_CITE = re.compile(r"\s*\[\d{1,2}\]")


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_text(text: str) -> str:
    """Collapse runs of spaces, keep paragraph breaks, cap the length."""
    text = re.sub(r"[ \t\r\f\v]+", " ", text or "")
    text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
    return text[:MAX_TEXT]


def sentences(text: str) -> list[tuple[int, int, str]]:
    """(start, end, sentence) for every sentence of the text, offsets into the text."""
    out, pos = [], 0
    for part in _SENT.split(text):
        if not part:
            continue
        start = text.find(part, pos)
        if start < 0:
            continue
        pos = start + len(part)
        s = part.strip()
        if len(s) >= 12:
            lead = len(part) - len(part.lstrip())
            out.append((start + lead, start + lead + len(s), s))
    return out


def locate(text: str, quote: str) -> tuple[int, int] | None:
    """Where the quote is in the text: exact (ignoring case and spacing), else the sentence that
    shares most of its words (at least 60%). None when the text doesn't say it."""
    words = re.findall(r"\S+", quote or "")
    if not words:
        return None
    pat = r"\s+".join(re.escape(w) for w in words)
    m = re.search(pat, text, re.I)
    if m:
        return m.start(), m.end()
    q = set(tokenize(quote))
    if not q:
        return None
    best, span = 0.0, None
    for a, b, s in sentences(text):
        t = set(tokenize(s))
        share = len(q & t) / len(q)
        if share > best:
            best, span = share, (a, b)
    return span if best >= 0.6 else None


_CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


def grounded(claim: str, text: str) -> bool:
    """A restated claim may resolve "it" to a name or reword a verb, but must not bring in facts the
    text doesn't have: every number must be in the text, and at most a quarter of its words may be
    missing from it (words compared by their first 5 letters, so "created" matches "creating")."""
    if _CJK.search(text):           # no word boundaries to compare on; the quote check still applies
        return True
    nums = lambda x: {n.replace(",", "") for n in re.findall(r"\d[\d,.]*\d|\d", x)}
    if not nums(claim) <= nums(text):
        return False
    have = {t[:5] for t in tokenize(text)}
    toks = [t for t in tokenize(claim) if not t[0].isdigit()]
    missing = sum(1 for t in toks if t[:5] not in have)
    return missing <= len(toks) // 4


def checkability(sentence: str) -> float:
    """How checkable a sentence looks, in code: numbers and years, names, "first/largest" words."""
    s = _CITE.sub("", sentence)
    score = 2.0 * len(re.findall(r"\b\d[\d,.]*\b", s))
    words = s.split()
    score += sum(1 for w in words[1:] if w[:1].isupper())
    score += 1.5 * len(re.findall(r"\b(first|largest|biggest|smallest|oldest|founded|invented|discovered|born|died|"
                                   r"capital|tallest|highest|million|billion|percent)\b", s, re.I))
    if s.rstrip().endswith("?") or re.match(r"(?i)^(i think|in my opinion|maybe|perhaps)\b", s):
        score = 0.0
    return score


def fallback_claims(text: str, limit: int = MAX_CLAIMS) -> list[dict]:
    """Without the model: the most checkable sentences, in reading order, checked as they are."""
    scored = [(checkability(s), a, b, s) for a, b, s in sentences(text)]
    keep = sorted([x for x in scored if x[0] >= 2], key=lambda x: -x[0])[:limit]
    return [{"quote": text[a:b], "claim": _CITE.sub("", s).strip(), "start": a, "end": b}
            for _, a, b, s in sorted(keep, key=lambda x: x[1])]


def parse_claims(raw: str, text: str, limit: int = MAX_CLAIMS) -> tuple[list[dict], int]:
    """Model reply -> claims found in the text (in reading order), and how many were dropped
    because their quote isn't in the text."""
    rows = _json_from(raw).get("claims")
    if not isinstance(rows, list):
        return [], 0
    out: list[dict] = []
    dropped = 0
    seen: set[str] = set()
    for r in rows:
        if not isinstance(r, dict):
            continue
        quote = str(r.get("quote") or "").strip()
        claim = _CITE.sub("", str(r.get("claim") or quote)).strip()[:300]
        if len(claim) < 8:
            continue
        span = locate(text, quote) or locate(text, claim)
        if not span or not grounded(claim, text):
            dropped += 1
            continue
        key = " ".join(sorted(set(tokenize(claim))))
        if key in seen or any(abs(span[0] - c["start"]) < 3 and abs(span[1] - c["end"]) < 3 and c["claim"] == claim for c in out):
            continue
        seen.add(key)
        out.append({"quote": text[span[0]:span[1]], "claim": claim, "start": span[0], "end": span[1]})
        if len(out) >= limit:
            break
    return sorted(out, key=lambda c: c["start"]), dropped


async def extract_claims(engine, text: str) -> tuple[list[dict], str, int, list[str]]:
    """(claims, model used or "", dropped, warnings)."""
    warnings: list[str] = []
    if engine.nv.enabled:
        s = engine.s
        messages = [{"role": "system", "content": EXTRACT_SYSTEM.replace("MAX", str(MAX_CLAIMS))},
                    {"role": "user", "content": f"TEXT:\n{text}"}]
        models = [s.llm_model] + [m for m in [s.llm_backup_model] if m and m != s.llm_model]
        for model in models:
            try:
                raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.0, max_tokens=900),
                                             timeout=30)
            except Exception as e:
                log.warning("claim extraction failed on %s: %r", model, e)
                continue
            claims, dropped = parse_claims(raw, text)
            if claims:
                return claims, model, dropped, warnings
            log.warning("claim extraction reply unusable on %s: %.200s", model, raw)
        warnings.append("NVIDIA could not list the claims right now, so the most checkable sentences are checked as they are.")
    return fallback_claims(text), "", 0, warnings


def summarize(claims: list[dict]) -> dict:
    """Counts per verdict and a one-line headline, computed from the claim verdicts."""
    counts = {k: 0 for k in ("supported", "contradicted", "disputed", "not_enough_evidence", "unverified", "error")}
    for c in claims:
        v = (c.get("result") or {}).get("verdict", "error")
        counts[v if v in counts else "error"] += 1
    total = len(claims)
    judged = counts["supported"] + counts["contradicted"] + counts["disputed"]
    score = round(100 * counts["supported"] / judged) if judged else None
    if not total:
        headline = "No checkable facts found in this text."
    elif counts["unverified"] + counts["error"] == total:
        headline = f"{total} {'claim' if total == 1 else 'claims'} found, but none could be judged right now."
    else:
        bits = [f"{counts['supported']} of {total} {'claim' if total == 1 else 'claims'} supported"]
        if counts["contradicted"]:
            bits.append(f"{counts['contradicted']} contradicted")
        if counts["disputed"]:
            bits.append(f"{counts['disputed']} disputed")
        open_ = counts["not_enough_evidence"] + counts["unverified"] + counts["error"]
        if open_:
            bits.append(f"{open_} not settled by the sources")
        headline = " · ".join(bits)
    if counts["contradicted"]:
        verdict = "issues"
    elif total and counts["supported"] == total:
        verdict = "holds_up"
    elif judged:
        verdict = "mixed"
    else:
        verdict = "unclear"
    return {"counts": counts, "total": total, "judged": judged, "score": score, "headline": headline, "verdict": verdict}


async def check_text(engine, text: str, focus: str = "all", lang: str | None = None) -> dict:
    t0 = time.perf_counter()
    text = clean_text(text)
    claims, model, dropped, warnings = await extract_claims(engine, text)
    t1 = time.perf_counter()
    sem = asyncio.Semaphore(PARALLEL)

    async def one(c: dict) -> None:
        async with sem:
            try:
                c["result"] = await fact_check(engine, c["claim"], focus, lang)
            except Exception as e:  # one failed claim must not sink the report
                log.warning("text check: claim failed %r: %r", c["claim"][:80], e)
                c["result"] = None
                c["error"] = "This claim could not be checked right now."

    await asyncio.gather(*(one(c) for c in claims))
    for i, c in enumerate(claims):
        c["i"] = i + 1
    t2 = time.perf_counter()
    judges = sorted({(c.get("result") or {}).get("models", {}).get("judge") for c in claims} - {None})
    return {
        "text": text, "claims": claims, "summary": summarize(claims), "dropped": dropped,
        "mode": "nvidia" if model else "code", "warnings": warnings, "focus": focus,
        "models": {"extract": model or None, "judge": judges[0] if judges else None},
        "timings": {"extract": round(t1 - t0, 2), "check": round(t2 - t1, 2), "total": round(t2 - t0, 2)},
    }
