"""Edit watch: Wikipedia edit history -> activity verdicts, and each answer sentence looked up in the version of 30 days ago."""
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import httpx

from app.editwatch import (EditWatchService, activity, clean_comment, clean_points, compare_then, is_revert, notable_edits,
                           plain_text, summarize)

NOW = datetime(2026, 12, 27, 12, 0, tzinfo=timezone.utc)

THEN = """{{Short description|American technology company}}
{{Infobox company | name = Nvidia | founded = {{Start date|1993|04|05}} }}
'''Nvidia Corporation''' is an American technology company headquartered in [[Santa Clara, California|Santa Clara]].<ref>{{cite web|url=https://x.test|title=X}}</ref>

== History ==
Nvidia was founded on April 5, 1993, by [[Jensen Huang]], Chris Malachowsky and Curtis Priem.<ref name="ft"/> The founders met at a Denny's restaurant in San Jose.{{citation needed|date=May 2024}}
In 2024 the company had 29,600 employees.
[[File:Nvidia HQ.jpg|thumb|The [[headquarters]] in 2018]]
{| class="wikitable"
| Revenue || 60.9
|}
[[Category:Companies]]
"""

NOW_TEXT = THEN.replace("29,600 employees", "36,000 employees") + (
    "\n== Recent events ==\nIn December 2026 Nvidia announced a new data center in Mumbai, India.\n")


def _rev(i, days, user="Ed", comment="copyedit", tags=(), size=5000):
    return {"revid": 1000 + i, "timestamp": (NOW - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "user": user, "comment": comment, "tags": list(tags), "size": size}


def test_plain_text_strips_markup_and_keeps_sections():
    ss = plain_text(THEN)
    texts = [s["text"] for s in ss]
    assert texts[0] == "Nvidia Corporation is an American technology company headquartered in Santa Clara."
    founded = next(s for s in ss if "founded on April 5, 1993" in s["text"])
    assert founded["section"] == "History" and "[[" not in founded["text"] and "<ref" not in founded["text"]
    assert "Jensen Huang" in founded["text"]
    assert not any("Infobox" in t or "wikitable" in t or "headquarters in 2018" in t or "Category" in t for t in texts)
    assert any(t.startswith("The founders met at a Denny's") for t in texts)


def test_compare_then_statuses():
    then = plain_text(THEN)
    same = compare_then("Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem.", then)
    assert same["status"] == "unchanged" and same["kept"] == 1.0 and not same["before"]
    changed = compare_then("In 2024 the company had 36,000 employees.", then)
    assert changed["status"] == "reworded" and changed["numbers_changed"] == ["36,000"]
    assert "29,600" in changed["before"]
    new = compare_then("In December 2026 Nvidia announced a new data center in Mumbai, India.", then)
    assert new["status"] == "new" and not new["before"] and new["numbers_changed"] == []


def test_activity_verdicts():
    quiet = activity([_rev(1, 20)], NOW)
    assert quiet["verdict"] == "quiet" and quiet["edits"] == 1 and quiet["edits_7d"] == 0
    active = activity([_rev(i, 10 + i) for i in range(6)], NOW)
    assert active["verdict"] == "active"
    busy = activity([_rev(i, 1) for i in range(16)], NOW)
    assert busy["verdict"] == "busy" and busy["edits_1d"] == 16 and busy["edits_7d"] == 16
    war = [_rev(1, 2, comment="Reverted edits by 1.2.3.4"), _rev(2, 2, tags=["mw-undo"]), _rev(3, 3, tags=["mw-rollback"]),
           _rev(4, 3, user="203.0.113.9", comment="fixed facts")]
    c = activity(war, NOW)
    assert c["verdict"] == "contested" and c["reverts"] == 3 and c["anon"] == 1 and c["editors"] == 2
    flagged = activity([_rev(1, 20)], NOW, "{{POV|date=December 2026}}\n{{Current}}\nText.{{cn}} More.{{Citation needed|date=x}}",
                       [{"type": "edit", "level": "extendedconfirmed"}, {"type": "move", "level": "sysop"}])
    assert flagged["verdict"] == "contested" and flagged["flags"] == ["Neutrality disputed", "Current event"]
    assert flagged["citation_needed"] == 2 and flagged["protection"] == "Extended-protected"
    assert activity([_rev(1, 20)], NOW, "{{Current event}}")["verdict"] == "busy"
    assert is_revert({"comment": "rv vandalism"}) and not is_revert({"comment": "Revised the lead"})
    # reverting vandals is routine on a popular page, not a dispute between editors
    patrol = [_rev(i, 2, comment="Reverted edits by 1.2.3.4 (HG) (3.4.14)", tags=["mw-rollback"]) for i in range(8)]
    v = activity(patrol + [_rev(9, 3, comment="Undid revision 5: not in the source", tags=["mw-undo"])], NOW)
    assert v["verdict"] == "active" and v["reverts"] == 9 and v["vandalism"] == 8 and v["disputes"] == 1
    assert clean_comment("/* Early life */ fixed [[Tektronix|the Oregon company]] per [[WP:RS]]") == "Early life: fixed the Oregon company per WP:RS"


def test_notable_edits_and_points():
    revs = [_rev(1, 1, comment=""), _rev(2, 2, comment="big rewrite") | {"delta": 4000},
            _rev(3, 3, comment="Undid revision 5") | {"delta": -10}, _rev(4, 4, comment="typo") | {"delta": 2}]
    pick = notable_edits(revs, 2)
    assert [r["revid"] for r in pick] == [1002, 1003]              # the revert and the largest change, newest first
    pts = clean_points([{"text": "Editors updated the employee count.", "edits": [1, "2", 9]},
                        {"text": "Made up", "edits": [42]}, {"text": "", "edits": [1]}, "junk"], 3)
    assert pts == [{"text": "Editors updated the employee count.", "edits": [1, 2]}]


def test_summarize_verdicts():
    page = lambda v: {"ok": True, "activity": {"verdict": v, "edits": 3, "reverts": 0}}
    items = [{"status": "unchanged"}, {"status": "unchanged"}]
    assert summarize(items, [page("quiet")])["verdict"] == "stable"
    assert summarize(items, [page("busy")])["verdict"] == "busy"
    s = summarize(items + [{"status": "reworded"}, {"status": "not_found"}], [page("active")])
    assert s["verdict"] == "changed" and s["score"] == 67 and s["checked"] == 3
    assert summarize(items, [page("contested")])["verdict"] == "contested"
    assert summarize([], [])["verdict"] == "none"


# ---------------------------------------------------------------------------------------- the service, on a fake MediaWiki API
def mediawiki(edited=True):
    revs = [_rev(1, 1, comment="Updated employees to 36,000 per 2025 annual report", size=5200),
            _rev(2, 3, comment="Added Mumbai data center", size=5100),
            _rev(3, 4, comment="Reverted vandalism", tags=["mw-rollback"], size=5000)] if edited else []
    seen = []

    def handler(req: httpx.Request):
        p = dict(req.url.params)
        seen.append(p)
        assert req.url.host == "en.wikipedia.org"
        if "revids" in p:
            pages = [{"title": "Nvidia", "revisions": [{"revid": 1001, "slots": {"main": {"content": NOW_TEXT if edited else THEN}}}]
                      + ([{"revid": 900, "slots": {"main": {"content": THEN}}}] if edited else [])}]
        elif "rvstart" in p:
            pages = [{"title": "Nvidia", "revisions": [{"revid": 900, "timestamp": "2026-11-20T00:00:00Z", "size": 4900}]}]
        else:
            assert p["rvend"].startswith("2026-11-2")
            pages = [{"title": "Nvidia", "lastrevid": 1001 if edited else 900, "revisions": revs,
                      "protection": [{"type": "edit", "level": "autoconfirmed"}]}]
        return httpx.Response(200, json={"query": {"pages": pages}})

    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), seen


class FakeNV:
    enabled = True

    def __init__(self, rerank_fails=False):
        self.rerank_fails = rerank_fails
        self.chats = 0

    async def rerank(self, q, docs):
        if self.rerank_fails:
            raise RuntimeError("DEGRADED")
        qa = set(q.lower().split())
        return [4.0 * len(qa & set(d.lower().split())) / max(1, len(qa)) - 1 for d in docs]

    async def chat(self, msgs, **kw):
        self.chats += 1
        assert "Updated employees" in msgs[1]["content"]
        return '{"points": [{"text": "The employee count was updated to 36,000.", "edits": [1]}, {"text": "Invented", "edits": [99]}]}'


def _engine(nv):
    return SimpleNamespace(nv=nv, s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b",
                                                     llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
                                                     llm_fast_model="nvidia/nemotron-3.5-bolt-e4b"))


def _turn():
    return {"question": "Tell me about Nvidia",
            "answer": ("Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                       "In 2024 the company had 36,000 employees [1]. "
                       "In December 2026 Nvidia announced a new data center in Mumbai, India [1]. "
                       "Nvidia also sells spaceships to the Moon base every single year [1]. "
                       "Transformers rely entirely on attention mechanisms instead of recurrence [2]."),
            "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
                         "source": "wikipedia"},
                        {"n": 2, "title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762",
                         "domain": "arxiv.org", "source": "arxiv"}]}


def test_service_finds_what_changed(monkeypatch):
    import app.editwatch as ew
    monkeypatch.setattr(ew, "datetime", SimpleNamespace(now=lambda tz=None: NOW, fromisoformat=datetime.fromisoformat))
    http, seen = mediawiki()
    nv = FakeNV()
    out = asyncio.run(EditWatchService(http, "test").watch(_engine(nv), _turn()))
    st = {x["i"]: x["status"] for x in out["items"]}
    assert st == {0: "unchanged", 1: "reworded", 2: "new", 3: "not_found"}
    assert out["items"][1]["numbers_changed"] == ["36,000"] and "29,600" in out["items"][1]["before"]
    assert out["items"][2]["section"] == "Recent events" and out["items"][0]["rerank"] is not None
    assert out["mode"] == "nvidia" and out["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    p = out["pages"][0]
    assert p["activity"]["edits"] == 3 and p["activity"]["reverts"] == 1 and p["activity"]["protection"] == "Semi-protected"
    assert p["activity"]["citation_needed"] == 1 and p["since"] == "2026-11-20T00:00:00Z"
    assert p["diff_url"].endswith("title=Nvidia&diff=cur&oldid=900") and p["history_url"].endswith("&action=history")
    assert [x["delta"] for x in p["edits"]] == [100, 100, 100]
    assert p["summary"] == [{"text": "The employee count was updated to 36,000.",
                             "edits": [{"revid": 1001, "timestamp": "2026-12-26T12:00:00Z",
                                        "comment": "Updated employees to 36,000 per 2025 annual report"}]}]
    assert out["summary"]["verdict"] == "changed" and out["summary"]["score"] == 33
    assert not out["warnings"] and len(seen) == 3


def test_service_quiet_page_and_without_nvidia(monkeypatch):
    import app.editwatch as ew
    monkeypatch.setattr(ew, "datetime", SimpleNamespace(now=lambda tz=None: NOW, fromisoformat=datetime.fromisoformat))
    http, seen = mediawiki(edited=False)
    out = asyncio.run(EditWatchService(http, "test").watch(_engine(None), _turn()))
    assert {x["status"] for x in out["items"]} == {"unchanged"} and all(x["quiet_page"] for x in out["items"])
    assert out["mode"] == "history" and out["summary"]["verdict"] == "stable" and out["pages"][0]["diff_url"] == ""
    assert len(seen) == 2                                           # no edits: the old version is never fetched

    http, _ = mediawiki()
    out = asyncio.run(EditWatchService(http, "test").watch(_engine(FakeNV(rerank_fails=True)), _turn()))
    assert out["mode"] == "lexical" and any("reranker not used" in w for w in out["warnings"])
    assert out["items"][1]["status"] == "reworded" and out["items"][2]["status"] == "new"


def test_service_page_failure_and_no_wikipedia():
    def boom(req):
        return httpx.Response(503)
    out = asyncio.run(EditWatchService(httpx.AsyncClient(transport=httpx.MockTransport(boom)), "test")
                      .watch(_engine(None), _turn()))
    assert out["pages"][0]["ok"] is False and any("Could not read the edit history" in w for w in out["warnings"])
    assert out["summary"]["verdict"] == "none"
    t = _turn()
    t["sources"] = t["sources"][1:]
    t["answer"] = "Transformers rely entirely on attention mechanisms instead of recurrence [2]."
    out = asyncio.run(EditWatchService(None, "test").watch(_engine(None), t))
    assert any("no Wikipedia" in w for w in out["warnings"]) and out["items"] == []


def test_api_route(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import app
    from app.nvidia import NvidiaClient
    from app.pipeline import AnswerEngine
    from app.store import ThreadStore
    from conftest import DOCS, FakeSource, make_settings

    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")

    class Fake(EditWatchService):
        calls = 0

        async def watch(self, engine, turn):
            Fake.calls += 1
            return {"mode": "history", "items": [], "pages": [], "summary": {"verdict": "stable"}, "warnings": []}

    app.state.editwatch = Fake(None, "test")
    try:
        with TestClient(app) as c:
            assert "editwatch" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/editwatch", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200 and r.json()["cached"] is False
            assert c.post("/api/editwatch", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"] is True
            assert "_at" not in c.post("/api/editwatch", json={"turn_id": turn_id, "thread_id": tid}).json()
            assert Fake.calls == 1
            assert c.post("/api/editwatch", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.editwatch = None
