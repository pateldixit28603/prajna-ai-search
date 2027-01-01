"""Held up?: the papers behind an answer, looked up in OpenAlex, and what the works citing them say."""
import asyncio
import json
from types import SimpleNamespace

import httpx

from app.heldup import (CRITIQUE, HeldUpService, citation_trend, clean_judgements, hint_terms, is_notice_for, later_work,
                        lookup_keys, notice_kind, paper_verdict, publication, quote_ok, same_title, summarize)


def _inv(text):
    inv = {}
    for i, w in enumerate(text.split()):
        inv.setdefault(w, []).append(i)
    return inv


PREPRINT = {"id": "https://openalex.org/W1", "doi": "https://doi.org/10.48550/arxiv.1706.03762", "title": "Attention Is All You Need",
            "publication_year": 2017, "type": "preprint", "cited_by_count": 900, "is_retracted": False,
            "primary_location": {"source": {"display_name": "arXiv (Cornell University)", "type": "repository"}},
            "locations": [{"source": {"display_name": "arXiv (Cornell University)", "type": "repository"}}],
            "open_access": {"is_oa": True, "oa_url": "https://arxiv.org/pdf/1706.03762"},
            "counts_by_year": [{"year": 2025, "cited_by_count": 100}], "authorships": []}
PUBLISHED = PREPRINT | {"id": "https://openalex.org/W2", "doi": None, "type": "article", "cited_by_count": 120000,
                        "primary_location": {"source": {"display_name": "Neural Information Processing Systems", "type": "conference"}},
                        "locations": [{"source": {"display_name": "Neural Information Processing Systems", "type": "conference"}},
                                      {"source": {"display_name": "arXiv (Cornell University)", "type": "repository"}}],
                        "counts_by_year": [{"year": y, "cited_by_count": c} for y, c in
                                           [(2021, 9000), (2022, 14000), (2023, 20000), (2024, 26000), (2025, 30000), (2026, 21000)]],
                        "authorships": [{"author": {"display_name": n}} for n in ("Ashish Vaswani", "Noam Shazeer", "Niki Parmar", "Jakob Uszkoreit")]}
OTHER = PREPRINT | {"id": "https://openalex.org/W3", "title": "Attention in animals", "cited_by_count": 5}

BERT = {"id": "https://openalex.org/C1", "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "publication_year": 2019, "cited_by_count": 90000, "doi": "https://doi.org/10.18653/v1/n19-1423",
        "abstract_inverted_index": _inv("We introduce a new language representation model called BERT which is built on the "
                                        "Transformer encoder and obtains new state-of-the-art results on eleven tasks"),
        "primary_location": {"source": {"display_name": "NAACL"}}, "authorships": []}
LIMITS = {"id": "https://openalex.org/C2", "title": "Theoretical Limitations of Self-Attention in Neural Sequence Models",
          "publication_year": 2020, "cited_by_count": 300, "doi": None,
          "abstract_inverted_index": _inv("We show that self-attention cannot model periodic finite-state languages nor hierarchical "
                                          "structure unless the number of layers or heads grows with the input length"),
          "primary_location": {"source": {"display_name": "TACL"}}, "authorships": []}
SURVEY = {"id": "https://openalex.org/C3", "title": "A Survey of Deep Learning for Weather Forecasting", "publication_year": 2025,
          "cited_by_count": 12, "abstract_inverted_index": _inv("We review deep learning methods for weather forecasting"),
          "primary_location": {}, "authorships": []}
NOTICE = {"id": "https://openalex.org/C4", "title": "Retraction Note: Attention Is All You Need", "publication_year": 2026,
          "cited_by_count": 0, "abstract_inverted_index": None, "primary_location": {}, "authorships": []}


def openalex(retracted_notice=False, fail_citing=False):
    seen = []

    def handler(req: httpx.Request):
        p = dict(req.url.params)
        path = req.url.path
        seen.append((path, p))
        assert req.url.host == "api.openalex.org"
        if path.startswith("/works/doi:"):
            assert path.lower() == "/works/doi:10.48550/arxiv.1706.03762"
            return httpx.Response(200, json=PREPRINT)
        if path.startswith("/works/W"):
            return httpx.Response(404, json={"error": "not found"})
        f = p.get("filter", "")
        if not f:                                                            # title search
            return httpx.Response(200, json={"results": [PUBLISHED, PREPRINT, OTHER]})
        if fail_citing:
            return httpx.Response(503)
        assert f.startswith("cites:W2|W1")
        if "from_publication_date" in f:
            res = [SURVEY]
        elif p.get("search") == CRITIQUE:
            res = [LIMITS] + ([NOTICE] if retracted_notice else [])
        elif p.get("search"):
            res = [BERT, LIMITS]
        else:
            res = [BERT, LIMITS, SURVEY]
        return httpx.Response(200, json={"meta": {"count": 118000}, "results": res})

    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), seen


class FakeNV:
    enabled = True

    def __init__(self, rerank_fails=False, chat_fails=False):
        self.rerank_fails, self.chat_fails = rerank_fails, chat_fails
        self.prompts = []

    async def rerank(self, q, docs):
        if self.rerank_fails:
            raise RuntimeError("DEGRADED")
        return [3.0 if "BERT" in d else 1.0 if "Limitations" in d else -4.0 for d in docs]

    async def chat(self, msgs, **kw):
        if self.chat_fails:
            raise RuntimeError("down")
        u = msgs[1]["content"]
        self.prompts.append(u)
        works = [line.split(". ", 1)[1] for line in u.split("\n") if line[:1].isdigit()]
        out = []
        for i, w in enumerate(works, 1):
            if w.startswith("BERT"):
                out.append({"n": i, "stance": "builds", "quote": "BERT which is built on the Transformer encoder"})
            elif w.startswith("Theoretical"):
                out.append({"n": i, "stance": "questions", "quote": "self-attention cannot model periodic finite-state languages"})
            elif w.startswith("A Survey"):
                out.append({"n": i, "stance": "confirms", "quote": "a quote the model made up from nowhere at all"})
            else:
                out.append({"n": i, "stance": "mentions"})
        return json.dumps({"works": out})


def _engine(nv):
    return SimpleNamespace(nv=nv, s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b",
                                                     llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
                                                     llm_fast_model="nvidia/nemotron-3.5-bolt-e4b"))


def _turn():
    return {"question": "How does the Transformer work?",
            "answer": ("The Transformer relies entirely on self-attention instead of recurrence [1]. "
                       "It was introduced in 2017 by researchers at Google [1][2]."),
            "sources": [{"n": 1, "title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762v7", "source": "arxiv"},
                        {"n": 2, "title": "Transformer (deep learning architecture)",
                         "url": "https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)", "source": "wikipedia"}]}


# ---------------------------------------------------------------------------------------- pure functions
def test_lookup_keys():
    k = lookup_keys({"title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762v7"})
    assert k["arxiv"] == "1706.03762" and k["doi"] == "10.48550/arXiv.1706.03762"
    assert lookup_keys({"url": "https://doi.org/10.1038/nature14539"})["doi"] == "10.1038/nature14539"
    assert lookup_keys({"url": "https://openalex.org/W2963403868"})["openalex"] == "W2963403868"
    assert lookup_keys({"url": "https://arxiv.org/pdf/2005.11401v4.pdf"})["arxiv"] == "2005.11401"


def test_publication_status():
    assert publication(PUBLISHED)["kind"] == "published" and publication(PUBLISHED)["venue"] == "Neural Information Processing Systems"
    pre = publication(PREPRINT)
    assert pre["kind"] == "preprint" and pre["venue"].startswith("arXiv") and pre["oa_url"].endswith("1706.03762")
    assert publication(PUBLISHED | {"is_retracted": True})["kind"] == "retracted"


def test_citation_trend():
    t = citation_trend(PUBLISHED["counts_by_year"], 2026)
    assert t["trend"] == "rising" and t["last_full"] == 30000 and t["last_full_year"] == 2025
    assert t["years"][-1] == {"year": 2026, "count": 21000, "partial": True} and t["years"][0]["year"] == 2021
    fading = citation_trend([{"year": 2023, "cited_by_count": 100}, {"year": 2024, "cited_by_count": 90}, {"year": 2025, "cited_by_count": 30}], 2026)
    assert fading["trend"] == "fading"
    assert citation_trend([], 2026)["trend"] == "none"
    assert citation_trend([{"year": 2026, "cited_by_count": 3}], 2026)["trend"] == "new"


def test_notices_and_quotes():
    n = later_work(NOTICE)
    assert n["notice"] == "retraction" and notice_kind(n["notice"]) == "retraction"
    assert notice_kind("erratum") == "correction" and notice_kind("comment on") == "comment" and notice_kind("") == ""
    assert is_notice_for(n, "Attention Is All You Need") and not is_notice_for(later_work(BERT), "Attention Is All You Need")
    w = later_work(LIMITS)
    assert quote_ok("Self-attention cannot model periodic, finite-state languages", w)
    assert not quote_ok("self-attention is always wrong", w) and not quote_ok("cannot model", w)
    assert same_title("Attention is all you need.", "Attention Is All You Need") and not same_title("Attention", "BERT")


def test_clean_judgements_drops_unquoted_stances():
    works = [later_work(BERT), later_work(LIMITS), later_work(SURVEY)]
    raw = {"works": [{"n": 1, "stance": "extends", "quote": "built on the Transformer encoder and obtains new"},
                     {"n": 2, "stance": "challenges", "quote": "this paper is completely wrong about everything"},
                     {"n": 3, "stance": "mentions"}, {"n": 9, "stance": "builds", "quote": "x"}, "junk"]}
    got = clean_judgements(raw, works)
    assert got[0]["stance"] == "builds" and got[1] == {"stance": "unjudged", "quote": "", "dropped": "questions"}
    assert got[2] == {"stance": "mentions", "quote": ""} and 8 not in got


def test_verdicts():
    def p(**kw):
        base = {"status": {"retracted": False, "kind": "published"}, "later": [], "cited_by": 1000, "year": 2017,
                "stances": {"confirms": 0, "builds": 0, "questions": 0, "mentions": 0, "unjudged": 0}}
        base["stances"] = base["stances"] | kw.pop("st", {})
        return base | kw
    assert paper_verdict(p(st={"builds": 2})) == "holding"
    assert paper_verdict(p(st={"questions": 1})) == "questioned"
    assert paper_verdict(p(st={"builds": 1, "questions": 1})) == "holding"
    assert paper_verdict(p(st={"builds": 2, "questions": 2})) == "questioned"
    assert paper_verdict(p(st={"builds": 3, "questions": 2})) == "holding"
    assert paper_verdict(p()) == "cited" and paper_verdict(p(cited_by=4)) == "early"
    assert paper_verdict(p(status={"retracted": True, "kind": "retracted"})) == "retracted"
    assert paper_verdict(p(later=[{"notice_kind": "retraction", "about": True}])) == "retracted"
    s = summarize([p(st={"builds": 2}) | {"ok": True, "verdict": "holding", "later": [{}] * 3}, {"ok": False}])
    assert s["verdict"] == "holding" and s["papers"] == 1 and s["later_read"] == 3
    assert summarize([])["verdict"] == "none"
    assert hint_terms("The Transformer relies entirely on self-attention instead of recurrence")


# ---------------------------------------------------------------------------------------- the service, on a fake OpenAlex
def test_service_reads_later_research(monkeypatch):
    import datetime as dt

    import app.heldup as heldup

    class Frozen(dt.datetime):                  # the fixture's citation counts end in 2026
        @classmethod
        def now(cls, tz=None):
            return dt.datetime(2026, 12, 31, 12, tzinfo=tz)

    monkeypatch.setattr(heldup, "datetime", Frozen)
    http, seen = openalex()
    nv = FakeNV()
    out = asyncio.run(HeldUpService(http, "test").check(_engine(nv), _turn()))
    assert out["mode"] == "nvidia" and out["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b" and not out["warnings"]
    [p] = out["papers"]
    assert p["n"] == 1 and p["ok"] and p["openalex_url"].endswith("/W2")               # the published record wins
    assert p["status"]["kind"] == "published" and p["cited_by"] == 120000
    assert p["all_citing_url"].endswith("cites:W2%7CW1") and p["citations"]["trend"] == "rising"
    assert [u["i"] for u in p["used_for"]] == [0, 1] and p["authors"][-1] == "et al."
    st = {w["title"][:12]: w["stance"] for w in p["later"]}
    assert st == {"BERT: Pre-tr": "builds", "Theoretical ": "questions", "A Survey of ": "unjudged"}
    assert p["later"][0]["title"].startswith("BERT") and p["later"][0]["rerank"] == 3.0
    assert p["later"][2]["dropped"] == "confirms"                                          # its quote was made up
    assert p["stances"]["builds"] == 1 and p["stances"]["questions"] == 1 and p["verdict"] == "holding"
    assert out["summary"]["verdict"] == "holding" and out["summary"]["papers"] == 1
    assert len([s for s in seen if s[1].get("filter", "").startswith("cites:")]) == 4
    assert not any(path.startswith("/works/doi:") for path, _ in seen)                     # the title search found both records


def test_service_retraction_notice_and_without_nvidia():
    http, _ = openalex(retracted_notice=True)
    out = asyncio.run(HeldUpService(http, "test").check(_engine(FakeNV()), _turn()))
    p = out["papers"][0]
    assert p["later"][0]["notice_kind"] == "retraction" and p["later"][0]["about"] and p["later"][0]["stance"] == "questions"
    assert p["verdict"] == "retracted" and out["summary"]["verdict"] == "retracted"

    http, _ = openalex()
    out = asyncio.run(HeldUpService(http, "test").check(_engine(None), _turn()))
    assert out["mode"] == "lexical" and any("without a stance" in w for w in out["warnings"])
    assert {w["stance"] for w in out["papers"][0]["later"]} == {"unjudged"} and out["papers"][0]["verdict"] == "cited"

    http, _ = openalex()
    out = asyncio.run(HeldUpService(http, "test").check(_engine(FakeNV(rerank_fails=True, chat_fails=True)), _turn()))
    assert out["mode"] == "lexical" and any("reranker not used" in w for w in out["warnings"])
    assert any("could not judge" in w for w in out["warnings"])


def test_service_failures_and_no_papers():
    http, _ = openalex(fail_citing=True)
    out = asyncio.run(HeldUpService(http, "test").check(_engine(None), _turn()))
    assert out["papers"][0]["ok"] and out["papers"][0]["later"] == []
    assert any("did not list the works citing [1]" in w for w in out["warnings"])

    def boom(req):
        return httpx.Response(503)
    out = asyncio.run(HeldUpService(httpx.AsyncClient(transport=httpx.MockTransport(boom)), "test").check(_engine(None), _turn()))
    assert out["papers"][0]["ok"] is False and out["summary"]["verdict"] == "none" and not out["summary"]["rate_limited"]
    assert any("Could not find [1]" in w for w in out["warnings"])

    def busy(req):
        return httpx.Response(429, headers={"Retry-After": "0"})
    out = asyncio.run(HeldUpService(httpx.AsyncClient(transport=httpx.MockTransport(busy)), "test").check(_engine(None), _turn()))
    assert out["summary"]["rate_limited"] is True and any("HTTP 429" in w for w in out["warnings"])

    t = _turn()
    t["sources"] = t["sources"][1:]
    out = asyncio.run(HeldUpService(None, "test").check(_engine(None), t))
    assert out["mode"] == "none" and out["papers"] == [] and any("no research paper" in w for w in out["warnings"])


def test_api_route(tmp_path):
    from fastapi.testclient import TestClient

    from app.main import app
    from app.nvidia import NvidiaClient
    from app.pipeline import AnswerEngine
    from app.store import ThreadStore
    from conftest import DOCS, FakeSource, make_settings

    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")

    class Fake(HeldUpService):
        calls = 0

        async def check(self, engine, turn):
            Fake.calls += 1
            return {"mode": "nvidia", "papers": [], "summary": {"verdict": "holding"}, "warnings": []}

    app.state.heldup = Fake(None, "test")
    try:
        with TestClient(app) as c:
            assert "heldup" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/heldup", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200 and r.json()["cached"] is False
            again = c.post("/api/heldup", json={"turn_id": turn_id, "thread_id": tid}).json()
            assert again["cached"] is True and "_at" not in again and Fake.calls == 1
            assert c.post("/api/heldup", json={"turn_id": turn_id, "thread_id": tid, "refresh": True}).json()["cached"] is False
            assert c.post("/api/heldup", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.heldup = None
