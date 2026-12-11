import asyncio
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.debate import debate_stream, parse_points, parse_rebuttals, score_point, tally, verdict
from app.infographic import check_card, extractive_card, infographic, number_in
from app.main import app
from app.nvidia import NvidiaClient
from app.perspectives import PerspectiveService, parse_map, quote_found, year_matrix, years_of
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

# ------------------------------------------------------------------ fake NVIDIA for the new prompts
PERSPECTIVE_REPLY = {
    "common": ["Nvidia is a technology company that makes GPUs [en][ru][hi][xx]", "Bad"],
    "editions": {"ru": {"emphasis": "Founding and founders", "unique": ["Calls it a pioneer"]}, "fr": {"emphasis": "x"}},
    "differences": [
        {"aspect": "Founding year", "views": [
            {"lang": "en", "says": "Founded in 1993", "quote": "founded in 1993"},
            {"lang": "ru", "says": "Founded in 1994", "quote": "основана в 1994 году"},
            {"lang": "ru", "says": "duplicate", "quote": "x"}]},
        {"aspect": "Only one side", "views": [{"lang": "en", "says": "x", "quote": "y"}]},
    ],
}


def new_modes_transport():
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            sys_prompt = body["messages"][0]["content"]
            user = body["messages"][-1]["content"]
            content = None
            if "language editions of Wikipedia" in sys_prompt:
                content = "Sure: " + json.dumps(PERSPECTIVE_REPLY, ensure_ascii=False)
            elif "formal debate" in sys_prompt and "OTHER side's points" in sys_prompt:
                content = json.dumps({"rebuttals": [{"target": 1, "text": "Nvidia was founded in 1993, not later [1]."},
                                                    {"target": 9, "text": "Bananas are fruit [3]."},
                                                    {"target": 1, "text": "x"}]})
            elif "formal debate" in sys_prompt:
                if "FOR side" in sys_prompt:
                    content = json.dumps({"points": ["Nvidia was founded in 1993 by Jensen Huang [1].",
                                                     "CUDA lets developers use GPUs for general processing [2].",
                                                     "It invented time travel [42]."], "concede": "Bananas [3]."})
                else:
                    content = json.dumps({"points": ["A banana is an edible fruit [1]."], "concede": ""})
            elif "neutral debate moderator" in sys_prompt:
                content = "<think>hmm</think>The evidence settles the founding year [1] but not much else."
            elif "one-page infographic" in sys_prompt:
                content = json.dumps({"title": "Nvidia at a glance", "subtitle": "The GPU company",
                                      "stats": [{"value": "1993", "label": "Founded", "cite": 1},
                                                {"value": "2001", "label": "Made up", "cite": 1},
                                                {"value": "5", "label": "Bad cite", "cite": 9}],
                                      "points": [{"text": "Founded by Jensen Huang [1]", "cite": 1},
                                                 {"text": "Makes GPUs", "cite": 7}],
                                      "takeaway": "A GPU pioneer [1]."})
            if content is not None:
                return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})
        return base(req)
    return httpx.MockTransport(handler)


@pytest.fixture
def nv_new(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    return s, NvidiaClient(s, client=httpx.AsyncClient(transport=new_modes_transport()))


def engine_with(s, nv):
    return AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})


# ------------------------------------------------------------------ perspectives
EN = "Nvidia Corporation is an American technology company founded in 1993 by Jensen Huang. It designs GPUs. In 2006 it released CUDA."
RU = "Nvidia — американская технологическая компания, основана в 1994 году Дженсеном Хуангом. Производит графические процессоры с 1999 года."
HI = "एनविडिया एक अमेरिकी प्रौद्योगिकी कंपनी है जिसकी स्थापना 1993 में हुई।"


def wiki_transport(fail=False):
    def handler(req: httpx.Request):
        if fail:
            return httpx.Response(503)
        p = dict(req.url.params)
        lang = req.url.host.split(".")[0]
        if p.get("generator") == "search":
            return httpx.Response(200, json={"query": {"pages": [
                {"index": 1, "title": "Nvidia", "langlinks": [{"lang": "ru", "title": "Nvidia"}, {"lang": "hi", "title": "एनविडिया"},
                                                              {"lang": "zh", "title": "英伟达"}, {"lang": "de", "title": "Nvidia"}]}]}})
        texts = {"en": EN, "ru": RU, "hi": HI}
        if lang == "zh":
            return httpx.Response(200, json={"query": {"pages": [{"title": "英伟达", "missing": True}]}})
        return httpx.Response(200, json={"query": {"pages": [{"title": p["titles"], "extract": texts[lang],
                                                             "fullurl": f"https://{lang}.wikipedia.org/wiki/x", "length": 5000}]}})
    return httpx.MockTransport(handler)


def test_perspective_helpers():
    assert quote_found("основана в 1994 году", RU) and quote_found("«Founded in 1993»", "it was founded in 1993 by")
    assert quote_found("American technology … founded in 1993", EN)
    assert not quote_found("founded in 1995", EN) and not quote_found("ab", EN)
    assert years_of(EN) == [1993, 2006]
    eds = [{"lang": "en", "exists": True, "years": [1993, 2006]}, {"lang": "ru", "exists": True, "years": [1994, 1999]},
           {"lang": "hi", "exists": True, "years": [1993]}, {"lang": "zh", "exists": False, "years": []}]
    m = {r["year"]: r for r in year_matrix(eds)}
    assert m[1993]["langs"] == ["en", "hi"] and not m[1993]["all"] and m[1994]["langs"] == ["ru"]


def test_parse_map_checks_languages_and_quotes():
    eds = [{"lang": "en", "exists": True, "intro": EN}, {"lang": "ru", "exists": True, "intro": RU}]
    out = parse_map(json.dumps(PERSPECTIVE_REPLY, ensure_ascii=False), eds)
    assert out["common"][0]["langs"] == ["en", "ru"] and "[" not in out["common"][0]["text"]
    assert set(out["per_edition"]) == {"ru"}
    assert len(out["differences"]) == 1
    views = out["differences"][0]["views"]
    assert [v["lang"] for v in views] == ["en", "ru"] and all(v["quote_found"] for v in views)
    assert parse_map("not json", eds) is None


def test_perspectives_build_with_nvidia(nv_new):
    s, nv = nv_new
    svc = PerspectiveService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    out = asyncio.run(svc.build(engine_with(s, nv), "Nvidia"))
    eds = {e["lang"]: e for e in out["editions"]}
    assert [e["lang"] for e in out["editions"]] == ["en", "zh", "hi", "es", "ar", "ru"]
    assert eds["en"]["exists"] and eds["ru"]["exists"] and eds["hi"]["exists"]
    assert not eds["zh"]["exists"] and not eds["es"]["exists"] and not eds["ar"]["exists"]
    assert out["nvidia"] and out["stats"] == {"editions": 3, "differences": 1, "quotes": 2, "quotes_found": 2}
    assert out["home"] == "en" and out["years"]
    json.dumps(out)


def test_perspectives_without_nvidia_and_offline(offline_nv):
    s, nv = offline_nv
    svc = PerspectiveService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    out = asyncio.run(svc.build(engine_with(s, nv), "Nvidia"))
    assert not out["nvidia"] and out["note"] and out["differences"] == [] and out["stats"]["editions"] == 3
    bad = PerspectiveService(httpx.AsyncClient(transport=wiki_transport(fail=True)), "ua")
    with pytest.raises(RuntimeError):
        asyncio.run(bad.build(engine_with(s, nv), "Nvidia"))


# ------------------------------------------------------------------ debate
ITEMS = [{"n": 1, "passage": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem."},
         {"n": 2, "passage": "CUDA is a platform that lets developers use a GPU for general purpose processing."}]


def test_score_point_and_tally():
    p = score_point("Nvidia was founded in 1993 by Jensen Huang [1][9].", ITEMS)
    assert p["cites"] == [1] and p["status"] == "backed" and "[9]" not in p["text"]
    assert score_point("Bananas are yellow and tasty [2].", ITEMS)["status"] == "cited"
    assert score_point("No citation here at all.", ITEMS)["status"] == "none"
    side = {"points": [p, score_point("x y z [2]", ITEMS)], "rebuttals": [score_point("none", ITEMS)]}
    assert tally(side) == {"backed": 1, "cited": 1, "none": 1, "score": 2.5}
    sides = {"for": {"points": [p], "tally": {"score": 4}}, "against": {"points": [p], "tally": {"score": 3}}}
    assert verdict(sides)["winner"] is None
    sides["for"]["tally"]["score"] = 6
    assert verdict(sides)["winner"] == "for"
    assert parse_points("nope", ITEMS) is None and parse_rebuttals("{}", ITEMS, 2) is None


def test_debate_stream_with_nvidia(nv_new):
    s, nv = nv_new
    events = asyncio.run(_collect(debate_stream(engine_with(s, nv), "Nvidia was founded in 1993")))
    types = [e["type"] for e in events]
    assert types.count("opening") == 2 and types.count("rebuttal") == 2 and types[-2:] == ["verdict", "done"]
    op = {e["side"]: e for e in events if e["type"] == "opening"}
    assert len(op["for"]["points"]) == 3 and op["for"]["points"][2]["status"] == "none"   # [42] removed
    assert op["for"]["points"][0]["status"] == "backed"
    rb = {e["side"]: e for e in events if e["type"] == "rebuttal"}
    assert rb["for"]["rebuttals"][0]["target"] == 1 and rb["against"]["rebuttals"][1]["target"] is None
    v = events[-2]
    assert v["winner"] == "for" and v["tally"]["for"]["score"] > v["tally"]["against"]["score"]
    assert v["note"].startswith("The evidence settles") and "[1]" not in v["note"] and "think" not in v["note"]


def test_debate_without_nvidia(offline_nv):
    s, nv = offline_nv
    events = asyncio.run(_collect(debate_stream(engine_with(s, nv), "Nvidia was founded in 1993")))
    assert [e["type"] for e in events][-2:] == ["evidence", "error"] and events[-2]["items"]


async def _collect(gen):
    return [e async for e in gen]


# ------------------------------------------------------------------ infographic
TEXTS = {1: "Nvidia was founded in 1993 by Jensen Huang. It employs 29,600 people.", 2: "CUDA arrived in 2006."}


def test_number_check_and_card_validation():
    assert number_in("29,600", TEXTS[1]) and number_in("1993", TEXTS[1]) and not number_in("2001", TEXTS[1])
    assert not number_in("no digits", TEXTS[1])
    card = check_card({"title": "T", "stats": [{"value": "1993", "label": "Founded", "cite": 1},
                                               {"value": "2001", "label": "Wrong", "cite": 1}],
                       "points": [{"text": "Founded [1]", "cite": 1}, {"text": "bad cite", "cite": 5}]}, TEXTS)
    assert card["stats"] == [{"value": "1993", "label": "Founded", "cite": 1}] and card["dropped"] == 1
    assert card["points"][0]["text"] == "Founded" and card["points"][1]["cite"] is None
    assert check_card({"stats": []}, TEXTS) is None


def test_extractive_card():
    ans = "Nvidia was founded in 1993 by Jensen Huang [1]. It has 29,600 employees [1]. CUDA came out in 2006 [2]."
    card = extractive_card("When was Nvidia founded?", ans, TEXTS)
    assert card["title"] == "When was Nvidia founded" and len(card["points"]) == 2
    assert {s["value"] for s in card["stats"]} >= {"1993", "29,600", "2006"} - {"2006"}


def test_infographic_api_caches(tmp_path, nv_new):
    s, nv = nv_new
    app.state.engine = engine_with(s, nv)
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        h = c.get("/api/health").json()["features"]
        assert {"perspectives", "debate", "infographic"} <= set(h)
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/infographic", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["mode"] == "nvidia" and j["title"] == "Nvidia at a glance" and j["dropped"] == 2
        assert [x["value"] for x in j["stats"]] == ["1993"] and j["sources"][0]["n"] == 1
        assert c.post("/api/infographic", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/infographic", json={"turn_id": 999, "thread_id": tid}).status_code == 404
        body = c.post("/api/debate", json={"motion": "Nvidia was founded in 1993"}).text
        assert '"type": "verdict"' in body
        assert c.post("/api/debate", json={"motion": "x"}).status_code == 422


def test_perspectives_api(tmp_path, nv_new):
    s, nv = nv_new
    app.state.engine = engine_with(s, nv)
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.perspectives = PerspectiveService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    with TestClient(app) as c:
        j = c.post("/api/perspectives", json={"topic": "Nvidia"}).json()
        assert j["stats"]["differences"] == 1
        app.state.perspectives = PerspectiveService(httpx.AsyncClient(transport=wiki_transport(fail=True)), "ua")
        assert c.post("/api/perspectives", json={"topic": "Nvidia"}).status_code == 502
    app.state.perspectives = None


def test_uncite_tidies_spacing():
    from app.infographic import uncite
    assert uncite("A GPU pioneer [1].") == "A GPU pioneer." and uncite("x [1] , y [2]") == "x, y"


def test_parse_map_salvages_a_reply_cut_off_by_the_token_limit():
    from app.perspectives import repair_json
    eds = [{"lang": "en", "exists": True, "intro": "The Taj Mahal is a mausoleum in Agra."},
           {"lang": "ru", "exists": True, "intro": "Тадж-Махал — мавзолей в Агре."}]
    full = json.dumps({"common": ["A mausoleum in Agra [en][ru]"],
                       "editions": {"en": {"emphasis": "Architecture", "unique": []}},
                       "differences": [{"aspect": "Tone", "views": [{"lang": "en", "says": "x", "quote": "a mausoleum in Agra"},
                                                                    {"lang": "ru", "says": "y", "quote": "мавзолей в Агре"}]},
                                       {"aspect": "Cut", "views": [{"lang": "en", "says": 'a "quoted, word'}]}]},
                      ensure_ascii=False)
    cut = full[:full.index("Cut") + 30]                # the reply stops in the middle of the second difference
    out = parse_map("Here you go:\n" + cut, eds)
    assert out and out["common"][0]["langs"] == ["en", "ru"]
    assert [d["aspect"] for d in out["differences"]] == ["Tone"] and out["differences"][0]["views"][1]["quote_found"]
    assert parse_map('{"common": ["A [en][ru]",], "differences": []}', eds)["common"][0]["text"] == "A"   # trailing comma
    assert repair_json('{"a": "unterminated') == {}
