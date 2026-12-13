import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.citecheck import (answer_sentences, assess, citecheck, missing_numbers, overlap, score_source, sigmoid,
                           source_passages, summarize, verdict)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

ANSWER = ("## Overview\n"
          "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1].\n"
          "Its headquarters are in Santa Clara, California [2].\n"
          "The company makes graphics processing units for gaming and AI [2][3].\n"
          "Nvidia had about 36,000 employees in 2024 [1].\n"
          "Many people consider it the most important chip company of the decade.\n"
          "Key products:\n"
          "- **GeForce** graphics cards are sold to gamers worldwide [3].")

PASSAGES = {
    "1": ["Nvidia Corporation was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky, and Curtis Priem. "
          "The company designs GPUs."],
    "2": ["Nvidia is headquartered in Santa Clara, California. It is a software and fabless company."],
    "3": ["GeForce is a brand of graphics processing units designed by Nvidia and marketed for gaming. "
          "Nvidia had 36,000 employees as of 2024."],
}
SOURCES = [{"n": i, "title": f"Source {i}", "url": f"https://example.com/{i}", "domain": "example.com", "snippet": ""}
           for i in (1, 2, 3)]
TURN = {"question": "Tell me about Nvidia", "answer": ANSWER, "sources": SOURCES, "meta": {"passages": PASSAGES}}


def test_answer_sentences_strip_markdown_and_skip_headings():
    ss = answer_sentences(ANSWER)
    texts = [s["text"] for s in ss]
    assert "Overview" not in texts and "Key products:" not in texts
    assert texts[0].startswith("Nvidia was founded in 1993") and ss[0]["cites"] == [1]
    assert ss[2]["cites"] == [2, 3]
    assert any(t.startswith("Many people consider") and s["cites"] == [] for t, s in zip(texts, ss))
    assert texts[-1] == "GeForce graphics cards are sold to gamers worldwide."
    assert answer_sentences("```py\nx = a[1]\n```\nShort.") == []                # code is not prose, short uncited skipped


def test_numbers_and_overlap():
    assert missing_numbers("Founded in 1993 with 3 people", ["founded in 1993"]) == []
    assert missing_numbers("about 36,000 employees in 2024", ["36000 staff as of 2023"]) == ["2024"]
    o, quote = overlap("Its headquarters are in Santa Clara, California", PASSAGES["2"][0])
    assert o > 0.6 and quote.startswith("Nvidia is headquartered")
    assert sigmoid(float("-inf")) == 0.0 and round(sigmoid(0), 2) == 0.5
    assert verdict(0.8, []) == "backed" and verdict(0.8, ["2024"]) == "partial" and verdict(0.1, []) == "weak"


def test_score_source_uses_rerank_when_given():
    lex = score_source("Nvidia was founded in 1993 by Jensen Huang", PASSAGES["1"], None)
    nv = score_source("Nvidia was founded in 1993 by Jensen Huang", PASSAGES["1"], [6.0])
    assert lex["rerank"] is None and nv["rerank"] > 0.99 and nv["verdict"] == "backed"
    weak = score_source("Nvidia was founded in 1993 by Jensen Huang", PASSAGES["2"], [-6.0])
    assert weak["verdict"] == "weak" and weak["missing"] == ["1993"]


def test_assess_finds_wrong_citation_and_suggests_better_source():
    passages = {int(k): v for k, v in PASSAGES.items()}
    items = assess(answer_sentences(ANSWER), passages, None)
    by = {x["text"][:20]: x for x in items}
    assert by["Nvidia was founded i"]["verdict"] == "backed"
    emp = by["Nvidia had about 36,"]                       # cited [1], but the number is only in [3]
    assert emp["verdict"] != "backed" and emp["cites"][0]["missing"] == ["36,000", "2024"]
    assert emp["better"] and emp["better"]["n"] == 3
    unc = by["Many people consider"]
    assert unc["verdict"] == "uncited" and unc["score"] is None
    s = summarize(items)
    assert s["sentences"] == len(items) and s["uncited"] == 1 and s["better"] >= 1
    assert s["citations"] == 6 and 0 <= s["score"] <= 100


def rerank_nim():
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/ranking"):
            body = json.loads(req.content)
            q = set(body["query"]["text"].lower().split())
            ranks = [{"index": i, "logit": 3.0 if len(q & set(p["text"].lower().split())) >= 4 else -4.0}
                     for i, p in enumerate(body["passages"])]
            return httpx.Response(200, json={"rankings": ranks})
        return base(req)
    return httpx.MockTransport(handler)


def test_citecheck_with_and_without_nvidia(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=rerank_nim()))
    out = asyncio.run(citecheck(SimpleNamespace(nv=nv, s=s), TURN))
    assert out["mode"] == "nvidia" and out["model"] == s.rerank_model and out["warnings"] == []
    assert out["items"][0]["cites"][0]["rerank"] > 0.9
    assert out["summary"]["backed"] >= 3 and [x["n"] for x in out["sources"]] == [1, 2, 3]

    down = NvidiaClient(s, client=httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))))
    out = asyncio.run(citecheck(SimpleNamespace(nv=down, s=s), TURN))
    assert out["mode"] == "extractive" and "word overlap" in out["warnings"][0] and out["items"]

    off = make_settings(tmp_path)
    out = asyncio.run(citecheck(SimpleNamespace(nv=NvidiaClient(off), s=off), TURN))
    assert out["mode"] == "extractive" and "not configured" in out["warnings"][0]
    assert source_passages({"sources": SOURCES, "meta": {}}) == {}         # no stored text, no snippet: nothing to check


def test_citecheck_api(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "citecheck" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/citecheck", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["items"] and j["items"][0]["cites"][0]["n"] == 1
        assert j["mode"] == "nvidia" and j["summary"]["citations"] >= 1
        assert c.post("/api/citecheck", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/citecheck", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
        assert c.post("/api/citecheck", json={"turn_id": 999, "thread_id": tid}).status_code == 404


def test_calibrated_on_live_rerank_logits():
    """Logits as Rerank 8B gave them in the 2026-12-12 daily check: the right passage -1.15, a wrong one -2.3."""
    passages = {1: ["Nvidia Corporation is an American technology company. It was founded on April 5, 1993, by Jensen Huang, "
                    "Chris Malachowsky, and Curtis Priem, who wanted to build graphics chips."],
                2: ["Santa Clara is a city in Santa Clara County, California. It is home to the headquarters of Nvidia, "
                    "Intel and other technology companies."]}
    sents = answer_sentences("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                             "Nvidia is headquartered in Santa Clara, California [1].")
    items = assess(sents, passages, [{1: [-1.15], 2: [-4.0]}, {1: [-2.3], 2: [-0.6]}])
    assert items[0]["verdict"] == "backed"
    assert items[1]["verdict"] == "weak" and items[1]["better"]["n"] == 2
    # a typical live sentence: cited passage is the best match but the logit is low (-2.6), half the words shared
    mid = score_source("The company was started to build chips for gaming", ["Nvidia was founded to make graphics chips for PC games."], [-2.6])
    assert mid["verdict"] in ("backed", "partial")
