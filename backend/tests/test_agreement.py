import asyncio

from fastapi.testclient import TestClient

from app.agreement import agreement, build_report, classify, extract_claims, lexical_matrix, parse_matrix, source_texts
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings

ANSWER = ("## Overview\n"
          "Nvidia is an American technology company founded in 1993 by Jensen Huang [1].\n"
          "- **CUDA** is a parallel computing platform created by Nvidia in 2006 [2].\n"
          "Short line [1].\n"
          "Nvidia is an American technology company founded in 1993 by Jensen Huang [1].\n"
          "Bananas are elongated edible fruits grown in many tropical countries.")

TURN = {
    "answer": ANSWER,
    "meta": {"lang": "en", "passages": {
        "1": ["Nvidia Corporation is an American technology company. It was founded in 1993 by Jensen Huang, "
              "Chris Malachowsky and Curtis Priem."],
        "2": ["CUDA is a parallel computing platform and programming model created by Nvidia in 2006."],
        "3": ["Some histories say the company traces its roots to 1991, when the founders first met."]}},
    "sources": [
        {"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org", "source": "wikipedia"},
        {"n": 2, "title": "CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org", "source": "wikipedia"},
        {"n": 3, "title": "Old blog", "url": "https://blog.example.com/x", "domain": "blog.example.com", "source": "hackernews"},
        {"n": 4, "title": "Tiny", "url": "https://t.example", "domain": "t.example", "snippet": "too short", "source": "x"}],
}


def test_extract_claims_skips_headings_short_and_duplicates():
    claims = extract_claims(ANSWER)
    texts = [c["text"] for c in claims]
    assert texts[0].startswith("Nvidia is an American") and claims[0]["cited"] == [1]
    assert texts[1].startswith("CUDA is a parallel") and "**" not in texts[1]
    assert len(claims) == 3 and not any("Overview" in t or "Short line" in t for t in texts)
    assert claims[2]["cited"] == [] and [c["c"] for c in claims] == [1, 2, 3]
    assert len(extract_claims(ANSWER, limit=1)) == 1


def test_source_texts_prefers_stored_passages_and_skips_empty():
    src = source_texts(TURN)
    assert [s["n"] for s in src] == [1, 2, 3]
    assert "1993" in src[0]["text"]
    old = {"answer": ANSWER, "meta": {"evidence": [{"n": 1, "passage": "Evidence passage about Nvidia founded 1993 here."}]},
           "sources": [{"n": 1, "title": "N", "snippet": "snippet text that is long enough to be used as a passage"},
                       {"n": 2, "title": "C", "snippet": "CUDA snippet that is long enough to be used as a passage"}]}
    src = source_texts(old)
    assert src[0]["text"].startswith("Evidence passage") and src[1]["text"].startswith("CUDA snippet")


def test_classify_and_parse_matrix_defensive():
    assert classify(2, 0) == "consensus" and classify(1, 0) == "single" and classify(0, 0) == "unsupported"
    assert classify(1, 1) == "disputed" and classify(0, 2) == "contradicted"
    raw = ('x {"claims": [{"c": 1, "supports": [1, "2", 9, "z"], "contradicts": [{"n": 3, "says": "1991"}, {"n": 1}, 7]},'
           ' {"c": 1, "supports": [3]}, {"c": 5}, {"c": 2, "supports": [], "contradicts": [3]}, "junk"]}')
    m = parse_matrix(raw, 2, {1, 2, 3})
    assert m[1]["supports"] == {1, 2} and m[1]["contradicts"] == {3: "1991"}
    assert m[2] == {"supports": set(), "contradicts": {3: ""}}
    assert parse_matrix("no json", 2, {1}) is None and parse_matrix('{"claims": []}', 2, {1}) is None


def test_build_report_counts_meter_and_both_sides():
    claims = extract_claims(ANSWER)
    sources = source_texts(TURN)
    matrix = {1: {"supports": {1}, "contradicts": {3: "the company dates to 1991"}},
              2: {"supports": {1, 2}, "contradicts": {}}, 3: {"supports": set(), "contradicts": {}}}
    r = build_report(claims, sources, matrix)
    assert [c["status"] for c in r["claims"]] == ["disputed", "consensus", "unsupported"]
    assert r["counts"]["consensus"] == 1 and r["agreement"] == 0.5 and r["consensus_share"] == 0.33
    assert r["claims"][1]["sites"] == 1          # both on en.wikipedia.org
    assert r["claims"][0]["cells"] == {"1": "agree", "2": "silent", "3": "differ"}
    d = r["disagreements"][0]
    assert d["for"][0]["n"] == 1 and d["against"][0]["n"] == 3 and "1991" in d["against"][0]["passage"]
    assert d["against"][0]["highlight"] and d["against"][0]["says"]
    assert {s["n"]: (s["agree"], s["differ"]) for s in r["sources"]} == {1: (2, 0), 2: (1, 0), 3: (0, 1)}


def test_lexical_fallback_never_reports_disagreement():
    m = lexical_matrix(extract_claims(ANSWER), source_texts(TURN))
    assert 1 in m[1]["supports"] and 2 in m[2]["supports"] and not m[3]["supports"]
    assert all(not v["contradicts"] for v in m.values())


def test_agreement_with_nim(online_nv):
    s, nv = online_nv
    engine = AnswerEngine(s, nv, {})
    out = asyncio.run(agreement(engine, TURN))
    assert out["mode"] == "nvidia" and out["model"] == s.llm_model
    first = out["claims"][0]
    assert first["supports"] == [1] and first["contradicts"] == [3] and first["status"] == "disputed"
    assert out["claims"][1]["status"] == "single" and out["claims"][2]["status"] == "unsupported"
    assert out["disagreements"][0]["against"][0]["says"].startswith("Founded in 1991")


def test_agreement_without_nvidia(offline_nv):
    s, nv = offline_nv
    out = asyncio.run(agreement(AnswerEngine(s, nv, {}), TURN))
    assert out["mode"] == "lexical" and out["model"] is None and "unavailable" in out["note"]
    assert not out["disagreements"] and out["claims"][0]["supports"] == [1]
    empty = asyncio.run(agreement(AnswerEngine(s, nv, {}), {"answer": "", "sources": [], "meta": {}}))
    assert empty["claims"] == [] and empty["agreement"] is None and empty["note"]


def test_agreement_api_uses_stored_turn_and_caches(tmp_path, online_nv):
    s, nv = online_nv
    s.data_dir = tmp_path
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "agreement" in c.get("/api/health").json()["features"]
        body = c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        assert '"type": "done"' in body
        tid = c.get("/api/threads").json()[0]["id"]
        thread = c.get(f"/api/threads/{tid}").json()
        assert "passages" not in thread["turns"][0]["meta"]          # raw passages stay server-side
        turn_id = thread["turns"][0]["id"]
        assert app.state.store.get_turn(turn_id)["meta"]["passages"]
        r = c.post("/api/agreement", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["mode"] == "nvidia" and j["claims"] and not j["cached"]
        assert c.post("/api/agreement", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/agreement", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
        assert c.post("/api/agreement", json={"turn_id": 9999, "thread_id": tid}).status_code == 404
