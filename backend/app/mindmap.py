"""Mind map: a stored answer turned into a cited concept map, where every fact on the map is proven by its source.

   stored answer + its passages ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) groups the key facts into
                                    3-5 branches, 2-4 facts each, every fact with its source [n] and the exact
                                    words from that source that back it
                                ──► code checks every fact: the quote must really be in the cited passage and the
                                    fact must be backed by it (all its numbers appear there, most key words too);
                                    unproven facts are removed and counted, empty branches disappear
                                ──► NVIDIA Nemotron Rerank 8B orders the branches by how directly they answer
                                    the question (most relevant first) and gives each a relevance score
                                ──► the browser draws the map (no library) and shows the proof quote on click

Without NVIDIA the map is built in code: one branch per source, holding the answer's sentences that cite it.
"""
from __future__ import annotations

import asyncio
import logging
import math
import re

from .nvidia import served_by
from .agreement import source_texts
from .codeblocks import prose
from .infographic import CITE, uncite
from .quiz import _json_from, norm, option_backed, quote_span

log = logging.getLogger("prajna.mindmap")

MAX_BRANCHES = 5
MAX_LEAVES = 4
MIN_LEAVES = 3          # fewer proven facts than this -> not worth a map, use the fallback

SYSTEM = """You turn an ANSWER into a mind map of its key facts. Use ONLY facts stated in the numbered SOURCES.
Return ONLY compact JSON:
{"center": "the topic in 1-4 words",
 "branches": [{"label": "one aspect of the topic, 1-3 words",
   "facts": [{"text": "one key fact, max 12 words", "cite": 2,
              "quote": "words copied EXACTLY from source [2] that back this fact, 6-25 words"}]}]}
Make 3-5 branches on clearly different aspects (for example: what it is, history, how it works, numbers, impact).
Give each branch 2-4 short facts. Facts must be concrete (names, dates, numbers, causes), not vague.
Never repeat a fact. Write labels and facts in the answer's language."""


def _clean(s, limit: int) -> str:
    s = re.sub(r"\s+", " ", uncite(str(s or ""))).strip().strip("*").strip()
    return s[:limit].rstrip() + ("…" if len(s) > limit else "")


def check_map(data: dict, texts: dict[int, str]) -> dict | None:
    """Validate a model mind map against the passages. None if too few facts survive."""
    if not isinstance(data, dict) or not isinstance(data.get("branches"), list):
        return None
    branches, dropped, seen, labels = [], 0, set(), set()
    for b in data["branches"]:
        if not isinstance(b, dict):
            continue
        label = _clean(b.get("label"), 40)
        if not label or norm(label) in labels:
            dropped += len(b.get("facts") or []) if isinstance(b.get("facts"), list) else 0
            continue
        facts = []
        for f in b.get("facts") or []:
            if not isinstance(f, dict):
                continue
            text = _clean(f.get("text"), 120)
            try:
                n = int(f.get("cite"))
            except (TypeError, ValueError):
                dropped += 1
                continue
            if not text or norm(text) in seen or n not in texts:
                dropped += 1
                continue
            span = quote_span(str(f.get("quote") or "").strip().strip('"“”'), texts[n])
            if not span or not fact_backed(text, texts[n]):
                dropped += 1                 # the source doesn't say this (or the quote isn't really there)
                continue
            seen.add(norm(text))
            a, z = span
            facts.append({"text": text, "cite": n, "quote": texts[n][a:z]})
            if len(facts) >= MAX_LEAVES:
                break
        if facts:
            labels.add(norm(label))
            branches.append({"label": label, "facts": facts})
        if len(branches) >= MAX_BRANCHES:
            break
    if len(branches) < 2 or sum(len(b["facts"]) for b in branches) < MIN_LEAVES:
        return None
    return {"center": _clean(data.get("center"), 48), "branches": branches, "dropped": dropped}


def fact_backed(text: str, passage: str) -> bool:
    """Stricter than a quiz option: numbers and most key words must be in the passage, and every name
    (a capitalised word after the first) too, so "Founded by Lisa Su" can't ride on the word "founded"."""
    if not option_backed(text, passage):
        return False
    hay = set(norm(passage).split())
    names = [w for w in re.findall(r"(?<!^)(?<![.!?]\s)\b[A-Z][\w'-]+", text.strip()) if len(w) > 2]
    return all(norm(w) in hay or any(h.startswith(norm(w)[:5]) for h in hay) for w in names)


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, x))))


def order_branches(branches: list[dict], scores: list[float]) -> list[dict]:
    """Most relevant branch first; each gets a 0-100 relevance from the reranker's logit."""
    scored = [b | {"relevance": round(sigmoid(s) * 100)} for b, s in zip(branches, scores)]
    return sorted(scored, key=lambda b: -b["relevance"])


# --------------------------------------------------------------------------- no-model fallback
def _sentences(answer: str) -> list[str]:
    text = prose(answer or "")
    return [s.strip() for s in re.split(r"(?<=[.!?।。])\s+|\n+", text) if len(s.strip()) > 20]


def _topic(question: str) -> str:
    q = re.sub(r"^(what|who|when|where|why|how)\s+(is|are|was|were|does|do|did)\s+(the\s+|a\s+|an\s+)?", "",
               (question or "").strip(), flags=re.I).rstrip("?？.! ")
    return q[:48] or "This answer"


def extractive_map(turn: dict, srcs: list[dict]) -> dict:
    """One branch per cited source (its title), holding the answer's sentences that cite it."""
    by: dict[int, list[str]] = {}
    seen = set()
    for s in _sentences(turn.get("answer", "")):
        plain = re.sub(r"^[#>*\-\s\d.]+(?=\w)", "", uncite(s)).replace("**", "").strip()
        if not plain or norm(plain) in seen:
            continue
        for n in dict.fromkeys(int(x) for x in CITE.findall(s)):
            if any(x["n"] == n for x in srcs):
                by.setdefault(n, []).append(plain)
                seen.add(norm(plain))
                break
    branches = []
    for x in srcs:
        facts = by.get(x["n"])
        if facts:
            title = re.sub(r"\s*[-–|:].*$", "", x["title"]).strip() or x["domain"]
            branches.append({"label": _clean(title, 40),
                             "facts": [{"text": _clean(f, 120), "cite": x["n"], "quote": ""} for f in facts[:MAX_LEAVES]]})
        if len(branches) >= MAX_BRANCHES:
            break
    return {"center": _topic(turn.get("question", "")), "branches": branches, "dropped": 0}


async def mindmap(engine, turn: dict) -> dict:
    srcs = source_texts(turn, limit=10)
    texts = {s["n"]: s["text"] for s in srcs}
    result, model, rerank = None, None, None
    nv = engine.nv
    if nv.enabled and texts and turn.get("answer"):
        block = "\n\n".join(f"[{s['n']}] {s['title']}\n{s['text']}" for s in srcs)
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"QUESTION: {turn['question']}\n\nANSWER:\n{turn['answer'][:3000]}\n\nSOURCES:\n{block}"}]
        s = engine.s
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.2, max_tokens=1400), 45)
            except Exception as e:
                log.warning("mind map failed on %s: %r", m, e)
                continue
            result = check_map(_json_from(raw), texts)
            if result:
                model = served_by(nv, m)
                break
        if result and len(result["branches"]) > 1:
            docs = [f"{b['label']}: " + "; ".join(f["text"] for f in b["facts"]) for b in result["branches"]]
            try:
                scores = await asyncio.wait_for(nv.rerank(turn["question"], docs), 15)
                if len(scores) == len(docs):
                    result["branches"] = order_branches(result["branches"], scores)
                    rerank = s.rerank_model
            except Exception as e:
                log.warning("mind map rerank failed: %r", e)
    mode = "nvidia" if result else "extractive"
    if not result:
        result = extractive_map(turn, srcs)
    if not result.get("center"):
        result["center"] = _topic(turn.get("question", ""))
    used = {f["cite"] for b in result["branches"] for f in b["facts"]}
    facts = sum(len(b["facts"]) for b in result["branches"])
    note = ""
    if mode == "extractive":
        note = ("Built in code from the answer's cited sentences, one branch per source (NVIDIA model unavailable)."
                if facts else "This answer doesn't have enough cited facts for a mind map yet.")
    return result | {"question": turn.get("question", ""), "facts": facts, "mode": mode, "model": model, "rerank": rerank,
                     "sources": [{"n": x["n"], "title": x["title"], "domain": x["domain"], "url": x["url"]}
                                 for x in srcs if x["n"] in used],
                     "note": note}
