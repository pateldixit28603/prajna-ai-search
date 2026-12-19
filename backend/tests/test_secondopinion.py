import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.citecheck import answer_sentences
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.secondopinion import (candidates, clean_citations, compare, conflict, first_writer, second_opinion,
                               summarize)
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

FIRST = ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
         "The company is headquartered in Santa Clara, California [1]. "
         "Its CUDA platform was introduced in 2006 for general-purpose GPU computing [2]. "
         "Nvidia employs about 29,600 people worldwide [3].")
SECOND = ("Jensen Huang, Chris Malachowsky and Curtis Priem founded Nvidia in 1993 [1]. "
          "Nvidia has its headquarters in Santa Clara, California [1]. "
          "Nvidia employs about 36,000 people worldwide [3]. "
          "Nvidia's GPUs are widely used to train artificial intelligence models [2][9].")
TURN = {"question": "What is Nvidia?", "answer": FIRST,
        "sources": [{"n": i, "title": f"S{i}", "url": f"https://e.com/{i}", "domain": "e.com"} for i in (1, 2, 3)],
        "meta": {"lang": "en",
                 "passages": {"1": ["Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem. "
                                    "It is headquartered in Santa Clara, California."],
                              "2": ["CUDA was introduced in 2006. Nvidia GPUs are used to train AI models."],
                              "3": ["Nvidia had about 36,000 employees in 2024."]},
                 "trace": {"stages": [{"id": "plan", "model": "Nemotron 3.5 Bolt"},
                                      {"id": "answer", "model": "Nemotron 3.5 Lightning"}]}}}


def test_helpers():
    assert conflict("about 29,600 people", "about 36,000 people") == (["29600"], ["36000"])
    assert conflict("founded in 1993", "founded on April 5, 1993") is None
    assert conflict("founded in 1993", "based in California") is None
    assert conflict("about 29,600 people", "36,000 employees in 2025") == (["29600"], ["36000"])
    assert conflict("founded in 1993", "founded in 1994") == (["1993"], ["1994"])
    text, bad = clean_citations("A [1]. B [9][2].", {1, 2})
    assert bad == 1 and "[9]" not in text and "[2]" in text
    assert first_writer(TURN) == "Nemotron 3.5 Lightning" and first_writer({"meta": {}}) is None
    s = make_settings(".")
    got = candidates(s, "Nemotron 3.5 Lightning")
    assert got[0] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert "nvidia/nemotron-3.5-lightning-30b-a3b" not in got and "nvidia/nemotron-3.5-bolt-e4b" in got


def test_compare_statuses_by_words():
    pts, sec = compare(answer_sentences(FIRST), answer_sentences(SECOND))
    st = [p["status"] for p in pts]
    assert st == ["agree", "agree", "only_first", "differs"], pts
    assert pts[3]["numbers"] == {"first": ["29600"], "second": ["36000"]} and pts[3]["match"] == 2
    assert [x["status"] for x in sec] == ["agree", "agree", "differs", "only_second"]
    sm = summarize(pts, sec)
    assert sm["agree"] == 2 and sm["differs"] == 1 and sm["only_first"] == 1 and sm["only_second"] == 1
    assert sm["consensus"] == 50 and sm["verdict"] == "They differ on 1 point"


def test_rerank_decides_matches():
    first, second = answer_sentences(FIRST), answer_sentences(SECOND)
    # reranker: strong matches 0->0, 1->1, 3->2 (employees) and a topical but different 2->3 (CUDA vs AI training)
    hi = {(0, 0): 4.0, (1, 1): 4.0, (3, 2): 3.0, (2, 3): 2.0}
    logits = [[hi.get((i, j), -9.0) for j in range(len(second))] for i in range(len(first))]
    pts, sec = compare(first, second, logits)
    assert pts[0]["status"] == "agree" and pts[0]["rerank"] == 4.0 and pts[0]["score"] > 0.8
    assert pts[2]["status"] == "only_first"          # a reranker match alone, with almost no shared words, is not agreement
    assert pts[3]["status"] == "differs" and pts[3]["match"] == 2
    assert sec[3]["status"] == "only_second"


def nim(chat_ok=True, rerank_ok=True, seen=None):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/ranking"):
            if not rerank_ok:
                return httpx.Response(500)
            body = json.loads(req.content)
            q = body["query"]["text"]
            return httpx.Response(200, json={"rankings": [
                {"index": i, "logit": 3.0 if p["text"][:12] in SECOND and q.split()[0] in p["text"] else -6.0}
                for i, p in enumerate(body["passages"])]})
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            if "Search results" in body["messages"][-1]["content"] and not body.get("stream"):
                if seen is not None:
                    seen.append((body["model"], body["messages"][-1]["content"]))
                if not chat_ok:
                    return httpx.Response(500)
                return httpx.Response(200, json={"choices": [{"message": {"content": SECOND}}]})
        return base(req)
    return httpx.MockTransport(handler)


def test_second_opinion_modes(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    seen = []
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(seen=seen)))
    out = asyncio.run(second_opinion(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "partial" or out["mode"] == "nvidia"
    assert out["model"] == "nvidia/nemotron-3-ultra-550b-a55b" and out["model_name"] == "Nemotron 3 Ultra"
    assert out["first_model"] == "Nemotron 3.5 Lightning" and out["rerank"]
    assert seen[0][0] == "nvidia/nemotron-3-ultra-550b-a55b"
    assert "[1] S1" in seen[0][1] and "29,600" not in seen[0][1]          # same sources, never the first answer
    assert "[9]" not in out["answer"] and any("Removed 1 citation" in w for w in out["warnings"])
    assert out["summary"]["points"] == 4 and out["summary"]["second_points"] == 4
    assert any(p["status"] == "differs" for p in out["points"])

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(rerank_ok=False)))
    out = asyncio.run(second_opinion(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "partial" and any("reranker" in w for w in out["warnings"])

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(chat_ok=False)))
    out = asyncio.run(second_opinion(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "code" and out["model"] is None and out["answer"]
    assert any("No second NVIDIA model" in w for w in out["warnings"])

    off = make_settings(tmp_path)
    out = asyncio.run(second_opinion(SimpleNamespace(nv=NvidiaClient(off), s=off), TURN))
    assert out["mode"] == "code" and "not configured" in out["warnings"][0] and out["second"]

    bare = TURN | {"meta": {}, "sources": []}
    out = asyncio.run(second_opinion(SimpleNamespace(nv=NvidiaClient(off), s=off), bare))
    assert out["second"] == [] and out["summary"]["verdict"] == "No second answer"


def test_second_opinion_api(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "secondopinion" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/secondopinion", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["points"] and j["answer"] and "summary" in j
        assert c.post("/api/secondopinion", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404


def test_differs_when_same_source_but_few_shared_words():
    # 2026-12-18 daily check: "employs about 29,600 people [2]" vs "approximately 36,000 employees in 38 countries [2]"
    first = answer_sentences("Nvidia employs about 29,600 people [2].")
    second = answer_sentences("As of fiscal 2025, the company had approximately 36,000 employees in 38 countries [2].")
    pts, sec = compare(first, second, [[-2.13]])
    assert pts[0]["status"] == "differs" and pts[0]["numbers"]["second"] == ["36000", "38"]
    assert sec[0]["status"] == "differs"
    other = answer_sentences("As of fiscal 2025, the company had approximately 36,000 employees in 38 countries [5].")
    assert compare(first, other, [[-2.13]])[0][0]["status"] == "only_first"   # different source, few shared words
