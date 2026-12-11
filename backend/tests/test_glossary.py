import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from app.glossary import (GlossaryService, check_terms, clean_extract, fallback_terms, page_matches, parse_pages,
                          pick_page, usage)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

ANSWER = ("A **large language model** is built on the Transformer architecture, which uses self-attention [1]. "
          "Models are trained on a GPU cluster with CUDA [2]. Retrieval-augmented generation (RAG) adds sources [3].")

SOURCES = [
    {"n": 1, "title": "Transformer (deep learning architecture)", "url": "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)",
     "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 2, "title": "CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org", "source": "wikipedia"},
    {"n": 3, "title": "RAG explained", "url": "https://example.com/rag", "domain": "example.com", "source": "web"},
]


def page(title, extract, desc="", qid=None, index=1):
    p = {"title": title, "index": index, "extract": extract, "description": desc}
    if qid:
        p["pageprops"] = {"wikibase_item": qid}
    return p


EXACT = {   # titles= lookups (redirects followed)
    "Transformer": [page("Transformer", "A transformer is a passive component that transfers electrical energy from one circuit to another.",
                         "Electrical device", "Q11658")],
    "Graphics processing unit": [page("Graphics processing unit", "A graphics processing unit (GPU) is a specialized electronic circuit "
                                      "designed for digital image processing and to accelerate computer graphics.", "Electronic circuit", "Q183484")],
    "GPU": [page("Graphics processing unit", "A graphics processing unit (GPU) is a specialized electronic circuit "
                 "designed for digital image processing and to accelerate computer graphics.", "Electronic circuit", "Q183484")],
    "CUDA": [page("CUDA", "CUDA (Compute Unified Device Architecture) is a proprietary parallel computing platform and API "
                  "that allows software to use certain types of GPUs.", "Parallel computing platform", "Q477690")],
    "Mercury": [page("Mercury", "Mercury may refer to:")],
}
SEARCH = {
    "Transformer machine learning": [
        page("Transformer (deep learning architecture)", "In deep learning, the transformer is an architecture based on the "
             "multi-head attention mechanism ( ; listen) proposed in 2017.", "Machine learning architecture", "Q85810444", 1),
        page("Transformer", "A transformer is a passive component that transfers electrical energy from one circuit to another.",
             "Electrical device", "Q11658", 2)],
}


def wiki_transport(calls=None):
    def handler(req: httpx.Request):
        title = req.url.params.get("titles")
        q = req.url.params.get("gsrsearch", "")
        if calls is not None:
            calls.append(title or q)
        pages = EXACT.get(title) if title else SEARCH.get(q)
        return httpx.Response(200, json={"query": {"pages": pages}} if pages else {"batchcomplete": True})
    return httpx.MockTransport(handler)


def test_clean_extract_and_usage():
    assert clean_extract("CUDA ( ; listen) is a platform .") == "CUDA is a platform."
    assert clean_extract("Python (/ˈpaɪθən/) is a language.") == "Python is a language."
    long = "Word " * 120
    assert len(clean_extract(long)) <= 362 and clean_extract(long).endswith("…")
    u = usage(ANSWER, "CUDA")
    assert u == {"text": "Models are trained on a GPU cluster with CUDA.", "cites": [2]}
    assert usage(ANSWER, "quantum") is None


def test_check_terms_keeps_only_terms_in_the_answer():
    data = {"terms": [
        {"term": "CUDA", "en": "CUDA", "field": "computing", "use": "GPU programming [2]"},
        {"term": "Transformer", "en": "Transformer", "field": "machine learning"},
        {"term": "backpropagation", "en": "Backpropagation"},          # not in the answer
        {"term": "cuda", "en": "CUDA"},                                 # duplicate
        {"term": "the"}, {"term": "2017"}, "junk",
    ]}
    terms, dropped = check_terms(data, ANSWER)
    assert [t["term"] for t in terms] == ["Transformer", "CUDA"]       # ordered by first use in the answer
    assert dropped == 3 and terms[1]["use"] == "GPU programming"
    assert check_terms({"nope": 1}, ANSWER) == ([], 0)


def test_fallback_terms_use_acronyms_bold_and_wiki_titles():
    names = [t["term"] for t in fallback_terms(ANSWER, SOURCES)]
    assert names[0] == "large language model"
    assert {"GPU", "CUDA", "RAG"} <= set(names)
    assert "RAG explained" not in names                                # not a Wikipedia source


def test_parse_pages_and_pick_page():
    assert parse_pages({"query": {"pages": EXACT["Mercury"]}}) == []   # "may refer to" pages are skipped
    assert parse_pages({"query": {"pages": [{"title": "X", "missing": True}]}}) == []
    hits = parse_pages({"query": {"pages": EXACT["Transformer"]}}, exact=True) + parse_pages({"query": {"pages": SEARCH["Transformer machine learning"]}})
    cand = {"term": "Transformer", "en": "Transformer", "field": "machine learning"}
    assert hits[1]["definition"].startswith("In deep learning, the transformer is an architecture") and "listen" not in hits[1]["definition"]
    assert pick_page(hits, cand)["title"] == "Transformer (deep learning architecture)"         # field words win
    assert pick_page(hits, cand | {"field": ""})["title"] == "Transformer"                    # else the exact page
    assert pick_page(hits, cand, [5.0, -1.0, 0.0])["title"] == "Transformer"                   # rerank decides
    gpu = parse_pages({"query": {"pages": EXACT["GPU"]}}, exact=True)[0]
    assert page_matches(gpu, {"term": "GPU", "en": "GPU"})                                   # Wikipedia's redirect counts
    assert not page_matches(hits[2] | {"exact": False}, {"term": "CUDA", "en": "CUDA"})


def fake_engine(nv, s):
    return SimpleNamespace(nv=nv, s=s)


def glossary_nim(reply):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            if "KEY TERMS" in body["messages"][0]["content"]:
                return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})
        if req.url.path.endswith("/ranking"):
            body = json.loads(req.content)
            ranks = [{"index": i, "logit": 4.0 if "deep learning" in p["text"] else -1.0} for i, p in enumerate(body["passages"])]
            return httpx.Response(200, json={"rankings": ranks})
        return base(req)
    return httpx.MockTransport(handler)


REPLY = json.dumps({"terms": [
    {"term": "Transformer", "en": "Transformer", "field": "machine learning", "use": "The architecture behind LLMs"},
    {"term": "GPU", "en": "Graphics processing unit", "field": "computing", "use": "Hardware for training"},
    {"term": "CUDA", "en": "CUDA", "field": "", "use": "NVIDIA's GPU platform"},
    {"term": "quantum annealing", "en": "Quantum annealing", "field": "physics", "use": "invented"},
]})


def test_glossary_service_with_nvidia(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=glossary_nim(REPLY)))
    svc = GlossaryService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    out = asyncio.run(svc.glossary(fake_engine(nv, s), {"question": "What is an LLM?", "answer": ANSWER, "sources": SOURCES}))
    titles = [t["title"] for t in out["terms"]]
    assert titles == ["Transformer (deep learning architecture)", "Graphics processing unit", "CUDA"]
    assert out["dropped"] == 1 and out["mode"] == "nvidia" and out["model"] == s.llm_fast_model
    assert out["rerank"] == s.rerank_model                              # rerank chose deep learning over the electrical device
    tr = out["terms"][0]
    assert tr["n"] == 1 and tr["usage"]["cites"] == [1] and tr["wikidata"].endswith("Q85810444")
    assert tr["url"] == "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)"
    assert out["terms"][1]["term"] == "GPU" and "graphics" in out["terms"][1]["definition"]
    assert out["warnings"] == [] and not out["note"]


def test_glossary_service_without_nvidia_and_with_wikipedia_down(tmp_path):
    s = make_settings(tmp_path)
    nv = NvidiaClient(s)
    svc = GlossaryService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    out = asyncio.run(svc.glossary(fake_engine(nv, s), {"question": "LLM", "answer": ANSWER, "sources": SOURCES}))
    assert out["mode"] == "lexical" and out["note"] and out["rerank"] is None
    assert {"GPU", "CUDA"} <= {t["term"] for t in out["terms"]}
    assert "large language model" in out["unmatched_terms"]           # no page under that exact name in the mock

    down = GlossaryService(httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))), "ua")
    out = asyncio.run(down.glossary(fake_engine(nv, s), {"question": "q", "answer": ANSWER, "sources": SOURCES}))
    assert out["terms"] == [] and out["warnings"] == ["wikipedia (HTTP 500)"] and out["note"]


@pytest.mark.parametrize("reply,count", [(json.dumps({"terms": [{"term": "Atlantis", "en": "Atlantis"}]}), 0), ("no json", None)])
def test_glossary_api(tmp_path, reply, count):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=glossary_nim(reply)))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.glossary = GlossaryService(httpx.AsyncClient(transport=wiki_transport()), "ua")
    try:
        with TestClient(app) as c:
            assert "glossary" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/glossary", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200, r.text
            j = r.json()
            assert not j["cached"] and isinstance(j["terms"], list)
            if count is not None:
                assert len(j["terms"]) == count and j["note"] and j["mode"] == "nvidia"
                assert c.post("/api/glossary", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
            else:
                assert j["mode"] == "lexical"
            assert c.post("/api/glossary", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
            assert c.post("/api/glossary", json={"turn_id": 999, "thread_id": tid}).status_code == 404
    finally:
        app.state.glossary = None
