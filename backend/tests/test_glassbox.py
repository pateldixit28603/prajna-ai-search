import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.glassbox import build_trace, count_repairs, model_name
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, BrokenSource, FakeSource, make_settings


def stage(tr, sid):
    return next(s for s in tr["stages"] if s["id"] == sid)


def test_model_names():
    assert model_name("nvidia/nemotron-3.5-bolt-e4b") == "Nemotron 3.5 Bolt"
    assert model_name("acme/some-new-model") == "some-new-model"
    assert model_name(None) is None
    assert count_repairs("a [1]. b.", "a [1]. b [2].") == 1
    assert count_repairs("a [1].", "a [1].") == 0


@pytest.mark.asyncio
async def test_trace_nvidia_path(online_nv, docs):
    s, nv = online_nv
    eng = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", docs), "arxiv": BrokenSource()})
    res = await eng.retrieve("When was Nvidia founded?", "all", [])
    answer = "".join([t async for t in eng.answer_stream(res, [])])
    await eng.followups("When was Nvidia founded?", answer, res)
    tr = build_trace(res, answer, ttft=0.4, total=2.0, repaired=0, evidence=1)
    json.dumps(tr)                                            # JSON-safe for SSE + storage

    assert [x["id"] for x in tr["stages"]] == ["plan", "search", "bm25", "embed", "rerank", "select",
                                               "answer", "cite", "followups"]
    assert stage(tr, "plan")["model"] == "Nemotron 3.5 Bolt" and stage(tr, "plan")["status"] == "ok"
    assert tr["queries"] == ["nvidia founding year"]
    assert stage(tr, "embed")["model"] == "Nemotron 3.5 Embed 1B" and stage(tr, "embed")["status"] == "ok"
    assert stage(tr, "rerank")["model"] == "Nemotron 3.5 Rerank 8B" and stage(tr, "rerank")["status"] == "ok"
    assert stage(tr, "answer")["model"] == "Nemotron 3.5 Lightning" and stage(tr, "answer")["status"] == "ok"
    assert stage(tr, "followups")["status"] == "ok"
    # per-source stats: the broken source is reported, not hidden
    srcs = {x["name"]: x for x in tr["sources"]}
    assert srcs["wikipedia"]["docs"] > 0 and srcs["arxiv"]["docs"] == 0 and srcs["arxiv"]["error"]
    assert stage(tr, "search")["status"] == "partial" and "broken" in stage(tr, "search")["note"]
    # reranker's top passage is the founding sentence, mapped to citation [1] and marked as cited
    assert tr["score_kind"] == "rerank"
    top = tr["ranked"][0]
    assert top["score"] == 5.0 and top["n"] == 1 and top["cited"] is True
    assert tr["nvidia_calls"] == 6                            # plan + 2 embed + rerank + answer + follow-ups
    assert tr["nvidia_stages"] == {"ok": 5, "total": 5}
    assert tr["ttft_ms"] == 400.0 and tr["total_ms"] == 2000.0


@pytest.mark.asyncio
async def test_trace_offline_shows_fallbacks(offline_nv, docs):
    s, nv = offline_nv
    eng = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", docs)})
    res = await eng.retrieve("When was Nvidia founded?", "wiki", [])
    answer = "".join([t async for t in eng.answer_stream(res, [])])
    await eng.followups("q", answer, res)
    tr = build_trace(res, answer)
    assert stage(tr, "plan")["status"] == "skipped" and "NVIDIA" in stage(tr, "plan")["note"]
    assert stage(tr, "embed")["status"] == "skipped" and stage(tr, "rerank")["status"] == "skipped"
    assert stage(tr, "answer")["status"] == "extractive"
    assert tr["score_kind"] == "rrf" and tr["nvidia_calls"] == 0
    assert tr["ranked"] and tr["ranked"][0]["title"]


@pytest.mark.asyncio
async def test_trace_records_backup_model(online_nv, docs):
    s, nv = online_nv
    eng = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", docs)})
    res = await eng.retrieve("When was Nvidia founded?", "wiki", [])
    real = nv.chat_stream

    async def flaky(messages, model=None, **kw):
        if model == s.llm_model:
            raise httpx.ReadTimeout("")
        async for t in real(messages, model=model, **kw):
            yield t

    nv.chat_stream = flaky
    answer = "".join([t async for t in eng.answer_stream(res, [])])
    tr = build_trace(res, answer)
    a = stage(tr, "answer")
    assert a["status"] == "backup" and a["model"] == "Nemotron 3.5 Bolt"
    assert "ReadTimeout" in a["note"] and "backup" in a["note"]
    assert tr["nvidia_calls"] == 1 + 2 + 1 + 2               # both answer attempts counted


@pytest.mark.asyncio
async def test_trace_when_rerank_fails(online_nv, docs):
    s, nv = online_nv

    async def boom(*a, **kw):
        raise httpx.ConnectError("down")

    nv.rerank = boom
    eng = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", docs)})
    res = await eng.retrieve("When was Nvidia founded?", "wiki", [])
    tr = build_trace(res, "")
    r = stage(tr, "rerank")
    assert r["status"] == "fallback" and "ConnectError" in r["note"]
    assert tr["score_kind"] == "rrf"


def test_search_stream_emits_trace_and_stores_it(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "glassbox" in c.get("/api/health").json()["features"]
        r = c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"})
        ev = [json.loads(l[5:]) for l in r.text.splitlines() if l.startswith("data:")]
        types = [e["type"] for e in ev]
        assert "trace" in types and types.index("trace") < types.index("done")
        tr = next(e for e in ev if e["type"] == "trace")["trace"]
        assert len(tr["stages"]) == 9 and tr["total_ms"] > 0
        assert stage(tr, "cite")["metrics"][2]["value"] >= 1     # evidence cards counted
        thread = c.get(f"/api/threads/{ev[-1]['thread_id']}").json()
        assert thread["turns"][0]["meta"]["trace"]["stages"][0]["id"] == "plan"
