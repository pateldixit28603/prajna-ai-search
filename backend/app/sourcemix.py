"""Source mix: how independent are the sources behind an answer, and which points rest on a single voice?

Eight citations look reassuring, but eight Wikipedia articles are one publisher, and two pages that copy the same
paragraph are one voice, not two. This panel counts the voices, not the links:

   stored answer + its sources and the passages Prajna read from them
      ──► each source gets a kind (encyclopedia, research paper, Q&A, docs, community, web) and an origin, in code:
              Wikipedia edition, a paper's first author, the site that published the page
      ──► NVIDIA Nemotron Embed 1B embeds every source's passages; two sources whose passages are near-identical
          (cosine >= ECHO_COS), or that share long runs of identical wording (6-word shingles, code), are echoes
      ──► sources with the same origin or that echo each other are merged into one *independent voice*
      ──► NVIDIA Nemotron Rerank 8B reads every point of the answer against every stored passage (as the citation
          check does); code adds the share of words in common and the number check. A point is backed by the
          sources it cites that back it and by any other source that backs it on its own
      ──► each point gets the number of independent voices behind it:
              corroborated   2 or more independent voices back it
              one voice      every source that backs it is the same publisher, author or copied text
              unbacked       no source Prajna read clearly backs it (cited or not)
      ──► an independence score (share of points corroborated) and a verdict sum it up

No model writes anything here, so every quote is a source's own words. Without NVIDIA, echoes are found from
identical wording only and points are matched on shared words and numbers, and the result says so.
"""
from __future__ import annotations

import asyncio
import logging
import math
import re

from .citecheck import _rerank_all, answer_sentences, score_source, source_passages
from .pipeline import retrieval_reason
from .retrieval.text import tokenize

log = logging.getLogger("prajna.sourcemix")

MAX_POINTS = 12
ECHO_COS = 0.93        # Embed 1B cosine of two sources' passages from which they say nearly the same thing
ECHO_SHINGLE = 0.3     # share of the smaller text's 6-word runs found word for word in the other
SHINGLE = 6
SOURCE_CHARS = 1500

WIKI_LANG = {"en": "English", "hi": "Hindi", "zh": "Chinese", "es": "Spanish", "ar": "Arabic", "ru": "Russian",
             "de": "German", "fr": "French", "ja": "Japanese", "pt": "Portuguese", "it": "Italian", "ko": "Korean",
             "bn": "Bengali", "ta": "Tamil", "mr": "Marathi", "te": "Telugu", "ur": "Urdu", "simple": "Simple English"}
KINDS = {"wikipedia": "Encyclopedia", "arxiv": "Research paper", "openalex": "Research paper",
         "stackoverflow": "Q&A", "mdn": "Documentation", "hackernews": "Community", "local": "Your files"}
KIND_ORDER = ["Encyclopedia", "Research paper", "Documentation", "Q&A", "Community", "News & web", "Your files"]


def _site(domain: str) -> str:
    parts = [p for p in (domain or "").lower().split(".") if p]
    if len(parts) >= 3 and parts[-2] in ("co", "com", "ac", "org", "gov", "edu", "net") and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if parts else "unknown"


def _surname(name: str) -> str:
    bits = re.sub(r"[^\w\s.'-]", "", name or "").split()
    return bits[-1] if bits else ""


def origin_of(src: dict) -> tuple[str, str, str]:
    """(kind, origin key, readable origin) of one source. Same key = same publisher or author = one voice."""
    kind_src = (src.get("source") or "").lower()
    domain = (src.get("domain") or "").lower()
    if kind_src == "wikipedia" or domain.endswith("wikipedia.org"):
        code = domain.split(".")[0] if domain.endswith("wikipedia.org") else "en"
        return "Encyclopedia", f"wikipedia:{code}", f"Wikipedia ({WIKI_LANG.get(code, code)})"
    if kind_src in ("arxiv", "openalex"):
        authors = [a for a in (src.get("authors") or []) if a]
        if authors:
            lead = _surname(authors[0])
            label = f"{authors[0]}" + (" et al." if len(authors) > 1 else "")
            return "Research paper", f"author:{lead.lower()}", label
        return "Research paper", f"paper:{src.get('url') or src.get('title')}", (src.get("title") or "Paper")[:60]
    if kind_src == "mdn" or domain.endswith("developer.mozilla.org"):
        return "Documentation", "mdn", "MDN Web Docs"
    if kind_src == "stackoverflow":
        return "Q&A", f"so:{src.get('url')}", "Stack Overflow: " + (src.get("title") or "question")[:48]
    if kind_src == "local":
        return "Your files", f"local:{src.get('url')}", src.get("title") or "Your file"
    site = _site(domain)
    if kind_src == "hackernews":
        if site == "ycombinator.com":
            return "Community", f"hn:{src.get('url')}", "Hacker News discussion"
        return "Community", f"site:{site}", f"{site} (via Hacker News)"
    return KINDS.get(kind_src, "News & web"), f"site:{site}", site


def shingles(text: str) -> set[tuple[str, ...]]:
    toks = tokenize(text or "")
    return {tuple(toks[i:i + SHINGLE]) for i in range(max(0, len(toks) - SHINGLE + 1))}


def shared_wording(a: str, b: str) -> float:
    sa, sb = shingles(a), shingles(b)
    if not sa or not sb:
        return 0.0
    return round(len(sa & sb) / min(len(sa), len(sb)), 3)


def cosine(u: list[float], v: list[float]) -> float:
    dot = sum(x * y for x, y in zip(u, v))
    nu = math.sqrt(sum(x * x for x in u))
    nv = math.sqrt(sum(y * y for y in v))
    return round(dot / (nu * nv), 4) if nu and nv else 0.0


class _UF:
    def __init__(self, keys):
        self.p = {k: k for k in keys}

    def find(self, k):
        while self.p[k] != k:
            self.p[k] = self.p[self.p[k]]
            k = self.p[k]
        return k

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def find_echoes(texts: dict[int, str], cos: dict[tuple[int, int], float] | None) -> list[dict]:
    """Pairs of sources that say nearly the same thing: near-identical embeddings or long runs of identical words."""
    out = []
    ns = sorted(texts)
    for i, a in enumerate(ns):
        for b in ns[i + 1:]:
            c = (cos or {}).get((a, b))
            w = shared_wording(texts[a], texts[b])
            if (c is not None and c >= ECHO_COS) or w >= ECHO_SHINGLE:
                out.append({"a": a, "b": b, "cosine": c, "shared": w,
                            "why": "copied wording" if w >= ECHO_SHINGLE else "near-identical content"})
    return out


def group_voices(srcs: list[dict], echoes: list[dict]) -> tuple[dict[int, int], list[dict]]:
    """Merge sources with the same origin or that echo each other. Returns (n -> voice id, voices)."""
    uf = _UF([s["n"] for s in srcs])
    first: dict[str, int] = {}
    for s in srcs:
        if s["origin_key"] in first:
            uf.union(first[s["origin_key"]], s["n"])
        else:
            first[s["origin_key"]] = s["n"]
    for e in echoes:
        if e["a"] in uf.p and e["b"] in uf.p:
            uf.union(e["a"], e["b"])
    roots: dict[int, list[dict]] = {}
    for s in srcs:
        roots.setdefault(uf.find(s["n"]), []).append(s)
    voices, of = [], {}
    for vid, (_, members) in enumerate(sorted(roots.items(), key=lambda kv: (-len(kv[1]), kv[0]))):
        origins = list(dict.fromkeys(m["origin"] for m in members))
        ns = [m["n"] for m in members]
        reasons = []
        if len(members) > len(origins):
            reasons.append("same publisher" if members[0]["kind"] != "Research paper" else "same lead author")
        if any(e["a"] in ns and e["b"] in ns for e in echoes):
            reasons.append("say nearly the same thing")
        label = (origins[0] if len(origins) == 1 else " + ".join(origins) if len(origins) == 2
                 else f"{origins[0]} + {len(origins) - 1} more")
        voices.append({"id": vid, "label": label, "origins": origins, "kind": members[0]["kind"], "members": ns,
                       "reason": " and ".join(reasons) if len(members) > 1 else ""})
        for n in ns:
            of[n] = vid
    return of, voices


def assess_points(sentences: list[dict], passages: dict[int, list[str]], logits, voice_of: dict[int, int]) -> list[dict]:
    """For every point: the sources that back it (cited or not) and how many independent voices they are."""
    out = []
    for i, s in enumerate(sentences):
        lg = logits[i] if logits else None
        flat = [x for v in (lg or {}).values() for x in v if x is not None and x == x and x != float("-inf")]
        best_all = max(flat) if flat else None
        backing = []
        for n, ps in passages.items():
            sc = score_source(s["text"], ps, (lg or {}).get(n) if lg is not None else None, best_all)
            if sc["verdict"] == "backed":
                backing.append({"n": n, "score": sc["score"], "quote": sc["quote"], "cited": n in s["cites"],
                                "voice": voice_of.get(n)})
        backing.sort(key=lambda b: (not b["cited"], -b["score"]))
        voices = list(dict.fromkeys(b["voice"] for b in backing if b["voice"] is not None))
        status = "corroborated" if len(voices) >= 2 else "single" if voices else "unbacked"
        out.append({"i": i, "text": s["text"], "cites": s["cites"], "backing": backing[:6], "voices": voices,
                    "status": status, "extra": [b["n"] for b in backing if not b["cited"]][:4]})
    return out


def summarize(srcs: list[dict], voices: list[dict], echoes: list[dict], points: list[dict]) -> dict:
    count = {k: sum(1 for p in points if p["status"] == k) for k in ("corroborated", "single", "unbacked")}
    kinds: dict[str, int] = {}
    for s in srcs:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
    backed = count["corroborated"] + count["single"]
    score = round(100 * count["corroborated"] / len(points)) if points else None
    if not srcs:
        verdict = "No sources to weigh"
    elif len(voices) == 1:
        verdict = f"One voice: every source is {voices[0]['label']}"
    elif score is None:
        verdict = f"{len(voices)} independent voices"
    elif score >= 70:
        verdict = "Well corroborated"
    elif score >= 40:
        verdict = "Partly corroborated"
    else:
        verdict = "Most points rest on one voice" if backed else "Little independent backing"
    return count | {"sources": len(srcs), "voices": len(voices), "echoes": len(echoes), "points": len(points),
                    "kinds": [{"kind": k, "count": kinds[k]} for k in KIND_ORDER if k in kinds],
                    "score": score, "verdict": verdict}


async def _embed_pairs(nv, texts: dict[int, list[str]]) -> dict[tuple[int, int], float]:
    """Cosine of every pair of sources: the closest pair of their stored passages (Embed 1B)."""
    flat = [(n, p) for n, ps in texts.items() for p in ps]
    vecs = await asyncio.wait_for(nv.embed([p for _, p in flat], input_type="passage"), 25)
    best: dict[tuple[int, int], float] = {}
    for i, (a, _) in enumerate(flat):
        for j in range(i + 1, len(flat)):
            b = flat[j][0]
            if a == b:
                continue
            key = (min(a, b), max(a, b))
            c = cosine(vecs[i], vecs[j])
            if c > best.get(key, -1.0):
                best[key] = c
    return best


async def source_mix(engine, turn: dict) -> dict:
    nv, s = engine.nv, engine.s
    passages = source_passages(turn)
    raw = {x["n"]: x for x in (turn.get("sources") or []) if x.get("n") is not None}
    srcs = []
    for n, x in raw.items():
        kind, key, label = origin_of(x)
        year = re.search(r"\b(1[89]\d\d|20\d\d)\b", str(x.get("published") or (x.get("extra") or {}).get("edited") or ""))
        srcs.append({"n": n, "title": x.get("title") or "", "url": x.get("url") or "", "domain": x.get("domain") or "",
                     "kind": kind, "origin": label, "origin_key": key, "year": int(year.group(1)) if year else None,
                     "has_text": n in passages})
    texts = {n: " ".join(ps)[:SOURCE_CHARS] for n, ps in passages.items()}
    warnings: list[str] = []
    enabled = getattr(nv, "enabled", False)
    cos, embed_used = None, False
    if enabled and len(passages) >= 2:
        try:
            cos = await _embed_pairs(nv, {n: [p[:SOURCE_CHARS] for p in ps] for n, ps in passages.items()})
            embed_used = True
        except Exception as e:                     # never fail the panel over embeddings
            log.warning("source mix embed failed: %r", e)
            warnings.append(f"NVIDIA Embed not used ({retrieval_reason(e)}): echoes found from identical wording only")
    echoes = find_echoes(texts, cos)
    voice_of, voices = group_voices(srcs, echoes)
    for x in srcs:
        x["voice"] = voice_of.get(x["n"])
        x.pop("origin_key", None)

    sentences = answer_sentences(turn.get("answer") or "")[:MAX_POINTS]
    logits, rerank_used = None, False
    if sentences and passages and enabled:
        try:
            logits, note = await _rerank_all(nv, sentences, passages)
            rerank_used = logits is not None
            if not rerank_used:
                warnings.append(f"NVIDIA reranker not used ({note}): points matched on shared words and numbers only")
            elif note:
                warnings.append(note)
        except Exception as e:
            log.warning("source mix rerank failed: %r", e)
            warnings.append(f"NVIDIA reranker not used ({retrieval_reason(e)}): points matched on shared words and numbers only")
    elif sentences and passages:
        warnings.append("NVIDIA not configured: echoes found from identical wording and points matched on shared words only")
    if not passages and srcs:
        warnings.append("Prajna kept no text from these sources, so only their publishers can be compared")
    points = assess_points(sentences, passages, logits, voice_of)
    if cos:
        top = sorted(cos.items(), key=lambda kv: -kv[1])[:3]
        log.info("source mix closest pairs: %s", top)
    mode = "nvidia" if (embed_used or len(passages) < 2) and (rerank_used or not sentences) and enabled else "code"
    return {
        "mode": mode, "embed": s.embed_model if embed_used else None, "rerank": s.rerank_model if rerank_used else None,
        "sources": sorted(srcs, key=lambda x: x["n"]), "voices": voices, "echoes": echoes, "points": points,
        "closest": [{"a": a, "b": b, "cosine": c} for (a, b), c in sorted((cos or {}).items(), key=lambda kv: -kv[1])[:3]],
        "summary": summarize(srcs, voices, echoes, points), "warnings": warnings,
        "thresholds": {"echo_cosine": ECHO_COS, "echo_wording": ECHO_SHINGLE},
    }
