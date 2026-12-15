import asyncio
import json

import httpx
from fastapi.testclient import TestClient

from app.main import app
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from app.trends import (TrendsService, asked_measures, question_names, check_answer, decimal_year, extract_series, fmt_value,
                        named_in, numbers_in, summarize)
from conftest import DOCS, FakeSource

USD = "http://www.wikidata.org/entity/Q4917"
INR = "http://www.wikidata.org/entity/Q80524"
PCT = "http://www.wikidata.org/entity/Q11229"
REF = [{"snaks": {"P854": [{"datavalue": {"value": "https://data.worldbank.org/x"}}],
                  "P248": [{"datavalue": {"value": {"id": "Q21540096"}}}]}}]
WIKI_ONLY = [{"snaks": {"P143": [{"datavalue": {"value": {"id": "Q328"}}}]}}]


def q(amount, when, unit="1", precision=9, **kw):
    return {"mainsnak": {"snaktype": "value", "datavalue": {"value": {"amount": amount, "unit": unit}}},
            "qualifiers": {"P585": [{"datavalue": {"value": {"time": when, "precision": precision}}}]},
            "rank": "normal"} | kw


def y(year):
    return f"+{year}-00-00T00:00:00Z"


NVIDIA = {
    "P2139": [q("+10918000000", y(2019), USD), q("+10918000000", y(2019), USD, references=REF),
              q("+16675000000", y(2021), USD), q("+26974000000", y(2023), USD), q("+60922000000", y(2024), USD),
              q("+1", y(2020), USD, rank="deprecated"),
              q("+99000000000", y(2022), INR)],                      # another currency: dropped
    "P1128": [q("+13775", y(2019)), q("+29600", y(2024))],           # only 2 points: no chart
    "P2295": [q("+4141000000", y(2020), USD), q("+9752000000", y(2022), USD), q("+4368000000", y(2023), USD),
              q("+29760000000", y(2024), USD)],
    "P1082": [q("+5", "+2020-00-00T00:00:00Z", precision=7)],       # century precision: not a point
}
INDIA = {"P1082": [q("+1240613620", y(2011), references=REF), q("+1338676785", y(2018)), q("+1428627663", y(2023))],
         "P2131": [q("+1.8e12", y(2011), USD), q("+2.7e12", y(2018), USD), q("+3.55e12", y(2023), USD)]}
CHINA = {"P1082": [q("+1344130000", y(2011)), q("+1402760000", y(2018)), q("+1410710000", y(2023))]}
CLAIMS = {"Q182477": NVIDIA, "Q668": INDIA, "Q148": CHINA, "Q11660": {}}
LABELS = {"Q182477": "Nvidia", "Q668": "India", "Q148": "People's Republic of China", "Q11660": "CUDA",
          "Q21540096": "World Bank Open Data"}
DESCS = {"Q182477": "American technology company", "Q668": "country in South Asia", "Q148": "country in East Asia",
         "Q11660": "parallel computing platform"}


def transport(calls=None, search=("Q182477",)):
    def handler(req: httpx.Request):
        p = dict(req.url.params)
        if calls is not None:
            calls.append(p)
        if "wikipedia.org" in req.url.host:
            return httpx.Response(200, json={"query": {"pages": [
                {"index": i, "title": LABELS[s], "pageprops": {"wikibase_item": s}} for i, s in enumerate(search)]}})
        ents = {}
        for qid in p["ids"].split("|"):
            e = {}
            if "labels" in p.get("props", ""):
                e["labels"] = {"en": {"value": LABELS[qid]}} if qid in LABELS else {}
            if "aliases" in p.get("props", "") and qid == "Q148":
                e["aliases"] = {"en": [{"value": "PRC"}, {"value": "China"}]}
            if "descriptions" in p.get("props", ""):
                e["descriptions"] = {"en": {"value": DESCS.get(qid, "")}}
            if "claims" in p.get("props", ""):
                e["claims"] = CLAIMS.get(qid, {})
                e["sitelinks"] = {"enwiki": {"url": f"https://en.wikipedia.org/wiki/{LABELS.get(qid, qid)}"}}
            ents[qid] = e
        return httpx.Response(200, json={"entities": ents})
    return httpx.MockTransport(handler)


def service(calls=None, **kw):
    return TrendsService(httpx.AsyncClient(transport=transport(calls, **kw)), "test-agent")


class Eng:
    def __init__(self, s, nv):
        self.s, self.nv = s, nv


def turn(question, answer, wikidata=()):
    return {"question": question, "answer": answer,
            "sources": [{"n": i + 1, "extra": {"wikidata": w}} for i, w in enumerate(wikidata)]}


# ------------------------------------------------------------------------------------------ pure helpers
def test_formatting_and_dates():
    assert fmt_value(60922000000, "Q4917", {}) == "US$60.92 billion"
    assert fmt_value(1428627663, "1", {}) == "1.43 billion"
    assert fmt_value(5.4, "Q11229", {}) == "5.4%" and fmt_value(12.0, "Q11229", {}) == "12%"
    assert fmt_value(70.2, "Q577", {}) == "70.2 years"
    assert fmt_value(3, "Q9", {"Q9": "Kenyan shilling"}) == "3 Kenyan shilling"
    assert decimal_year("+2023-07-01T00:00:00Z") == (2023.5, 2023, "2023-07-01")
    assert decimal_year("garbage") is None


def test_extract_series_one_point_per_date_one_unit():
    ser = extract_series(NVIDIA, LABELS)
    assert set(ser) == {"P2139", "P2295"}                   # employees has 2 points, population a century date
    rev = ser["P2139"]
    assert rev["unit"] == "Q4917" and rev["unit_label"] == "US$" and rev["other_units"] == ["Q80524"]
    assert [p["year"] for p in rev["points"]] == [2019, 2021, 2023, 2024]    # deprecated 2020 dropped
    assert rev["points"][0]["ref"] == {"label": "World Bank Open Data", "url": "https://data.worldbank.org/x"}
    assert rev["points"][-1]["text"] == "US$60.92 billion" and rev["points"][-1]["date"] == "2024"


def test_imported_from_wikipedia_is_not_a_reference():
    ser = extract_series({"P1082": [q("+1", y(2000), references=WIKI_ONLY), q("+2", y(2001)), q("+3", y(2002))]}, {})
    assert all(p["ref"] is None for p in ser["P1082"]["points"])


def test_summary_growth_and_peak():
    pts = extract_series(NVIDIA, LABELS)["P2139"]["points"]
    s = summarize(pts, "Q4917", LABELS)
    assert s["direction"] == "up" and round(s["change_pct"]) == 458 and s["cagr"] > 40
    assert s["text"].startswith("Rose 458%, from US$10.92 billion (2019) to US$60.92 billion (2024)")
    profit = summarize(extract_series(NVIDIA, LABELS)["P2295"]["points"], "Q4917", LABELS)
    assert profit["peak"] is None                         # the latest value is the highest
    dip = extract_series({"P2295": [q("+10", y(2020)), q("+30", y(2021)), q("+20", y(2022))]}, {})["P2295"]["points"]
    s = summarize(dip, "1", {})
    assert s["peak"] == {"text": "30", "date": "2021"} and "Highest: 30 in 2021." in s["text"]
    rate = extract_series({"P1279": [q("+5.1", y(2020), PCT), q("+5.2", y(2021), PCT), q("+5.0", y(2022), PCT)]}, {})
    assert summarize(rate["P1279"]["points"], "Q11229", {})["direction"] == "flat"


def test_answer_check_same_year_latest_and_nearest_number():
    pts = extract_series(NVIDIA, LABELS)["P2139"]["points"]
    ans = ("In fiscal 2024, Nvidia's revenue was $60.9 billion and its net income was $29.8 billion [1]. "
           "Revenue in 2021 was $26 billion [2]. Its revenue is about $61 billion today [3]. "
           "In 2020, revenue was $11 billion.")
    checks = check_answer(ans, "P2139", pts, "count")
    assert [c["status"] for c in checks] == ["match", "differs", "match"]     # 2020 has no Wikidata point: skipped
    assert checks[0]["says"] == "60.9 billion" and checks[0]["cites"] == [1] and checks[0]["wikidata_date"] == "2024"
    assert checks[1]["wikidata"] == "US$16.68 billion" and checks[1]["wikidata_date"] == "2021"
    profit = check_answer(ans, "P2295", extract_series(NVIDIA, LABELS)["P2295"]["points"], "count")
    assert profit[0]["says"] == "29.8 billion" and profit[0]["status"] == "match"
    assert numbers_in("It had 3 founders in 1993.", False) == []
    assert numbers_in("Inflation was 5.4% in 2023.", True) == [(5.4, "5.4%")]


def test_question_helpers():
    assert named_in("India vs China population", "India") and not named_in("India population", "People's Republic of China")
    assert named_in("Population of China", "China (country)")
    assert not named_in("India vs China population", "Population (United States)")
    assert asked_measures("How has India's population and GDP changed?")[:2] == ["P1082", "P2131"]


# ------------------------------------------------------------------------------------------ service
def test_trends_single_entity_with_nvidia(online_nv):
    s, nv = online_nv
    out = asyncio.run(service().trends(Eng(s, nv), turn(
        "How much revenue does Nvidia make?", "Nvidia's revenue was $60.9 billion in 2024 [1].", ["Q182477", "Q11660"])))
    assert [e["id"] for e in out["entities"]] == ["Q182477"]
    assert out["mode"] == "nvidia" and out["rerank"] == s.rerank_model
    assert out["measures"][0]["pid"] == "P2139" and out["measures"][0]["asked"]       # named in the question: first
    assert out["check"] == {"match": 1, "differs": 0} and not out["warnings"]
    assert out["picked_by"]["chosen"] == "Q182477"
    json.dumps(out)


def test_trends_two_named_entities_share_one_chart(online_nv):
    s, nv = online_nv
    out = asyncio.run(service().trends(Eng(s, nv), turn(
        "India vs China population", "India has about 1.43 billion people and China 1.41 billion [1][2].", ["Q668", "Q148"])))
    assert {e["id"] for e in out["entities"]} == {"Q668", "Q148"}
    assert {e["label"] for e in out["entities"]} == {"India", "China"}       # the name the question uses
    pop = out["measures"][0]
    assert pop["pid"] == "P1082" and len(pop["lines"]) == 2 and pop["asked"]
    assert [m["pid"] for m in out["measures"]] == ["P1082", "P2131"]


def test_trends_without_nvidia_uses_words_and_search(offline_nv):
    s, nv = offline_nv
    calls = []
    out = asyncio.run(service(calls, search=("Q668",)).trends(Eng(s, nv), turn(
        "Population of India", "India's population is about 1.4 billion.")))
    assert out["mode"] == "lexical" and out["rerank"] is None and out["note"]
    assert any(c.get("generator") == "search" for c in calls)
    assert out["measures"][0]["pid"] == "P1082" and out["check"]["match"] == 1


def test_trends_nothing_to_chart(offline_nv):
    s, nv = offline_nv
    out = asyncio.run(service().trends(Eng(s, nv), turn("What is CUDA?", "CUDA is a platform.", ["Q11660"])))
    assert out["measures"] == [] and "no dated figures" in out["note"]
    out = asyncio.run(service().trends(Eng(s, nv), turn("How do plants grow?", "With light.", ["Q182477"])))
    assert out["measures"] == [] and out["entities"] == [] and out["note"]
    bad = TrendsService(httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))), "ua")
    out = asyncio.run(bad.trends(Eng(s, nv), turn("Population of India", "x")))
    assert out["measures"] == [] and out["warnings"] == ["wikipedia (HTTP 500)"]


def test_trends_api_caches_on_the_answer(tmp_path, online_nv):
    s, nv = online_nv
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.trends = service()
    try:
        with TestClient(app) as c:
            assert "trends" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "Nvidia revenue growth", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/trends", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200, r.text
            j = r.json()
            assert not j["cached"] and j["measures"] and j["measures"][0]["pid"] == "P2139"
            assert c.post("/api/trends", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
            assert c.post("/api/trends", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.trends = None


def test_answer_check_assigns_sentences_to_the_item_they_name():
    pts = extract_series(INDIA, LABELS)["P1082"]["points"]
    ans = ("India overtook China in 2023 with a population of about 1.43 billion [1]. "
           "China's population was 1.41 billion in 2023 [2]. The population is 1.6 billion.")
    mine = check_answer(ans, "P1082", pts, "count", ["India"], ["People's Republic of China", "China"])
    assert [c["says"] for c in mine] == ["1.43 billion"]          # China's sentence and the unnamed one are skipped
    assert check_answer("Its population is 1.6 billion.", "P1082", pts, "count")[0]["status"] == "differs"
    assert check_answer("Its population is 1.52 billion.", "P1082", pts, "count")[0]["status"] == "differs"   # > 5% off


def test_question_names():
    assert question_names("india vs china population") == ["India", "China"]
    assert question_names("India vs China population") == ["India", "China"]
    assert question_names("What is Apple's market cap?") == ["Apple"]
    assert question_names("GDP of United States")[0] == "United States"


APPLE = {"Q312": {"P2139": [q("+260e9", y(2019), USD), q("+274e9", y(2020), USD), q("+383e9", y(2023), USD)]}, "Q89": {}}


def titles_transport(calls):
    """Wikipedia: exact titles (lower-case 'china' normalised, 'China' a redirect) and a search; Wikidata as above."""
    labels = LABELS | {"Q312": "Apple Inc.", "Q89": "apple"}
    descs = DESCS | {"Q312": "American technology company", "Q89": "fruit of the apple tree"}
    claims = CLAIMS | APPLE

    def handler(req):
        p = dict(req.url.params)
        calls.append(p)
        if "wikipedia.org" in req.url.host:
            if "titles" in p:
                pages = []
                for t in p["titles"].split("|"):
                    qid = {"India": "Q668", "People's Republic of China": "Q148", "Apple": "Q89"}.get(t)
                    if t == "China":
                        pages.append({"title": "People's Republic of China", "pageprops": {"wikibase_item": "Q148"}})
                    elif qid:
                        pages.append({"title": t, "pageprops": {"wikibase_item": qid}})
                    else:
                        pages.append({"title": t, "missing": True})
                return httpx.Response(200, json={"query": {"redirects": [{"from": "China", "to": "People's Republic of China"}],
                                                           "pages": pages}})
            return httpx.Response(200, json={"query": {"pages": [{"index": 1, "title": "Apple Inc.", "pageprops": {"wikibase_item": "Q312"}}]}})
        ents = {}
        for qid in p["ids"].split("|"):
            e = {"labels": {"en": {"value": labels[qid]}}, "descriptions": {"en": {"value": descs.get(qid, "")}}}
            if "claims" in p["props"]:
                e["claims"] = claims.get(qid, {})
            ents[qid] = e
        return httpx.Response(200, json={"entities": ents})
    return httpx.MockTransport(handler)


def test_names_in_the_question_are_found_by_exact_title(offline_nv):
    s, nv = offline_nv
    calls = []
    svc = TrendsService(httpx.AsyncClient(transport=titles_transport(calls)), "ua")
    out = asyncio.run(svc.trends(Eng(s, nv), turn("india vs china population", "Both have over a billion people.")))
    assert {e["label"] for e in out["entities"]} == {"India", "China"} and out["picked_by"]["origin"] == "question"
    assert len(out["measures"][0]["lines"]) == 2


def test_an_item_without_figures_gives_way_to_the_next(offline_nv):
    s, nv = offline_nv
    svc = TrendsService(httpx.AsyncClient(transport=titles_transport([])), "ua")
    out = asyncio.run(svc.trends(Eng(s, nv), turn("What is Apple's revenue?", "Apple's revenue was $383 billion in 2023.")))
    assert [e["id"] for e in out["entities"]] == ["Q312"] and out["picked_by"]["chosen"] == "Q312"
    assert out["measures"][0]["pid"] == "P2139" and out["check"]["match"] == 1
