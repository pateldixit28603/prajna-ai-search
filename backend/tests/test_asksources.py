"""Ask these sources: follow-ups answered only from the answer's own sources, every sentence checked in code."""
import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.asksources import ask_sources, quote_answer, rank, source_chunks, verify
from app.easyread import lex_share
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

SOURCES = [
    {"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
     "snippet": "Nvidia is an American technology company."},
    {"n": 2, "title": "CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org"},
]
FULL = {
    "1": "Nvidia Corporation is an American technology company. It was founded in 1993 by Jensen Huang, Chris "
         "Malachowsky and Curtis Priem. The company is headquartered in Santa Clara, California. Nvidia designs "
         "graphics processing units for gaming, data centers and professional visualization.",
    "2": "CUDA is a parallel computing platform and programming model created by Nvidia in 2006. It lets software "
         "developers use a GPU for general purpose processing. CUDA supports C, C++ and Fortran.",
}
TURN = {"question": "What is Nvidia?", "answer": "Nvidia is a chip company [1].", "sources": SOURCES,
        "meta": {"lang": "en", "fulltext": FULL}}


def engine(reply: str | None, rerank_ok: bool = True, calls: list | None = None):
    s = make_settings(".", key="nvapi-test")

    def handler(req: httpx.Request):
        body = json.loads(req.content)
        if req.url.path.endswith("/ranking"):
            if not rerank_ok:
                return httpx.Response(400, text='{"detail":"DEGRADED function cannot be invoked"}')
            q = body["query"]["text"]
            return httpx.Response(200, json={"rankings": [
                {"index": i, "logit": 2.0 if lex_share(q, p["text"]) >= 0.3 else -6.0} for i, p in enumerate(body["passages"])]})
        if calls is not None:
            calls.append(body["messages"][-1]["content"])
        if reply is None:
            return httpx.Response(500, text="boom")
        return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    return SimpleNamespace(nv=nv, s=s)


def test_chunks_use_stored_text_and_snippet():
    chunks = source_chunks(TURN)
    assert {c["n"] for c in chunks} == {1, 2}
    assert any("Santa Clara" in c["text"] for c in chunks)
    # older answers without fulltext fall back to the stored passages
    old = TURN | {"meta": {"passages": {"2": ["CUDA was created by Nvidia in 2006 for GPU computing."]}}}
    assert any(c["n"] == 2 and "2006" in c["text"] for c in source_chunks(old))


def test_rank_prefers_matching_chunk():
    top = rank("Where is Nvidia headquartered?", source_chunks(TURN))[0]
    assert top["n"] == 1 and top["score"] > 0


def test_verify_keeps_backed_and_drops_invented():
    chunks = source_chunks(TURN)
    kept, removed = verify(
        "Nvidia is headquartered in Santa Clara, California [1]. Nvidia employs 36,000 people in Santa Clara [1]. "
        "CUDA supports C, C++ and Fortran [2]. Bananas are the main export of Nvidia [2]. "
        "The sources don't say how many offices it has.", chunks, rank("x", chunks)[:6])
    assert [k["status"] for k in kept] == ["quoted", "quoted", "gap"]
    assert kept[0]["quote"].startswith("The company is headquartered")
    reasons = [r["reason"] for r in removed]
    assert any("36,000" in r for r in reasons) and any("doesn't say" in r for r in reasons)


def test_answered_with_nvidia():
    calls = []
    out = asyncio.run(ask_sources(engine("Nvidia is headquartered in Santa Clara, California [1].", calls=calls),
                                  TURN, "Where is Nvidia headquartered?"))
    assert out["verdict"] == "answered" and out["mode"] == "nvidia" and out["rerank"]
    assert out["sentences"][0]["n"] == 1 and out["used"][0]["title"] == "Nvidia" and not out["warnings"]
    assert "Santa Clara" in calls[0] and out["read"]["sources"] == 2


def test_not_in_sources():
    out = asyncio.run(ask_sources(engine("NOT_IN_SOURCES"), TURN, "Who is the CEO of Nvidia today?"))
    assert out["verdict"] == "not_found" and out["sentences"] == []
    # not one word of the question in the sources: no model call at all
    calls = []
    out = asyncio.run(ask_sources(engine("x [1].", calls=calls), TURN, "quantum banana smoothie"))
    assert out["verdict"] == "not_found" and calls == []


def test_partial_answer_and_fallbacks():
    out = asyncio.run(ask_sources(engine("CUDA was created by Nvidia in 2006 [2]. The sources don't say who led it."),
                                  TURN, "Who created CUDA and who led the project?"))
    assert out["verdict"] == "partial" and out["sentences"][-1]["status"] == "gap"
    # reranker down: still answered, with a readable warning
    out = asyncio.run(ask_sources(engine("CUDA was created by Nvidia in 2006 [2].", rerank_ok=False), TURN,
                                  "When was CUDA created?"))
    assert out["mode"] == "partial" and out["verdict"] == "answered" and "reranker not used" in out["warnings"][0]
    # model down: the best source sentence is quoted as it is
    out = asyncio.run(ask_sources(engine(None, rerank_ok=False), TURN, "When was CUDA created by Nvidia?"))
    assert out["mode"] == "code" and out["verdict"] == "answered" and "2006" in out["sentences"][0]["text"]
    assert quote_answer("", rank("", source_chunks(TURN))) == []


def test_ask_sources_api(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "asksources" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn = c.get(f"/api/threads/{tid}").json()["turns"][0]
        assert "fulltext" not in turn["meta"]               # source text stays on the server
        stored = app.state.store.get_turn(turn["id"])["meta"]["fulltext"]
        assert any("Santa Clara" in t for t in stored.values())
        r = c.post("/api/asksources", json={"turn_id": turn["id"], "thread_id": tid, "question": "Where is Nvidia based?"})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["verdict"] in ("answered", "partial", "not_found") and j["read"]["sources"] >= 1 and not j["cached"]
        assert c.post("/api/asksources", json={"turn_id": turn["id"], "thread_id": "other", "question": "x y"}).status_code == 404
        assert c.post("/api/asksources", json={"turn_id": turn["id"], "thread_id": tid, "question": ""}).status_code == 422
