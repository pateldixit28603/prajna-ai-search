"""Source agreement: for the key claims of an answer, where do the sources agree, and where do they disagree?

   stored answer ──► key claims (the answer's own sentences, split in code)
   stored passages ─► one passage text per source (the passages the NVIDIA reranker picked)
                  ──► Nemotron Lightning reads every claim against every source in ONE call and lists,
                      per claim, which sources back it and which say something different (with a quote)
                  ──► code builds the claim x source matrix and the verdict per claim:
                      consensus (2+ sources, none against) / single source / disputed / contradicted /
                      not in sources, plus an overall agreement meter and a "sources disagree" panel
                      that quotes both sides.

It runs only when someone opens the Agreement tab, and the result is cached on the stored turn.
Without NVIDIA it falls back to word overlap: it can still show which sources repeat a claim, but it
cannot detect disagreement, and it says so.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

from . import lang as L
from .evidence import _best_span, _claim_sentences, _window
from .retrieval.text import tokenize

log = logging.getLogger("prajna.agreement")

MAX_CLAIMS = 6
MAX_SOURCES = 8
SOURCE_CHARS = 900
LEXICAL_MIN = 0.5
STATUSES = {
    "consensus": "Sources agree",
    "single": "One source",
    "disputed": "Sources disagree",
    "contradicted": "Contradicted",
    "unsupported": "Not in sources",
}

AGREEMENT_SYSTEM = """You compare CLAIMS from an answer against numbered SOURCE passages.
For EACH claim, list:
- "supports": the source numbers whose passage clearly states the same fact as the claim.
- "contradicts": sources whose passage states something incompatible with the claim (a different number,
  date, name, place, or the opposite). For each, quote or closely paraphrase what that source says instead (max 30 words).
A source that does not mention the claim's fact goes in neither list. Judge ONLY from the passages, never from
your own knowledge. A source can only contradict if it talks about the same thing and gives a different answer.
Return ONLY compact JSON, no commentary:
{"claims": [{"c": 1, "supports": [1, 3], "contradicts": [{"n": 4, "says": "..."}]}]}
LANG_RULE"""


# ------------------------------------------------------------------ inputs
def _clean(sent: str) -> str:
    s = re.sub(r"\s*\[\d{1,2}\]", "", sent).strip()
    s = re.sub(r"\s+([.,;:!?।。])", r"\1", s)
    s = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", "", s)
    return re.sub(r"\*\*|__|`", "", s).strip()


def extract_claims(answer: str, limit: int = MAX_CLAIMS) -> list[dict]:
    """Key factual sentences of the answer: cited ones first, in answer order. No model call."""
    cands = []
    seen: set[str] = set()
    for i, sent in enumerate(_claim_sentences(answer)):
        raw = sent.strip()
        if raw.startswith(("#", "|", ">", "```")):
            continue
        text = _clean(raw)
        words = text.split()
        if len(words) < 5 and not re.search(r"[ऀ-ॿ一-鿿؀-ۿ]", text):
            continue
        if text.endswith(":") or len(text) < 20:
            continue
        key = " ".join(sorted(set(tokenize(text))))
        if not key or key in seen:
            continue
        seen.add(key)
        cited = sorted({int(n) for n in re.findall(r"\[(\d{1,2})\]", raw)})
        cands.append({"order": i, "text": text[:400], "cited": cited})
    picked = sorted(cands, key=lambda c: (not c["cited"], c["order"]))[:limit]
    picked.sort(key=lambda c: c["order"])
    return [{"c": k + 1, "text": c["text"], "cited": c["cited"]} for k, c in enumerate(picked)]


def source_texts(turn: dict, limit: int = MAX_SOURCES) -> list[dict]:
    """One passage text per source: stored reranked passages (new turns), else evidence passages, else snippet."""
    meta = turn.get("meta") or {}
    stored = {int(k): v for k, v in (meta.get("passages") or {}).items()}
    ev: dict[int, list[str]] = {}
    for e in meta.get("evidence") or []:
        if e.get("passage") and e["passage"] not in ev.get(e["n"], []):
            ev.setdefault(e["n"], []).append(e["passage"])
    out = []
    for s in turn.get("sources") or []:
        n = s.get("n")
        if n is None:
            continue
        parts = stored.get(n) or ev.get(n) or [s.get("snippet") or ""]
        text = " … ".join(p.strip() for p in parts if p and p.strip())[:SOURCE_CHARS]
        if len(text) < 40:
            continue
        out.append({"n": n, "title": s.get("title") or "", "url": s.get("url") or "", "domain": s.get("domain") or "",
                    "source": s.get("source") or "", "published": s.get("published"), "text": text})
        if len(out) >= limit:
            break
    return out


# ------------------------------------------------------------- judgement
def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def parse_matrix(raw: str, n_claims: int, valid_n: set[int]) -> dict[int, dict] | None:
    """Model reply -> {claim c: {"supports": set, "contradicts": {n: says}}}. None when unusable."""
    rows = _json_from(raw).get("claims")
    if not isinstance(rows, list):
        return None
    out: dict[int, dict] = {}
    for r in rows:
        if not isinstance(r, dict):
            continue
        try:
            c = int(r.get("c"))
        except (TypeError, ValueError):
            continue
        if not 1 <= c <= n_claims or c in out:
            continue
        sup: set[int] = set()
        for n in r.get("supports") or []:
            try:
                if int(n) in valid_n:
                    sup.add(int(n))
            except (TypeError, ValueError):
                pass
        con: dict[int, str] = {}
        for x in r.get("contradicts") or []:
            n, says = (x.get("n"), x.get("says", "")) if isinstance(x, dict) else (x, "")
            try:
                n = int(n)
            except (TypeError, ValueError):
                continue
            if n in valid_n and n not in sup:      # a source can't be on both sides
                con[n] = str(says or "").strip()[:300]
        out[c] = {"supports": sup, "contradicts": con}
    return out or None


def lexical_matrix(claims: list[dict], sources: list[dict], min_overlap: float = LEXICAL_MIN) -> dict[int, dict]:
    """No-model fallback: a source backs a claim when it contains most of the claim's content words."""
    vocab = {s["n"]: set(tokenize(f"{s['title']} {s['text']}")) for s in sources}
    out = {}
    for c in claims:
        terms = set(tokenize(c["text"]))
        sup = {n for n, v in vocab.items() if terms and len(terms & v) / len(terms) >= min_overlap}
        out[c["c"]] = {"supports": sup, "contradicts": {}}
    return out


def classify(n_support: int, n_contra: int) -> str:
    if n_support and n_contra:
        return "disputed"
    if n_contra:
        return "contradicted"
    if n_support >= 2:
        return "consensus"
    if n_support == 1:
        return "single"
    return "unsupported"


def _quote(text: str, terms: set[str]) -> dict:
    a, b, hit = _best_span(text, terms)
    t, s, e, cut_l, cut_r = _window(text, a, b)
    return {"passage": t, "highlight": [s, e] if hit > 0 else None, "cut_before": cut_l, "cut_after": cut_r}


def build_report(claims: list[dict], sources: list[dict], matrix: dict[int, dict]) -> dict:
    by_n = {s["n"]: s for s in sources}
    rows, disagreements = [], []
    for c in claims:
        m = matrix.get(c["c"]) or {"supports": set(), "contradicts": {}}
        sup, con = sorted(m["supports"]), m["contradicts"]
        status = classify(len(sup), len(con))
        cells = {str(s["n"]): ("agree" if s["n"] in m["supports"] else "differ" if s["n"] in con else "silent")
                 for s in sources}
        rows.append({"c": c["c"], "text": c["text"], "cited": c["cited"], "status": status, "label": STATUSES[status],
                     "supports": sup, "contradicts": sorted(con),
                     "sites": len({by_n[n]["domain"] for n in sup if n in by_n} - {""}), "cells": cells})
        if con:
            terms = set(tokenize(c["text"]))
            side = lambda n, says="": {"n": n, "title": by_n[n]["title"], "url": by_n[n]["url"],      # noqa: E731
                                       "domain": by_n[n]["domain"], "says": says,
                                       **_quote(by_n[n]["text"], set(tokenize(says)) or terms)}
            disagreements.append({"c": c["c"], "claim": c["text"],
                                  "for": [side(n) for n in sup], "against": [side(n, s) for n, s in sorted(con.items())]})
    counts = {k: sum(r["status"] == k for r in rows) for k in STATUSES}
    backed = counts["consensus"] + counts["single"]
    judged = len(rows) - counts["unsupported"]
    per_source = []
    for s in sources:
        a = sum(r["cells"][str(s["n"])] == "agree" for r in rows)
        d = sum(r["cells"][str(s["n"])] == "differ" for r in rows)
        per_source.append({k: s[k] for k in ("n", "title", "url", "domain", "source", "published")} | {"agree": a, "differ": d})
    return {
        "claims": rows, "sources": per_source, "disagreements": disagreements, "counts": counts,
        # share of the claims with any source behind them where no source disagrees
        "agreement": round(backed / judged, 2) if judged else None,
        "consensus_share": round(counts["consensus"] / len(rows), 2) if rows else None,
    }


async def judge_matrix(engine, claims: list[dict], sources: list[dict], lang: str | None) -> tuple[dict | None, str]:
    """One NIM LLM call for the whole claim x source matrix. Returns (matrix, model) or (None, "")."""
    if not claims or not sources or not engine.nv.enabled:
        return None, ""
    claim_block = "\n".join(f"C{c['c']}: {c['text']}" for c in claims)
    src_block = "\n\n".join(f"[{s['n']}] {s['title']} ({s['domain'] or s['source']}"
                            f"{', ' + s['published'] if s['published'] else ''})\n{s['text']}" for s in sources)
    rule = L.language_instruction(lang).replace("whole answer", "\"says\" quotes")
    messages = [{"role": "system", "content": AGREEMENT_SYSTEM.replace("LANG_RULE", rule)},
                {"role": "user", "content": f"CLAIMS:\n{claim_block}\n\nSOURCES:\n{src_block}"}]
    s = engine.s
    valid = {x["n"] for x in sources}
    for model in [s.llm_model] + [m for m in [s.llm_backup_model] if m and m != s.llm_model]:
        try:
            raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.0, max_tokens=1000),
                                         timeout=40)
        except Exception as e:
            log.warning("agreement failed on %s: %r", model, e)
            continue
        parsed = parse_matrix(raw, len(claims), valid)
        if parsed:
            return parsed, model
        log.warning("agreement reply unusable on %s: %.200s", model, raw)
    return None, ""


async def agreement(engine, turn: dict, lang: str | None = None) -> dict:
    t0 = time.perf_counter()
    lang = lang or (turn.get("meta") or {}).get("lang") or "en"
    claims = extract_claims(turn.get("answer") or "")
    sources = source_texts(turn)
    matrix, model = await judge_matrix(engine, claims, sources, lang)
    mode = "nvidia" if model else "lexical"
    if not matrix:
        matrix = lexical_matrix(claims, sources)
    report = build_report(claims, sources, matrix)
    if not claims or not sources:
        note = "This answer has no checkable claims or no source passages to compare."
    elif mode == "lexical":
        note = ("The NVIDIA model is unavailable right now, so this shows which sources repeat each claim's "
                "key words. Disagreements can't be detected without the model.")
    else:
        note = ""
    return report | {"mode": mode, "model": model or None, "note": note, "lang": lang,
                     "ms": round((time.perf_counter() - t0) * 1000)}
