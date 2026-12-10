import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.places import (PlacesService, check_candidates, fallback_candidates, find_name, haversine_km, mentions,
                        parse_search, pick_hit, valid_coord)
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

ANSWER = ("The Taj Mahal is an ivory-white marble mausoleum in Agra, India [1]. It was commissioned in 1631 by "
          "Shah Jahan [1][2]. Its design draws on Humayun's Tomb in Delhi [2]. Many visitors also see Paris in their trips [3].")

SOURCES = [
    {"n": 1, "title": "Taj Mahal", "url": "https://en.wikipedia.org/wiki/Taj_Mahal", "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 2, "title": "Humayun's Tomb", "url": "https://en.wikipedia.org/wiki/Humayun%27s_Tomb", "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 3, "title": "Travel", "url": "https://example.com/travel", "domain": "example.com", "source": "web"},
]

PAGES = {
    "Taj Mahal": [{"index": 1, "title": "Taj Mahal", "description": "Mausoleum in Agra, India",
                   "coordinates": [{"lat": 27.175, "lon": 78.0421, "globe": "earth"}], "pageprops": {"wikibase_item": "Q9141"}}],
    "Agra": [{"index": 1, "title": "Agra", "description": "City in Uttar Pradesh, India",
              "coordinates": [{"lat": 27.18, "lon": 78.02}], "pageprops": {"wikibase_item": "Q42941"}}],
    "Delhi": [{"index": 1, "title": "Delhi", "description": "Capital territory of India",
               "coordinates": [{"lat": 28.61, "lon": 77.23}], "pageprops": {"wikibase_item": "Q1353"}}],
    "Paris": [{"index": 1, "title": "Paris, Texas", "description": "City in Texas, United States",
               "coordinates": [{"lat": 33.66, "lon": -95.55}]},
              {"index": 2, "title": "Paris", "description": "Capital city of France",
               "coordinates": [{"lat": 48.8567, "lon": 2.3522}], "pageprops": {"wikibase_item": "Q90"}},
              {"index": 3, "title": "Paris (disambiguation)", "description": ""}],
}


def wiki_transport(calls=None):
    def handler(req: httpx.Request):
        q = req.url.params.get("gsrsearch", "")
        if calls is not None:
            calls.append(q)
        key = next((k for k in PAGES if q.startswith(k)), None)
        return httpx.Response(200, json={"query": {"pages": PAGES[key]}} if key else {"batchcomplete": True})
    return httpx.MockTransport(handler)


def test_find_name_and_mentions():
    assert find_name("Agra", ANSWER) > 0 and find_name("agra, india", ANSWER) > 0
    assert find_name("Agr", ANSWER) == -1                      # whole words only
    assert find_name("Humayun's Tomb", ANSWER) > 0
    m = mentions(ANSWER, "Delhi")
    assert m == [{"text": "Its design draws on Humayun's Tomb in Delhi.", "cites": [2]}]
    assert mentions(ANSWER, "Shah Jahan")[0]["cites"] == [1, 2]


def test_check_candidates_drops_places_not_in_answer_and_dupes():
    data = {"places": [
        {"name": "Delhi", "en": "Delhi", "country": "India", "why": "Site of Humayun's Tomb"},
        {"name": "Agra", "en": "Agra", "country": "India", "why": "City of the Taj Mahal [1]"},
        {"name": "Mumbai", "en": "Mumbai", "country": "India", "why": "invented"},
        {"name": "agra", "en": "Agra", "country": "India"},
        {"name": "the", "en": "the"},
        "junk",
    ]}
    cands, dropped = check_candidates(data, ANSWER)
    assert [c["name"] for c in cands] == ["Agra", "Delhi"]      # sorted by first mention in the answer
    assert dropped == 2 and cands[0]["why"] == "City of the Taj Mahal"
    assert check_candidates({"nope": 1}, ANSWER) == ([], 0)


def test_fallback_candidates_use_wiki_titles_and_prepositions():
    names = [c["name"] for c in fallback_candidates(ANSWER, SOURCES)]
    assert names[:2] == ["Taj Mahal", "Agra"]
    assert "Delhi" in names and "Humayun's Tomb" in names
    assert "Paris" not in names                                 # no "in/at/near" before it, no Wikipedia source
    assert "Travel" not in names                                # not a Wikipedia source, not in the answer


def test_pick_hit_prefers_rerank_and_matching_title():
    hits = parse_search({"query": {"pages": PAGES["Paris"]}})
    cand = {"name": "Paris", "en": "Paris", "country": "France"}
    assert hits[2]["lat"] is None
    assert pick_hit(hits, cand)["title"] == "Paris"             # exact title wins without a reranker
    assert pick_hit(hits, cand, [5.0, -2.0, 0.0])["title"] == "Paris, Texas"
    assert pick_hit(hits, cand, [-5.0, 3.0, 9.0])["title"] == "Paris"   # no coordinates -> never picked
    assert pick_hit(hits, {"name": "Lyon", "en": "Lyon", "country": ""}) is None


def test_geometry_helpers():
    assert round(haversine_km((27.175, 78.0421), (28.61, 77.23))) in range(175, 185)   # Agra -> Delhi
    assert round(haversine_km((48.8567, 2.3522), (51.5072, -0.1276))) in range(340, 346)   # Paris -> London
    assert valid_coord(27.1, 78.0) and not valid_coord(95, 0) and not valid_coord(0, 0) and not valid_coord("x", 1)


def fake_engine(nv, s):
    return SimpleNamespace(nv=nv, s=s)


def places_nim(reply):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            if "geographic places" in body["messages"][0]["content"]:
                return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})
        if req.url.path.endswith("/ranking"):
            body = json.loads(req.content)
            ranks = [{"index": i, "logit": 4.0 if "France" in p["text"] else -1.0} for i, p in enumerate(body["passages"])]
            return httpx.Response(200, json={"rankings": ranks})
        return base(req)
    return httpx.MockTransport(handler)


REPLY = json.dumps({"places": [
    {"name": "Taj Mahal", "en": "Taj Mahal", "country": "India", "why": "The monument itself"},
    {"name": "Agra", "en": "Agra", "country": "India", "why": "Where it stands"},
    {"name": "Delhi", "en": "Delhi", "country": "India", "why": "Humayun's Tomb"},
    {"name": "Paris", "en": "Paris", "country": "France", "why": "Travel"},
    {"name": "Atlantis", "en": "Atlantis", "country": "", "why": "invented"},
]})


def test_places_service_with_nvidia(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=places_nim(REPLY)))
    svc = PlacesService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    out = asyncio.run(svc.places(fake_engine(nv, s), {"question": "Taj Mahal", "answer": ANSWER, "sources": SOURCES}))
    names = [p["title"] for p in out["places"]]
    assert names == ["Taj Mahal", "Agra", "Delhi", "Paris"]
    assert out["dropped"] == 1 and out["mode"] == "nvidia" and out["model"] == s.llm_fast_model
    paris = out["places"][3]
    assert paris["lat"] == 48.8567 and out["rerank"] == s.rerank_model     # rerank chose France over Texas
    assert [p["n"] for p in out["places"]] == [1, 2, 3, 4] and out["places"][0]["km_from_first"] == 0
    assert out["places"][2]["km_from_first"] in range(170, 190) and out["span_km"] > 6000
    assert out["places"][0]["mentions"][0]["cites"] == [1]
    assert {x["n"] for x in out["sources"]} == {1, 2, 3}
    assert out["places"][1]["wikidata"].endswith("Q42941") and "openstreetmap.org" in out["places"][1]["osm"]


def test_places_service_without_nvidia_and_with_wikipedia_down(tmp_path):
    s = make_settings(tmp_path)
    nv = NvidiaClient(s)
    svc = PlacesService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    out = asyncio.run(svc.places(fake_engine(nv, s), {"question": "Taj Mahal", "answer": ANSWER, "sources": SOURCES}))
    assert out["mode"] == "lexical" and out["note"] and out["rerank"] is None
    assert out["places"][0]["title"] == "Taj Mahal" and "Delhi" in [p["title"] for p in out["places"]]

    down = PlacesService(httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))), "ua")
    out = asyncio.run(down.places(fake_engine(nv, s), {"question": "q", "answer": ANSWER, "sources": SOURCES}))
    assert out["places"] == [] and out["warnings"] == ["wikipedia (HTTP 500)"] and out["note"]


@pytest.mark.parametrize("reply,count", [(json.dumps({"places": [{"name": "Atlantis", "en": "Atlantis"}]}), 0), ("no json", 0)])
def test_places_api(tmp_path, reply, count):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=places_nim(reply)))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.places = PlacesService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    try:
        with TestClient(app) as c:
            assert "places" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/places", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200, r.text
            j = r.json()
            assert len(j["places"]) == count and j["note"] and not j["cached"]
            assert c.post("/api/places", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
            assert c.post("/api/places", json={"turn_id": 999, "thread_id": tid}).status_code == 404
    finally:
        app.state.places = None


def test_pick_hit_prefers_direct_title_and_never_steals_another_places_page():
    cand = {"name": "Taj Mahal", "en": "Taj Mahal, Agra", "country": "India"}
    agra = parse_search({"query": {"pages": PAGES["Agra"]}})
    # "Taj Mahal, Agra" shares the word "Agra" with the Agra page, but Agra is another named place on this map
    assert pick_hit(agra, cand) is not None
    assert pick_hit(agra, cand, avoid=frozenset({"agra"})) is None
    taj = [h | {"index": 0, "exact": True} for h in parse_search({"query": {"pages": PAGES["Taj Mahal"]}})]
    # a direct title hit beats any rerank score
    assert pick_hit(taj + agra, cand, [-3.0, 9.0], frozenset({"agra"}))["title"] == "Taj Mahal"
    # missing and disambiguation pages are dropped
    assert parse_search({"query": {"pages": [{"title": "X", "missing": True},
                                             {"title": "Georgia", "pageprops": {"disambiguation": ""}}]}}) == []


def test_places_service_uses_direct_title_lookup(tmp_path):
    """Search ranks the city first and the model wrote "Taj Mahal, Agra": the direct title lookup still finds the monument."""
    def handler(req: httpx.Request):
        title = req.url.params.get("titles")
        if title:
            pages = PAGES["Taj Mahal"] if title.startswith("Taj Mahal") and "," not in title else (
                PAGES[title] if title in PAGES else [{"title": title, "missing": True}])
            return httpx.Response(200, json={"query": {"pages": pages}})
        q = req.url.params.get("gsrsearch", "")
        pages = PAGES["Agra"] if q.startswith("Taj") else PAGES.get(q.split(" ")[0], [])
        return httpx.Response(200, json={"query": {"pages": pages}})

    reply = json.dumps({"places": [{"name": "Taj Mahal", "en": "Taj Mahal", "country": "India", "why": "subject"},
                                   {"name": "Agra", "en": "Agra", "country": "India", "why": "city"}]})

    class NV:
        enabled = True
        async def chat(self, msgs, **kw):
            return reply
        async def rerank(self, q, docs):
            return [0.0] * len(docs)

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            svc = PlacesService(http, "test")
            eng = SimpleNamespace(nv=NV(), s=SimpleNamespace(llm_fast_model="b", llm_model="l", rerank_model="r"))
            return await svc.places(eng, {"question": "Where is the Taj Mahal?", "answer": ANSWER, "sources": SOURCES})

    r = asyncio.run(run())
    assert [p["title"] for p in r["places"]] == ["Taj Mahal", "Agra"]
    assert r["candidates"][:2] == ["Taj Mahal", "Agra"] and r["unmatched_names"] == []


def test_places_service_adds_the_subject_the_model_skipped():
    """The model listed only Agra; the Taj Mahal (a Wikipedia source the answer names) is added via its exact page,
    while Humayun's Tomb without a direct page with coordinates is quietly left out, not counted as unmatched."""
    def handler(req: httpx.Request):
        title = req.url.params.get("titles")
        if title:
            pages = PAGES.get(title, [{"title": title, "missing": True}])
            return httpx.Response(200, json={"query": {"pages": pages}})
        q = req.url.params.get("gsrsearch", "")
        return httpx.Response(200, json={"query": {"pages": PAGES.get(q.split(" ")[0], [])}})

    class NV:
        enabled = True
        async def chat(self, msgs, **kw):
            assert "main subject" in msgs[0]["content"]
            return json.dumps({"places": [{"name": "Agra", "en": "Agra", "country": "India", "why": "city"}]})
        async def rerank(self, q, docs):
            return [0.0] * len(docs)

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            eng = SimpleNamespace(nv=NV(), s=SimpleNamespace(llm_fast_model="b", llm_model="l", rerank_model="r"))
            return await PlacesService(http, "test").places(eng, {"question": "Where is the Taj Mahal?", "answer": ANSWER,
                                                                  "sources": SOURCES})

    r = asyncio.run(run())
    assert [p["title"] for p in r["places"]] == ["Taj Mahal", "Agra"]
    assert r["unmatched"] == 0 and r["mode"] == "nvidia"
