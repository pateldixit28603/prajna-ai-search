import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.mindmap import check_map, extractive_map, order_branches
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

TEXTS = {
    1: "Nvidia Corporation is an American technology company. It was founded in 1993 by Jensen Huang, "
       "Chris Malachowsky and Curtis Priem. It employs 29,600 people.",
    2: "CUDA is a parallel computing platform and programming model created by Nvidia in 2006.",
}

GOOD = {"center": "Nvidia", "branches": [
    {"label": "Founding", "facts": [
        {"text": "Founded in 1993", "cite": 1, "quote": "It was founded in 1993 by Jensen Huang"},
        {"text": "Founders include Jensen Huang", "cite": 1, "quote": "founded in 1993 by Jensen Huang, Chris Malachowsky"},
        {"text": "Founded in 1994", "cite": 1, "quote": "It was founded in 1994 by Jensen Huang"},       # wrong quote
        {"text": "Founded by Lisa Su", "cite": 1, "quote": "It was founded in 1993 by Jensen Huang"},     # not backed
    ]},
    {"label": "Software", "facts": [
        {"text": "CUDA launched in 2006", "cite": 2, "quote": "created by Nvidia in 2006"},
        {"text": "CUDA launched in 2006", "cite": 2, "quote": "created by Nvidia in 2006"},               # duplicate
        {"text": "Made up", "cite": 9, "quote": "nothing"},                                              # unknown source
    ]},
    {"label": "Empty", "facts": [{"text": "x", "cite": "nope"}]},
    {"label": "founding", "facts": [{"text": "Employs 29,600 people", "cite": 1, "quote": "It employs 29,600 people"}]},
    "junk",
]}


def test_check_map_keeps_only_proven_facts():
    out = check_map(GOOD, TEXTS)
    assert [b["label"] for b in out["branches"]] == ["Founding", "Software"]
    assert [f["text"] for f in out["branches"][0]["facts"]] == ["Founded in 1993", "Founders include Jensen Huang"]
    assert out["branches"][1]["facts"][0]["quote"] == "created by Nvidia in 2006"
    assert out["dropped"] == 6 and out["center"] == "Nvidia"
    # the quote returned is the passage's own text, not the model's copy
    assert out["branches"][0]["facts"][0]["quote"] in TEXTS[1]


def test_check_map_rejects_thin_or_broken_maps():
    one_branch = {"branches": [GOOD["branches"][0]]}
    assert check_map(one_branch, TEXTS) is None                     # one branch is not a map
    assert check_map({}, TEXTS) is None and check_map({"branches": "x"}, TEXTS) is None
    two_facts = {"branches": [{"label": "A", "facts": [GOOD["branches"][0]["facts"][0]]},
                              {"label": "B", "facts": [GOOD["branches"][1]["facts"][0]]}]}
    assert check_map(two_facts, TEXTS) is None                       # fewer than 3 proven facts


def test_order_branches_by_rerank():
    bs = [{"label": "a", "facts": []}, {"label": "b", "facts": []}, {"label": "c", "facts": []}]
    out = order_branches(bs, [-2.0, 4.0, 0.0])
    assert [b["label"] for b in out] == ["b", "c", "a"]
    assert out[0]["relevance"] == 98 and out[1]["relevance"] == 50 and out[2]["relevance"] == 12


def test_extractive_map_groups_sentences_by_source():
    turn = {"question": "What is Nvidia?", "answer": "Nvidia was founded in 1993 [1]. It employs 29,600 people [1].\n\n"
            "CUDA is a parallel computing platform from 2006 [2]. Uncited sentence here, nothing more."}
    srcs = [{"n": 1, "title": "Nvidia - Wikipedia", "domain": "en.wikipedia.org"}, {"n": 2, "title": "CUDA", "domain": "x"}]
    out = extractive_map(turn, srcs)
    assert out["center"] == "Nvidia"
    assert [b["label"] for b in out["branches"]] == ["Nvidia", "CUDA"]
    assert [f["text"] for f in out["branches"][0]["facts"]] == ["Nvidia was founded in 1993.", "It employs 29,600 people."]


def mindmap_transport(reply):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            if "mind map" in body["messages"][0]["content"]:
                return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})
        return base(req)
    return httpx.MockTransport(handler)


@pytest.mark.parametrize("ok", [True, False])
def test_mindmap_api(tmp_path, ok):
    s = make_settings(tmp_path, key="nvapi-test")
    # the fake search source's passages: use facts that are really in them
    reply = json.dumps({"center": "Nvidia", "branches": [
        {"label": "Founding", "facts": [
            {"text": "Founded in 1993", "cite": 1, "quote": "It was founded in 1993 by Jensen Huang"},
            {"text": "Co-founded by Curtis Priem", "cite": 1, "quote": "Chris Malachowsky and Curtis Priem"}]},
        {"label": "Company", "facts": [
            {"text": "Headquartered in Santa Clara", "cite": 1, "quote": "headquartered in Santa Clara, California"},
            {"text": "Invented fact", "cite": 1, "quote": "this sentence is not in any source"}]},
    ]}) if ok else "no json"
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=mindmap_transport(reply)))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "mindmap" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/mindmap", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["center"]
        for b in j["branches"]:
            for f in b["facts"]:
                assert f["cite"] in {x["n"] for x in j["sources"]}
        if ok:
            assert j["mode"] == "nvidia" and j["facts"] == 3 and j["model"] and j["rerank"]
            assert all("relevance" in b for b in j["branches"])
            assert c.post("/api/mindmap", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        else:
            assert j["mode"] == "extractive" and j["note"] and j["model"] is None
        assert c.post("/api/mindmap", json={"turn_id": 999, "thread_id": tid}).status_code == 404
        assert c.post("/api/mindmap", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
