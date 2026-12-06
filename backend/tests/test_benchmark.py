import asyncio
import json

import httpx
from fastapi.testclient import TestClient

from app import benchmark as B
from app.main import app

HISTORY = """date,mode,questions,answer_accuracy,retrieval_recall,citation_coverage,citation_validity,faithfulness,latency_p50,latency_p95
2026-11-25 16:48 UTC,extractive (no NVIDIA key),20,0.700,0.900,0.950,0.950,0.950,1.065,1.266
2026-12-03 19:00 UTC,NVIDIA NIM (24/24 answers by the LLM),24,0.958,1.000,0.900,1.000,0.800,4.0,9.0
2026-12-04 19:50 UTC,NVIDIA NIM (24/24 answers by the LLM),24,1.000,1.000,0.911,1.000,0.777,3.754,8.782
bad row,,,,
2026-12-05 00:58 UTC,NVIDIA NIM (24/24 answers by the LLM),24,1.000,1.000,0.912,1.000,0.859,5.451,9.493
2026-12-05 19:21 UTC,NVIDIA NIM (24/24 answers by the LLM),24,1.000,1.000,0.878,1.000,0.879,3.599,7.733
"""
LATEST = {"summary": {"date": "2026-12-05 19:21 UTC", "questions": 4, "errors": 1,
                      "mode": "NVIDIA NIM (3/3 answers by the LLM)", "answer_accuracy": 1.0, "retrieval_recall": 1.0,
                      "citation_coverage": 0.878, "citation_validity": 1.0, "faithfulness": 0.879,
                      "avg_sources": 7.25, "latency_p50": 3.599, "latency_p95": 7.733},
          "rows": [
              {"id": "cuda", "focus": "wiki", "question": "What is CUDA?", "answer_hit": True, "source_hit": True,
               "n_sources": 5, "latency": 2.95, "nvidia": True, "rerank": True,
               "citation_coverage": 1.0, "citation_validity": 1.0, "faithfulness": 1.0},
              {"id": "tcp-udp", "focus": "wiki", "question": "TCP vs UDP?", "answer_hit": True, "source_hit": True,
               "n_sources": 8, "latency": 4.2, "nvidia": True, "rerank": True,
               "citation_coverage": 1.0, "citation_validity": 1.0, "faithfulness": 0.5},
              {"id": "rag", "focus": "all", "question": "What is RAG?", "answer_hit": False, "source_hit": True,
               "n_sources": 8, "latency": 3.5, "nvidia": True, "rerank": True,
               "citation_coverage": 0.6, "citation_validity": 1.0, "faithfulness": None},
              {"id": "boom", "error": "TimeoutError: x"},
          ]}
NIM = {"date": "2026-12-05 19:19 UTC", "key_present": True, "results": [
    {"check": "chat:nvidia/nemotron-3.5-lightning-30b-a3b", "ok": True, "detail": "ready"},
    {"check": "embed:nvidia/nemotron-3.5-embed-1b", "ok": True, "detail": "[[0.1, 0.2, 0.3"},
    {"check": "image:google", "ok": False, "detail": "GEMINI_API_KEY not set (Studio uses NVIDIA FLUX)"},
    {"check": "source:arxiv", "ok": False, "detail": "HTTP 503"},
    {"check": "debate:run", "ok": True, "detail": "Too close to call"},
]}
QUESTIONS = "\n".join(json.dumps(q) for q in [
    {"id": "cuda", "question": "What is CUDA?", "focus": "wiki", "expect": ["parallel", "GPU"]},
    {"id": "boom", "question": "Explodes?", "focus": "tech", "expect": ["x"]},
    {"id": "rag", "question": "RAG kya hai?", "focus": "all", "expect": ["retriev"], "lang": "Hinglish", "en": "What is RAG?"},
]) + "\nnot json\n"


def test_parse_history_skips_bad_rows_and_flags_mode():
    h = B.parse_history(HISTORY)
    assert len(h) == 5
    assert [p["nvidia"] for p in h] == [False, True, True, True, True]
    assert h[-1]["latency_p95"] == 7.733


def test_metric_cards_compare_with_previous_same_mode_run():
    cards = {c["key"]: c for c in B.metric_cards(LATEST["summary"], B.parse_history(HISTORY))}
    acc = cards["answer_accuracy"]
    assert acc["value"] == 1.0 and acc["previous"] == 1.0 and acc["trend"] == "flat"
    assert acc["spark"] == [0.958, 1.0, 1.0, 1.0]          # extractive run excluded
    cov = cards["citation_coverage"]
    assert cov["previous"] == 0.912 and cov["trend"] == "worse"
    lat = cards["latency_p50"]
    assert lat["delta"] < 0 and lat["trend"] == "better"   # lower latency is better
    assert lat["unit"] == "s" and not lat["higher_is_better"]


def test_metric_cards_when_latest_not_yet_in_history():
    s = dict(LATEST["summary"], date="2026-12-06 19:00 UTC", faithfulness=0.95)
    cards = {c["key"]: c for c in B.metric_cards(s, B.parse_history(HISTORY))}
    assert cards["faithfulness"]["previous"] == 0.879 and cards["faithfulness"]["trend"] == "better"


def test_question_rows_status_and_issues():
    rows = {r["id"]: r for r in B.question_rows(LATEST["rows"], B.parse_questions(QUESTIONS))}
    assert rows["cuda"]["status"] == "pass" and rows["cuda"]["expect"] == ["parallel", "GPU"]
    assert rows["tcp-udp"]["status"] == "weak" and "partly" in rows["tcp-udp"]["issues"][0]
    assert rows["rag"]["status"] == "fail" and "Few sentences cited" in rows["rag"]["issues"]
    assert rows["rag"]["lang"] == "Hinglish" and rows["rag"]["english"] == "What is RAG?"
    assert rows["cuda"]["lang"] is None and rows["cuda"]["english"] is None
    assert rows["boom"]["status"] == "error" and rows["boom"]["question"] == "Explodes?" and rows["boom"]["focus"] == "tech"


def test_health_checks_groups_and_not_configured():
    h = B.health_checks(NIM)
    st = {c["check"]: c for c in h["checks"]}
    assert st["image:google"]["status"] == "off"
    assert st["embed:nvidia/nemotron-3.5-embed-1b"]["detail"] == "ready"
    assert st["chat:nvidia/nemotron-3.5-lightning-30b-a3b"]["label"].startswith("Nemotron 3.5 Lightning")
    assert st["source:arxiv"]["group"] == "data" and st["source:arxiv"]["status"] == "fail"
    assert st["debate:run"]["group"] == "feature" and st["debate:run"]["label"] == "Debate mode"
    assert st["source:arxiv"]["label"] == "arXiv"
    assert (h["ok"], h["total"]) == (3, 4)                 # "not configured" isn't counted as a failure


def test_scorecard_streak_counts_and_focus():
    card = B.build_scorecard(LATEST, HISTORY, NIM, QUESTIONS)
    assert card["counts"] == {"pass": 1, "weak": 1, "fail": 1, "error": 1}
    assert card["streak"]["perfect_days"] == 2 and card["streak"]["days_tracked"] == 4
    wiki = next(f for f in card["focus"] if f["focus"] == "wiki")
    assert wiki["label"] == "Encyclopedia" and wiki["answer_accuracy"] == 1.0 and wiki["faithfulness"] == 0.75
    assert card["summary"]["nvidia"] is True
    assert card["history"][0]["nvidia"] is False


def test_service_prefers_github_and_falls_back_to_bundled(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "latest.json").write_text(json.dumps(LATEST))
    (tmp_path / "results" / "history.csv").write_text(HISTORY)
    (tmp_path / "results" / "nim_status.json").write_text(json.dumps(NIM))
    (tmp_path / "questions.jsonl").write_text(QUESTIONS)
    fresh = dict(LATEST, summary=dict(LATEST["summary"], date="2026-12-06 19:00 UTC"))
    calls = []

    def handler(req: httpx.Request):
        calls.append(req.url.path)
        if req.url.path.endswith("latest.json"):
            return httpx.Response(200, text=json.dumps(fresh))
        return httpx.Response(404)

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            svc = B.BenchmarkService(http, raw_base="https://raw.example/repo/main", local_dir=tmp_path)
            a = await svc.scorecard()
            b = await svc.scorecard()                    # cached: no new requests
            return a, b
    a, b = asyncio.run(go())
    assert a["data_source"] == "github" and a["summary"]["date"] == "2026-12-06 19:00 UTC"
    assert a["health"]["total"] == 4                     # nim_status came from the bundled copy
    assert len(calls) == 4 and a is b


def test_service_offline_uses_bundled_files(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "latest.json").write_text(json.dumps(LATEST))

    async def go():
        return await B.BenchmarkService(None, raw_base="", local_dir=tmp_path).scorecard()
    card = asyncio.run(go())
    assert card["data_source"] == "bundled" and card["summary"]["questions"] == 4
    assert card["history"] == [] and card["health"]["checks"] == []


def test_api_benchmark_endpoint_uses_bundled_results():
    app.state.benchmark = B.BenchmarkService(None, raw_base="")
    try:
        with TestClient(app) as c:
            r = c.get("/api/benchmark")
            assert r.status_code == 200
            d = r.json()
            assert d["summary"]["questions"] >= 20 and len(d["metrics"]) == 7 and d["questions"]
            assert "scorecard" in c.get("/api/health").json()["features"]
    finally:
        app.state.benchmark = None
