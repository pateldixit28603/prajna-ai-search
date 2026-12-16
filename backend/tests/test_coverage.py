import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.coverage import (FOUND, assess, clean_aspects, coverage, fallback_aspects, focus_terms, lex, side_score,
                          status_of, stem, summarize)
from app.citecheck import answer_sentences
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

QUESTION = "Tell me about Nvidia"
ANSWER = ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
          "Its headquarters are in Santa Clara, California [2]. "
          "Nvidia's annual revenue grew very fast during the AI boom of recent years.")
PASSAGES = {
    "1": ["Nvidia Corporation was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky, and Curtis Priem."],
    "2": ["Nvidia is headquartered in Santa Clara, California. Nvidia sells GeForce graphics cards to gamers worldwide."],
}
SOURCES = [{"n": i, "title": f"Source {i}", "url": f"https://example.com/{i}", "domain": "example.com", "snippet": ""}
           for i in (1, 2)]
TURN = {"question": QUESTION, "answer": ANSWER, "sources": SOURCES,
        "meta": {"passages": PASSAGES, "queries": ["Nvidia founding history", "Nvidia headquarters location"]}}
ASPECTS = ["When was Nvidia founded?", "What products does Nvidia sell to gamers?",
           "How much revenue does Nvidia make?", "What are the main criticisms of Nvidia?"]


def test_text_helpers():
    assert stem("founded") == stem("founding") == stem("founders") == stem("founder") == "found"
    assert stem("leaders") == stem("lead") and stem("water") == "water"
    assert stem("criticisms") == stem("criticism")[:7]
    assert focus_terms("When was Nvidia founded?", QUESTION) == {"found"}          # the subject word is dropped
    assert focus_terms("Tell me about Nvidia?", QUESTION) == {"tell", "nvidia"}    # nothing left: keep all words
    assert lex({"found"}, "It was founded in 1993") == 1.0 and lex(set(), "x") == 0.0
    assert status_of(0.6, 0.6) == "answered" and status_of(0.2, 0.7) == "skipped"
    assert status_of(0.7, 0.1) == "unsourced" and status_of(0.1, 0.1) == "gap"
    assert side_score(None, None, 0.4) == 0.4
    assert side_score(-1.0, -1.0, 1.0) > side_score(-4.0, -1.0, 1.0)              # far below the question scores lower


def test_clean_aspects_drops_junk_and_duplicates():
    got, dropped = clean_aspects(["1. When was Nvidia founded", "When was Nvidia founded?", "", 42, "x" * 200,
                                  {"q": "Who founded Nvidia?"}, "a", "Where is Nvidia based?", "What does Nvidia make?",
                                  "Who runs Nvidia?", "How big is Nvidia?", "Is Nvidia profitable?"], QUESTION)
    assert got[0] == "When was Nvidia founded?" and got[1] == "Who founded Nvidia?"
    assert len(got) == 6 and dropped == 5
    assert fallback_aspects(TURN) == ["Tell me about Nvidia?", "Nvidia founding history?", "Nvidia headquarters location?"]


def test_assess_statuses_on_shared_words():
    passages = {int(k): v for k, v in PASSAGES.items()}
    items = assess(QUESTION, ASPECTS, answer_sentences(ANSWER), passages, None, None)
    by = {x["q"]: x for x in items}
    assert by["When was Nvidia founded?"]["status"] == "answered"
    a = by["When was Nvidia founded?"]
    assert a["answer"]["cites"] == [1] and a["source"]["n"] == 1 and "1993" in a["source"]["quote"]
    sk = by["What products does Nvidia sell to gamers?"]
    assert sk["status"] == "skipped" and sk["source"]["n"] == 2 and "GeForce" in sk["source"]["quote"]
    assert sk["answer"] is None
    assert by["How much revenue does Nvidia make?"]["status"] == "unsourced"
    assert by["What are the main criticisms of Nvidia?"]["status"] == "gap"
    s = summarize(items)
    assert s == {"answered": 1, "skipped": 1, "unsourced": 1, "gap": 1, "aspects": 4, "score": 38}
    assert summarize([])["score"] is None


def test_assess_uses_rerank_relative_to_question():
    passages = {1: ["Nvidia makes chips."], 2: ["Nvidia is a company."]}
    sents = [{"text": "Nvidia designs chips for computers and phones.", "cites": [1]}]
    # docs: passage 1, passage 2, answer sentence; question best = -1.0
    items = assess(QUESTION, ["Is Nvidia good?", "Why is Nvidia hated?"], sents, passages,
                   [[-1.0, -1.2, -1.1], [-5.0, -5.5, -5.2]], [-1.0, -1.3, -1.0])
    assert items[0]["rerank"] == -1.0 and items[0]["source_score"] > items[1]["source_score"]
    assert items[1]["status"] == "gap"


def nim(aspects_ok=True, rerank_ok=True):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/ranking"):
            if not rerank_ok:
                return httpx.Response(500)
            body = json.loads(req.content)
            q = focus_terms(body["query"]["text"], QUESTION)
            ranks = [{"index": i, "logit": -1.0 if lex(q, p["text"]) >= 0.5 else -5.0} for i, p in enumerate(body["passages"])]
            return httpx.Response(200, json={"rankings": ranks})
        if req.url.path.endswith("/chat/completions") and "COMPLETE, honest answer" in json.loads(req.content)["messages"][0]["content"]:
            if not aspects_ok:
                return httpx.Response(500)
            return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps({"aspects": ASPECTS})}}]})
        return base(req)
    return httpx.MockTransport(handler)


def test_coverage_modes(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim()))
    out = asyncio.run(coverage(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "nvidia" and out["rerank"] == s.rerank_model and out["warnings"] == []
    assert [x["q"] for x in out["items"]] == ASPECTS and out["model"]
    st = {x["q"]: x["status"] for x in out["items"]}
    assert st["When was Nvidia founded?"] == "answered" and st["What are the main criticisms of Nvidia?"] == "gap"
    assert st["What products does Nvidia sell to gamers?"] == "skipped"

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(aspects_ok=False, rerank_ok=False)))
    out = asyncio.run(coverage(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "lexical" and len(out["warnings"]) == 2 and out["items"][0]["q"] == "Tell me about Nvidia?"

    off = make_settings(tmp_path)
    out = asyncio.run(coverage(SimpleNamespace(nv=NvidiaClient(off), s=off), TURN))
    assert out["mode"] == "lexical" and "not configured" in out["warnings"][0] and out["summary"]["aspects"] == 3
    assert FOUND == out["threshold"]


def test_coverage_api(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "coverage" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/coverage", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["mode"] == "nvidia" and len(j["items"]) == 3
        assert j["items"][0]["q"] == "When was Nvidia founded?" and j["items"][0]["status"] == "answered"
        assert c.post("/api/coverage", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/coverage", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
