"""Original sources: Wikipedia HTML -> passages with their footnotes -> the references behind an answer's sentences."""
import asyncio
from types import SimpleNamespace

from app.origins import OriginsService, choose, shortlist, via_lead, parse_article, resolve_note, status_of, wiki_page

# Shaped like MediaWiki parser output (action=parse, formatversion=2): cite-bracket spans, COinS, a shortened
# footnote pointing at the bibliography, a citation-needed flag, new-style headings, an infobox table.
HTML = """<div class="mw-content-ltr mw-parser-output" lang="en" dir="ltr">
<table class="infobox vcard"><tbody><tr><th>Founded</th><td>April 5, 1993<sup id="cite_ref-x_9-0" class="reference"><a href="#cite_note-x-9"><span class="cite-bracket">&#91;</span>9<span class="cite-bracket">&#93;</span></a></sup></td></tr></tbody></table>
<p class="mw-empty-elt"></p>
<p><b>Nvidia Corporation</b> is an American technology company headquartered in <a href="/wiki/Santa_Clara,_California">Santa Clara, California</a>. It designs graphics processing units used in gaming and artificial intelligence.</p>
<div class="mw-heading mw-heading2"><h2 id="History">History</h2></div>
<p>Nvidia was founded on April 5, 1993, by <a href="/wiki/Jensen_Huang">Jensen Huang</a>, Chris Malachowsky and Curtis Priem.<sup id="cite_ref-ft_1-0" class="reference"><a href="#cite_note-ft-1"><span class="cite-bracket">&#91;</span>1<span class="cite-bracket">&#93;</span></a></sup><sup id="cite_ref-2" class="reference"><a href="#cite_note-2"><span class="cite-bracket">&#91;</span>2<span class="cite-bracket">&#93;</span></a></sup> The founders met at a Denny's restaurant in San Jose.<sup class="noprint Inline-Template Template-Fact" style="white-space:nowrap;">&#91;<i><a href="/wiki/Wikipedia:Citation_needed" title="Wikipedia:Citation needed"><span title="This claim needs references.">citation needed</span></a></i>&#93;</sup> In 1999 the company released the GeForce 256, marketed as the first GPU.<sup id="cite_ref-3" class="reference"><a href="#cite_note-3"><span class="cite-bracket">&#91;</span>3<span class="cite-bracket">&#93;</span></a></sup></p>
<div class="mw-heading mw-heading2"><h2 id="References">References</h2></div>
<div class="reflist"><div class="mw-references-wrap mw-references-columns"><ol class="references">
<li id="cite_note-ft-1"><span class="mw-cite-backlink">^ <a href="#cite_ref-ft_1-0"><sup><i><b>a</b></i></sup></a></span> <span class="reference-text"><cite id="CITEREFWaters2021" class="citation news cs1">Waters, Richard (May 5, 2021). <a rel="nofollow" class="external text" href="https://www.ft.com/content/nvidia-story">"How Nvidia became a chip giant"</a>. <i>Financial Times</i>. <a rel="nofollow" class="external text" href="https://web.archive.org/web/2021/https://www.ft.com/content/nvidia-story">Archived</a> from the original.</cite><span title="ctx_ver=Z39.88-2004&amp;rft_val_fmt=info%3Aofi%2Ffmt%3Akev%3Amtx%3Ajournal&amp;rft.genre=article&amp;rft.jtitle=Financial+Times&amp;rft.atitle=How+Nvidia+became+a+chip+giant&amp;rft.date=2021-05-05&amp;rft.aulast=Waters&amp;rft.aufirst=Richard&amp;rft_id=https%3A%2F%2Fwww.ft.com%2Fcontent%2Fnvidia-story" class="Z3988"></span></span></li>
<li id="cite_note-2"><span class="mw-cite-backlink"><b><a href="#cite_ref-2">^</a></b></span> <span class="reference-text"><a href="#CITEREFHarris2019">Harris 2019</a>, pp. 12–14.</span></li>
<li id="cite_note-3"><span class="mw-cite-backlink"><b><a href="#cite_ref-3">^</a></b></span> <span class="reference-text"><cite class="citation journal cs1">Lee, Ann (2001). "GPU history". <i>IEEE Micro</i>. <b>21</b> (3): 1–9. <a href="/wiki/Doi_(identifier)">doi</a>:<a rel="nofollow" class="external text" href="https://doi.org/10.1109%2F40.123">10.1109/40.123</a>.</cite><span title="ctx_ver=Z39.88-2004&amp;rft.genre=article&amp;rft.jtitle=IEEE+Micro&amp;rft.atitle=GPU+history&amp;rft.date=2001&amp;rft_id=info%3Adoi%2F10.1109%2F40.123&amp;rft.au=Lee%2C+Ann" class="Z3988"></span></span></li>
<li id="cite_note-x-9"><span class="reference-text">Infobox note.</span></li>
</ol></div></div>
<div class="mw-heading mw-heading2"><h2 id="Bibliography">Bibliography</h2></div>
<ul><li><cite id="CITEREFHarris2019" class="citation book cs1">Harris, Tom (2019). <i>The Chip Makers</i>. New York: Penguin. <a href="/wiki/ISBN_(identifier)">ISBN</a>&#160;<a href="/wiki/Special:BookSources/978-0-14-312345-6"><bdi>978-0-14-312345-6</bdi></a>.</cite><span title="ctx_ver=Z39.88-2004&amp;rft.genre=book&amp;rft.btitle=The+Chip+Makers&amp;rft.place=New+York&amp;rft.pub=Penguin&amp;rft.date=2019&amp;rft.isbn=978-0-14-312345-6&amp;rft.aulast=Harris&amp;rft.aufirst=Tom" class="Z3988"></span></li></ul>
</div>"""


def test_wiki_page():
    assert wiki_page("https://en.wikipedia.org/wiki/Santa_Clara,_California") == ("en", "Santa Clara, California")
    assert wiki_page("https://hi.wikipedia.org/wiki/%E0%A4%AD%E0%A4%BE%E0%A4%B0%E0%A4%A4") == ("hi", "भारत")
    assert wiki_page("https://en.m.wikipedia.org/wiki/Nvidia") == ("en", "Nvidia")
    assert wiki_page("https://en.wikipedia.org/wiki/Special:Search") is None
    assert wiki_page("https://example.com/wiki/Nvidia") is None


def test_parse_splits_paragraphs_at_footnotes():
    art = parse_article(HTML)
    ps = [p for p in art["passages"] if p["len"] == 1]
    texts = [p["text"] for p in ps]
    # lead paragraph has no footnote; infobox (table) text is not a passage
    assert ps[0]["lead"] and not ps[0]["notes"] and "Santa Clara, California" in ps[0]["text"]
    assert not any("April 5, 1993" in t and "Founded" in t for t in texts)
    founded = next(p for p in ps if "founded on April 5, 1993" in p["text"])
    assert [n["label"] for n in founded["notes"]] == ["1", "2"]
    assert founded["section"] == "History" and founded["section_id"] == "History"
    assert "[1]" not in founded["text"] and "cite" not in founded["text"]
    dennys = next(p for p in ps if "Denny's" in p["text"])
    assert dennys["notes"] == [] and dennys["flags"] == ["citation needed"]
    geforce = next(p for p in ps if "GeForce 256" in p["text"])
    assert [n["id"] for n in geforce["notes"]] == ["cite_note-3"]
    # the references section itself is never a passage
    assert not any("How Nvidia became" in t for t in texts)
    # runs of consecutive pieces are candidates too, with all their footnotes
    run = next(p for p in art["passages"] if p["len"] == 2 and "founded on" in p["text"] and "Denny's" in p["text"])
    assert len(run["notes"]) == 2 and run["flags"] == ["citation needed"] and len(run["parts"]) == 2
    assert art["paragraphs"] == 2


def test_runs_only_when_every_piece_matches():
    ps = parse_article(HTML)["passages"]
    # the Denny's piece in between shares no words with this claim, so no run may jump over it to footnote 3
    claim = ("Nvidia was founded on April 5, 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem, "
             "and in 1999 released the GeForce 256, marketed as the first GPU.")
    assert all(ps[i]["len"] == 1 or "Denny" not in ps[i]["text"] for i in shortlist(claim, ps, 50))
    # a claim that sums up two neighbouring pieces gets the run, with the flag of the unsourced piece
    pick = choose("Jensen Huang, Chris Malachowsky and Curtis Priem founded Nvidia in 1993 after the three founders "
                  "met at a Denny's restaurant in San Jose.", ps)
    assert ps[pick["i"]]["len"] == 2 and ps[pick["i"]]["flags"] == ["citation needed"]


def test_references_resolved_from_coins_and_bibliography():
    refs = parse_article(HTML)["refs"]
    ft = refs["cite_note-ft-1"][0]
    assert ft["kind"] == "news" and ft["title"] == "How Nvidia became a chip giant"
    assert ft["work"] == "Financial Times" and ft["date"] == "2021-05-05" and ft["authors"] == ["Richard Waters"]
    assert ft["url"] == "https://www.ft.com/content/nvidia-story" and "web.archive.org" in ft["archive_url"]
    book = refs["cite_note-2"][0]                 # shortened footnote -> the full book, with its pages
    assert book["kind"] == "book" and book["title"] == "The Chip Makers" and book["publisher"] == "Penguin"
    assert book["isbn"] == "978-0-14-312345-6" and book["page"].startswith("pp. 12")
    paper = refs["cite_note-3"][0]
    assert paper["kind"] == "journal" and paper["doi"] == "10.1109/40.123" and paper["work"] == "IEEE Micro"
    assert refs["cite_note-x-9"][0]["kind"] == "note"


def test_resolve_note_plain_text():
    note = {"text": ["Company annual report, 2023."], "cites": [], "links": [], "harv": []}
    r = resolve_note(note, {})
    assert r[0]["kind"] == "note" and r[0]["title"].startswith("Company annual report")
    assert resolve_note({"text": [], "cites": [], "links": [], "harv": []}, {}) == []


def test_choose_prefers_referenced_body_passage_over_lead():
    ps = [{"text": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem.", "notes": [],
           "flags": [], "lead": True},
          {"text": "Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem.",
           "notes": [{"id": "cite_note-1", "label": "1"}], "flags": [], "lead": False},
          {"text": "The GeForce 256 was released in 1999.", "notes": [{"id": "cite_note-3", "label": "3"}], "flags": [], "lead": False}]
    pick = choose("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem.", ps)
    assert pick["i"] == 1 and pick["lead_unreferenced"]
    assert status_of(pick, ps[pick["i"]]) == "traced"
    # numbers that are not in the passage lower the score and are named
    pick = choose("The GeForce 256 was released in 2004.", ps)
    assert pick["missing"] == ["2004"]
    assert status_of(choose("Penguins live in Antarctica.", ps), ps[0]) == "not_found"


def test_choose_uses_rerank_logits():
    ps = [{"text": "Huang studied at Oregon State University.", "notes": [{"id": "a", "label": "1"}], "flags": [], "lead": False},
          {"text": "The chief executive attended a university in Oregon.", "notes": [{"id": "b", "label": "2"}], "flags": [], "lead": False}]
    pick = choose("Jensen Huang went to college in Oregon", ps, [-6.0, 3.0])
    assert pick["i"] == 1 and pick["rerank"] is not None


class FakeOrigins(OriginsService):
    def __init__(self):
        super().__init__(http=None, user_agent="test")
        self.calls = 0

    async def article(self, lang, title):
        self.calls += 1
        return parse_article(HTML) | {"title": title}


class FakeNV:
    enabled = True

    async def rerank(self, q, docs):
        raise RuntimeError("DEGRADED")


def _turn():
    return {"question": "Who founded Nvidia?",
            "answer": ("Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                       "The founders met at a Denny's restaurant in San Jose [1]. "
                       "Transformers rely entirely on attention mechanisms instead of recurrence [2]. "
                       "Nvidia also sells spaceships to the Moon base every year [1]."),
            "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
                         "source": "wikipedia"},
                        {"n": 2, "title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762",
                         "domain": "arxiv.org", "source": "arxiv"}]}


def test_service_traces_answer_sentences():
    svc = FakeOrigins()
    engine = SimpleNamespace(nv=FakeNV(), s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b"))
    out = asyncio.run(svc.origins(engine, _turn()))
    st = {x["i"]: x["status"] for x in out["items"]}
    assert st == {0: "traced", 1: "citation_needed", 2: "primary", 3: "not_found"}
    first = out["items"][0]
    assert first["section"] == "History" and first["section_url"].endswith("#History")
    kinds = sorted(out["originals"][j]["kind"] for j in first["refs"])
    assert kinds == ["book", "news"]
    assert all(o["used_by"] == [0] for o in out["originals"])
    assert out["summary"]["traced"] == 1 and out["summary"]["wiki_sentences"] == 3 and out["summary"]["originals"] == 2
    assert out["mode"] == "lexical" and any("reranker not used" in w for w in out["warnings"])
    assert out["pages"][0]["ok"] and svc.calls == 1


def test_service_without_wikipedia():
    t = _turn()
    t["sources"] = t["sources"][1:]
    t["answer"] = "Transformers rely entirely on attention mechanisms instead of recurrence [2]."
    out = asyncio.run(FakeOrigins().origins(SimpleNamespace(nv=None, s=SimpleNamespace(rerank_model="x")), t))
    assert out["summary"]["primary"] == 1 and out["summary"]["score"] is None
    assert any("no Wikipedia" in w for w in out["warnings"])


def test_service_with_nvidia_rerank_and_api(tmp_path):
    import httpx
    from fastapi.testclient import TestClient

    from app.main import app
    from app.nvidia import NvidiaClient
    from app.pipeline import AnswerEngine
    from app.store import ThreadStore
    from conftest import DOCS, FakeSource, make_settings
    from test_citecheck import rerank_nim

    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=rerank_nim()))
    out = asyncio.run(FakeOrigins().origins(SimpleNamespace(nv=nv, s=s), _turn()))
    assert out["mode"] == "nvidia" and out["model"] == s.rerank_model
    assert out["items"][0]["status"] == "traced" and out["items"][0]["rerank"] is not None

    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.origins = FakeOrigins()
    try:
        with TestClient(app) as c:
            assert "origins" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/origins", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200, r.text
            j = r.json()
            assert not j["cached"] and j["pages"] and j["pages"][0]["ok"]
            assert c.post("/api/origins", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.origins = None


def test_lead_sentence_is_looked_up_in_the_body():
    lead = {"text": "Huang led Nvidia to explosive growth during the AI boom; in 2025 it became the first company to "
                    "surpass US$5 trillion in market capitalization.", "notes": [], "flags": [], "lead": True}
    body = {"text": "In October 2025, Nvidia became the first publicly traded company in the world to reach a market "
                    "capitalization exceeding $5 trillion.", "notes": [{"id": "cite_note-9", "label": "9"}], "flags": [], "lead": False}
    other = {"text": "Huang was born in Taipei.", "notes": [{"id": "cite_note-2", "label": "2"}], "flags": [], "lead": False}
    claim = "Under Huang, Nvidia grew from near-bankruptcy into a company worth $5 trillion in 2025."
    pick = choose(claim, [lead, body, other])
    assert pick["i"] == 0 and status_of(pick, lead) != "traced"            # the opening alone has no footnote
    hop = via_lead(claim, pick, [lead, body, other])
    assert hop and hop["passage"] is body and hop["lead_unreferenced"] and hop["via"].startswith("Huang led Nvidia")
    assert status_of(hop, hop["passage"]) == "traced"
    assert via_lead(claim, pick, [lead, other]) is None
