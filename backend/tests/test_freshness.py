import asyncio
import datetime as dt
import json

import httpx
from fastapi.testclient import TestClient

from app.freshness import (age_label, band_of, date_sources, freshness, judge_statements, parse_date, parse_rating,
                           rule_sensitive, rule_volatility, summarize, wiki_edits, wiki_title)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource

TODAY = dt.date(2026, 12, 6)
SOURCES = [
    {"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
     "source": "wikipedia", "extra": {"edited": "2026-12-01T08:00:00Z"}},
    {"n": 2, "title": "Jensen_Huang", "url": "https://en.wikipedia.org/wiki/Jensen_Huang", "domain": "en.wikipedia.org",
     "source": "wikipedia", "extra": {}},
    {"n": 3, "title": "GPU paper", "url": "https://openalex.org/W1", "domain": "openalex.org", "source": "openalex",
     "published": "2019"},
    {"n": 4, "title": "Old HN thread", "url": "https://news.ycombinator.com/item?id=1", "domain": "news.ycombinator.com",
     "source": "hackernews", "published": "2021-03-02"},
]
ANSWER = ("Nvidia was founded in 1993 by Jensen Huang and two others [1]. "
          "Jensen Huang is the CEO of Nvidia today and leads the company [2]. "
          "The company's current CEO was praised in a 2021 thread on Hacker News [4]. "
          "GPUs became widely used for deep learning research [3].")
TURN = {"question": "Who is the CEO of Nvidia?", "answer": ANSWER, "sources": SOURCES, "meta": {},
        "created_at": dt.datetime(2026, 12, 5, tzinfo=dt.timezone.utc).timestamp()}


def test_parse_date_and_labels():
    assert parse_date("2026-12-01T08:00:00Z") == (dt.date(2026, 12, 1), "day")
    assert parse_date("2023") == (dt.date(2023, 12, 31), "year")
    assert parse_date("2024-02") == (dt.date(2024, 2, 29), "month")
    assert parse_date("sometime") is None and parse_date(None) is None and parse_date("2023-13-40") is None
    assert age_label(0) == "today" and age_label(1) == "yesterday" and age_label(5) == "5 days ago"
    assert age_label(20) == "2 weeks ago" and age_label(95) == "3 months ago" and age_label(400) == "1 year ago"
    assert age_label(800) == "2 years ago"
    assert band_of(3)[0] == "fresh" and band_of(200)[0] == "recent" and band_of(700)[0] == "aging" and band_of(4000)[0] == "old"


def test_date_sources_prefers_edit_date_and_handles_missing():
    rows = {r["n"]: r for r in date_sources(SOURCES, TODAY)}
    assert rows[1]["kind"] == "edited" and rows[1]["days"] == 5 and rows[1]["age"] == "5 days ago"
    assert rows[1]["display"] == "1 Dec 2026" and rows[1]["band"] == "fresh"
    assert rows[2]["date"] is None and rows[2]["days"] is None
    assert rows[3]["kind"] == "published" and rows[3]["display"] == "2019" and rows[3]["age"] == "in 2019"
    assert rows[4]["band"] == "old" or rows[4]["band"] == "aging"
    future = date_sources([{"n": 9, "published": "2027-05-01"}], TODAY)[0]
    assert future["days"] == 0


def test_rules():
    assert rule_volatility("What is the bitcoin price of today?") == "live"
    assert rule_volatility("Who is the CEO of Nvidia?") == "fast"
    assert rule_volatility("What is the population of India?") == "slow"
    assert rule_volatility("How does photosynthesis work?") == "stable"
    claims = [{"c": 1, "text": "Jensen Huang is the current CEO.", "cited": [1]},
              {"c": 2, "text": "It was founded in 1993.", "cited": [1]},
              {"c": 3, "text": "It has 36,000 employees as of 2025.", "cited": []}]
    assert set(rule_sensitive(claims, "fast")) == {1, 3}
    assert rule_sensitive(claims, "stable") == {}


def test_parse_rating_defensive():
    assert parse_rating("no json", 3) is None
    assert parse_rating('{"volatility": "weekly"}', 3) is None
    r = parse_rating('ok {"volatility": "FAST", "why": "x", "sensitive": [{"s": 2, "why": "y"}, {"s": 9}, {"s": "a"}, 1]}', 3)
    assert r["volatility"] == "fast" and r["sensitive"] == {2: "y", 1: ""}
    assert parse_rating('{"volatility": "stable", "sensitive": [{"s": 1}]}', 3)["sensitive"] == {}


def test_judge_and_summarize():
    dated = date_sources(SOURCES, TODAY)
    claims = [{"c": 1, "text": "CEO today", "cited": [1]}, {"c": 2, "text": "old figure", "cited": [4]},
              {"c": 3, "text": "no date", "cited": [2]}, {"c": 4, "text": "uncited", "cited": []},
              {"c": 5, "text": "not sensitive", "cited": [1]}]
    rows = judge_statements(claims, {1: "", 2: "", 3: "", 4: ""}, dated, 180)
    assert [r["status"] for r in rows] == ["current", "stale", "undated", "uncited"]
    assert rows[0]["newest"]["n"] == 1
    s = summarize("fast", rows, dated, dt.date(2026, 12, 5), TODAY)
    assert s["tone"] == "warn" and s["headline"] == "1 statement may be out of date"
    assert s["newest"]["n"] == 1 and s["oldest"]["n"] in (3, 4) and s["dated"] == 3 and s["total"] == 4
    assert s["counts"] == {"current": 1, "stale": 1, "undated": 1, "uncited": 1}
    assert summarize("stable", [], dated, None, TODAY)["tone"] == "good"
    old = summarize("fast", rows[:1], dated, dt.date(2026, 1, 1), TODAY)
    assert old["headline"].startswith("This answer is 11 months old")
    good = summarize("fast", rows[:1], dated, TODAY, TODAY)
    assert good["tone"] == "good" and "six months" in good["headline"]


def wiki_transport(calls):
    def handler(req: httpx.Request):
        calls.append(req)
        assert req.url.params["prop"] == "revisions"
        titles = req.url.params["titles"].split("|")
        return httpx.Response(200, json={"query": {
            "normalized": [{"from": "Jensen_Huang", "to": "Jensen Huang"}],
            "pages": [{"title": t.replace("_", " "), "revisions": [{"timestamp": "2026-11-20T00:00:00Z"}]} for t in titles]}})
    return httpx.MockTransport(handler)


def test_wiki_title_and_backfill():
    assert wiki_title("https://en.wikipedia.org/wiki/Taj_Mahal") == ("en.wikipedia.org", "Taj Mahal")
    assert wiki_title("https://hi.wikipedia.org/wiki/%E0%A4%A4%E0%A4%BE%E0%A4%9C") == ("hi.wikipedia.org", "ताज")
    assert wiki_title("https://openalex.org/W1") is None
    calls = []
    client = httpx.AsyncClient(transport=wiki_transport(calls))
    out = asyncio.run(wiki_edits(client, SOURCES, "ua"))
    assert out == {2: "2026-11-20T00:00:00Z"} and len(calls) == 1       # source 1 already has a date
    broken = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500)))
    assert asyncio.run(wiki_edits(broken, SOURCES, "ua")) == {}


def test_freshness_with_nim(online_nv):
    s, nv = online_nv
    calls = []
    out = asyncio.run(freshness(AnswerEngine(s, nv, {}), TURN, httpx.AsyncClient(transport=wiki_transport(calls)),
                                "ua", today=TODAY))
    assert out["mode"] == "nvidia" and out["model"] == s.llm_fast_model and out["volatility"] == "fast"
    assert out["label"] == "Changes within months" and out["answered"] == "2026-12-05"
    st = {x["c"]: x for x in out["statements"]}
    assert st[2]["status"] == "current" and st[2]["newest"]["n"] == 2 and st[2]["why"] == "Office holders change"
    assert st[3]["status"] == "stale" and st[3]["label"] == "Check for updates"
    assert out["tone"] == "warn" and not out["warnings"]
    assert {r["n"]: r["kind"] for r in out["sources"]}[2] == "edited"
    json.dumps(out)


def test_freshness_without_nvidia(tmp_path):
    from conftest import make_settings
    s = make_settings(tmp_path)
    out = asyncio.run(freshness(AnswerEngine(s, NvidiaClient(s), {}), TURN, None, today=TODAY))
    assert out["mode"] == "rules" and out["volatility"] == "fast" and "unavailable" in out["note"]
    assert any(x["status"] == "stale" for x in out["statements"])
    stable = asyncio.run(freshness(AnswerEngine(s, NvidiaClient(s), {}),
                                   {"question": "How does photosynthesis work?", "answer": "Plants use light [1].",
                                    "sources": [], "meta": {}}, None, today=TODAY))
    assert stable["volatility"] == "stable" and stable["statements"] == [] and stable["tone"] == "good"


def test_freshness_api_caches(tmp_path, online_nv):
    s, nv = online_nv
    s.data_dir = tmp_path
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "freshness" in c.get("/api/health").json()["features"]
        app.state.http = None            # no network in tests: skip the Wikipedia backfill
        c.post("/api/search", json={"query": "Who is the CEO of Nvidia?", "focus": "wiki"})
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/freshness", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["mode"] == "nvidia" and j["volatility"] == "fast" and not j["cached"] and j["answered"]
        assert c.post("/api/freshness", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/freshness", json={"turn_id": turn_id, "thread_id": "x"}).status_code == 404
