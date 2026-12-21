"""Citation check: does every [n] in an answer really back the sentence it is attached to?

   stored answer ──► split into sentences, each with the [n] markers it carries
                 ──► NVIDIA Nemotron Rerank 8B reads every sentence against every stored passage (the passages
                     Prajna actually retrieved, two per source): one small rerank call per sentence
                 ──► code adds what a reranker can't see: how many of the sentence's words are in the passage,
                     and whether every number in the sentence (years, amounts, counts) really appears there
                 ──► each citation gets a verdict (backed / partly backed / not found in the source), each sentence
                     the verdict of its best citation, and when another retrieved source backs it much better than
                     the cited one, that source is suggested ("better source: [4]")

Without NVIDIA the same check runs on word overlap and numbers only, and the result says so. No model writes
anything here: the quotes are the sources' own words, so this is cheap enough for the 512 MB plan.
"""
from __future__ import annotations

import asyncio
import logging
import math
import re

from .agreement import source_texts
from .pipeline import retrieval_reason
from .codeblocks import prose
from .infographic import CITE, NUMBER, uncite
from .retrieval.text import tokenize

log = logging.getLogger("prajna.citecheck")

MAX_SENTENCES = 30
MAX_PASSAGES = 2           # per source, as stored with the answer
PASSAGE_CHARS = 900
BACKED, PARTIAL = 0.55, 0.33
BETTER_MARGIN = 0.2
# Rerank 8B logits for "sentence vs the passage it came from" sit around -3..-1 on the live site (2026-12-12), and a
# wrongly cited passage only ~1 logit lower, so the logit is used twice: shifted to a 0-1 strength, and relative to the
# best passage Prajna has for that sentence (is the cited source the best match, or is another one far better?).
W_ABS, W_REL = 0.35, 0.25  # combined = 0.35 * strength + 0.25 * relative rank + 0.4 * word overlap
ABS_SHIFT = 2.5            # logit -2.5 -> strength 0.5
REL_SLOPE, REL_BIAS = 2.0, 2.0   # best passage -> 0.88, 1 logit below the best -> 0.5, 2 below -> 0.12

_SENT = re.compile(r"(?<=[.!?।。！？])\s+(?!\[\d)|\n+")
_PSG_SENT = re.compile(r"(?<=[.!?।。！？])\s+")
_MD = re.compile(r"^\s*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+|>\s*)|\*\*|__|`")


def sigmoid(x: float) -> float:
    if x is None or x != x or x == float("-inf"):
        return 0.0
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, x))))


def answer_sentences(answer: str) -> list[dict]:
    """The answer's sentences: clean text (no [n], no Markdown) plus the citations it carries, in order."""
    out = []
    for raw in _SENT.split(prose(answer or "")):
        if not raw or not raw.strip():
            continue
        cites = list(dict.fromkeys(int(m.group(1)) for m in CITE.finditer(raw)))
        text = uncite(_MD.sub("", raw.strip())).strip()
        if not text or text.startswith("|") or set(text) <= set("-|: "):
            continue                                   # table rows / rules are not sentences
        words = len(text.split())
        if not cites and (words < 6 or text.endswith(":")):
            continue                                   # headings, list intros, "In short:" ...
        out.append({"text": text[:400], "cites": cites})
        if len(out) >= MAX_SENTENCES:
            break
    return out


def source_passages(turn: dict) -> dict[int, list[str]]:
    """Source number -> the passages stored with the answer (falls back to evidence passages or the snippet)."""
    meta = turn.get("meta") or {}
    stored = {int(k): v for k, v in (meta.get("passages") or {}).items()}
    out: dict[int, list[str]] = {}
    for s in source_texts(turn, limit=12):
        parts = [p.strip()[:PASSAGE_CHARS] for p in (stored.get(s["n"]) or [s["text"]]) if p and p.strip()]
        if parts:
            out[s["n"]] = parts[:MAX_PASSAGES]
    return out


def best_quote(passage: str, terms: set[str]) -> tuple[str, float]:
    """The passage sentence sharing most words with the claim, and the share of claim words it holds."""
    best, hit = "", 0.0
    for sent in _PSG_SENT.split(passage):
        toks = set(tokenize(sent))
        if not toks or not terms:
            continue
        h = len(toks & terms) / len(terms)
        if h > hit:
            best, hit = sent.strip(), h
    return best[:320], hit


def overlap(claim: str, passage: str) -> tuple[float, str]:
    """Word overlap of a claim with a passage: max(best single sentence, 0.85 x whole passage), and the best quote."""
    terms = set(tokenize(claim))
    if not terms:
        return 0.0, ""
    quote, hit = best_quote(passage, terms)
    whole = len(terms & set(tokenize(passage))) / len(terms)
    return round(max(hit, 0.85 * whole), 3), quote or passage[:240]


def missing_numbers(claim: str, passages: list[str]) -> list[str]:
    """Numbers in the claim (years, amounts, counts), as written, that appear in none of the passages."""
    hay = " ".join(passages).replace(",", "").replace("\u00a0", " ")
    out = []
    for raw in NUMBER.findall(claim or ""):
        raw = raw.rstrip(".,")
        d = raw.replace(",", "")
        if len(d.replace(".", "")) < 2 or raw in out:      # "3" is often written "three" in sources
            continue
        if d not in hay and d.replace(".", "") not in hay.replace(".", ""):
            out.append(raw)
    return out


def verdict(score: float, missing: list[str]) -> str:
    if score >= BACKED and not missing:
        return "backed"
    if score >= PARTIAL or (score >= BACKED and missing):
        return "partial"
    return "weak"


def score_source(claim: str, passages: list[str], logits: list[float] | None, best_all: float | None = None) -> dict:
    """How well one source's passages back one claim. logits: rerank logits for those passages (or None);
    best_all: the highest logit any stored passage got for this claim (defaults to the best of these)."""
    lex, quote, best_i = 0.0, "", 0
    for i, p in enumerate(passages):
        o, q = overlap(claim, p)
        if o > lex or not quote:
            lex, quote, best_i = o, q, i
    p_rr = None
    good = [x for x in (logits or []) if x is not None and x == x and x != float("-inf")]
    if good:
        top = max(good)
        j = logits.index(top)
        p_rr = sigmoid(top + ABS_SHIFT)
        ref = top if best_all is None else max(best_all, top)
        rel = sigmoid(REL_SLOPE * (top - ref) + REL_BIAS)
        if j != best_i:                     # the reranker preferred another passage: quote from that one
            o, q = overlap(claim, passages[j])
            if o >= 0.5 * lex:
                quote = q
        score = W_ABS * p_rr + W_REL * rel + (1 - W_ABS - W_REL) * lex
    else:
        score = lex
    miss = missing_numbers(claim, passages)
    return {"score": round(score, 3), "rerank": None if p_rr is None else round(p_rr, 3), "overlap": lex,
            "quote": quote, "missing": miss, "verdict": verdict(score, miss)}


ORDER = {"backed": 0, "partial": 1, "weak": 2}


def assess(sentences: list[dict], passages: dict[int, list[str]], logits: list[dict[int, list[float]] | None]) -> list[dict]:
    """Verdict per sentence and per citation. logits[i]: source n -> rerank logits for sentence i (None = no rerank)."""
    items = []
    for i, s in enumerate(sentences):
        lg = logits[i] if logits else None
        flat = [x for v in (lg or {}).values() for x in v if x is not None and x == x and x != float("-inf")]
        best_all = max(flat) if flat else None
        scored = {n: score_source(s["text"], ps, (lg or {}).get(n) if lg is not None else None, best_all)
                  for n, ps in passages.items()}
        cites = []
        for n in s["cites"]:
            if n in scored:
                cites.append({"n": n} | scored[n])
            else:
                cites.append({"n": n, "score": 0.0, "rerank": None, "overlap": 0.0, "quote": "", "missing": [],
                              "verdict": "weak", "no_text": True})
        item = {"i": i, "text": s["text"], "cites": cites, "better": None}
        if not cites:
            item |= {"verdict": "uncited", "score": None}
            top = max(scored.items(), key=lambda kv: kv[1]["score"], default=None)
            if top and top[1]["verdict"] == "backed":
                item["better"] = {"n": top[0], "score": top[1]["score"], "quote": top[1]["quote"]}
        else:
            best = min(cites, key=lambda c: (ORDER[c["verdict"]], -c["score"]))
            item |= {"verdict": best["verdict"], "score": best["score"]}
            if best["verdict"] != "backed":
                others = [(n, v) for n, v in scored.items() if n not in s["cites"] and v["verdict"] == "backed"
                          and v["score"] >= best["score"] + BETTER_MARGIN]
                if others:
                    n, v = max(others, key=lambda kv: kv[1]["score"])
                    item["better"] = {"n": n, "score": v["score"], "quote": v["quote"]}
        items.append(item)
    return items


def summarize(items: list[dict]) -> dict:
    count = {k: sum(1 for x in items if x["verdict"] == k) for k in ("backed", "partial", "weak", "uncited")}
    cited = [x for x in items if x["verdict"] != "uncited"]
    n_cites = sum(len(x["cites"]) for x in items)
    good = sum(1 for x in items for c in x["cites"] if c["verdict"] == "backed")
    return count | {
        "sentences": len(items), "cited": len(cited), "citations": n_cites, "citations_backed": good,
        "better": sum(1 for x in items if x["better"]),
        "score": round(100 * sum(x["score"] for x in cited) / len(cited)) if cited else None,
    }


async def _rerank_all(nv, sentences: list[dict], passages: dict[int, list[str]]) -> tuple[list[dict[int, list[float]]] | None, str]:
    """One rerank call per sentence over every stored passage. None (+ reason) when the reranker is unavailable."""
    flat = [(n, p) for n, ps in passages.items() for p in ps]
    docs = [p for _, p in flat]
    sem = asyncio.Semaphore(4)

    async def one(text: str):
        async with sem:
            return await asyncio.wait_for(nv.rerank(text, docs), 15)

    res = await asyncio.gather(*(one(s["text"]) for s in sentences), return_exceptions=True)
    errs = [r for r in res if isinstance(r, Exception)]
    if errs and len(errs) * 2 > len(res):
        e = errs[0]
        return None, retrieval_reason(e)
    out = []
    for r in res:
        if isinstance(r, Exception):
            out.append(None)
            continue
        by: dict[int, list[float]] = {}
        for (n, _), x in zip(flat, r):
            by.setdefault(n, []).append(x)
        out.append(by)
    return out, (f"{len(errs)} sentence(s) scored by word overlap only" if errs else "")


async def citecheck(engine, turn: dict) -> dict:
    sentences = answer_sentences(turn.get("answer") or "")
    passages = source_passages(turn)
    sources = [{"n": s["n"], "title": s.get("title") or "", "url": s.get("url") or "", "domain": s.get("domain") or ""}
               for s in (turn.get("sources") or []) if s.get("n") is not None]
    warnings: list[str] = []
    logits, mode = None, "extractive"
    nv = engine.nv
    if sentences and passages and getattr(nv, "enabled", False):
        try:
            logits, note = await _rerank_all(nv, sentences, passages)
            if logits is None:
                warnings.append(f"NVIDIA reranker not used ({note}): scored by word overlap and numbers only")
            else:
                mode = "nvidia"
                if note:
                    warnings.append(note)
        except Exception as e:                       # never fail the panel over the reranker
            log.warning("citecheck rerank failed: %s", e)
            warnings.append(f"NVIDIA reranker not used ({retrieval_reason(e)}): scored by word overlap and numbers only")
    elif sentences and passages:
        warnings.append("NVIDIA reranker not configured: scored by word overlap and numbers only")
    items = assess(sentences, passages, logits)
    return {"mode": mode, "model": engine.s.rerank_model if mode == "nvidia" else None,
            "question": turn.get("question", ""), "items": items, "summary": summarize(items),
            "sources": sources, "warnings": warnings,
            "thresholds": {"backed": BACKED, "partial": PARTIAL}}
