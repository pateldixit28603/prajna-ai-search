"""Glass-box mode: a plain-language record of how one answer was made.

The pipeline writes a raw trace while it works (SearchResult.trace). `build_trace` turns it into
what the UI shows: every stage in order, which NVIDIA model did it (or that it ran locally), how
long it took, whether it fell back, the queries that were searched, what each open-data source
returned, and the reranker's top passages with their scores and whether the answer cited them.

Everything here is computed from data the pipeline already has, so it costs no extra model call
and still works (showing the fallbacks) when NVIDIA is unavailable.
"""
from __future__ import annotations

import re
from typing import Any

from .codeblocks import prose

MODEL_NAMES = {
    "nvidia/nemotron-3.5-lightning-30b-a3b": "Nemotron 3.5 Lightning",
    "nvidia/nemotron-3.5-bolt-e4b": "Nemotron 3.5 Bolt",
    "nvidia/nemotron-3.5-embed-1b": "Nemotron 3.5 Embed 1B",
    "nvidia/nemotron-3.5-embed-8b": "Nemotron 3.5 Embed 8B",
    "nvidia/nemotron-3.5-rerank-8b": "Nemotron 3.5 Rerank 8B",
    "nvidia/nemotron-3-ultra-550b-a55b": "Nemotron 3 Ultra",
    "nvidia/nemotron-3.5-super-vl-120b-a12b": "Nemotron 3.5 Super VL",
    "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning": "Nemotron 3 Nano Omni",
}

_CITE = re.compile(r"\[(\d{1,2})\]")


def model_name(model: str | None) -> str | None:
    """Readable name for a model id ('nvidia/nemotron-3.5-bolt-e4b' -> 'Nemotron 3.5 Bolt')."""
    if not model:
        return None
    return MODEL_NAMES.get(model, model.split("/")[-1])


def _ms(seconds: Any) -> float | None:
    try:
        return round(float(seconds) * 1000, 1)
    except (TypeError, ValueError):
        return None


def _r(x: Any) -> float | None:
    return None if x is None else round(float(x), 1)


def cited_numbers(answer: str) -> set[int]:
    return {int(n) for n in _CITE.findall(prose(answer or ""))}


def build_trace(res, answer: str = "", *, ttft: float | None = None, total: float | None = None,
                repaired: int = 0, evidence: int = 0) -> dict:
    """Shape the pipeline's raw trace into the Glass-box view (JSON-safe, a few KB)."""
    raw = res.trace or {}
    t = res.timings or {}
    plan = raw.get("plan", {"status": "skipped", "model": None, "note": ""})
    search = raw.get("search", {"sources": [], "unique_docs": len(res.sources)})
    rank = raw.get("rank", {})
    dense = rank.get("dense", {"status": "skipped", "model": None, "ms": None, "note": ""})
    rerank = rank.get("rerank", {"status": "skipped", "model": None, "ms": None, "note": ""})
    ans = raw.get("answer", {"status": "skipped", "model": None, "tried": [], "note": ""})
    fol = raw.get("followups", {"status": "skipped", "model": None, "note": ""})
    sel = raw.get("select", {"sources": len(res.sources), "passages": len(res.passages)})

    found = sum(s.get("docs", 0) for s in search.get("sources", []))
    failed = [s for s in search.get("sources", []) if s.get("errors") and not s.get("docs")]
    num = {d.id: i + 1 for i, d in enumerate(res.sources)}
    cited = cited_numbers(answer)

    answer_ms = sum(x.get("ms") or 0 for x in ans.get("tried", [])) or None
    first_try = (ans.get("tried") or [{}])[0]
    answer_note = ans.get("note", "")
    stood = next((x for x in ans.get("tried", []) if x.get("ok") and x.get("stood_in_for")), None)
    if stood and not answer_note:
        answer_note = (f"{model_name(stood['stood_in_for'])} is unavailable at NVIDIA right now, "
                       f"so {model_name(stood['model'])} stood in")
    if ans.get("status") == "backup":
        answer_note = (f"{model_name(first_try.get('model'))} failed ({first_try.get('error') or 'error'}), "
                       f"so the backup model wrote the answer")

    stages = [
        {"id": "plan", "title": "Plan searches", "kind": "nvidia" if plan.get("model") else "local",
         "what": "Rewrites your question into focused search queries.",
         "model": model_name(plan.get("model")), "status": plan.get("status", "skipped"),
         "ms": _ms(t.get("plan")), "note": plan.get("note", ""),
         "metrics": []},
        {"id": "search", "title": "Search open data", "kind": "local",
         "what": "Sends every query to each open source in parallel.",
         "model": None,
         "status": ("fallback" if len(failed) == len(search.get("sources", [])) else "partial") if failed else "ok",
         "ms": _ms(t.get("search")),
         "note": ("Unavailable this time: " + ", ".join(s["label"] for s in failed)) if failed else "",
         "metrics": [{"label": "results", "value": found}, {"label": "unique", "value": search.get("unique_docs", 0)}]},
        {"id": "bm25", "title": "Keyword ranking", "kind": "local",
         "what": "Splits documents into passages and scores them with BM25 keyword matching.",
         "model": "BM25", "status": "ok" if rank.get("passages") else "skipped", "ms": None, "note": "",
         "metrics": [{"label": "passages", "value": rank.get("passages", 0)}]},
        {"id": "embed", "title": "Meaning match", "kind": "nvidia",
         "what": "Embeds the question and passages, then matches by meaning, fused with the keyword ranking.",
         "model": model_name(dense.get("model")), "status": dense.get("status", "skipped"),
         "ms": _r(dense.get("ms")), "note": dense.get("note", ""), "metrics": []},
        {"id": "rerank", "title": "Rerank", "kind": "nvidia",
         "what": "A cross-encoder reads the question with each top passage and scores how well it answers.",
         "model": model_name(rerank.get("model")), "status": rerank.get("status", "skipped"),
         "ms": _r(rerank.get("ms")), "note": rerank.get("note", ""),
         "metrics": [{"label": "candidates", "value": rank.get("candidates", 0)}]},
        {"id": "select", "title": "Pick sources", "kind": "local",
         "what": "Keeps the best passages, at most 2 per source.",
         "model": None, "status": "ok" if sel.get("sources") else "skipped", "ms": None, "note": "",
         "metrics": [{"label": "sources", "value": sel.get("sources", 0)},
                     {"label": "passages", "value": sel.get("passages", 0)}]},
        {"id": "answer", "title": "Write answer", "kind": "nvidia",
         "what": "Streams an answer grounded only in the picked passages, with [n] citations.",
         "model": model_name(ans.get("model") or first_try.get("model")), "status": ans.get("status", "skipped"),
         "ms": _r(answer_ms), "note": answer_note,
         "metrics": [{"label": "first word", "value": f"{ttft:.1f}s"}] if ttft is not None else []},
        {"id": "cite", "title": "Check citations", "kind": "local",
         "what": "Adds a citation only where a source clearly supports an uncited sentence, then matches each "
                 "citation to its passage for the Evidence view.",
         "model": None, "status": "ok" if answer else "skipped", "ms": None, "note": "",
         "metrics": [{"label": "cited sources", "value": len(cited & set(num.values()))},
                     {"label": "repaired", "value": repaired}, {"label": "evidence cards", "value": evidence}]},
        {"id": "followups", "title": "Suggest follow-ups", "kind": "nvidia" if fol.get("model") else "local",
         "what": "Proposes related questions to ask next.",
         "model": model_name(fol.get("model")), "status": fol.get("status", "skipped"), "ms": None,
         "note": fol.get("note", ""), "metrics": []},
    ]

    ranked = []
    for i, p in enumerate(rank.get("ranked", [])[:8]):
        n = num.get(p["doc"])
        ranked.append({"rank": i + 1, "title": p["title"], "source": p["source"], "score": round(p["score"], 3),
                       "text": p["text"], "n": n, "cited": bool(n and n in cited)})

    nvidia_calls = sum([
        1 if plan.get("model") else 0,
        2 if dense.get("model") else 0,     # passages + query
        1 if rerank.get("model") else 0,
        len(ans.get("tried", [])),
        1 if fol.get("model") else 0,
    ])
    nvidia_ok = sum(1 for s in stages if s["kind"] == "nvidia" and s["status"] in ("ok", "backup"))
    nvidia_total = sum(1 for s in stages if s["kind"] == "nvidia")
    return {
        "v": 1,
        "total_ms": _ms(total), "ttft_ms": _ms(ttft),
        "queries": list(res.queries),
        "focus": search.get("focus"),
        "sources": [{"name": s["name"], "label": s["label"], "docs": s["docs"], "calls": s["calls"],
                     "ms": _r(s["ms"]), "error": (s["errors"] or [""])[0]} for s in search.get("sources", [])],
        "stages": stages,
        "ranked": ranked,
        "score_kind": rank.get("score_kind", "rrf"),
        "nvidia_calls": nvidia_calls,
        "nvidia_stages": {"ok": nvidia_ok, "total": nvidia_total},
    }


def count_repairs(before: str, after: str) -> int:
    """How many citations citation repair added."""
    return max(0, len(_CITE.findall(prose(after))) - len(_CITE.findall(prose(before))))
