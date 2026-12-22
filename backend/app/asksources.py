"""Ask these sources: a follow-up question answered ONLY from the sources an answer already found, or an honest
"these sources don't say".

   follow-up question + the sources stored with the answer (their text as Prajna read it, cut into ~70-word chunks)
      ──► BM25 + the share of the question's words pick the candidate chunks; NVIDIA Nemotron Rerank 8B reorders
          them by meaning when it is up (one small rerank call)
      ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) answers from the best 6 chunks only, citing [n], or replies
          NOT_IN_SOURCES when they don't answer the question; no new web search is made
      ──► every sentence of the reply is checked in code against the text of the source it cites: share of words in
          common and every number in it. A sentence the cited source doesn't back is removed (and listed), so
          what is left is a quote-backed answer, with the source's own words under each sentence

General chatbots answer a follow-up from everything they know, so you can't tell what the sources you were reading
actually say. Here the scope is fixed and visible: these N sources, nothing else. Without NVIDIA the best matching
sentences of the sources are quoted as they are, and the result says so.
"""
from __future__ import annotations

import asyncio
import logging
import re
import time

from .citecheck import answer_sentences, missing_numbers, overlap, sigmoid, source_passages
from .glassbox import model_name
from .infographic import CITE
from .lang import detect_language, language_instruction
from .pipeline import retrieval_reason
from .retrieval.bm25 import BM25
from .retrieval.text import chunk_text, tokenize

log = logging.getLogger("prajna.asksources")

MAX_QUESTION = 300
FULLTEXT_CHARS = 3000      # per source, stored with new answers (see main.py)
CHUNK_WORDS, CHUNK_OVERLAP = 70, 15
MAX_CHUNKS = 160
CANDIDATES = 16            # chunks sent to the reranker
TOP_K = 6                  # chunks the model may answer from
QUOTED, PARTIAL = 0.55, 0.34
ABS_SHIFT = 2.5            # Rerank 8B logit -2.5 -> strength 0.5 (as in the citation check)
MIN_RERANK = 0.15          # rerank strength below which a passage is unrelated (logit < about -4.2)
LLM_TIMEOUT = 25
NOT_FOUND = "NOT_IN_SOURCES"
_GAP = re.compile(r"^(?:the |these )?sources? (?:do(?:es)? not|don't|doesn't|never) (?:say|mention|cover|state|give)|"
                  r"^(?:the |these )?(?:passages|results) (?:do not|don't) (?:say|mention|cover|state|give)", re.I)

ASK_SYSTEM = """You answer a follow-up question using ONLY the numbered source passages below. They are the sources of an earlier answer; nothing else may be used, not even what you know.
Rules:
- If the passages do not answer the question at all, reply with exactly: NOT_IN_SOURCES
- Otherwise answer in 1-4 short sentences. EVERY sentence must end with the number of the passage it comes from, like [2].
- Use only facts written in the passages. Never add numbers, dates or names that are not in them.
- If the passages answer only part of the question, answer that part, then add one last sentence that starts with "The sources don't say" and names what is missing (no citation on that sentence).
- {lang_rule}
- No preamble."""

ASK_USER = """Source passages:
{context}

Follow-up question: {question}"""


def source_chunks(turn: dict) -> list[dict]:
    """Every source of the answer cut into ~70-word chunks: {n, title, text}. New answers store each source's text
    (meta.fulltext); older ones fall back to the passages stored for the Citations tab."""
    meta = turn.get("meta") or {}
    full = {int(k): v for k, v in (meta.get("fulltext") or {}).items() if v}
    stored = source_passages(turn)
    titles = {s.get("n"): s.get("title") or "" for s in turn.get("sources") or []}
    out, seen = [], set()
    for s in turn.get("sources") or []:
        n = s.get("n")
        if n is None:
            continue
        texts = [full[n]] if n in full else list(stored.get(n) or [])
        if s.get("snippet"):
            texts.append(s["snippet"])
        for t in texts:
            for c in chunk_text(re.sub(r"\s+", " ", t or "").strip(), CHUNK_WORDS, CHUNK_OVERLAP):
                key = (n, c[:120].lower())
                if len(c) < 30 or key in seen:
                    continue
                seen.add(key)
                out.append({"n": n, "title": titles.get(n, ""), "text": c})
                if len(out) >= MAX_CHUNKS:
                    return out
    return out


def lexical(question: str, chunks: list[dict]) -> list[float]:
    """0-1 match per chunk: half BM25 (relative to the best chunk), half the share of the question's words present."""
    if not chunks:
        return []
    terms = set(tokenize(question))
    bm = BM25([c["text"] for c in chunks]).scores(question)
    top = max(bm) or 1.0
    out = []
    for c, b in zip(chunks, bm):
        share = len(terms & set(tokenize(c["text"]))) / len(terms) if terms else 0.0
        out.append(round(0.5 * (b / top if top > 0 else 0.0) + 0.5 * share, 4))
    return out


def rank(question: str, chunks: list[dict], logits: dict[int, float] | None = None) -> list[dict]:
    """Chunks in order of how well they answer the question, each with its score (and rerank strength if used)."""
    lex = lexical(question, chunks)
    ranked = []
    for i, (c, lx) in enumerate(zip(chunks, lex)):
        rr = None
        if logits and i in logits:
            rr = round(sigmoid(logits[i] + ABS_SHIFT), 4)
        score = 0.6 * rr + 0.4 * lx if rr is not None else lx
        ranked.append(c | {"i": i, "score": round(score, 4), "lex": lx, "rerank": rr})
    ranked.sort(key=lambda c: -c["score"])
    return ranked


def build_context(top: list[dict]) -> str:
    groups: dict[int, list[dict]] = {}
    for c in top:
        groups.setdefault(c["n"], []).append(c)
    return "\n\n".join(f"[{n}] {cs[0]['title']}\n" + "\n".join(c["text"] for c in cs) for n, cs in sorted(groups.items()))


def verify(text: str, chunks: list[dict], top: list[dict]) -> tuple[list[dict], list[dict]]:
    """Check each sentence of the reply against the text of the source it cites. Returns (kept, removed)."""
    by_src: dict[int, list[str]] = {}
    for c in chunks:
        by_src.setdefault(c["n"], []).append(c["text"])
    valid = set(by_src)
    kept, removed = [], []
    raw_sents = answer_sentences(text)
    # answer_sentences drops short uncited lines; the "sources don't say" line is uncited, so look for it too
    gaps = [g.strip() for g in re.split(r"(?<=[.!?])\s+|\n+", CITE.sub("", text or "")) if _GAP.search(g.strip())]
    for s in raw_sents:
        if _GAP.search(s["text"]):
            continue
        cites = [n for n in s["cites"] if n in valid]
        best = {"n": None, "support": 0.0, "quote": ""}
        for n in cites or [c["n"] for c in top]:            # uncited: the best of the passages it was given
            for p in by_src.get(n, []):
                o, q = overlap(s["text"], p)
                if o > best["support"]:
                    best = {"n": n, "support": o, "quote": q}
        n = best["n"]
        miss = missing_numbers(s["text"], by_src.get(n, [])) if n else []
        item = {"text": s["text"], "cites": cites or ([n] if n else []), "n": n, "support": round(best["support"], 3),
                "quote": best["quote"], "missing_numbers": miss}
        if n is None or best["support"] < PARTIAL:
            removed.append(item | {"reason": "the cited source doesn't say this" if cites else "no source says this"})
        elif miss:
            removed.append(item | {"reason": f"{', '.join(miss)} is not in source [{n}]"})
        else:
            kept.append(item | {"status": "quoted" if best["support"] >= QUOTED else "partial"})
    for g in dict.fromkeys(gaps):
        kept.append({"text": g, "cites": [], "n": None, "support": None, "quote": "", "missing_numbers": [],
                     "status": "gap"})
    return kept, removed


def quote_answer(question: str, top: list[dict]) -> list[dict]:
    """No model: the source sentences that share most of the question's words, quoted as they are."""
    terms = set(tokenize(question))
    if not terms:
        return []
    scored = []
    for c in top:
        for sent in re.split(r"(?<=[.!?])\s+", c["text"]):
            toks = set(tokenize(sent))
            if len(sent.split()) < 6 or not toks:
                continue
            share = len(terms & toks) / len(terms)
            if share >= 0.5:
                scored.append((share, c["n"], sent.strip()))
    scored.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for share, n, sent in scored:
        if sent.lower() in seen:
            continue
        seen.add(sent.lower())
        out.append({"text": sent[:400], "cites": [n], "n": n, "support": 1.0, "quote": sent[:320],
                    "missing_numbers": [], "status": "quoted"})
        if len(out) >= 2:
            break
    return out


async def _rerank(nv, question: str, cands: list[dict]) -> tuple[dict[int, float] | None, str]:
    try:
        logits = await nv.rerank(question, [c["text"] for c in cands])
    except Exception as e:                      # never fail the panel over the reranker
        log.warning("ask sources rerank failed: %s", e)
        return None, retrieval_reason(e)
    return {c["i"]: lg for c, lg in zip(cands, logits) if lg is not None and lg == lg and lg != float("-inf")}, ""


async def ask_sources(engine, turn: dict, question: str) -> dict:
    nv, s = engine.nv, engine.s
    t0 = time.perf_counter()
    question = re.sub(r"\s+", " ", question or "").strip()[:MAX_QUESTION]
    chunks = source_chunks(turn)
    n_sources = len({c["n"] for c in chunks})
    warnings: list[str] = []
    nv_on = bool(getattr(nv, "enabled", False))
    ranked = rank(question, chunks)
    logits, rerank_used = None, False
    if nv_on and ranked:
        cands = ranked[:CANDIDATES]
        logits, note = await _rerank(nv, question, cands)
        rerank_used = bool(logits)
        if rerank_used:
            ranked = rank(question, chunks, logits)
        else:
            warnings.append(f"NVIDIA reranker not used ({note or 'no scores'}): passages picked by shared words")
    top = ranked[:TOP_K]
    # not one word of the question in the sources, and no passage the reranker finds even loosely related
    any_match = any(c["lex"] > 0 or (c["rerank"] or 0) >= MIN_RERANK for c in top)
    model, raw, kept, removed, verdict = None, "", [], [], "not_found"
    if not chunks:
        warnings.append("This answer has no stored source text to ask")
    elif not any_match:
        pass                                          # not one word of the question is in the sources
    elif nv_on:
        lang = detect_language(question) if question else "en"
        msgs = [{"role": "system", "content": ASK_SYSTEM.format(lang_rule=language_instruction(lang))},
                {"role": "user", "content": ASK_USER.format(context=build_context(top), question=question)}]
        try:
            raw = await asyncio.wait_for(nv.chat(msgs, model=s.llm_model, temperature=0.1, max_tokens=400), LLM_TIMEOUT)
            served = getattr(nv, "last_served", {}).get(s.llm_model, s.llm_model)
            model = served or s.llm_model
        except Exception as e:
            log.warning("ask sources: model failed: %r", e)
            warnings.append(f"{model_name(s.llm_model)} did not answer ({type(e).__name__}), so the best matching "
                            "sentences of the sources are quoted instead")
            raw = ""
        raw = (raw or "").strip()
        if model and raw and NOT_FOUND not in raw.upper().replace(" ", "_")[:40]:
            kept, removed = verify(raw, chunks, top)
        elif model:
            kept = []
        if not model:
            kept = quote_answer(question, top)
    else:
        warnings.append("NVIDIA not configured: the best matching sentences of the sources are quoted as they are")
        kept = quote_answer(question, top)
    facts = [k for k in kept if k["status"] != "gap"]
    if facts:
        verdict = "partial" if any(k["status"] == "gap" for k in kept) else "answered"
    else:
        kept = []
    mode = ("nvidia" if rerank_used else "partial") if model else "code"
    titles = {x.get("n"): x for x in turn.get("sources") or []}
    used = sorted({k["n"] for k in facts if k["n"] is not None})
    return {
        "question": question, "verdict": verdict, "mode": mode, "model": model,
        "model_name": model_name(model) if model else None, "rerank": s.rerank_model if rerank_used else None,
        "sentences": kept, "removed": removed,
        "read": {"sources": n_sources, "chunks": len(chunks), "top": len(top)},
        "passages": [{"n": c["n"], "title": c["title"], "text": c["text"][:400], "score": c["score"],
                      "rerank": c["rerank"]} for c in top[:3]],
        "used": [{"n": n, "title": (titles.get(n) or {}).get("title") or "", "url": (titles.get(n) or {}).get("url") or "",
                  "domain": (titles.get(n) or {}).get("domain") or ""} for n in used],
        "seconds": round(time.perf_counter() - t0, 1), "warnings": warnings,
    }
