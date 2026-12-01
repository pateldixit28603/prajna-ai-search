import asyncio

import httpx
from fastapi.testclient import TestClient

from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.sources.base import err_label, polite_get
from app.store import ThreadStore
from app.timeline import (extractive_events, first_date_in, is_timeline_query, parse_date, timeline,
                          topic_of, year_in_text)
from conftest import DOCS, BrokenSource, FakeSource, make_settings

NVIDIA, CUDA, BANANA = DOCS


def test_parse_date_formats():
    assert parse_date("1993")["label"] == "1993"
    assert parse_date("1993-04")["label"] == "Apr 1993"
    d = parse_date("1993-04-05")
    assert d["label"] == "5 Apr 1993" and d["precision"] == "day" and d["sort"] == 19930405
    assert parse_date("April 5, 1993")["sort"] == 19930405
    assert parse_date("5th April 1993")["sort"] == 19930405
    assert parse_date("Sept 1969")["label"] == "Sep 1969"
    assert parse_date("c. 1450")["year"] == 1450
    assert parse_date(-221)["label"] == "221 BC"
    assert parse_date("221 BC")["sort"] < parse_date("1993")["sort"]
    assert parse_date("1993-13-40")["label"] == "1993"           # impossible month/day fall back to the year
    for bad in ("sometime", "", None, True, "0", "99999"):
        assert parse_date(bad) is None


def test_year_in_text_and_sentence_dates():
    assert year_in_text(1993, "It was founded in 1993 by Jensen Huang.")
    assert not year_in_text(1993, "Founded 19930 or 1,993 times.")
    assert year_in_text(-221, "unified China in 221 BC.")
    assert first_date_in("On July 20, 1969 Apollo 11 landed.")["sort"] == 19690720
    assert first_date_in("Launched in March 2023 after delays.")["label"] == "Mar 2023"
    assert first_date_in("It has 300 employees.") is None


def test_timeline_query_detection():
    assert is_timeline_query("History of the Internet")
    assert is_timeline_query("timeline of ISRO missions")
    assert is_timeline_query("When did India become a republic?")
    assert is_timeline_query("How did the smartphone evolve?")
    assert not is_timeline_query("What is CUDA?")
    assert topic_of("A brief history of the Internet?") == "the Internet"
    assert topic_of("Chandrayaan programme") == "Chandrayaan programme"


def test_timeline_with_nim(online_nv):
    s, nv = online_nv
    s.use_query_rewrite = False
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", [NVIDIA, CUDA])})
    out = asyncio.run(timeline(engine, "History of Nvidia", "wiki"))
    assert out["topic"] == "Nvidia" and out["nvidia"] and out["models"]["write"] == s.llm_model
    ev = {e["title"]: e for e in out["events"]}
    titles = [e["title"] for e in out["events"]]
    # sorted oldest first, bad date dropped, same-day duplicate ("Nvidia founded!") merged
    assert titles == ["Nvidia founded", "GeForce 256 launched", "CUDA released", "Something uncited"]
    assert ev["Nvidia founded"]["date"]["label"] == "5 Apr 1993" and ev["Nvidia founded"]["cites"] == [1]
    assert ev["Nvidia founded"]["status"] == "verified"            # 1993 is in passage [1]
    assert ev["GeForce 256 launched"]["status"] == "unverified"    # 1999 is not in passage [1]
    assert ev["Something uncited"]["status"] == "uncited"
    by_n = {it["n"]: it for it in out["evidence"]}
    assert "2006" in by_n[2]["passage"] and ev["CUDA released"]["status"] == "verified"
    assert out["stats"] == {"events": 4, "verified": 2, "unverified": 1, "uncited": 1, "from": "1993", "to": "2010"}
    assert "[88]" not in out["summary"] and by_n[1]["used"]


def test_timeline_without_nvidia_quotes_dated_sentences(offline_nv):
    s, nv = offline_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", [CUDA, NVIDIA, BANANA])})
    out = asyncio.run(timeline(engine, "Nvidia", "wiki"))
    assert not out["nvidia"] and "unavailable" in out["summary"]
    years = [e["date"]["year"] for e in out["events"]]
    assert years == sorted(years) and 1993 in years and 2006 in years
    assert all(e["status"] == "verified" and len(e["cites"]) == 1 for e in out["events"])
    assert not any("banana" in e["detail"].lower() for e in out["events"])


def test_extractive_skips_undated_and_future():
    items = [{"n": 1, "title": "T", "passage": "Nothing dated here at all, really. It will happen in 2999 maybe, people say."}]
    assert extractive_events(items) == []


def test_timeline_api(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", [NVIDIA, CUDA])})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "timeline" in c.get("/api/health").json()["features"]
        r = c.post("/api/timeline", json={"topic": "history of Nvidia", "focus": "wiki"})
        assert r.status_code == 200
        j = r.json()
        assert j["topic"] == "Nvidia" and j["events"] and j["evidence"][0]["url"].startswith("https://")
        assert c.post("/api/timeline", json={"topic": "x"}).status_code == 422
        assert c.post("/api/timeline", json={"topic": "Nvidia", "focus": "nope"}).status_code == 400


# ---- source robustness (OpenAlex / arXiv rate limits) ----------------------
def test_polite_get_retries_once_on_429():
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(429 if len(calls) == 1 else 200, json={"ok": True}, headers={"Retry-After": "0"})

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            return await polite_get(c, "https://x.test/", {}, {}, 5)
    assert asyncio.run(go()).json() == {"ok": True} and len(calls) == 2


def test_polite_get_gives_up_with_status_label():
    def handler(req):
        return httpx.Response(429)

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            await polite_get(c, "https://x.test/", {}, {}, 5, max_wait=0)
    try:
        asyncio.run(go())
    except httpx.HTTPStatusError as e:
        assert err_label(e) == "HTTP 429"
    else:
        raise AssertionError("expected HTTPStatusError")


def test_focus_falls_back_to_wikipedia_when_all_sources_fail(offline_nv):
    s, nv = offline_nv
    broken_a, broken_b = BrokenSource(), BrokenSource()
    broken_a.name = broken_a.label = "openalex"
    broken_b.name = broken_b.label = "arxiv"
    engine = AnswerEngine(s, nv, {"openalex": broken_a, "arxiv": broken_b,
                                  "wikipedia": FakeSource("wikipedia", [NVIDIA])})
    docs, warnings = asyncio.run(engine.gather(["nvidia"], "academic"))
    assert [d.title for d in docs] == ["NVIDIA"]
    assert any(w.startswith("fallback:") for w in warnings) and "openalex: ConnectError" in warnings


def test_openalex_sends_api_key():
    from app.sources.openalex import OpenAlexSource
    seen = {}

    def handler(req):
        seen.update(dict(req.url.params))
        return httpx.Response(200, json={"results": []})

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            await OpenAlexSource(c, "ua", mailto="me@x.org", api_key="k123").search("rag", 3)
    asyncio.run(go())
    assert seen["api_key"] == "k123" and seen["mailto"] == "me@x.org"
