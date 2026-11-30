"""Compare mode: "A vs B" becomes a side-by-side table where every cell is cited.

   A, B ──► the normal retrieval pipeline runs for each side in parallel (Nemotron Bolt plans
            queries, open sources are searched, Embed 1B + Rerank 8B pick the best passages)
        ──► the top passages of both sides are numbered into one evidence list
        ──► Nemotron Lightning (Bolt as backup) fills a comparison table as JSON: 4-7 aspects,
            one short cell per side, each cell cited with [n]
        ──► checked here in code: invented citation numbers are removed, and every cell is marked
            cited / uncited / not in sources, so the UI can show how well grounded the table is

If NVIDIA is unavailable (or the reply is unusable), the table falls back to the best passage per
side, quoted with its citation, and says so.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

from . import lang as L
from .factcheck import pick_evidence

log = logging.getLogger("prajna.compare")

PER_SIDE = 5          # evidence passages per side
MAX_ROWS = 7
MISSING = re.compile(r"^\s*(not (?:in|found in|stated in|mentioned in) (?:the )?sources?|n/?a|unknown|—|-)\s*\.?\s*$", re.I)
CITE = re.compile(r"\[(\d{1,2})\]")

# "compare X and Y", "difference between X and Y", "X vs Y", "X versus Y", "X compared to Y"
_LEAD = re.compile(r"^\s*(?:compare|comparison of|differences? between|what(?:'s| is) the difference between)\s+", re.I)
_VS = re.compile(r"\s+(?:vs\.?|versus|v\.|compared (?:to|with))\s+", re.I)
_AND = re.compile(r"\s+(?:and|with|to)\s+", re.I)

COMPARE_SYSTEM = """You build a side-by-side comparison table of two subjects, A and B, from numbered EVIDENCE passages (Wikipedia, research papers, tech news).
Rules:
- Pick ASPECTS_RULE.
- Each cell is one short factual phrase or sentence (max 22 words) about that side only.
- Cite every cell with the passage number(s) it comes from, like [3]. Use ONLY the passages, never your own knowledge.
- If the passages do not say anything for a cell, write exactly "Not in sources".
- "summary": 2-3 neutral sentences on the most important differences and similarities, cited with [n].
Return ONLY compact JSON, no commentary:
{"rows": [{"aspect": "What it is", "a": "... [1]", "b": "... [6]"}], "summary": "... [1][6]"}
LANG_RULE"""


def split_pair(text: str) -> tuple[str, str] | None:
    """'Rust vs Go' / 'compare Rust and Go' / 'difference between X and Y' -> ('Rust', 'Go')."""
    t = (text or "").strip().rstrip("?.! ")
    lead = _LEAD.match(t)
    body = t[lead.end():] if lead else t
    parts = _VS.split(body, maxsplit=1)
    if len(parts) != 2 and lead:
        parts = _AND.split(body, maxsplit=1)
    if len(parts) != 2:
        return None
    a, b = (re.sub(r"^(?:the|a|an)\s+", "", p.strip(" ,:;\"'"), flags=re.I) for p in parts)
    if not (1 <= len(a) <= 80 and 1 <= len(b) <= 80) or a.lower() == b.lower():
        return None
    return a, b


def build_evidence(res_a, res_b, per_side: int = PER_SIDE) -> list[dict]:
    """Top passages of each side as one numbered list (A first), each tagged with its side."""
    items: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for side, res in (("a", res_a), ("b", res_b)):
        for it in pick_evidence(res, limit=per_side * 2):
            key = (it["url"], it["passage"][:120])
            if key in seen:
                continue
            seen.add(key)
            items.append(it | {"side": side})
            if sum(1 for x in items if x["side"] == side) >= per_side:
                break
    for i, it in enumerate(items):
        it["n"] = i + 1
        it.pop("stance", None)
        it.pop("reason", None)
    return items


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_cites(text: str, n_items: int) -> str:
    """Drop citation numbers that point at no passage; tidy spacing left behind."""
    out = CITE.sub(lambda m: m.group(0) if 1 <= int(m.group(1)) <= n_items else "", text)
    return re.sub(r"\s+([.,;])", r"\1", re.sub(r"\s{2,}", " ", out)).strip()


def cell(text, n_items: int) -> dict:
    text = clean_cites(str(text or "").strip()[:400], n_items)
    cites = sorted({int(n) for n in CITE.findall(text)})
    plain = CITE.sub("", text).strip()
    if not plain or MISSING.match(plain):
        return {"text": "Not in sources", "cites": [], "status": "missing"}
    return {"text": text, "cites": cites, "status": "cited" if cites else "uncited"}


def parse_table(raw: str, n_items: int) -> tuple[list[dict], str] | None:
    """Model reply -> (rows, summary). None when the reply is unusable."""
    data = _json_from(raw)
    rows_in = data.get("rows")
    if not isinstance(rows_in, list):
        return None
    rows: list[dict] = []
    seen: set[str] = set()
    for r in rows_in:
        if not isinstance(r, dict):
            continue
        aspect = str(r.get("aspect", "")).strip()[:60]
        if not aspect or aspect.lower() in seen:
            continue
        seen.add(aspect.lower())
        a, b = cell(r.get("a"), n_items), cell(r.get("b"), n_items)
        if a["status"] == "missing" and b["status"] == "missing":
            continue
        rows.append({"aspect": aspect, "a": a, "b": b})
        if len(rows) >= MAX_ROWS:
            break
    if not rows:
        return None
    summary = data.get("summary") if isinstance(data.get("summary"), str) else ""
    return rows, clean_cites(summary[:1200], n_items)


def coverage(rows: list[dict]) -> dict:
    cells = [c for r in rows for c in (r["a"], r["b"])]
    return {"cited": sum(c["status"] == "cited" for c in cells),
            "uncited": sum(c["status"] == "uncited" for c in cells),
            "missing": sum(c["status"] == "missing" for c in cells), "total": len(cells)}


def _first_sentence(text: str, limit: int = 220) -> str:
    s = re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)[0]
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + "…"


def extractive_rows(items: list[dict]) -> list[dict]:
    """No model: quote the best two passages per side, each with its citation."""
    rows = []
    for k, aspect in enumerate(("Overview", "Also noted")):
        row = {"aspect": aspect}
        for side in ("a", "b"):
            mine = [it for it in items if it["side"] == side]
            if k < len(mine):
                it = mine[k]
                row[side] = {"text": f"{_first_sentence(it['passage'])} [{it['n']}]", "cites": [it["n"]], "status": "cited"}
            else:
                row[side] = {"text": "Not in sources", "cites": [], "status": "missing"}
        if row["a"]["status"] != "missing" or row["b"]["status"] != "missing":
            rows.append(row)
    return rows


async def write_table(engine, a: str, b: str, items: list[dict], aspects: list[str], lang: str | None):
    """Ask the NIM LLM to fill the table. Returns (rows, summary, model) or ([], "", "")."""
    if not items or not engine.nv.enabled:
        return [], "", ""
    names = {"a": a, "b": b}
    evidence = "\n\n".join(
        f"[{it['n']}] (about {names[it['side']]}) {it['title']} ({it['source']}"
        f"{', ' + it['published'] if it['published'] else ''})\n{it['passage']}" for it in items)
    aspects_rule = (f"these aspects, in this order: {', '.join(aspects)}" if aspects else
                    "4 to 6 aspects that matter most for comparing these two (for example: what it is, origin/date, "
                    "how it works, key numbers, strengths, typical use). Start with \"What it is\"")
    rule = L.language_instruction(lang).replace("whole answer", "table cells, aspect names and the summary")
    messages = [{"role": "system", "content": COMPARE_SYSTEM.replace("ASPECTS_RULE", aspects_rule).replace("LANG_RULE", rule)},
                {"role": "user", "content": f"A: {a}\nB: {b}\n\nEVIDENCE:\n{evidence}"}]
    s = engine.s
    for model in [s.llm_model] + [m for m in [s.llm_backup_model] if m and m != s.llm_model]:
        try:
            raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.1, max_tokens=1100),
                                         timeout=45)
        except Exception as e:
            log.warning("compare table failed on %s: %r", model, e)
            continue
        parsed = parse_table(raw, len(items))
        if parsed:
            return parsed[0], parsed[1], model
        log.warning("compare reply unusable on %s: %.200s", model, raw)
    return [], "", ""


async def compare(engine, a: str, b: str, focus: str = "all", lang: str | None = None,
                  aspects: list[str] | None = None) -> dict:
    t0 = time.perf_counter()
    a, b = a.strip(), b.strip()
    lang = lang or L.detect_language(f"{a} {b}")
    aspects = [x.strip()[:40] for x in (aspects or []) if x and x.strip()][:6]
    res_a, res_b = await asyncio.gather(engine.retrieve(a, focus, [], lang), engine.retrieve(b, focus, [], lang))
    items = build_evidence(res_a, res_b)
    t1 = time.perf_counter()
    rows, summary, model = await write_table(engine, a, b, items, aspects, lang)
    t2 = time.perf_counter()
    if not items:
        summary = "No relevant passages were found in the open sources. Try more specific names or another focus."
    elif not model:
        rows = extractive_rows(items)
        summary = ("The NVIDIA model is unavailable right now, so this table quotes the most relevant passage "
                   "for each side instead of a full comparison.")
    dense = bool(res_a.timings.get("dense") or res_b.timings.get("dense"))
    reranked = bool(res_a.timings.get("rerank") or res_b.timings.get("rerank"))
    return {
        "a": a, "b": b, "lang": lang, "focus": focus, "rows": rows, "summary": summary,
        "coverage": coverage(rows), "evidence": items, "nvidia": bool(model),
        "queries": {"a": res_a.queries, "b": res_b.queries},
        "sources": {"a": len(res_a.sources), "b": len(res_b.sources)},
        "warnings": sorted(set(res_a.warnings) | set(res_b.warnings)),
        "models": {"plan": engine.s.llm_fast_model if engine.nv.enabled else None,
                   "embed": engine.s.embed_model if dense else None,
                   "rerank": engine.s.rerank_model if reranked else None,
                   "write": model or None},
        "timings": {"retrieve": round(t1 - t0, 2), "write": round(t2 - t1, 2), "total": round(t2 - t0, 2)},
    }
