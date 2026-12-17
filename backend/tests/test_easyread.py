import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.citecheck import answer_sentences
from app.easyread import (check, easyread, new_names, numbers, parse_sentences, plain_fallback, readability,
                          syllables)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

ANSWER = ("Nvidia Corporation, an American multinational technology company headquartered in Santa Clara, "
          "California, was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
          "It designs graphics processing units (GPUs), which are specialised processors that accelerate the "
          "rendering of images, and it later became dominant in artificial intelligence hardware [2]. "
          "Its CUDA platform, introduced in 2006, enabled general-purpose computation on GPUs [2][3].")
ORIG = answer_sentences(ANSWER)
TURN = {"question": "What is Nvidia?", "answer": ANSWER,
        "sources": [{"n": i, "title": f"S{i}", "url": f"https://e.com/{i}", "domain": "e.com"} for i in (1, 2, 3)],
        "meta": {}}
GOOD = [{"text": "Nvidia is a tech company in Santa Clara, California.", "from": [1]},
        {"text": "Jensen Huang, Chris Malachowsky and Curtis Priem started it in 1993.", "from": [1]},
        {"text": "It makes chips called GPUs that draw images fast.", "from": [2]},
        {"text": "In 2006 it brought out CUDA.", "from": [2]},                       # wrong trace: 2006 is in sentence 3
        {"text": "Nvidia is worth 3 trillion dollars.", "from": [1]},                 # invented number
        {"text": "Its rival AMD makes chips too.", "from": [2]},                      # invented name
        {"text": "Cats are nice pets.", "from": []}]                                  # nothing to trace


def test_reading_level_helpers():
    assert syllables("cat") == 1 and syllables("computer") == 3 and syllables("rendering") >= 2
    assert syllables("make") == 1 and syllables("") == 0
    hard = readability([o["text"] for o in ORIG], "en")
    easy = readability(["The cat sat on the mat.", "It was a big cat."], "en")
    assert hard["grade"] > 12 and hard["band"] == "Hard" and easy["grade"] < 3 and easy["band"] == "Easy"
    assert hard["long_words_pct"] > easy["long_words_pct"] == 0
    assert easy["words_per_sentence"] == 5.5
    hi = readability(["एनवीडिया एक कंपनी है।"], "hi")
    assert hi["grade"] is None and hi["words"] == 4


def test_checks_numbers_names_and_trace():
    assert numbers("In 1,993 and 2006.") == {"1993", "2006"}
    assert new_names("Its rival AMD makes chips.", ANSWER) == ["AMD"]
    assert new_names("Nvidia's GPUs are fast. California is sunny.", ANSWER) == []
    kept, removed = check(GOOD, ORIG)
    assert [x["text"] for x in kept] == [g["text"] for g in GOOD[:4]]
    assert kept[0]["from"] == [0] and kept[0]["cites"] == [1]
    assert kept[3]["from"] == [1, 2] and kept[3]["cites"] == [2, 3]          # the sentence holding 2006 joined the trace
    reasons = [r["reason"] for r in removed]
    assert "number" in reasons[0] and "3" in reasons[0]
    assert "AMD" in reasons[1] and "traced" in reasons[2]
    assert all(0 <= x["score"] <= 1 for x in kept)


def test_rerank_corrects_trace():
    raw = [{"text": "CUDA lets GPUs do general work.", "from": [1]}]
    kept, _ = check(raw, ORIG, [[-6.0, -4.0, 1.5]])
    assert kept[0]["from"] == [0, 2] and kept[0]["rerank"] == 1.5 and kept[0]["score"] > 0.5
    kept, _ = check(raw, ORIG, [[-1.0, -4.0, -0.5]])                        # not far better: trace kept as named
    assert kept[0]["from"] == [0]


def test_parse_cut_off_reply_and_fallback():
    full = json.dumps({"sentences": GOOD[:2]})
    assert parse_sentences("ok " + full) == GOOD[:2]
    cut = full[:full.index("Jensen") + 10]
    assert parse_sentences(cut) == [GOOD[0]]
    assert parse_sentences("nope") == []
    out = plain_fallback(ORIG, 15)
    assert len(out) > len(ORIG) and all("(" not in x["text"] for x in out)
    assert {k for x in out for k in x["from"]} == {0, 1, 2}
    assert all(x["text"][0].isupper() and x["text"].endswith(".") for x in out)


def nim(rewrite_ok=True, rerank_ok=True):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/ranking"):
            if not rerank_ok:
                return httpx.Response(500)
            body = json.loads(req.content)
            return httpx.Response(200, json={"rankings": [{"index": i, "logit": -1.0} for i, _ in enumerate(body["passages"])]})
        if req.url.path.endswith("/chat/completions") and "can read it easily" in json.loads(req.content)["messages"][0]["content"]:
            if not rewrite_ok:
                return httpx.Response(500)
            return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps({"sentences": GOOD})}}]})
        return base(req)
    return httpx.MockTransport(handler)


def test_easyread_modes(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim()))
    out = asyncio.run(easyread(SimpleNamespace(nv=nv, s=s), TURN, "child"))
    assert out["mode"] == "nvidia" and out["level"] == "child" and out["warnings"] == [] and out["model"]
    assert out["summary"]["sentences"] == 4 and out["summary"]["removed"] == 3 and out["left_out"] == []
    assert out["after"]["grade"] < out["before"]["grade"] and out["lang"] == "en"
    assert out["summary"]["kept"] == 3 == out["summary"]["points"]

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(rerank_ok=False)))
    out = asyncio.run(easyread(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "partial" and "reranker" in out["warnings"][0] and out["sentences"]

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(rewrite_ok=False)))
    out = asyncio.run(easyread(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "code" and "could not rewrite" in out["warnings"][0] and len(out["sentences"]) >= 3

    off = make_settings(tmp_path)
    out = asyncio.run(easyread(SimpleNamespace(nv=NvidiaClient(off), s=off), TURN, "bogus"))
    assert out["mode"] == "code" and out["level"] == "simple" and "not configured" in out["warnings"][0]


def test_easyread_api(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "easyread" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/easyread", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["sentences"] and j["original"] and j["level"] == "simple"
        assert c.post("/api/easyread", json={"turn_id": turn_id, "thread_id": tid, "level": "x"}).status_code == 400
        assert c.post("/api/easyread", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404


def test_too_hard_rewrite_is_retried(tmp_path):
    calls = []
    copied = [{"text": o["text"], "from": [k + 1]} for k, o in enumerate(ORIG)]       # a "rewrite" that copies the answer

    def handler(req: httpx.Request):
        if req.url.path.endswith("/ranking"):
            body = json.loads(req.content)
            return httpx.Response(200, json={"rankings": [{"index": i, "logit": -1.0} for i, _ in enumerate(body["passages"])]})
        user = json.loads(req.content)["messages"][1]["content"]
        calls.append("still too hard" in user)
        got = GOOD[:4] if "still too hard" in user else copied
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps({"sentences": got})}}]})

    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    out = asyncio.run(easyread(SimpleNamespace(nv=nv, s=s), TURN))
    assert calls == [False, True] and out["summary"]["sentences"] == 4
    assert out["after"]["grade"] < out["before"]["grade"] - 5
