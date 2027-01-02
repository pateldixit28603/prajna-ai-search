import asyncio
import json
from types import SimpleNamespace

import httpx

from app.datasets import (DatasetsService, apa_dataset, clean_judgements, clean_plan, clean_text, human_bytes,
                          licence_kind, parse_hf, parse_zenodo, summarize)

HF_ITEMS = [
    {"id": "zeroshot/twitter-financial-news-sentiment", "author": "zeroshot", "gated": False, "private": False,
     "lastModified": "2024-02-23T19:04:10.000Z", "createdAt": "2022-09-01T21:21:56.000Z", "likes": 185, "downloads": 12351,
     "description": "\n\t\n\t\tDataset Description\n\t\nThe Twitter Financial News dataset is an English-language dataset of "
                    "finance tweets annotated with their sentiment.",
     "tags": ["task_categories:text-classification", "language:en", "license:mit", "size_categories:10K<n<100K",
              "format:csv", "modality:text", "library:datasets", "region:us", "twitter", "finance"]},
    {"id": "someone/gated-sentiment", "gated": "manual", "downloads": 40, "description": "Sentiment of reviews.",
     "tags": ["license:cc-by-nc-4.0", "format:parquet"]},
    {"id": "me/private", "private": True, "tags": []},
    {"id": "x/unrelated-cooking", "downloads": 9, "description": "Recipes.", "tags": []},
] + [{"id": f"series/sentiment-{w}", "downloads": 5, "description": "Sentiment part.", "tags": []} for w in ("tweets", "reviews", "news")]
ZENODO_HITS = {"hits": {"total": 2, "hits": [
    {"id": 5153542, "doi": "10.5061/dryad.qbzkh18gs", "updated": "2022-04-01T10:00:00+00:00",
     "links": {"self_html": "https://zenodo.org/records/5153542"}, "stats": {"downloads": 66, "unique_downloads": 60},
     "files": [{"key": "Table_S1.xlsx", "size": 89256, "links": {"self": "https://zenodo.org/api/records/5153542/files/Table_S1.xlsx/content"}}],
     "metadata": {"title": "Sentiment of tweets about markets", "publication_date": "2022-03-31",
                  "description": "<p><span>Annotated <i>sentiment</i> labels &amp; scores.</span></p>", "access_right": "open",
                  "license": {"id": "cc-by-4.0"}, "creators": [{"name": "Flexas, Jaume"}, {"name": "Diaz, Maria"}],
                  "keywords": ["sentiment", "twitter"]}},
    {"id": 99, "metadata": {"title": "Closed survey on sentiment", "access_right": "restricted", "description": "x"},
     "files": [{"key": "a.csv", "size": 10}, {"key": "b.csv", "size": 10}]},
]}}

def test_clean_text_and_sizes():
    assert clean_text("<p>A &amp; B</p>\n\n[More Information Needed]") == "A & B"
    assert clean_text("word " * 100, limit=20).endswith("…")
    assert human_bytes(89256) == "89.3 KB" and human_bytes(0) == "" and human_bytes(512) == "512 bytes"
    assert human_bytes(2_500_000_000) == "2.5 GB"


def test_licences():
    assert licence_kind("mit") == "open" and licence_kind("cc-by-4.0") == "open" and licence_kind("cc0-1.0") == "open"
    assert licence_kind("cc-by-nc-sa-4.0") == "noncommercial" and licence_kind("cc-zero") == "open"
    assert licence_kind("") == "unknown" and licence_kind("other") == "unknown" and licence_kind("proprietary-x") == "unknown"
    assert licence_kind("mit", restricted=True) == "restricted"


def test_parse_hf():
    d = parse_hf(HF_ITEMS[0])
    assert d["title"] == "twitter-financial-news-sentiment" and d["by"] == "zeroshot"
    assert d["licence"] == "mit" and d["licence_kind"] == "open" and d["size"] == "10K-100K rows"
    assert d["formats"] == ["CSV"] and d["tasks"] == ["text classification"] and d["languages"] == ["en"]
    assert d["keywords"] == ["twitter", "finance"] and d["updated"] == "2024-02-23"
    assert d["description"].startswith("The Twitter Financial News dataset")
    assert 'load_dataset("zeroshot/twitter-financial-news-sentiment")' in d["code"]
    assert d["url"] == "https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment"
    g = parse_hf(HF_ITEMS[1])
    assert g["gated"] and g["licence_kind"] == "noncommercial" and "accept the terms" in g["code"]
    assert parse_hf(HF_ITEMS[2]) is None and parse_hf({}) is None


def test_parse_zenodo():
    z = parse_zenodo(ZENODO_HITS["hits"]["hits"][0])
    assert z["licence_kind"] == "open" and z["size"] == "89.3 KB" and z["formats"] == ["Excel"] and z["files"] == 1
    assert z["download"].endswith("/files/Table_S1.xlsx/content") and z["doi"] == "10.5061/dryad.qbzkh18gs"
    assert z["description"] == "Annotated sentiment labels & scores." and z["created"] == "2022-03-31" and z["downloads"] == 60
    closed = parse_zenodo(ZENODO_HITS["hits"]["hits"][1])
    assert closed["licence_kind"] == "restricted" and closed["download"] == "" and closed["formats"] == ["CSV"]


def test_apa():
    z = parse_zenodo(ZENODO_HITS["hits"]["hits"][0])
    assert apa_dataset(z) == ("Flexas, Jaume, & Diaz, Maria. (2022). *Sentiment of tweets about markets* [Data set]. "
                              "Zenodo. https://doi.org/10.5061/dryad.qbzkh18gs")
    h = parse_hf(HF_ITEMS[0])
    assert apa_dataset(h) == ("zeroshot. (2022). *zeroshot/twitter-financial-news-sentiment* [Data set]. Hugging Face. "
                              "https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment")


def test_plan_and_judgements_are_checked():
    kws, phrase = clean_plan({"keywords": ["sentiment", "Sentiment", "a very long keyword phrase here", 3, "tweets!"],
                              "search": "tweet sentiment labels"})
    assert kws == ["sentiment", "tweets"] and phrase == "tweet sentiment labels"
    assert clean_plan({}) == ([], "")
    items = [{}, {}]
    assert clean_judgements({"datasets": [{"id": 1, "fit": 3}, {"id": 1, "fit": 0}, {"id": 5, "fit": 2},
                                          {"id": 2, "fit": 7}, {"id": "2", "fit": "1"}, "x"]}, items) == {0: 3, 1: 1}


def catalogues(fail_zenodo=False):
    seen = {"hf": [], "zenodo": []}

    def handler(req: httpx.Request):
        p = req.url.params
        if req.url.host == "huggingface.co":
            seen["hf"].append(p["search"])
            return httpx.Response(200, json=HF_ITEMS if "sentiment" in p["search"].lower() else [])
        assert req.url.host == "zenodo.org"
        seen["zenodo"].append(p["q"])
        assert p["type"] == "dataset"
        return httpx.Response(503 if fail_zenodo else 200, json=ZENODO_HITS)
    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), seen


class FakeNV:
    enabled = True

    def __init__(self, rerank_fails=False, chat_fails=False):
        self.rerank_fails, self.chat_fails = rerank_fails, chat_fails
        self.prompts = []

    async def rerank(self, q, docs):
        if self.rerank_fails:
            raise RuntimeError("DEGRADED")
        return [2.0 if "markets" in d else 0.0 for d in docs]

    async def chat(self, msgs, **kw):
        if self.chat_fails:
            raise RuntimeError("down")
        text = msgs[1]["content"]
        self.prompts.append(text)
        if "DATASETS:" not in text:
            return '{"keywords": ["sentiment"], "search": "sentiment analysis"}'
        out = []
        for l in [l for l in text.split("DATASETS:\n")[1].splitlines() if l.strip()]:
            i = int(l.split(".", 1)[0])
            out.append({"id": i, "fit": 0 if "Closed survey" in l else 3 if "financial" in l else 2})
        return json.dumps({"datasets": out})


def _engine(nv):
    return SimpleNamespace(nv=nv, s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b",
                                                     llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
                                                     llm_fast_model="nvidia/nemotron-3.5-bolt-e4b"))


def _turn():
    return {"question": "What is sentiment analysis?", "answer": "Sentiment analysis finds the opinion in a text [1].",
            "sources": [{"n": 1, "title": "Sentiment analysis", "url": "https://en.wikipedia.org/wiki/Sentiment_analysis",
                         "domain": "en.wikipedia.org", "source": "wikipedia"}]}


def test_service_with_nvidia():
    http, seen = catalogues()
    nv = FakeNV()
    out = asyncio.run(DatasetsService(http, "test").datasets(_engine(nv), _turn()))
    assert out["mode"] == "nvidia" and out["planner"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert out["keywords"] == ["sentiment"] and out["search"] == "sentiment analysis"
    assert seen == {"hf": ["sentiment"], "zenodo": ["sentiment analysis"]}
    titles = [d["title"] for d in out["datasets"]]
    assert titles[0] == "twitter-financial-news-sentiment"                   # fit 3 first
    assert "unrelated-cooking" not in titles and "private" not in titles      # no topic word / private
    assert "sentiment-news" not in titles and "sentiment-reviews" in titles   # one uploader's series: 2 at most
    assert titles[-1] == "Closed survey on sentiment" and out["datasets"][-1]["fit"] == 0
    s = out["summary"]
    assert s["found"] == 6 and s["unrelated"] == 1 and s["datasets"] == 5
    assert s["by_source"] == {"huggingface": 4, "zenodo": 1} and s["open"] == 2 and s["doi"] == 1
    assert out["rerank"] == "nvidia/nemotron-3.5-rerank-8b" and [d["n"] for d in out["datasets"]] == [1, 2, 3, 4, 5, 6]
    assert out["datasets"][1]["title"] == "Sentiment of tweets about markets"   # fit 2, reranked above the other fit 2s
    assert all(d["apa"] for d in out["datasets"]) and out["warnings"] == []


def test_service_without_nvidia_uses_wikipedia_titles():
    http, seen = catalogues()
    out = asyncio.run(DatasetsService(http, "test").datasets(_engine(None), _turn()))
    assert out["mode"] == "words" and out["planner"] is None and out["model"] is None
    assert out["keywords"] == ["sentiment", "Sentiment analysis"] and seen["zenodo"] == ["sentiment"]
    assert all(d["fit"] is None for d in out["datasets"]) and out["summary"]["unrelated"] == 0


def test_a_catalogue_down_and_nvidia_down():
    http, _ = catalogues(fail_zenodo=True)
    out = asyncio.run(DatasetsService(http, "test").datasets(_engine(FakeNV(rerank_fails=True, chat_fails=True)), _turn()))
    w = " | ".join(out["warnings"])
    assert "Zenodo could not be searched (HTTP 503)" in w and "could not rate" in w
    assert out["mode"] == "words" and {d["source"] for d in out["datasets"]} == {"huggingface"}


def test_hub_datasets_must_name_the_subject():
    http, _ = catalogues()

    class Generic(FakeNV):                       # a generic first keyword pulls in datasets that don't name the subject
        async def chat(self, msgs, **kw):
            if "DATASETS:" not in msgs[1]["content"]:
                return '{"keywords": ["sentiment"], "search": "sentiment analysis"}'
            return await super().chat(msgs, **kw)
    turn = _turn() | {"question": "Which opinion mining corpora exist?"}
    out = asyncio.run(DatasetsService(http, "test").datasets(_engine(Generic()), turn))
    assert any(d["source"] == "huggingface" for d in out["datasets"])      # "sentiment" is the first keyword: kept
    http2, _ = catalogues()

    class Other(FakeNV):
        async def chat(self, msgs, **kw):
            if "DATASETS:" not in msgs[1]["content"]:
                return '{"keywords": ["opinion", "sentiment"], "search": "opinion mining"}'
            return await super().chat(msgs, **kw)
    out = asyncio.run(DatasetsService(http2, "test").datasets(_engine(Other()), turn))
    assert not any(d["source"] == "huggingface" for d in out["datasets"])  # names neither the question nor keyword 1


def test_fallback_keywords_skip_unrelated_titles_and_generic_words():
    http, seen = catalogues()
    turn = {"question": "History of Nvidia", "answer": "Nvidia was founded in 1993 [1].",
            "sources": [{"n": i, "url": f"https://en.wikipedia.org/wiki/{t}", "source": "wikipedia", "domain": "en.wikipedia.org"}
                        for i, t in enumerate(["Anna's_Archive", "Jensen_Huang", "Nvidia"], 1)]}
    out = asyncio.run(DatasetsService(http, "test").datasets(_engine(None), turn))
    assert out["keywords"] == ["nvidia"] and out["search"] == "nvidia"
    assert seen["hf"] == ["nvidia"] and seen["zenodo"] == ["nvidia"]


def test_generic_plan_keywords_are_dropped():
    http, seen = catalogues()

    class Vague(FakeNV):
        async def chat(self, msgs, **kw):
            if "DATASETS:" not in msgs[1]["content"]:
                return '{"keywords": ["history", "sentiment", "data"], "search": "sentiment datasets"}'
            return await super().chat(msgs, **kw)
    out = asyncio.run(DatasetsService(http, "test").datasets(_engine(Vague()), _turn()))
    assert out["keywords"] == ["sentiment"] and out["search"] == "sentiment datasets"
    assert seen == {"hf": ["sentiment"], "zenodo": ["sentiment datasets"]}


def test_summary_counts():
    s = summarize([{"fit": 2, "licence_kind": "open", "source": "zenodo", "doi": "x", "download": "u"},
                   {"fit": 0, "licence_kind": "open", "source": "huggingface", "code": "c"},
                   {"fit": None, "licence_kind": "unknown", "source": "huggingface", "code": "c"}])
    assert s == {"datasets": 2, "found": 3, "unrelated": 1, "open": 1, "download": 2, "doi": 1,
                 "by_source": {"huggingface": 1, "zenodo": 1}}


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

    class Fake(DatasetsService):
        calls = 0

        async def datasets(self, engine, turn):
            Fake.calls += 1
            return {"mode": "words", "datasets": [{"n": 1}], "summary": {"datasets": 1}, "warnings": [], "seconds": 0.1}

    app.state.datasets = Fake(None, "test")
    try:
        with TestClient(app) as c:
            assert "datasets" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/datasets", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200 and r.json()["cached"] is False
            again = c.post("/api/datasets", json={"turn_id": turn_id, "thread_id": tid}).json()
            assert again["cached"] is True and "_at" not in again and Fake.calls == 1
            assert c.post("/api/datasets", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.datasets = None
