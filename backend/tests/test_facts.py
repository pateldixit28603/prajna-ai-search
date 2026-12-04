import asyncio
import json

import httpx
from fastapi.testclient import TestClient

from app.facts import (FactsService, best_statements, check_answer, extract_facts, fmt_quantity, fmt_time,
                       lexical_score, mentioned, reference)
from app.main import app
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource


def ent(qid):
    return {"mainsnak": {"snaktype": "value", "datavalue": {"type": "wikibase-entityid", "value": {"id": qid}}},
            "rank": "normal"}


def tm(t, p=11, **kw):
    return {"mainsnak": {"snaktype": "value", "datavalue": {"value": {"time": t, "precision": p}}}, "rank": "normal"} | kw


def qty(amount, unit="1", when=None, **kw):
    c = {"mainsnak": {"snaktype": "value", "datavalue": {"value": {"amount": amount, "unit": unit}}}, "rank": "normal"}
    if when:
        c["qualifiers"] = {"P585": [{"datavalue": {"value": {"time": when, "precision": 9}}}]}
    return c | kw


REF_URL = [{"snaks": {"P854": [{"datavalue": {"value": "https://www.sec.gov/nvda-10k"}}], "P248": [{"datavalue": {"value": {"id": "Q29"}}}]}}]
REF_WIKI = [{"snaks": {"P143": [{"datavalue": {"value": {"id": "Q328"}}}]}}]

NVIDIA_CLAIMS = {
    "P31": [ent("Q4830453"), ent("Q891723")],
    "P571": [tm("+1993-04-05T00:00:00Z", references=REF_URL)],
    "P112": [ent("Q305177"), ent("Q7008"), ent("Q7009")],
    "P169": [ent("Q1111") | {"qualifiers": {"P582": [{}]}}, ent("Q305177")],     # ended CEO is dropped
    "P159": [ent("Q159288") | {"references": REF_WIKI}],                          # 'imported from' isn't a reference
    "P1128": [qty("+26196", when="+2023-01-01T00:00:00Z"), qty("+29600", when="+2024-01-01T00:00:00Z"),
              qty("+1", when="+1990-01-01T00:00:00Z", rank="deprecated")],
    "P2139": [qty("+60922000000", "http://www.wikidata.org/entity/Q4917", when="+2024-01-01T00:00:00Z")],
    "P18": [{"mainsnak": {"snaktype": "value", "datavalue": {"value": "Nvidia HQ.jpg"}}, "rank": "normal"}],
    "P856": [{"mainsnak": {"snaktype": "value", "datavalue": {"value": "https://www.nvidia.com/"}}, "rank": "normal"}],
    "P99999": [ent("Q1")],
}
LABELS = {"Q4830453": "business", "Q891723": "public company", "Q305177": "Jensen Huang", "Q7008": "Chris Malachowsky",
          "Q7009": "Curtis Priem", "Q159288": "Santa Clara", "Q29": "U.S. SEC", "Q182477": "Nvidia",
          "Q1111": "Old CEO", "Q11660": "CUDA"}
DESCS = {"Q182477": "American multinational technology company", "Q11660": "parallel computing platform"}


def wiki_transport(calls=None):
    def handler(req: httpx.Request):
        p = dict(req.url.params)
        if calls is not None:
            calls.append(p)
        if "wikipedia.org" in req.url.host:
            return httpx.Response(200, json={"query": {"pages": [
                {"index": 1, "title": "Nvidia", "pageprops": {"wikibase_item": "Q182477"}},
                {"index": 2, "title": "Banana", "pageprops": {}}]}})
        ids = p["ids"].split("|")
        ents = {}
        for q in ids:
            e = {"labels": {"en": {"value": LABELS[q]}} if q in LABELS else {}}
            if "descriptions" in p["props"]:
                e["descriptions"] = {"en": {"value": DESCS.get(q, "")}}
            if "claims" in p["props"] and q == "Q182477":
                e["claims"] = NVIDIA_CLAIMS
                e["sitelinks"] = {"enwiki": {"url": "https://en.wikipedia.org/wiki/Nvidia"}}
            ents[q] = e
        return httpx.Response(200, json={"entities": ents})
    return httpx.MockTransport(handler)


def service(calls=None):
    return FactsService(httpx.AsyncClient(transport=wiki_transport(calls)), "test-agent")


ANSWER = ("Nvidia was founded in 1994 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
          "It is headquartered in Santa Clara and has about 29,600 employees [2].")
SOURCES = [{"n": 1, "extra": {"wikidata": "Q182477"}}, {"n": 2, "extra": {"wikidata": "Q11660"}}, {"n": 3, "extra": {}}]


def test_time_and_quantity_formatting():
    assert fmt_time({"time": "+1993-04-05T00:00:00Z", "precision": 11}) == ("5 April 1993", 1993)
    assert fmt_time({"time": "+1632-00-00T00:00:00Z", "precision": 9}) == ("1632", 1632)
    assert fmt_time({"time": "-0500-00-00T00:00:00Z", "precision": 9}) == ("500 BC", -500)
    assert fmt_time({"time": "+1950-00-00T00:00:00Z", "precision": 8})[0] == "1950s"
    assert fmt_time({"time": "+1801-00-00T00:00:00Z", "precision": 7})[0] == "19th century"
    assert fmt_quantity({"amount": "+8848.86", "unit": "http://www.wikidata.org/entity/Q11573"}, {}) == ("8,848.86 m", 8848.86)
    assert fmt_quantity({"amount": "+60922000000", "unit": "http://www.wikidata.org/entity/Q4917"}, {})[0] == "US$60.92 billion"
    assert fmt_quantity({"amount": "+5", "unit": "http://www.wikidata.org/entity/Q9"}, {"Q9": "parsec"})[0] == "5 parsec"


def test_statement_selection_and_references():
    assert [c["mainsnak"]["datavalue"]["value"]["id"] for c in best_statements(NVIDIA_CLAIMS["P169"])] == ["Q305177"]
    pref = [ent("Q1"), ent("Q2") | {"rank": "preferred"}]
    assert len(best_statements(pref)) == 1
    assert reference(NVIDIA_CLAIMS["P571"][0])[0] == {"url": "https://www.sec.gov/nvda-10k", "stated_in": "Q29"}
    assert reference(NVIDIA_CLAIMS["P159"][0])[0] is None


def test_extract_facts():
    facts = {f["pid"]: f for f in extract_facts(NVIDIA_CLAIMS, LABELS)}
    assert "P99999" not in facts and "P18" not in facts
    assert facts["P571"]["values"][0]["text"] == "5 April 1993" and facts["P571"]["referenced"]
    assert facts["P571"]["ref"] == {"label": "U.S. SEC", "url": "https://www.sec.gov/nvda-10k"}
    assert [v["text"] for v in facts["P112"]["values"]] == ["Jensen Huang", "Chris Malachowsky", "Curtis Priem"]
    assert facts["P169"]["values"][0]["text"] == "Jensen Huang"
    assert not facts["P159"]["referenced"]
    assert facts["P1128"]["values"][0]["text"] == "29,600" and facts["P1128"]["as_of"] == "2024"
    assert facts["P2139"]["values"][0]["text"] == "US$60.92 billion"


def test_answer_check_marks_match_and_differs():
    facts = extract_facts(NVIDIA_CLAIMS, LABELS)
    counts = check_answer(ANSWER, facts)
    by = {f["pid"]: f["check"] for f in facts}
    assert by["P571"] == {"status": "differs", "answer_says": "1994"}
    assert by["P1128"]["status"] == "match"
    assert by["P112"] is None
    assert counts == {"match": 1, "differs": 1}
    # years elsewhere in the text don't count, and a correct year matches
    facts = extract_facts(NVIDIA_CLAIMS, LABELS)
    check_answer("In 2024 it was worth a lot. Nvidia, founded in 1993, makes GPUs [1].", facts)
    assert {f["pid"]: f["check"] for f in facts}["P571"]["status"] == "match"
    # citation numbers and code are ignored
    facts = extract_facts(NVIDIA_CLAIMS, LABELS)
    assert check_answer("It has employees [29600].\n```\nemployees = 12\n```", facts) == {"match": 0, "differs": 0}


def test_number_check_scales_and_tolerance():
    claims = {"P1082": [qty("+1428627663", when="+2023-01-01T00:00:00Z")], "P2044": [qty("+8848.86", "http://www.wikidata.org/entity/Q11573")]}
    facts = extract_facts(claims, {})
    check_answer("India has a population of about 1.4 billion. Everest's summit is 8,849 metres above sea level (29,032 ft).", facts)
    assert [f["check"]["status"] for f in facts] == ["match", "match"]
    facts = extract_facts(claims, {})
    check_answer("Its summit is 9,100 m high.", facts)
    assert facts[1]["check"] == {"status": "differs", "answer_says": "9,100"}


def test_picking_helpers():
    assert lexical_score("When was Nvidia founded?", "", "Nvidia", "company") > lexical_score("When was Nvidia founded?", "", "CUDA", "")
    assert mentioned("Who founded Nvidia?", "", "Nvidia") and not mentioned("How do plants grow?", "", "Nvidia")


def test_card_with_nvidia_rerank(online_nv):
    _, nv = online_nv
    out = asyncio.run(service().card(nv, "nvidia/nemotron-3.5-rerank-8b", "When was Nvidia founded?", ANSWER, SOURCES))
    assert out["entity"]["id"] == "Q182477" and out["entity"]["label"] == "Nvidia"
    assert out["entity"]["image"].startswith("https://commons.wikimedia.org/wiki/Special:FilePath/Nvidia_HQ.jpg")
    assert out["entity"]["website"] == "https://www.nvidia.com/"
    assert out["entity"]["wikipedia"] == "https://en.wikipedia.org/wiki/Nvidia"
    assert out["picked_by"]["mode"] == "nvidia" and out["picked_by"]["origin"] == "sources"
    assert {c["id"] for c in out["picked_by"]["candidates"]} == {"Q182477", "Q11660"}
    assert out["check"] == {"match": 1, "differs": 1, "checked": 2}
    assert out["referenced"] == 1 and not out["warnings"]
    assert all("raw" not in f for f in out["facts"])
    json.dumps(out)


def test_card_without_nvidia_falls_back_to_search_and_words(offline_nv):
    _, nv = offline_nv
    calls = []
    out = asyncio.run(service(calls).card(nv, "m", "Who founded Nvidia?", ANSWER, [{"n": 1, "extra": {}}]))
    assert out["entity"]["id"] == "Q182477" and out["picked_by"] == out["picked_by"] | {"mode": "lexical", "origin": "search", "model": None}
    assert any(c.get("generator") == "search" for c in calls)


def test_card_skips_unrelated_entities(offline_nv):
    _, nv = offline_nv
    out = asyncio.run(service().card(nv, "m", "How do plants make food?", "Plants use photosynthesis.", SOURCES))
    assert out["entity"] is None and out["note"] and out["facts"] == []


def test_card_when_wikipedia_search_fails(offline_nv):
    _, nv = offline_nv
    svc = FactsService(httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))), "ua")
    out = asyncio.run(svc.card(nv, "m", "Who founded Nvidia?", ANSWER, []))
    assert out["entity"] is None and out["warnings"] == ["wikipedia (HTTP 500)"]


def test_facts_api_uses_stored_turn_and_caches(tmp_path, online_nv):
    s, nv = online_nv
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.facts = service()
    with TestClient(app) as c:
        assert "facts" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/facts", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["entity"]["id"] == "Q182477" and not j["cached"]
        assert j["check"]["match"] == 1            # the fake answer says "founded in 1993"
        assert c.post("/api/facts", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/facts", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    app.state.facts = None
