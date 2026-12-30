"""Interest: Wikimedia pageviews -> trend and spikes, and Wikipedia's Current events -> what happened on those days."""
import asyncio
from datetime import date, timedelta
from types import SimpleNamespace

import httpx

from app.interest import (InterestService, clean_whys, long_term, mentions, news_days, parse_current_events,
                          portal_title, spikes, summarize, threshold, trend)

TODAY = date(2026, 12, 29)

PORTAL = """{{Current events|year=2026|month=11|day=12|top=yes}}
<!-- All news items below this line -->
'''Business and economy'''
*[[Nvidia]]
**[[Jensen Huang]] announces he will step down as [[chief executive officer|CEO]] of Nvidia at the end of the year. [https://apnews.com/x (AP)] [https://reuters.com/y (''Reuters'')]
*The [[Bank of Japan]] raises its key [[interest rate]] to 1.25%. [https://nikkei.com/z (Nikkei)]
'''Science and technology'''
*[[Artificial intelligence]]
**Chipmaker NVIDIA reports record quarterly revenue of US$81 billion. [https://cnbc.com/a (CNBC)]
*[[SpaceX]] launches 24 [[Starlink]] satellites. [https://space.com/b (Space.com)]
"""


def _series(base=1000, spikes_at=None, n=90):
    start = TODAY - timedelta(days=n)
    out = []
    for i in range(n):
        v = base + (i % 7) * 20
        for at, val in (spikes_at or {}).items():
            if i == at:
                v = val
        out.append({"date": (start + timedelta(days=i)).isoformat(), "views": v})
    return out


def test_threshold_is_robust_and_has_a_floor():
    assert threshold([1000] * 80 + [50000]) >= 2200
    assert threshold([3] * 90) == 150                     # tiny article: a few extra readers is not a spike


def test_spikes_finds_bursts_and_merges_neighbours():
    s = _series(spikes_at={40: 12000, 41: 30000, 42: 9000, 70: 5000})
    out = spikes(s)
    assert [x["views"] for x in out] == [30000, 5000]         # 40-42 is one burst, peak on day 41
    first = out[0]
    assert first["start"] == s[40]["date"] and first["days"] == 3 and first["ratio"] > 25
    assert not first["ongoing"]
    assert spikes(_series()) == []                         # a flat line has no spike
    assert spikes(_series()[:10]) == []


def test_trend_verdicts():
    flat = _series()
    assert trend(flat)["verdict"] == "steady"
    hot = flat[:-7] + [{"date": d["date"], "views": 3500} for d in flat[-7:]]
    assert trend(hot)["verdict"] == "surging" and trend(hot)["ratio"] > 2
    cold = flat[:-7] + [{"date": d["date"], "views": 500} for d in flat[-7:]]
    assert trend(cold)["verdict"] == "cooling"
    assert trend(flat[:10])["verdict"] == "unknown"


def test_long_term_drops_the_running_month():
    months = [{"month": f"{y}-{m:02d}", "views": 100 * (y - 2023) + m} for y in (2024, 2025, 2026) for m in range(1, 13)]
    lt = long_term(months, TODAY)
    assert lt["months"][-1]["month"] == "2026-11"
    assert lt["peak"]["month"] == "2026-11"
    assert lt["year"] and lt["prev_year"] and lt["yoy"] > 0


def test_parse_current_events_and_mentions():
    items = parse_current_events(PORTAL, "2026-11-12")
    assert len(items) == 4                                  # topic lines are context, not items
    ceo = items[0]
    assert ceo["category"] == "Business and economy"
    assert ceo["text"].startswith("Jensen Huang announces he will step down as CEO of Nvidia")
    assert "[" not in ceo["text"] and "http" not in ceo["text"]
    assert [s["name"] for s in ceo["sources"]] == ["AP", "Reuters"]
    assert ceo["topics"] == ["Nvidia"]
    assert mentions(ceo, "Nvidia") == "topic"
    assert mentions(ceo, "Jensen Huang") == "links"
    assert mentions(items[2], "Nvidia") == "names"           # "NVIDIA" in the text, case ignored
    assert mentions(items[1], "Nvidia") is None
    assert mentions(items[3], "Space") is None                # whole words only
    assert mentions(items[3], "SpaceX (company)") == "names"  # disambiguation stripped


def test_portal_title_and_news_days():
    assert portal_title(date(2026, 11, 2)) == "Portal:Current events/2026 November 2"
    days = news_days({"start": "2026-11-09", "date": "2026-11-12"})
    assert days == [date(2026, 11, 8), date(2026, 11, 9), date(2026, 11, 11), date(2026, 11, 12)]
    assert news_days({"start": "2026-11-12", "date": "2026-11-12"}) == [date(2026, 11, 11), date(2026, 11, 12)]


def test_clean_whys_keeps_only_grounded_lines():
    ev = {1: {0: "2026-11-12", 1: "Jensen Huang announces he will step down as CEO of Nvidia.", 2: "Record revenue of US$81 billion."}}
    raw = {"spikes": [{"id": 1, "why": "Jensen Huang said he would step down as CEO.", "items": [1, 7]},
                      {"id": 2, "why": "Something", "items": [1]}]}
    out = clean_whys(raw, ev)
    assert out == {1: {"why": "Jensen Huang said he would step down as CEO.", "items": [1]}}
    assert clean_whys({"spikes": [{"id": 1, "why": "Revenue hit US$95 billion.", "items": [2]}]}, ev) == {}   # 95 not in item
    assert clean_whys({"spikes": [{"id": 1, "why": "No items cited.", "items": []}]}, ev) == {}
    assert clean_whys("nonsense", ev) == {}
    only_edit = {"spikes": [{"id": 1, "why": "Editors tidied the article.", "items": [2]}]}
    assert clean_whys(only_edit, ev, {1: {1}}) == {}                  # an edit note alone explains nothing
    assert clean_whys(only_edit, ev, {1: {2}})[1]["items"] == [2]


def test_summarize():
    assert summarize([])["verdict"] == "none"
    pg = lambda n, v, sp, views: {"n": n, "ok": True, "trend": {"verdict": v}, "spikes": sp, "views_90d": views}
    s = summarize([pg(1, "steady", [], 900), pg(2, "surging", [], 100)])
    assert s["verdict"] == "surging" and s["lead"] == 2
    s = summarize([pg(1, "steady", [{"date": "x"}], 900)])
    assert s["verdict"] == "spiked" and s["spikes"] == 1
    s = summarize([pg(1, "steady", [{"ratio": 60}], 900), pg(2, "rising", [], 100)])
    assert s["verdict"] == "spiked"                                   # a 60x burst beats a mild rise
    assert summarize([pg(1, "steady", [{"ratio": 3}], 900), pg(2, "rising", [], 100)])["verdict"] == "rising"


# ------------------------------------------------------------------------------------------ the service, mocked APIs
def wikimedia(fail_pageviews=False):
    seen = {"pv": 0, "portal": 0, "revs": 0}

    def handler(req: httpx.Request):
        url = str(req.url)
        if "wikimedia.org" in url:
            seen["pv"] += 1
            if fail_pageviews:
                return httpx.Response(404, json={"detail": "not found"})
            if "/daily/" in url:
                start = TODAY - timedelta(days=90)
                items = [{"timestamp": f"{start + timedelta(days=i):%Y%m%d}00",
                          "views": 300000 if i == 43 else 5000 + (i % 5) * 100} for i in range(90)]
                return httpx.Response(200, json={"items": items})
            items = [{"timestamp": f"{y}{m:02d}0100", "views": 150000 + y + m} for y in (2025, 2026) for m in range(1, 13)]
            return httpx.Response(200, json={"items": items})
        p = dict(req.url.params)
        if p.get("titles", "").startswith("Portal:"):
            seen["portal"] += 1
            pages = [{"title": t, "revisions": [{"slots": {"main": {"content": PORTAL if t.endswith("November 12") else ""}}}]}
                     for t in p["titles"].split("|")]
            return httpx.Response(200, json={"query": {"pages": pages}})
        seen["revs"] += 1
        revs = [{"revid": i, "timestamp": "2026-11-12T10:00:00Z", "comment": c}
                for i, c in enumerate(["/* Leadership */ Huang to step down as CEO", "rv vandalism", "copyedit"])]
        return httpx.Response(200, json={"query": {"pages": [{"title": "Nvidia", "revisions": revs}]}})

    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), seen


class FakeNV:
    enabled = True

    def __init__(self, rerank_fails=False):
        self.rerank_fails = rerank_fails
        self.prompts = []

    async def rerank(self, q, docs):
        if self.rerank_fails:
            raise RuntimeError("DEGRADED")
        return [3.0 if "step down" in d else -2.0 for d in docs]

    async def chat(self, msgs, **kw):
        self.prompts.append(msgs[1]["content"])
        return '{"spikes": [{"id": 1, "why": "Jensen Huang announced he would step down as CEO of Nvidia.", "items": [1]}]}'


def _engine(nv):
    return SimpleNamespace(nv=nv, s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b",
                                                     llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
                                                     llm_fast_model="nvidia/nemotron-3.5-bolt-e4b"))


def _turn():
    return {"question": "Tell me about Nvidia",
            "answer": "Nvidia designs GPUs [1]. It was founded in 1993 [1]. Transformers use attention [2].",
            "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
                         "source": "wikipedia"},
                        {"n": 2, "title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762",
                         "domain": "arxiv.org", "source": "arxiv"}]}


def test_service_reads_spike_and_explains_it():
    http, seen = wikimedia()
    nv = FakeNV()
    out = asyncio.run(InterestService(http, "test").interest(_engine(nv), _turn(), today=TODAY))
    assert out["mode"] == "nvidia" and out["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert out["warnings"] == []
    [p] = out["pages"]
    assert p["ok"] and p["title"] == "Nvidia" and len(p["daily"]) == 90
    assert p["daily"][-1]["date"] == "2026-12-28"            # yesterday: the newest day Wikimedia has
    assert p["months"][-1]["month"] == "2026-11"
    [sp] = p["spikes"]
    assert sp["date"] == "2026-11-12" and sp["ratio"] > 50
    assert sp["news"][0]["text"].startswith("Jensen Huang announces")   # ranked first by the reranker
    assert {it["match"] for it in sp["news"]} == {"topic", "names"}
    assert sp["why"].startswith("Jensen Huang announced") and sp["why_items"] == [1]
    assert sp["edits"]["count"] == 3 and sp["edits"]["notes"] == ["Leadership: Huang to step down as CEO"]
    assert len(sp["portal_urls"]) == 2 and "Current_events" in sp["portal_urls"][0]["url"]
    assert out["summary"]["verdict"] == "spiked" and out["news_found"]
    assert seen["portal"] == 1                                # all days in one API call
    assert "step down" in nv.prompts[0]


def test_service_without_nvidia_lists_records():
    http, _ = wikimedia()
    out = asyncio.run(InterestService(http, "test").interest(_engine(None), _turn(), today=TODAY))
    assert out["mode"] == "records" and out["model"] is None
    sp = out["pages"][0]["spikes"][0]
    assert sp["why"] == "" and sp["news"][0]["match"] == "topic"   # links first, no model line


def test_service_rerank_down_still_answers():
    http, _ = wikimedia()
    out = asyncio.run(InterestService(http, "test").interest(_engine(FakeNV(rerank_fails=True)), _turn(), today=TODAY))
    assert any("reranker not used" in w for w in out["warnings"])
    assert out["pages"][0]["spikes"][0]["why"]


def test_service_pageviews_missing():
    http, _ = wikimedia(fail_pageviews=True)
    out = asyncio.run(InterestService(http, "test").interest(_engine(None), _turn(), today=TODAY))
    assert out["pages"][0]["ok"] is False
    assert "not found in the pageview record" in out["warnings"][0]
    assert out["summary"]["verdict"] == "none"


def test_service_no_wikipedia():
    t = _turn()
    t["sources"] = t["sources"][1:]
    out = asyncio.run(InterestService(None, "test").interest(_engine(None), t, today=TODAY))
    assert out["pages"] == [] and "cites no Wikipedia" in out["warnings"][0]


def test_route_caches_and_checks_thread(tmp_path):
    from conftest import DOCS, FakeSource, make_settings
    from fastapi.testclient import TestClient

    from app.main import app
    from app.nvidia import NvidiaClient
    from app.pipeline import AnswerEngine
    from app.store import ThreadStore

    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")

    class Fake(InterestService):
        calls = 0

        async def interest(self, engine, turn, today=None):
            Fake.calls += 1
            return {"mode": "records", "model": None, "pages": [{"n": 1, "ok": True}], "summary": {"pages": 1},
                    "warnings": [], "seconds": 0.1}

    app.state.interest = Fake(None, "test")
    try:
        with TestClient(app) as c:
            assert "interest" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/interest", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200 and r.json()["cached"] is False
            assert c.post("/api/interest", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"] is True
            assert "_at" not in c.post("/api/interest", json={"turn_id": turn_id, "thread_id": tid}).json()
            assert Fake.calls == 1
            assert c.post("/api/interest", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.interest = None
