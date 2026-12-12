import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from app.connections import (ConnectionsService, both_named, check_entities, fallback_entities, parse_claims,
                             parse_sparql, rank_links, sparql_query, when_label)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

ANSWER = ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
          "The company is headquartered in Santa Clara, California [2]. Its CUDA platform runs on GeForce GPUs [3].")
SOURCES = [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
            "source": "wikipedia"},
           {"n": 2, "title": "Santa Clara, California", "url": "https://en.wikipedia.org/wiki/Santa_Clara,_California",
            "domain": "en.wikipedia.org", "source": "wikipedia"}]

NV, JH, SC, CM = "Q182477", "Q305177", "Q159260", "Q5108223"
WD = "http://www.wikidata.org/entity/"


def page(title, extract, desc="", qid=None):
    p = {"title": title, "index": 1, "extract": extract, "description": desc}
    if qid:
        p["pageprops"] = {"wikibase_item": qid}
    return p


EXACT = {
    "Nvidia": page("Nvidia", "Nvidia Corporation is an American technology company headquartered in Santa Clara.", "American company", NV),
    "Jensen Huang": page("Jensen Huang", "Jen-Hsun Huang is a Taiwanese-American businessman and the CEO of Nvidia.", "Businessman", JH),
    "Santa Clara, California": page("Santa Clara, California", "Santa Clara is a city in Santa Clara County, California.", "City", SC),
    "Chris Malachowsky": page("Chris Malachowsky", "Chris Malachowsky is an American electrical engineer and co-founder of Nvidia.", "Engineer", CM),
}


def wiki_transport():
    def handler(req: httpx.Request):
        title = req.url.params.get("titles")
        p = EXACT.get(title) if title else None
        return httpx.Response(200, json={"query": {"pages": [p]}} if p else {"batchcomplete": True})
    return httpx.MockTransport(handler)


def b(a, prop, o, label, start=None, end=None):
    row = {"a": {"value": WD + a}, "b": {"value": WD + o}, "prop": {"value": WD + prop}, "propLabel": {"value": label}}
    if start:
        row["start"] = {"value": start}
    if end:
        row["end"] = {"value": end}
    return row


SPARQL_ROWS = {"results": {"bindings": [
    b(NV, "P112", JH, "founded by"), b(NV, "P112", CM, "founded by"),
    b(NV, "P159", SC, "headquarters location"),
    b(NV, "P169", JH, "chief executive officer", start="1993-04-05T00:00:00Z"),
    b(NV, "P169", JH, "chief executive officer", start="1993-04-05T00:00:00Z"),   # duplicate row (two qualifiers)
    b(NV, "P910", JH, "topic's main category"),                                  # bookkeeping: skipped
    b(NV, "P112", "Q999", "founded by"),                                         # not one of ours: skipped
]}}


def wikidata_transport(sparql_status=200, calls=None):
    def handler(req: httpx.Request):
        if calls is not None:
            calls.append(req.url.host)
        if req.url.host == "query.wikidata.org":
            if sparql_status != 200:
                return httpx.Response(sparql_status)
            return httpx.Response(200, json=SPARQL_ROWS)
        if req.url.host == "www.wikidata.org":
            ids = req.url.params.get("ids")
            if req.url.params.get("props") == "labels":
                return httpx.Response(200, json={"entities": {p: {"labels": {"en": {"value": "founded by" if p == "P112" else p}}}
                                                              for p in ids.split("|")}})
            claims = {"P112": [{"rank": "normal", "mainsnak": {"datavalue": {"value": {"id": JH}}}}]} if ids == NV else {}
            return httpx.Response(200, json={"entities": {ids: {"id": ids, "claims": claims}}})
        return wiki_transport().handle_request(req)
    return httpx.MockTransport(handler)


def test_check_entities_keeps_only_names_in_the_answer():
    data = {"entities": [
        {"name": "Nvidia", "en": "Nvidia", "kind": "company"},
        {"name": "Jensen Huang", "en": "Jensen Huang", "kind": "businessman"},
        {"name": "Elon Musk", "en": "Elon Musk", "kind": "businessman"},          # not in the answer
        {"name": "nvidia", "en": "Nvidia"},                                     # duplicate
        {"name": "1993", "en": "1993"},                                         # a number
        "junk",
    ]}
    out, dropped = check_entities(data, ANSWER)
    assert [e["name"] for e in out] == ["Nvidia", "Jensen Huang"]
    assert dropped == 2 and out[0]["kind"] == "company"
    assert check_entities({"nope": 1}, ANSWER) == ([], 0)


def test_fallback_entities_uses_wikipedia_sources_and_capitalised_names():
    names = [e["name"] for e in fallback_entities(ANSWER, SOURCES)]
    assert names[0] == "Nvidia" and "Santa Clara, California" in names and "Jensen Huang" in names
    assert "The" not in names and "Its" not in names


def test_both_named_and_when_label():
    s = both_named(ANSWER, ["Nvidia"], ["Jensen Huang"])
    assert s == {"text": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem.", "cites": [1]}
    assert both_named(ANSWER, ["Jensen Huang"], ["Santa Clara"]) is None
    assert when_label(1993, None, None) == "since 1993"
    assert when_label(1990, 2001, None) == "1990–2001"
    assert when_label(None, None, 2020) == "2020" and when_label(None, None, None) == ""


def test_parse_sparql_and_claims():
    links = parse_sparql(SPARQL_ROWS, {NV, JH, SC, CM})
    keys = {(ln["from"], ln["pid"], ln["to"]) for ln in links}
    assert keys == {(NV, "P112", JH), (NV, "P112", CM), (NV, "P159", SC), (NV, "P169", JH)}
    ceo = next(ln for ln in links if ln["pid"] == "P169")
    assert ceo["start"] == 1993 and ceo["label"] == "chief executive officer"
    ent = {"id": NV, "claims": {
        "P112": [{"rank": "normal", "mainsnak": {"datavalue": {"value": {"id": JH}}},
                  "qualifiers": {"P580": [{"datavalue": {"value": {"time": "+1993-04-05T00:00:00Z"}}}]}},
                 {"rank": "deprecated", "mainsnak": {"datavalue": {"value": {"id": CM}}}}],
        "P1343": [{"rank": "normal", "mainsnak": {"datavalue": {"value": {"id": JH}}}}],
        "P571": [{"rank": "normal", "mainsnak": {"datavalue": {"value": {"time": "+1993"}}}}]}}
    out = parse_claims(ent, {NV, JH, CM})
    assert [(x["pid"], x["to"], x["start"]) for x in out] == [("P112", JH, 1993)]
    q = sparql_query([NV, JH])
    assert "wd:Q182477 wd:Q305177" in q and "DeprecatedRank" in q


def test_rank_links_prefers_rerank_then_answer():
    links = [{"from": "A", "to": "B", "in_answer": None}, {"from": "A", "to": "C", "in_answer": {"text": "x", "cites": []}}]
    assert rank_links([dict(x) for x in links], None)[0]["to"] == "C"
    ranked = rank_links([dict(x) for x in links], [3.0, -1.0])
    assert ranked[0]["to"] == "B" and ranked[0]["score"] == 3.0


def conn_nim(reply):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            if "NAMED THINGS" in body["messages"][0]["content"]:
                return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})
        if req.url.path.endswith("/ranking"):
            body = json.loads(req.content)
            ranks = [{"index": i, "logit": 5.0 if "founded by Jensen" in p["text"] else -1.0}
                     for i, p in enumerate(body["passages"])]
            return httpx.Response(200, json={"rankings": ranks})
        return base(req)
    return httpx.MockTransport(handler)


REPLY = json.dumps({"entities": [
    {"name": "Nvidia", "en": "Nvidia", "kind": "company"},
    {"name": "Jensen Huang", "en": "Jensen Huang", "kind": "businessman"},
    {"name": "Chris Malachowsky", "en": "Chris Malachowsky", "kind": "engineer"},
    {"name": "Santa Clara", "en": "Santa Clara, California", "kind": "city"},
    {"name": "Atlantis", "en": "Atlantis", "kind": "city"},
]})


def engine(nv, s):
    return SimpleNamespace(nv=nv, s=s)


def test_connections_with_nvidia_and_sparql(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=conn_nim(REPLY)))
    svc = ConnectionsService(httpx.AsyncClient(transport=wikidata_transport()), "ua")
    out = asyncio.run(svc.connections(engine(nv, s), {"question": "Who founded Nvidia?", "answer": ANSWER, "sources": SOURCES}))
    assert [n["title"] for n in out["nodes"]] == ["Nvidia", "Jensen Huang", "Chris Malachowsky", "Santa Clara, California"]
    assert out["dropped"] == 1 and out["mode"] == "nvidia" and out["via"] == "sparql"
    assert out["rerank"] == s.rerank_model and out["link_rerank"]
    first = out["links"][0]
    assert (first["from"], first["label"], first["to"]) == (NV, "founded by", JH)       # rerank put it first
    assert first["in_answer"]["cites"] == [1] and first["url"].endswith("Q182477#P112") and first["n"] == 1
    ceo = next(ln for ln in out["links"] if ln["pid"] == "P169")
    assert ceo["when"] == "since 1993"
    hq = next(ln for ln in out["links"] if ln["pid"] == "P159")
    assert hq["in_answer"] is None                                 # the answer never names both in one sentence
    assert out["stated"] == 3 and out["unlinked"] == [] and out["warnings"] == [] and not out["note"]
    assert out["nodes"][0]["degree"] == 4


def test_connections_fallbacks(tmp_path):
    s = make_settings(tmp_path)
    nv = NvidiaClient(s)                                            # no NVIDIA key
    calls = []
    svc = ConnectionsService(httpx.AsyncClient(transport=wikidata_transport(sparql_status=503, calls=calls)), "ua")
    out = asyncio.run(svc.connections(engine(nv, s), {"question": "Nvidia", "answer": ANSWER, "sources": SOURCES}))
    assert out["mode"] == "lexical" and out["via"] == "api" and out["note"] and out["rerank"] is None
    assert [(ln["label"], ln["to"]) for ln in out["links"]] == [("founded by", JH)]
    assert "query.wikidata.org" in calls and "www.wikidata.org" in calls

    down = ConnectionsService(httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))), "ua")
    out = asyncio.run(down.connections(engine(nv, s), {"question": "q", "answer": ANSWER, "sources": SOURCES}))
    assert out["nodes"] == [] and out["links"] == [] and out["note"]


@pytest.mark.parametrize("reply,mode", [(json.dumps({"entities": [{"name": "Atlantis", "en": "Atlantis"}]}), "nvidia"),
                                        ("no json", "lexical")])
def test_connections_api(tmp_path, reply, mode):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=conn_nim(reply)))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.connections = ConnectionsService(httpx.AsyncClient(transport=wikidata_transport()), "ua")
    try:
        with TestClient(app) as c:
            assert "connections" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/connections", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200, r.text
            j = r.json()
            assert not j["cached"] and j["mode"] == mode and isinstance(j["links"], list)
            if mode == "nvidia":
                assert j["nodes"] == [] and j["note"]
                assert c.post("/api/connections", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
            assert c.post("/api/connections", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
            assert c.post("/api/connections", json={"turn_id": 999, "thread_id": tid}).status_code == 404
    finally:
        app.state.connections = None
