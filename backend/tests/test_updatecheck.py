import asyncio
import json
import time
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app import updatecheck as U
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.sources.base import Document
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

OLD = ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
       "The company is headquartered in Santa Clara, California [1]. "
       "Nvidia employs about 29,600 people worldwide [2].")
FRESH = ("Jensen Huang, Chris Malachowsky and Curtis Priem founded Nvidia in 1993 [2]. "
         "Nvidia employs about 36,000 people worldwide [1]. "
         "Nvidia became the most valuable company in the world in 2024 [3].")
OLD_SOURCES = [{"n": 1, "title": "Nvidia", "url": "https://en.m.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org"},
               {"n": 2, "title": "Annual report", "url": "https://www.example.com/report/", "domain": "example.com"}]
NEW_DOCS = [
    Document(title="Annual report", url="https://example.com/report", source="web",
             content="Nvidia employs about 36,000 people worldwide. The report was revised this year with new figures."),
    Document(title="Nvidia", url="https://en.wikipedia.org/wiki/Nvidia", source="wikipedia",
             content="Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem. "
                     "It is headquartered in Santa Clara, California."),
    Document(title="Market value", url="https://news.example.org/nvidia-value", source="web",
             content="Nvidia became the most valuable company in the world in 2024."),
]


def test_url_key_and_helpers():
    assert U.url_key("https://en.m.wikipedia.org/wiki/Nvidia#History") == U.url_key("http://en.wikipedia.org/wiki/Nvidia")
    assert U.url_key("https://www.example.com/report/?utm_source=x") == U.url_key("https://example.com/report")
    assert U.age_text(30) == "less than a minute" and U.age_text(7200) == "2 hours" and U.age_text(86400 * 40) == "1 month"
    assert U.text_change("a b c d", "a b c d") == 0.0 and U.text_change("a b c d", "w x y z") == 1.0
    assert U.parse_when("2026-12-05T10:30Z") == 1796466600.0 and U.parse_when("2026-12-05") and U.parse_when("soon") is None


def test_source_diff_and_edited_pages():
    new = [U._source(d.to_public() | {"n": i + 1}) for i, d in enumerate(NEW_DOCS)]
    diff = U.source_diff(OLD_SOURCES + [{"n": 3, "title": "Gone", "url": "https://gone.example/x", "domain": "gone.example"}], new)
    assert sorted((k["old_n"], k["n"]) for k in diff["kept"]) == [(1, 2), (2, 1)]
    assert [s["n"] for s in diff["added"]] == [3] and [s["old_n"] for s in diff["gone"]] == [3]
    old_text = {1: NEW_DOCS[1].content, 2: "Nvidia employs about 29,600 people worldwide. Old figures from last year."}
    edited = U.edited_pages(diff["kept"], old_text, {i + 1: d.content for i, d in enumerate(NEW_DOCS)})
    assert [e["old_n"] for e in edited] == [2] and edited[0]["changed"] > 0.2      # the report was rewritten; Wikipedia wasn't


def test_old_answer_from_turn_and_snapshot():
    turn = {"question": "Q?", "answer": OLD, "sources": OLD_SOURCES, "created_at": 1_700_000_000,
            "meta": {"lang": "en", "focus": "wiki", "fulltext": {"1": "text"},
                     "trace": {"stages": [{"id": "answer", "model": "Nemotron 3.5 Lightning"}]}}}
    o = U.old_from_turn(turn)
    assert o["focus"] == "wiki" and o["fulltext"] == {1: "text"} and o["model"] == "Nemotron 3.5 Lightning"
    snap = {"v": 1, "q": "Q?", "a": OLD, "lang": "en", "at": "2026-11-01T09:00Z", "focus": "all",
            "src": [{"n": 1, "t": "Nvidia", "u": "https://en.wikipedia.org/wiki/Nvidia", "site": "en.wikipedia.org", "kind": "wikipedia"}],
            "models": [{"step": "Write answer", "model": "Nemotron 3.5 Lightning"}]}
    o = U.old_from_snapshot(snap)
    assert o["sources"][0]["url"].endswith("/Nvidia") and o["made_at"] == U.parse_when("2026-11-01T09:00Z") and o["from"] == "link"


class FixedEngine(AnswerEngine):
    """The real pipeline, with the fresh answer fixed so the comparison can be checked."""
    async def answer_stream(self, res, history, lang=None):
        at = res.trace.setdefault("answer", {})
        at.update(status="ok", model="nvidia/nemotron-3.5-lightning-30b-a3b")
        yield FRESH


def engine(tmp_path, transport=None, key="nvapi-test", cls=FixedEngine):
    s = make_settings(tmp_path, key=key)
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=transport or nim_transport()))
    return cls(s, nv, {"wikipedia": FakeSource("wikipedia", NEW_DOCS)})


def test_update_check_statuses(tmp_path):
    old = {"question": "How many people work at Nvidia?", "answer": OLD, "lang": "en", "focus": "wiki",
           "made_at": time.time() - 86400 * 60, "sources": OLD_SOURCES, "model": "Nemotron 3.5 Lightning", "from": "answer",
           "fulltext": {1: NEW_DOCS[1].content, 2: "Nvidia employs about 29,600 people worldwide. Old figures from last year."}}
    out = asyncio.run(U.update_check(engine(tmp_path), old))
    st = [p["status"] for p in out["points"]]
    assert st[0] == "still" and st[2] == "changed", out["points"]
    assert out["points"][2]["numbers"] == {"first": ["29600"], "second": ["36000"]}
    assert out["points"][2]["cites"] == [2]                      # the old answer's own numbering is kept for display
    assert out["new"][out["points"][2]["match"]]["cites"] == [1]  # ... and today's for today's sentence
    assert any(x["status"] == "new" and "2024" in x["text"] for x in out["new"])
    sm = out["summary"]
    assert sm["changed"] == 1 and sm["verdict"] == "Updated: 1 point changed" and sm["edited_pages"] == 1
    assert out["age"] == "2 months" and out["model_name"] == "Nemotron 3.5 Lightning"
    d = out["source_diff"]
    assert len(d["kept"]) == 2 and [s["title"] for s in d["added"]] == ["Market value"] and d["compared_text"]
    assert d["edited"][0]["title"] == "Annual report"
    assert out["sources"][0]["n"] == 1 and "content" not in out["sources"][0]


def test_update_check_young_answer_note_and_no_nvidia(tmp_path):
    old = {"question": "When was Nvidia founded?", "answer": OLD, "lang": "en", "focus": "wiki",
           "made_at": time.time() - 120, "sources": OLD_SOURCES, "model": None, "from": "answer", "fulltext": {}}
    out = asyncio.run(U.update_check(engine(tmp_path, key="", cls=AnswerEngine), old))
    assert out["mode"] == "code" and out["model"] is None and out["answer"]
    assert any("quoted from today's sources" in w for w in out["warnings"])
    assert "only 2 minutes old" in out["summary"]["note"]
    sm = U.summarize([{"status": "changed"}, {"status": "still"}], [{"status": "changed"}], 300, 0)
    assert sm["verdict"] == "1 figure differs between the two answers"      # not "Updated" for a 5-minute-old answer


def test_update_check_rerank_down_is_partial(tmp_path):
    base = nim_transport().handler

    def handler(req):
        if req.url.path.endswith("/ranking"):
            return httpx.Response(500)
        return base(req)
    old = {"question": "Nvidia staff?", "answer": OLD, "lang": "en", "focus": "wiki", "made_at": time.time() - 86400 * 9,
           "sources": OLD_SOURCES, "model": None, "from": "link", "fulltext": {}}
    out = asyncio.run(U.update_check(engine(tmp_path, httpx.MockTransport(handler)), old))
    assert out["mode"] == "partial" and any("reranker not used" in w for w in out["warnings"])
    assert out["summary"]["changed"] == 1 and out["summary"]["note"] == ""


def test_update_check_api(tmp_path):
    U._cache.clear()
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "updatecheck" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/updatecheck", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert not j["cached"] and j["points"] and j["answer"] and j["summary"]["verdict"] and j["signature"] is None
        assert j["source_diff"]["compared_text"] and j["from"] == "answer"
        assert c.post("/api/updatecheck", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/updatecheck", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
        # a shared link: the snapshot itself is checked, with its signature status
        snap = c.post("/api/share", json={"turn_id": turn_id, "thread_id": tid}).json()["snapshot"]
        r = c.post("/api/updatecheck", json={"snapshot": snap, "refresh": True})
        assert r.status_code == 200, r.text
        assert r.json()["from"] == "link" and r.json()["signature"] in ("verified", "unknown", "unsigned")
        bad = c.post("/api/updatecheck", json={"snapshot": {"v": 1, "q": "", "a": "", "src": []}})
        assert bad.status_code == 400
        assert json.loads(c.post("/api/updatecheck", json={}).text)["detail"].startswith("Answer not found")


def test_refine_needs_same_topic_for_a_change():
    from app.citecheck import answer_sentences
    from app.secondopinion import compare
    first = answer_sentences("Nvidia employs about 29,600 people worldwide [1].")
    second = answer_sentences("Nvidia was founded in 1993 by three engineers [2]. "
                              "Nvidia employs about 36,000 people worldwide today [1].")
    # a reranker that wrongly prefers the founding sentence: the change must still pair the two employee counts
    pts, sec = U.refine(first, second, *compare(first, second, [[6.0, -6.0]]))
    assert pts[0]["status"] == "differs" and pts[0]["match"] == 1 and pts[0]["numbers"]["second"] == ["36000"]
    assert [x["status"] for x in sec] == ["only_second", "differs"]
    # nothing about the same topic today: a figure that is just different is "no longer said", not "changed"
    pts, sec = U.refine(first, second[:1], *compare(first, second[:1], [[6.0]]))
    assert pts[0]["status"] == "only_first" and sec[0]["status"] == "only_second"
