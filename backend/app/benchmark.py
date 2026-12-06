"""Public scorecard: Prajna's own daily benchmark and NVIDIA health check, shown in the app.

The daily GitHub Actions run (`.github/workflows/daily.yml`) benchmarks 24 questions against the live
pipeline and probes every NVIDIA model, then commits the results to `backend/eval/results/`. Those bot
commits don't necessarily redeploy the server, so the scorecard reads the newest files straight from the
repository on GitHub (cached for 30 minutes) and falls back to the copies baked into the image.

Everything here is plain parsing and arithmetic: no model calls, tiny memory footprint.
"""
from __future__ import annotations

import csv
import io
import json
import logging
import os
import statistics
import time
from pathlib import Path

import httpx

log = logging.getLogger("prajna.benchmark")

EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"
RAW_BASE = "https://raw.githubusercontent.com/pateldixit28603/prajna-ai-search/main"
FILES = {
    "latest": "backend/eval/results/latest.json",
    "history": "backend/eval/results/history.csv",
    "nim": "backend/eval/results/nim_status.json",
    "questions": "backend/eval/questions.jsonl",
}
TTL = 1800.0

# metric key, label, what it measures, unit ("pct" = 0..1, "s" = seconds), higher_is_better
METRICS = [
    ("answer_accuracy", "Answer accuracy", "Expected facts appear in the answer", "pct", True),
    ("retrieval_recall", "Retrieval recall", "Expected facts appear in the sources found", "pct", True),
    ("citation_coverage", "Citation coverage", "Answer sentences that carry a [n] citation", "pct", True),
    ("citation_validity", "Citation validity", "Citations that point at a real source", "pct", True),
    ("faithfulness", "Faithfulness", "Cited sentences backed by the words of the cited passage", "pct", True),
    ("latency_p50", "Typical time", "Median time for a full answer, live API calls included", "s", False),
    ("latency_p95", "Slow-case time", "95th percentile time for a full answer", "s", False),
]
FOCUS_LABELS = {"wiki": "Encyclopedia", "academic": "Academic", "tech": "Tech news", "all": "All sources",
                "code": "Code"}
CHECK_GROUPS = {"chat": "model", "embed": "model", "rerank": "model", "image": "model",
                "source": "data", "research": "data", "facts": "data"}
MODEL_NAMES = {
    "nvidia/nemotron-3.5-lightning-30b-a3b": "Nemotron 3.5 Lightning (answers)",
    "nvidia/nemotron-3.5-bolt-e4b": "Nemotron 3.5 Bolt (planning, backup)",
    "nvidia/nemotron-3.5-embed-1b": "Nemotron 3.5 Embed 1B",
    "nvidia/nemotron-3.5-rerank-8b": "Nemotron 3.5 Rerank 8B",
    "black-forest-labs/flux.2-klein-4b": "FLUX.2 klein (images)",
    "google": "Google Gemini (images)",
}
CHECK_NAMES = {
    "research:openalex": "OpenAlex (research papers)", "source:arxiv": "arXiv", "source:stackoverflow": "Stack Overflow",
    "source:mdn": "MDN Web Docs", "facts:wikidata": "Wikidata (fact cards)", "factcheck:judge": "Fact-check",
    "compare:table": "Compare", "timeline:events": "Timeline", "agreement:matrix": "Source agreement",
    "build:html": "Build a website", "code:review": "Code review", "code:answer": "Code answers",
    "perspectives:map": "Perspective map", "debate:run": "Debate mode", "infographic:card": "Infographic",
}


def _f(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v else None          # drop NaN


def is_nvidia_mode(mode: str) -> bool:
    return "nvidia" in (mode or "").lower() and "no nvidia" not in (mode or "").lower()


def parse_history(text: str) -> list[dict]:
    """history.csv -> list of runs (oldest first). Malformed rows are skipped."""
    out = []
    for row in csv.DictReader(io.StringIO(text or "")):
        date = (row.get("date") or "").strip()
        if not date:
            continue
        point = {"date": date, "day": date[:10], "mode": (row.get("mode") or "").strip(),
                 "questions": int(_f(row.get("questions")) or 0)}
        point["nvidia"] = is_nvidia_mode(point["mode"])
        for key, *_ in METRICS:
            point[key] = _f(row.get(key))
        if point["answer_accuracy"] is None:
            continue
        out.append(point)
    return out


def parse_questions(text: str) -> dict[str, dict]:
    qs = {}
    for line in (text or "").splitlines():
        try:
            q = json.loads(line)
        except ValueError:
            continue
        if isinstance(q, dict) and q.get("id"):
            qs[str(q["id"])] = q
    return qs


def _round(v: float | None, unit: str) -> float | None:
    if v is None:
        return None
    return round(v, 4 if unit == "pct" else 2)


def metric_cards(summary: dict, history: list[dict]) -> list[dict]:
    """One card per metric: today's value, change since the previous comparable run, and a sparkline.

    "Comparable" = the same mode (NVIDIA vs extractive), so a key outage doesn't look like a regression trend.
    """
    nv = is_nvidia_mode(summary.get("mode", ""))
    same = [h for h in history if h["nvidia"] == nv]
    # the newest history row is normally today's run; compare against the one before it
    prev = None
    if same:
        last = same[-1]
        prev = same[-2] if (last["date"] == summary.get("date") and len(same) > 1) else (
            None if last["date"] == summary.get("date") else last)
    cards = []
    for key, label, what, unit, higher in METRICS:
        value = _f(summary.get(key))
        before = prev.get(key) if prev else None
        delta = None if value is None or before is None else value - before
        trend = "flat"
        if delta is not None:
            eps = 0.005 if unit == "pct" else 0.15
            if abs(delta) > eps:
                trend = "better" if (delta > 0) == higher else "worse"
        cards.append({"key": key, "label": label, "what": what, "unit": unit, "higher_is_better": higher,
                      "value": _round(value, unit), "previous": _round(before, unit),
                      "delta": _round(delta, unit), "trend": trend,
                      "spark": [_round(h[key], unit) for h in same[-30:] if h.get(key) is not None]})
    return cards


def question_rows(rows: list[dict], questions: dict[str, dict]) -> list[dict]:
    out = []
    for r in rows or []:
        qid = str(r.get("id", ""))
        q = questions.get(qid, {})
        base = {"id": qid, "question": str(r.get("question") or q.get("question") or qid)[:300],
                "focus": str(r.get("focus") or q.get("focus") or "all"),
                "expect": [str(e)[:80] for e in (q.get("expect") or [])][:6],
                # non-English test questions carry an English version, so the page itself stays in English
                "lang": str(q.get("lang") or "")[:30] or None, "english": str(q.get("en") or "")[:300] or None}
        if r.get("error"):
            out.append({**base, "status": "error", "issues": [str(r["error"])[:160]], "answer_hit": False,
                        "source_hit": False, "citation_coverage": None, "faithfulness": None,
                        "n_sources": 0, "latency": None, "nvidia": False, "rerank": False})
            continue
        cov, faith = _f(r.get("citation_coverage")), _f(r.get("faithfulness"))
        issues = []
        if not r.get("answer_hit"):
            issues.append("Expected facts missing from the answer")
        if not r.get("source_hit"):
            issues.append("Expected facts missing from the sources")
        if cov is not None and cov < 0.7:
            issues.append("Few sentences cited")
        if faith is not None and faith < 0.6:
            issues.append("Cited passages only partly back the sentences")
        if not r.get("nvidia"):
            issues.append("Written without the NVIDIA model")
        status = "fail" if not r.get("answer_hit") else ("weak" if issues else "pass")
        out.append({**base, "status": status, "issues": issues,
                    "answer_hit": bool(r.get("answer_hit")), "source_hit": bool(r.get("source_hit")),
                    "citation_coverage": _round(cov, "pct"), "faithfulness": _round(faith, "pct"),
                    "n_sources": int(_f(r.get("n_sources")) or 0), "latency": _round(_f(r.get("latency")), "s"),
                    "nvidia": bool(r.get("nvidia")), "rerank": bool(r.get("rerank"))})
    return out


def by_focus(rows: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(r["focus"], []).append(r)
    out = []
    for focus, rs in groups.items():
        ok = [r for r in rs if r["status"] != "error"]
        faith = [r["faithfulness"] for r in ok if r["faithfulness"] is not None]
        lat = [r["latency"] for r in ok if r["latency"] is not None]
        out.append({"focus": focus, "label": FOCUS_LABELS.get(focus, focus.title()), "questions": len(rs),
                    "answer_accuracy": round(sum(r["answer_hit"] for r in rs) / len(rs), 4),
                    "faithfulness": round(statistics.mean(faith), 4) if faith else None,
                    "latency_p50": round(statistics.median(lat), 2) if lat else None})
    return sorted(out, key=lambda g: -g["questions"])


def health_checks(nim: dict) -> dict:
    checks = []
    for r in (nim or {}).get("results", []) or []:
        name = str(r.get("check", ""))
        kind, _, target = name.partition(":")
        detail = str(r.get("detail", ""))
        off = (not r.get("ok")) and "not set" in detail.lower()
        if kind in ("embed", "rerank") and r.get("ok"):
            detail = "ready"                                  # the raw vectors/scores mean nothing to readers
        group = CHECK_GROUPS.get(kind, "feature")
        label = MODEL_NAMES.get(target, target) if group == "model" else CHECK_NAMES.get(name, name)
        checks.append({"check": name[:80], "group": group, "label": label[:80], "kind": kind[:20],
                       "status": "off" if off else ("ok" if r.get("ok") else "fail"), "detail": detail[:160]})
    counted = [c for c in checks if c["status"] != "off"]
    return {"date": str((nim or {}).get("date", ""))[:40], "checks": checks,
            "ok": sum(c["status"] == "ok" for c in counted), "total": len(counted)}


def streak(history: list[dict]) -> dict:
    """Consecutive most recent days whose last NVIDIA run had 100% answer accuracy."""
    last_per_day: dict[str, dict] = {}
    for h in history:
        if h["nvidia"]:
            last_per_day[h["day"]] = h
    days = sorted(last_per_day)
    n = 0
    for d in reversed(days):
        if (last_per_day[d]["answer_accuracy"] or 0) >= 0.9999:
            n += 1
        else:
            break
    return {"perfect_days": n, "days_tracked": len({h["day"] for h in history}), "runs": len(history),
            "first_day": history[0]["day"] if history else None}


def build_scorecard(latest: dict, history_text: str, nim: dict, questions_text: str) -> dict:
    summary = (latest or {}).get("summary") or {}
    history = parse_history(history_text)
    rows = question_rows((latest or {}).get("rows") or [], parse_questions(questions_text))
    counts = {k: sum(r["status"] == k for r in rows) for k in ("pass", "weak", "fail", "error")}
    return {
        "summary": {"date": str(summary.get("date", ""))[:40], "mode": str(summary.get("mode", ""))[:120],
                    "nvidia": is_nvidia_mode(summary.get("mode", "")),
                    "questions": int(_f(summary.get("questions")) or len(rows)),
                    "errors": int(_f(summary.get("errors")) or 0),
                    "avg_sources": _round(_f(summary.get("avg_sources")), "s")},
        "metrics": metric_cards(summary, history),
        "history": [{k: h[k] for k in ("date", "nvidia", *[m[0] for m in METRICS])} for h in history[-90:]],
        "questions": rows,
        "counts": counts,
        "focus": by_focus(rows),
        "health": health_checks(nim),
        "streak": streak(history),
    }


class BenchmarkService:
    """Fetches the newest result files from GitHub (cached) and falls back to the bundled copies."""

    def __init__(self, http: httpx.AsyncClient | None, raw_base: str | None = None, ttl: float = TTL,
                 local_dir: Path = EVAL_DIR):
        self.http = http
        self.raw_base = (os.getenv("BENCHMARK_RAW_BASE", RAW_BASE) if raw_base is None else raw_base).rstrip("/")
        self.ttl = ttl
        self.local_dir = local_dir
        self._cache: tuple[float, dict] | None = None

    def _local(self, key: str) -> str:
        rel = FILES[key].removeprefix("backend/eval/")
        p = self.local_dir / rel
        return p.read_text(encoding="utf-8") if p.exists() else ""

    async def _remote(self, key: str) -> str | None:
        if not self.http or not self.raw_base:
            return None
        try:
            r = await self.http.get(f"{self.raw_base}/{FILES[key]}", timeout=8.0)
            if r.status_code != 200 or len(r.content) > 2_000_000:
                return None
            text = r.text
            if key in ("latest", "nim"):
                json.loads(text)                      # only accept valid JSON
            return text
        except (httpx.HTTPError, ValueError) as e:
            log.info("benchmark: remote %s unavailable (%s)", key, type(e).__name__)
            return None

    async def scorecard(self, refresh: bool = False) -> dict:
        now = time.time()
        if self._cache and not refresh and now - self._cache[0] < self.ttl:
            return self._cache[1]
        texts, origin = {}, {}
        for key in FILES:
            remote = await self._remote(key)
            texts[key], origin[key] = (remote, "github") if remote is not None else (self._local(key), "bundled")
        try:
            latest = json.loads(texts["latest"] or "{}")
            nim = json.loads(texts["nim"] or "{}")
        except ValueError:
            latest, nim = {}, {}
        card = build_scorecard(latest, texts["history"], nim, texts["questions"])
        card["data_source"] = "github" if origin["latest"] == "github" else "bundled"
        card["fetched_at"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now))
        self._cache = (now, card)
        return card
