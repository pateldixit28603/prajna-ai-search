import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.easyread import lex_share
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.sourcemix import find_echoes, group_voices, origin_of, shared_wording, source_mix
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

ANSWER = ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
          "CUDA was introduced in 2006 for general-purpose GPU computing [2][4]. "
          "Nvidia employs about 36,000 people around the world [3]. "
          "Nvidia sells the cheapest bananas in the whole world [3].")
PASSAGES = {
    "1": ["Nvidia Corporation is an American technology company. Nvidia was founded in 1993 by Jensen Huang, "
          "Chris Malachowsky and Curtis Priem. It is headquartered in Santa Clara, California."],
    "2": ["The CUDA platform was introduced in 2006 for general-purpose GPU computing on Nvidia hardware."],
    "3": ["Nvidia employs about 36,000 people around the world in more than 30 countries."],
    "4": ["We benchmark CUDA, introduced in 2006, for general-purpose GPU computing workloads in science."],
    "5": ["Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem. It is headquartered in "
          "Santa Clara, California. Read more tech news on our blog every day."],
    "6": ["In 1993 Jensen Huang, Curtis Priem and Chris Malachowsky started Nvidia, which was founded as a "
          "graphics chip maker."],
}
SOURCES = [
    {"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 2, "title": "CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 3, "title": "Nvidia workforce", "url": "https://en.wikipedia.org/wiki/Nvidia_people", "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 4, "title": "Benchmarking CUDA", "url": "https://arxiv.org/abs/1", "domain": "arxiv.org", "source": "arxiv",
     "authors": ["Ada Lovelace", "Alan Turing"], "published": "2021-04-02"},
    {"n": 5, "title": "Nvidia facts", "url": "https://www.techblog.co.uk/nvidia", "domain": "techblog.co.uk", "source": "web"},
    {"n": 6, "title": "एनवीडिया", "url": "https://hi.wikipedia.org/wiki/x", "domain": "hi.wikipedia.org", "source": "wikipedia"},
]
TURN = {"question": "What is Nvidia?", "answer": ANSWER, "sources": SOURCES, "meta": {"lang": "en", "passages": PASSAGES}}


def test_origins_and_echoes():
    assert origin_of(SOURCES[0]) == ("Encyclopedia", "wikipedia:en", "Wikipedia (English)")
    assert origin_of(SOURCES[5])[2] == "Wikipedia (Hindi)"
    assert origin_of(SOURCES[3]) == ("Research paper", "author:lovelace", "Ada Lovelace et al.")
    assert origin_of(SOURCES[4]) == ("News & web", "site:techblog.co.uk", "techblog.co.uk")
    assert origin_of({"source": "hackernews", "domain": "news.ycombinator.com", "url": "u"})[2] == "Hacker News discussion"
    assert origin_of({"source": "hackernews", "domain": "blog.rust-lang.org", "url": "u"})[1] == "site:rust-lang.org"
    texts = {int(k): v[0] for k, v in PASSAGES.items()}
    assert shared_wording(texts[1], texts[5]) >= 0.3 and shared_wording(texts[1], texts[6]) < 0.3
    echoes = find_echoes(texts, None)
    assert [(e["a"], e["b"], e["why"]) for e in echoes] == [(1, 5, "copied wording")]
    # an embedding cosine over the threshold is an echo too
    assert any(e["a"] == 2 and e["b"] == 4 for e in find_echoes(texts, {(2, 4): 0.97}))


def test_voices_grouping():
    srcs = []
    for s in SOURCES:
        kind, key, label = origin_of(s)
        srcs.append({"n": s["n"], "kind": kind, "origin": label, "origin_key": key})
    of, voices = group_voices(srcs, [{"a": 1, "b": 5}])
    assert len(voices) == 3
    big = voices[0]
    assert big["members"] == [1, 2, 3, 5] and "same publisher" in big["reason"] and "nearly the same" in big["reason"]
    assert of[1] == of[5] == of[2] and of[4] != of[1] and of[6] != of[1]


def test_source_mix_by_words():
    off = make_settings(".")
    out = asyncio.run(source_mix(SimpleNamespace(nv=NvidiaClient(off), s=off), TURN))
    assert out["mode"] == "code" and any("not configured" in w for w in out["warnings"])
    sm = out["summary"]
    assert sm["sources"] == 6 and sm["voices"] == 3 and sm["echoes"] == 1
    st = [p["status"] for p in out["points"]]
    assert st == ["corroborated", "corroborated", "single", "unbacked"], out["points"]
    p0 = out["points"][0]
    assert 6 in p0["extra"] and 5 in p0["extra"]          # backed by sources it doesn't cite
    assert sm["score"] == 50 and sm["verdict"] == "Partly corroborated"
    assert [k["kind"] for k in sm["kinds"]] == ["Encyclopedia", "Research paper", "News & web"]
    assert next(s for s in out["sources"] if s["n"] == 4)["year"] == 2021
    # one publisher only
    wiki = TURN | {"sources": SOURCES[:3], "meta": {"passages": {k: PASSAGES[k] for k in "123"}}}
    out = asyncio.run(source_mix(SimpleNamespace(nv=NvidiaClient(off), s=off), wiki))
    assert out["summary"]["voices"] == 1 and out["summary"]["verdict"].startswith("One voice: every source is Wikipedia")
    assert out["summary"]["corroborated"] == 0


def nim(embed_ok=True, rerank_ok=True):
    base = nim_transport().handler
    keys = ["Santa Clara", "CUDA platform", "36,000", "graphics chip maker", "We benchmark"]

    def handler(req: httpx.Request):
        body = json.loads(req.content or b"{}")
        if req.url.path.endswith("/embeddings"):
            if not embed_ok:
                return httpx.Response(500)
            vecs = [[1.0 if k in t else 0.0 for k in keys] + [0.01] for t in body["input"]]
            return httpx.Response(200, json={"data": [{"index": i, "embedding": v} for i, v in enumerate(vecs)]})
        if req.url.path.endswith("/ranking"):
            if not rerank_ok:
                return httpx.Response(500)
            q = body["query"]["text"]
            return httpx.Response(200, json={"rankings": [
                {"index": i, "logit": 3.0 if lex_share(q, p["text"]) >= 0.6 else -8.0} for i, p in enumerate(body["passages"])]})
        return base(req)
    return httpx.MockTransport(handler)


def test_source_mix_with_nvidia():
    s = make_settings(".", key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim()))
    out = asyncio.run(source_mix(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "nvidia" and out["embed"] and out["rerank"] and not out["warnings"]
    assert out["closest"][0]["a"] == 1 and out["closest"][0]["b"] == 5 and out["closest"][0]["cosine"] > 0.99
    assert out["summary"]["voices"] == 3
    assert [p["status"] for p in out["points"]] == ["corroborated", "corroborated", "single", "unbacked"]

    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim(embed_ok=False, rerank_ok=False)))
    out = asyncio.run(source_mix(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "code" and len(out["warnings"]) == 2 and out["summary"]["voices"] == 3


def test_source_mix_api(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "sourcemix" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/sourcemix", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["sources"] and j["voices"] and "summary" in j and j["points"]
        assert c.post("/api/sourcemix", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
