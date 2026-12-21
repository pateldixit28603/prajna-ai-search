"""Coverage: what a complete answer to this question needs, and which parts this answer (and its sources) really cover.

   question ──► NVIDIA Nemotron 3.5 Bolt (Lightning stands in while Bolt is down, Lightning as backup) lists the 3-6
                things a complete answer must address, as short stand-alone questions ("When was Nvidia founded?",
                "Who are Nvidia's main competitors?"). It sees ONLY the question, never the answer, so the list is
                what a reader needs, not what the answer happens to say.
            ──► NVIDIA Nemotron Rerank 8B reads every aspect against every passage Prajna retrieved and every sentence
                of the answer, in one small call per aspect. The question itself is scored the same way and serves
                as the reference: the sources were found for the question, so an aspect that matches about as well
                as the question does is covered, one far below it is not.
            ──► code adds what a reranker can't see: the share of the aspect's own words (minus the question's
                subject words, which are everywhere) that appear in the best sentence
            ──► every aspect gets a status:
                  answered   - the answer addresses it and a retrieved source backs it
                  skipped    - a retrieved source covers it, but the answer leaves it out (the quote is shown)
                  unsourced  - the answer addresses it, but none of the retrieved passages does
                  gap        - neither the answer nor any retrieved source covers it: search it next

Without NVIDIA, the aspects are the search queries Prajna planned for the answer and the matching runs on shared
words only; the result says so. Nothing here writes facts: the quotes are the answer's and the sources' own words.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re

from .citecheck import answer_sentences, sigmoid, source_passages
from .pipeline import retrieval_reason
from .nvidia import served_by
from .retrieval.text import tokenize

log = logging.getLogger("prajna.coverage")

MAX_ASPECTS = 6
MIN_ASPECTS = 2
FOUND = 0.5                 # an aspect is covered by the answer / by the sources at a score of 0.5 or more
W_ABS, W_REL = 0.3, 0.3     # score = 0.3 * rerank strength + 0.3 * rerank vs the question + 0.4 * shared words
ABS_SHIFT = 2.5             # Rerank 8B logits sit around -3..-1 for good matches (live site, 2026-12-12)
REL_SLOPE, REL_BIAS = 2.0, 2.0   # as good as the question -> 0.88, 1 logit below -> 0.5, 2 below -> 0.12

SYSTEM = """A reader asks the QUESTION below. List the distinct things a COMPLETE, honest answer must address:
the core fact first, then what a curious reader would naturally want next (how or why, when, who, numbers, limits,
criticism or risks, current status), only where they fit this question. Each item is a short question that stands
alone: name the subject, never "it" or "they". Write them in the language of the QUESTION. Do not answer them.
Return ONLY compact JSON: {"aspects": ["...", "..."]} with 3 to 6 items, most important first, max 14 words each."""

_PUNCT = re.compile(r"\s+")


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def stem(w: str) -> str:
    """A crude English stem, enough to match 'founded' / 'founding' / 'founders' and 'criticism' / 'criticisms'."""
    for suf in ("ings", "ers", "ing", "ies", "es", "ed", "er", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            w = w[: -len(suf)]
            break
    return w[:7]


# words that shape a question but say nothing about its topic ("How MUCH revenue does Nvidia MAKE?")
ASK_WORDS = frozenset("much many main make makes made major key important known kind kinds type types exactly really "
                      "currently current today now overall typically usually generally mean means".split())
WH = re.compile(r"\b(who|whom|whose|when|where|why|how|which|what)\b", re.I)


def terms(text: str) -> set[str]:
    return {stem(t) for t in tokenize(text or "") if t not in ASK_WORDS}


def dedupe_key(aspect: str) -> set[str]:
    """Topic words plus the question word, so "When was X founded?" and "Who founded X?" stay apart."""
    return terms(aspect) | {"?" + w.lower() for w in WH.findall(aspect)[:1]}


def focus_terms(aspect: str, question: str) -> set[str]:
    """The aspect's own words: its terms minus the question's subject words (which every source repeats)."""
    a = terms(aspect)
    own = a - terms(question)
    return own or a


def lex(focus: set[str], text: str) -> float:
    if not focus:
        return 0.0
    return round(len(focus & terms(text)) / len(focus), 3)


def clean_aspects(raw: list, question: str) -> tuple[list[str], int]:
    """Keep short, distinct, non-empty aspects (max MAX_ASPECTS). Returns (aspects, how many were dropped)."""
    out: list[str] = []
    seen: list[set[str]] = []
    dropped = 0
    for a in raw or []:
        if isinstance(a, dict):
            a = a.get("q") or a.get("question") or ""
        if not isinstance(a, str):
            dropped += 1
            continue
        a = _PUNCT.sub(" ", a).strip().strip("-•*0123456789. ").strip()
        t = dedupe_key(a)
        if len(a) < 6 or len(a) > 160 or not terms(a):
            dropped += 1
            continue
        if any(len(t & s) / max(1, len(t | s)) >= 0.8 for s in seen):
            dropped += 1                                  # a near-duplicate of an earlier aspect
            continue
        if not a.endswith(("?", "؟", "？", "।")):
            a += "?"
        out.append(a)
        seen.append(t)
        if len(out) >= MAX_ASPECTS:
            break
    return out, dropped


def fallback_aspects(turn: dict) -> list[str]:
    """No model: the question plus the distinct search queries Prajna planned for it."""
    q = (turn.get("question") or "").strip()
    raw = [q] + [x for x in ((turn.get("meta") or {}).get("queries") or []) if isinstance(x, str)]
    out, _ = clean_aspects(raw, q)
    return out


def best_quote(passage: str, focus: set[str]) -> str:
    best, hit = "", -1.0
    for sent in re.split(r"(?<=[.!?।。！？])\s+", passage):
        h = lex(focus, sent)
        if h > hit and sent.strip():
            best, hit = sent.strip(), h
    return (best or passage)[:320]


def side_score(top: float | None, ref: float | None, lx: float) -> float:
    """0-1 coverage score from the best rerank logit (None = no reranker), the question's logit and word overlap."""
    if top is None:
        return round(lx, 3)
    strength = sigmoid(top + ABS_SHIFT)
    rel = sigmoid(REL_SLOPE * (top - (ref if ref is not None else top)) + REL_BIAS)
    return round(W_ABS * strength + W_REL * rel + (1 - W_ABS - W_REL) * lx, 3)


def status_of(answer_score: float, source_score: float) -> str:
    a, s = answer_score >= FOUND, source_score >= FOUND
    return "answered" if a and s else "skipped" if s else "unsourced" if a else "gap"


def assess(question: str, aspects: list[str], sentences: list[dict], passages: dict[int, list[str]],
           logits: list[list[float] | None] | None, ref: list[float] | None) -> list[dict]:
    """Status per aspect. Documents are the passages (in source order) followed by the answer sentences;
    logits[i] holds Rerank 8B logits of aspect i against them, ref those of the question (None = no reranker)."""
    flat = [(n, p) for n, ps in passages.items() for p in ps]
    k = len(flat)

    def top(vals: list[float] | None, lo: int, hi: int) -> tuple[float | None, int]:
        if not vals:
            return None, -1
        seg = [(x, j) for j, x in enumerate(vals[lo:hi], start=lo) if x is not None and x == x and x != float("-inf")]
        if not seg:
            return None, -1
        x, j = max(seg)
        return x, j

    ref_src, _ = top(ref, 0, k)
    ref_ans, _ = top(ref, k, k + len(sentences))
    items = []
    for i, a in enumerate(aspects):
        focus = focus_terms(a, question)
        lg = logits[i] if logits else None
        # sources: the reranker's best passage, or the passage sharing most words
        lex_src = [lex(focus, p) for _, p in flat]
        t_src, j_src = top(lg, 0, k)
        if j_src < 0 and flat:
            j_src = max(range(k), key=lambda j: lex_src[j])
        src_lex = max(lex_src[j_src], max(lex_src) * 0.85) if flat else 0.0
        s_score = side_score(t_src, ref_src, src_lex) if flat else 0.0
        # the answer: its best sentence
        lex_ans = [lex(focus, s["text"]) for s in sentences]
        t_ans, j_ans = top(lg, k, k + len(sentences))
        j_ans = j_ans - k if j_ans >= 0 else (max(range(len(sentences)), key=lambda j: lex_ans[j]) if sentences else -1)
        a_score = side_score(t_ans, ref_ans, lex_ans[j_ans]) if sentences else 0.0
        st = status_of(a_score, s_score)
        item = {"i": i, "q": a, "status": st, "answer_score": a_score, "source_score": s_score,
                "rerank": None if t_src is None else round(t_src, 2), "answer": None, "source": None}
        if sentences and a_score >= FOUND * 0.8:
            s = sentences[j_ans]
            item["answer"] = {"text": s["text"], "cites": s["cites"], "score": a_score}
        if flat and s_score >= FOUND * 0.8:
            n, p = flat[j_src]
            item["source"] = {"n": n, "quote": best_quote(p, focus), "score": s_score}
        items.append(item)
    return items


def summarize(items: list[dict]) -> dict:
    count = {k: sum(1 for x in items if x["status"] == k) for k in ("answered", "skipped", "unsourced", "gap")}
    total = len(items)
    return count | {"aspects": total,
                    "score": round(100 * (count["answered"] + 0.5 * count["unsourced"]) / total) if total else None}


async def _aspects(engine, turn: dict, warnings: list[str]) -> tuple[list[str], str | None, int]:
    nv, s = engine.nv, engine.s
    q = (turn.get("question") or "").strip()
    if getattr(nv, "enabled", False) and q:
        msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"QUESTION: {q[:500]}"}]
        for m in dict.fromkeys([s.llm_fast_model, s.llm_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.2, max_tokens=500), 25)
            except Exception as e:
                log.warning("coverage aspects failed on %s: %r", m, e)
                continue
            got, dropped = clean_aspects(_json_from(raw).get("aspects") or [], q)
            if len(got) >= MIN_ASPECTS:
                return got, served_by(nv, m), dropped
        warnings.append("NVIDIA could not list the parts of this question, so Prajna used its own search queries instead")
    elif q:
        warnings.append("NVIDIA not configured: the parts of the question are Prajna's search queries")
    return fallback_aspects(turn), None, 0


async def _rerank(nv, question: str, aspects: list[str], docs: list[str]) -> tuple[list | None, list | None, str]:
    sem = asyncio.Semaphore(4)

    async def one(text: str):
        async with sem:
            return await asyncio.wait_for(nv.rerank(text, docs), 15)

    res = await asyncio.gather(*(one(t) for t in [question] + aspects), return_exceptions=True)
    errs = [r for r in res if isinstance(r, Exception)]
    if isinstance(res[0], Exception) or len(errs) * 2 > len(res):
        e = errs[0]
        return None, None, retrieval_reason(e)
    out = [None if isinstance(r, Exception) else list(r) for r in res[1:]]
    return res[0], out, (f"{len(errs)} aspect(s) matched by shared words only" if errs else "")


async def coverage(engine, turn: dict) -> dict:
    question = (turn.get("question") or "").strip()
    warnings: list[str] = []
    aspects, model, dropped = await _aspects(engine, turn, warnings)
    sentences = answer_sentences(turn.get("answer") or "")
    passages = source_passages(turn)
    docs = [p for ps in passages.values() for p in ps] + [s["text"] for s in sentences]
    ref = logits = None
    reranked = False
    nv = engine.nv
    if aspects and docs and getattr(nv, "enabled", False):
        try:
            ref, logits, note = await _rerank(nv, question, aspects, docs)
            if logits is None:
                warnings.append(f"NVIDIA reranker not used ({note}): matched by shared words only")
            else:
                reranked = True
                if note:
                    warnings.append(note)
        except Exception as e:                         # never fail the panel over the reranker
            log.warning("coverage rerank failed: %s", e)
            warnings.append(f"NVIDIA reranker not used ({retrieval_reason(e)}): matched by shared words only")
    items = assess(question, aspects, sentences, passages, logits, ref)
    sources = [{"n": s["n"], "title": s.get("title") or "", "url": s.get("url") or "", "domain": s.get("domain") or ""}
               for s in (turn.get("sources") or []) if s.get("n") is not None]
    mode = "nvidia" if model and reranked else "partial" if (model or reranked) else "lexical"
    return {"mode": mode, "model": model, "rerank": engine.s.rerank_model if reranked else None,
            "question": question, "items": items, "summary": summarize(items), "dropped": dropped,
            "sources": sources, "warnings": warnings, "threshold": FOUND}
