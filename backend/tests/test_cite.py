import asyncio
from datetime import date

from fastapi.testclient import TestClient

from app.cite import (bibtex, cite_sentence, clean_input, find_sources, format_all, in_text, initials, overall,
                      reference_meta, split_name)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.sources.base import Document
from app.sources.openalex import parse_openalex
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings

TODAY = date(2026, 12, 25)

PAPER = Document(
    title="Attention Is All You Need", url="https://doi.org/10.48550/arxiv.1706.03762", source="openalex",
    content="Attention Is All You Need. The Transformer, founded in 1993 (test), relies on attention.",
    published="2017", authors=["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"],
    extra={"authors_full": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"], "author_count": 3,
           "venue": "Neural Information Processing Systems", "cited_by": 1000})
PREPRINT = Document(title="BERT: Pre-training of Deep Bidirectional Transformers", url="http://arxiv.org/abs/1810.04805v2",
                    content="x", source="arxiv", published="2018-10-11", authors=["Jacob Devlin", "Ming-Wei Chang"])
WIKI = Document(title="Nvidia", url="https://en.wikipedia.org/wiki/Nvidia", content="x", source="wikipedia",
                extra={"edited": "2026-12-20T10:00:00Z", "lang": "en"})


def test_names_and_initials():
    assert split_name("Ashish Vaswani") == ("Ashish", "Vaswani")
    assert split_name("Ludwig van Beethoven") == ("Ludwig", "van Beethoven")
    assert split_name("Vaswani, Ashish") == ("Ashish", "Vaswani")
    assert split_name("Plato") == ("", "Plato")
    assert initials("Jean-Paul") == "J.-P." and initials("Aidan N.") == "A. N."


def test_clean_input_drops_wiki_markers():
    assert clean_input("Nvidia was founded in 1993.[1][citation needed]  Really ") == "Nvidia was founded in 1993. Really"


def test_apa_mla_chicago_harvard_for_a_paper():
    m = reference_meta(PAPER, TODAY)
    c = format_all(m)
    assert c["apa"] == ("Vaswani, A., Shazeer, N., & Parmar, N. (2017). Attention Is All You Need. "
                        "*Neural Information Processing Systems*. https://doi.org/10.48550/arxiv.1706.03762")
    assert c["mla"].startswith("Vaswani, Ashish, et al. \u201cAttention Is All You Need.\u201d *Neural")
    assert "2017. \u201cAttention Is All You Need.\u201d" in c["chicago"]
    assert c["harvard"].startswith("Vaswani, A., Shazeer, N. and Parmar, N. (2017) \u2018Attention Is All You Need\u2019")
    assert "doi = {10.48550/arxiv.1706.03762}" in c["bibtex"] and c["bibtex"].startswith("@article{vaswani2017attention,")
    assert in_text(m, "apa") == "(Vaswani et al., 2017)" and in_text(m, "mla") == "(Vaswani et al.)"


def test_more_authors_than_listed_says_et_al():
    m = reference_meta(PAPER, TODAY) | {"more_authors": True}
    assert format_all(m)["apa"].startswith("Vaswani, A., Shazeer, N., Parmar, N., et al. (2017)")
    assert "and others" in bibtex(m)


def test_preprint_and_wikipedia():
    p = reference_meta(PREPRINT, TODAY)
    assert p["doi"] == "10.48550/arXiv.1810.04805" and p["url"] == "https://arxiv.org/abs/1810.04805"
    c = format_all(p)
    assert c["apa"].startswith("Devlin, J., & Chang, M.-W. (2018). BERT") and "(arXiv:1810.04805). *arXiv*." in c["apa"]
    assert c["chicago"].startswith("Devlin, Jacob, and Ming-Wei Chang. 2018.")
    assert "eprint = {1810.04805}" in c["bibtex"]
    assert in_text(p, "apa") == "(Devlin & Chang, 2018)"

    w = format_all(reference_meta(WIKI, TODAY))
    assert w["apa"] == ("Nvidia. (2026, December 20). In *Wikipedia*. Retrieved December 25, 2026, "
                        "from https://en.wikipedia.org/wiki/Nvidia")
    assert w["mla"].endswith("20 Dec. 2026, en.wikipedia.org/wiki/Nvidia. Accessed 25 Dec. 2026.")
    assert "Wikipedia contributors" in w["bibtex"]


def test_short_title_for_wikipedia_in_text():
    m = reference_meta(Document(title="Transformer (deep learning architecture)", url="https://en.wikipedia.org/wiki/T",
                                content="x", source="wikipedia", extra={"edited": "2026-12-21T00:00:00Z"}), TODAY)
    assert in_text(m, "apa") == "(\u201cTransformer,\u201d 2026)"
    m2 = m | {"title": "History of the printing press in early modern Europe"}
    assert in_text(m2, "mla") == "(\u201cHistory of the printing press\u201d)"


def test_cite_sentence_appends_in_text_citations():
    refs = [{"in_text": {"apa": "(Vaswani et al., 2017)"}, "key": "a"}, {"in_text": {"apa": "(Devlin & Chang, 2018)"}, "key": "b"}]
    assert cite_sentence("Transformers rely on attention.", refs, "apa") == \
        "Transformers rely on attention (Vaswani et al., 2017; Devlin & Chang, 2018)."
    assert cite_sentence("Transformers rely on attention", refs, "bibtex") == r"Transformers rely on attention \cite{a,b}."


def test_overall_status():
    assert overall([], True)[0] == "none"
    assert overall([{"support": "backs", "kind": "article"}], True)[0] == "backed"
    assert overall([{"support": "backs", "kind": "article"}, {"support": "disagrees", "kind": "encyclopedia"}], True)[0] == "contested"
    assert overall([{"support": "related", "kind": "article"}], True)[0] == "related_only"
    assert overall([{"support": "unjudged", "kind": "article"}], False)[0] == "unjudged"


def test_openalex_keeps_full_author_list():
    data = {"results": [{"title": "T", "publication_year": 2020, "doi": "https://doi.org/10.1/x",
                         "authorships": [{"author": {"display_name": f"Person {i}"}} for i in range(9)]}]}
    d = parse_openalex(data)[0]
    assert len(d.authors) == 6 and len(d.extra["authors_full"]) == 9 and d.extra["author_count"] == 9


def test_find_sources_with_nim(online_nv):
    s, nv = online_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS + [WIKI]),
                                  "openalex": FakeSource("openalex", [PAPER]), "hackernews": FakeSource("hackernews", [
                                      Document(title="HN", url="https://news.ycombinator.com/item?id=1", content="Nvidia was founded in 1993.",
                                               source="hackernews")])})
    out = asyncio.run(find_sources(engine, "Nvidia was founded in 1993 by Jensen Huang.[1]", today=TODAY))
    assert out["text"] == "Nvidia was founded in 1993 by Jensen Huang." and out["nvidia"]
    refs = out["references"]
    assert refs and refs[0]["support"] == "backs" and refs[0]["n"] == 1
    assert all(r["source"] in ("wikipedia", "openalex", "arxiv") for r in refs)    # no HN post as a reference
    assert all(set(r["citations"]) == {"apa", "mla", "chicago", "harvard", "bibtex"} for r in refs)
    assert len({r["key"] for r in refs}) == len(refs)
    assert out["status"] in ("backed", "contested") and out["cited_text"]["apa"].endswith(").")
    assert out["models"]["judge"] == s.llm_model

    wrong = asyncio.run(find_sources(engine, "Nvidia was founded in 2001 by Jensen Huang.", today=TODAY))
    assert any(r["support"] == "disagrees" for r in wrong["references"]) and wrong["status"] == "contested"
    assert wrong["cited_text"] is None


def test_find_sources_without_nvidia(offline_nv):
    s, nv = offline_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    out = asyncio.run(find_sources(engine, "CUDA is a parallel computing platform created by Nvidia.", "wiki", today=TODAY))
    assert not out["nvidia"] and out["status"] == "unjudged"
    assert out["references"] and all(r["support"] == "unjudged" for r in out["references"])
    assert out["references"][0]["citations"]["apa"]


def test_cite_api(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "cite" in c.get("/api/health").json()["features"]
        r = c.post("/api/cite", json={"text": "CUDA was created by Nvidia in 2006.", "focus": "wiki"})
        assert r.status_code == 200 and r.json()["references"][0]["url"].startswith("https://")
        assert c.post("/api/cite", json={"text": "short"}).status_code == 422
        assert c.post("/api/cite", json={"text": "A long enough sentence here", "focus": "tech"}).status_code == 400
        assert c.post("/api/cite", json={"text": "[1][2][3][4][5][6]"}).status_code == 400
