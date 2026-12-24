import asyncio

from fastapi.testclient import TestClient

from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from app.textcheck import (check_text, checkability, clean_text, fallback_claims, locate, parse_claims,
                           sentences, summarize)
from conftest import DOCS, FakeSource, make_settings

TEXT = ("Nvidia is a big American chip company. Nvidia was founded in 1993 by Jensen Huang. "
        "I think its GPUs are great!")


def test_sentences_offsets_point_into_text():
    t = "First sentence is here. Second one, with 2 numbers 1993.\n\nA third sentence after a break?"
    out = sentences(t)
    assert [s for _, _, s in out] == ["First sentence is here.", "Second one, with 2 numbers 1993.",
                                      "A third sentence after a break?"]
    assert all(t[a:b] == s for a, b, s in out)


def test_locate_exact_fuzzy_and_missing():
    a, b = locate(TEXT, "nvidia WAS founded in\n1993")
    assert TEXT[a:b] == "Nvidia was founded in 1993"
    # paraphrased quote: falls back to the sentence that shares most of its words
    a, b = locate(TEXT, "Nvidia founded 1993 Jensen Huang")
    assert TEXT[a:b] == "Nvidia was founded in 1993 by Jensen Huang."
    assert locate(TEXT, "Bananas grow on the Moon") is None
    assert locate(TEXT, "") is None


def test_checkability_and_fallback_claims():
    assert checkability("Nvidia was founded in 1993 by Jensen Huang.") > checkability("It is nice.")
    assert checkability("Was Nvidia founded in 1993?") == 0
    claims = fallback_claims(TEXT)
    assert [c["claim"] for c in claims] == ["Nvidia was founded in 1993 by Jensen Huang."]
    assert all(TEXT[c["start"]:c["end"]] == c["quote"] for c in claims)


def test_parse_claims_keeps_only_what_the_text_says():
    raw = ('Sure: {"claims": [{"quote": "Nvidia was founded in 1993", "claim": "Nvidia was founded in 1993 [2]."},'
           ' {"quote": "Nvidia was built on Mars", "claim": "Nvidia was built on Mars by aliens."},'
           ' {"quote": "Nvidia was founded in 1993", "claim": "Nvidia was founded in 1993."},'
           ' {"quote": "Nvidia is a big American chip company", "claim": "Nvidia is an American chip company."}, 7]}')
    claims, dropped = parse_claims(raw, TEXT)
    assert dropped == 1
    assert [c["claim"] for c in claims] == ["Nvidia is an American chip company.", "Nvidia was founded in 1993."]
    assert all(TEXT[c["start"]:c["end"]] == c["quote"] for c in claims)
    assert parse_claims("nothing", TEXT) == ([], 0)


def test_summarize_headline_and_verdict():
    mk = lambda v: {"result": {"verdict": v}}
    s = summarize([mk("supported"), mk("contradicted"), mk("not_enough_evidence"), {"result": None}])
    assert s["counts"]["supported"] == 1 and s["counts"]["error"] == 1 and s["verdict"] == "issues"
    assert s["headline"] == "1 of 4 claims supported · 1 contradicted · 2 not settled by the sources"
    assert s["score"] == 50
    assert summarize([mk("supported")])["verdict"] == "holds_up"
    assert summarize([mk("unverified")])["headline"].startswith("1 claim found, but none")
    assert summarize([])["verdict"] == "unclear"


def test_clean_text_caps_and_collapses():
    assert clean_text("a   b\n\n\n\nc") == "a b\n\nc"
    assert len(clean_text("x" * 9000)) == 4000


def test_check_text_with_nim(online_nv):
    s, nv = online_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    text = "Nvidia makes GPUs. Nvidia was founded in 1993 by three engineers. It was founded in 2001, some say."
    out = asyncio.run(check_text(engine, text, "wiki"))
    assert out["mode"] == "nvidia" and out["models"]["extract"] == s.llm_model
    assert out["dropped"] == 1                          # "founded on the Moon" is not in the text
    by = {c["claim"]: c for c in out["claims"]}
    assert set(by) == {"Nvidia was founded in 1993.", "Nvidia was founded in 2001."}
    assert by["Nvidia was founded in 1993."]["result"]["verdict"] == "supported"
    assert by["Nvidia was founded in 2001."]["result"]["verdict"] == "contradicted"
    assert [c["i"] for c in out["claims"]] == [1, 2] and out["claims"][0]["start"] < out["claims"][1]["start"]
    assert out["summary"]["verdict"] == "issues" and out["summary"]["score"] == 50


def test_check_text_without_nvidia_degrades(offline_nv):
    s, nv = offline_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    out = asyncio.run(check_text(engine, TEXT, "wiki"))
    assert out["mode"] == "code" and out["claims"]
    assert all(c["result"]["verdict"] == "unverified" for c in out["claims"])
    assert out["claims"][0]["result"]["evidence"]
    assert out["summary"]["headline"].endswith("none could be judged right now.")


def test_textcheck_api(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "textcheck" in c.get("/api/health").json()["features"]
        r = c.post("/api/textcheck", json={"text": "CUDA was created by Nvidia in 2006. Bananas are yellow.", "focus": "wiki"})
        assert r.status_code == 200
        j = r.json()
        assert j["claims"] and j["claims"][0]["quote"] in j["text"] and j["summary"]["headline"]
        assert c.post("/api/textcheck", json={"text": "short"}).status_code == 422
        assert c.post("/api/textcheck", json={"text": "a long enough text to check", "focus": "nope"}).status_code == 400


def test_grounded_rejects_invented_facts():
    from app.textcheck import grounded
    t = "Nvidia makes GPUs. It was created in 1993 by three engineers in California."
    assert grounded("Nvidia was creating GPUs in 1993.", t)
    assert not grounded("Nvidia was created in 1994.", t)
    assert not grounded("Nvidia was created on the Moon.", t)
    assert grounded("英伟达成立于1993年。", "英伟达成立于1993年，总部位于加州。")
