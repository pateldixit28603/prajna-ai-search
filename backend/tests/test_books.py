import asyncio
import json
from types import SimpleNamespace

import httpx

from app.books import (BooksService, apa_book, clean_judgements, first_isbn, is_fiction, links, norm_isbn, parse_doc,
                       summarize, title_match, topic_match, wiki_books)
from app.origins import parse_article

ARTICLE_HTML = '''<div class="mw-parser-output"><p>Nvidia was founded in 1993 by Jensen Huang.<sup class="reference"><a href="#cite_note-1">[1]</a></sup>
It makes GPUs.<sup class="reference"><a href="#cite_note-2">[2]</a></sup></p>
<h2 id="Further_reading">Further reading</h2><ul><li><cite id="CITEREFKim2024" class="citation book cs1">Kim, Tae (2024). <i>The Nvidia Way</i>. W. W. Norton.</cite><span class="Z3988" title="ctx_ver=Z39.88-2004&amp;rft.btitle=The+Nvidia+Way&amp;rft.aulast=Kim&amp;rft.aufirst=Tae&amp;rft.date=2024&amp;rft.isbn=978-1-324-08671-0&amp;rft.pub=W.+W.+Norton"></span></li></ul>
<ol class="references">
<li id="cite_note-1"><span class="reference-text"><cite class="citation book cs1">Witt, Stephen (2025). <i>The Thinking Machine</i>. Viking. p. 12.</cite><span class="Z3988" title="ctx_ver=Z39.88-2004&amp;rft.btitle=The+Thinking+Machine&amp;rft.aulast=Witt&amp;rft.aufirst=Stephen&amp;rft.date=2025&amp;rft.isbn=0593832698&amp;rft.pub=Viking"></span></span></li>
<li id="cite_note-2"><span class="reference-text"><cite class="citation book cs1">Witt, Stephen (2025). <i>The Thinking Machine</i>. Viking.</cite><span class="Z3988" title="ctx_ver=Z39.88-2004&amp;rft.btitle=The+Thinking+Machine&amp;rft.aulast=Witt&amp;rft.aufirst=Stephen&amp;rft.date=2025&amp;rft.isbn=9780593832691&amp;rft.pub=Viking"></span> <cite class="citation news cs1">"Nvidia's rise". <i>Reuters</i>.</cite></span></li>
</ol></div>'''


def _doc(title, key, isbn=(), **kw):
    return {"key": key, "title": title, "author_name": kw.pop("authors", ["Stephen Witt"]), "first_publish_year": kw.pop("year", 2025),
            "edition_count": 3, "ebook_access": kw.pop("access", "no_ebook"), "cover_i": 123, "isbn": list(isbn),
            "subject": kw.pop("subject", ["Nvidia Corporation", "History", "Computer industry"]), "publisher": ["Viking"],
            "number_of_pages_median": 256, "want_to_read_count": 20} | kw


ISBN_DOCS = {"docs": [_doc("The Thinking Machine", "/works/OL1W", ["0593832698", "9780593832691"], subtitle="Jensen Huang, Nvidia, and the World's Most Coveted Microchip")]}
TITLE_DOCS = {"docs": [_doc("The Nvidia way", "/works/OL2W", ["9781324086710"], authors=["Tae Kim"], year=2024)]}
TOPIC_DOCS = {"docs": [
    _doc("The Thinking Machine", "/works/OL1W", ["9780593832691"]),                      # already from Wikipedia
    _doc("Nvidia Graphics Programming", "/works/OL3W", subject=["Nvidia", "Computer graphics"], access="borrowable",
         ia=["nvidiagraphics00"], year=2005, authors=["A. Writer"]),
    _doc("GPU Gems", "/works/OL4W", subject=["Computer graphics"], authors=["Randima Fernando"]),   # no "nvidia": dropped
    _doc("Nvidia: a novel", "/works/OL5W", subject=["Nvidia", "Fiction"]),                           # fiction: dropped
]}


def test_isbns():
    assert norm_isbn("978-0-593-83269-1") == "9780593832691"
    assert norm_isbn("0593832698") == "9780593832691"               # ISBN-10 -> ISBN-13
    assert norm_isbn("12345") == "" and norm_isbn(None) == ""
    assert first_isbn("978-1-324-08671-0 ; 1324086718") == "9781324086710"


def test_wiki_books_count_footnotes_and_further_reading():
    parsed = parse_article(ARTICLE_HTML)
    books = wiki_books(parsed, 1, "Nvidia", "https://en.wikipedia.org/wiki/Nvidia")
    assert [b["title"] for b in books] == ["The Thinking Machine", "The Nvidia Way"]
    tm, kim = books
    assert tm["notes"] == 2 and tm["isbn"] == "9780593832691" and tm["wiki"]["pages"] == ["p. 12"]
    assert kim["notes"] == 0 and kim["isbn"] == "9781324086710" and kim["authors"] == ["Tae Kim"]
    # the news reference is not a book
    assert all(b["title"] != "Nvidia's rise" for b in books)


def test_parse_doc_and_links():
    d = parse_doc(_doc("Photosynthesis", "/works/OL46254W", ["0465057039"], access="borrowable", ia=["photosynthesis00asim"],
                       first_sentence=["Light is life."], ratings_average=4.123, ratings_count=9,
                       subject=["Photosynthesis", "Qk882 .b53 2002", "Biology--study"]))
    assert d["access"] == "borrowable" and d["ia"] == "photosynthesis00asim" and d["isbn"] == "9780465057030"
    assert d["subjects"] == ["Photosynthesis"] and d["first_sentence"] == "Light is life." and d["rating"] == 4.1
    assert d["cover"] == "https://covers.openlibrary.org/b/id/123-M.jpg"
    ln = links(d)
    assert ln["read"] == "https://archive.org/details/photosynthesis00asim"
    assert ln["openlibrary"] == "https://openlibrary.org/works/OL46254W"
    assert ln["library"] == "https://search.worldcat.org/search?q=bn:9780465057030"
    # no ebook: no read link, even if the record lists a scan
    assert links(parse_doc(_doc("X", "/works/OL9W", ia=["x00"], access="printdisabled")))["read"] == ""
    assert parse_doc({"title": "Odd", "ebook_access": "weird", "cover_i": -1, "first_sentence": "Hi"})["access"] == "no_ebook"


def test_matching_helpers():
    nv = parse_doc(_doc("Nvidia Graphics Programming", "/works/OL3W", subject=["Nvidia"]))
    assert topic_match(nv, "Nvidia") and not topic_match(nv, "Taj Mahal")
    assert is_fiction(parse_doc(_doc("N", "/works/OL5W", subject=["Juvenile fiction"])))
    assert title_match("The Nvidia way", "The Nvidia Way: Jensen Huang and the Making of a Tech Giant")
    assert not title_match("GPU Gems", "The Nvidia Way")


def test_apa_book():
    b = {"title": "The Thinking Machine", "subtitle": "Jensen Huang, Nvidia, and the World's Most Coveted Microchip",
         "authors": ["Stephen Witt"], "year": 2025, "publisher": "Viking", "work": "/works/OL1W"}
    assert apa_book(b) == ("Witt, S. (2025). *The Thinking Machine: Jensen Huang, Nvidia, and the World's Most Coveted "
                           "Microchip*. Viking. https://openlibrary.org/works/OL1W")
    two = apa_book({"title": "Gems", "authors": ["Randima Fernando", "Mark Kilgard"], "year": None, "publisher": ""})
    assert two == "Fernando, R., & Kilgard, M. (n.d.). *Gems*."


def test_judgements_are_checked():
    books = [{"title": "a"}, {"title": "b"}]
    raw = {"books": [{"id": 1, "fit": 3, "level": "General"}, {"id": 2, "fit": 1, "level": "expert"},
                     {"id": 2, "fit": 0}, {"id": 7, "fit": 3}, {"id": 1, "fit": 9}, "x"]}
    assert clean_judgements(raw, books) == {0: {"fit": 3, "level": "general"}, 1: {"fit": 1, "level": None}}


def library(fail_isbn=False, fail_article=False):
    seen = {"isbn": 0, "title": 0, "topic": 0}

    def handler(req: httpx.Request):
        p = req.url.params
        assert req.url.path == "/search.json" and "ebook_access" in p["fields"]
        if "isbn:" in p.get("q", ""):
            seen["isbn"] += 1
            assert "isbn:9780593832691" in p["q"] and "isbn:9781324086710" in p["q"]
            return httpx.Response(503 if fail_isbn else 200, json=ISBN_DOCS)
        if p.get("title"):
            seen["title"] += 1
            return httpx.Response(200, json=TITLE_DOCS if "nvidia" in p["title"] else {"docs": []})
        seen["topic"] += 1
        assert p["q"] == "Nvidia"
        return httpx.Response(200, json=TOPIC_DOCS)
    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), seen


class FakeOrigins:
    def __init__(self, fail=False):
        self.fail = fail

    async def article(self, lang, title):
        if self.fail:
            raise RuntimeError("down")
        return parse_article(ARTICLE_HTML) | {"title": title}


class FakeNV:
    enabled = True

    def __init__(self, rerank_fails=True, chat_fails=False):
        self.rerank_fails, self.chat_fails = rerank_fails, chat_fails
        self.prompts = []

    async def rerank(self, q, docs):
        if self.rerank_fails:
            raise RuntimeError("DEGRADED")
        return [1.0] * len(docs)

    async def chat(self, msgs, **kw):
        if self.chat_fails:
            raise RuntimeError("down")
        self.prompts.append(msgs[1]["content"])
        out = []
        for l in [l for l in msgs[1]["content"].split("BOOKS:\n")[1].splitlines() if l.strip()]:
            i = int(l.split(".", 1)[0])
            fit = 3 if "Thinking Machine" in l else 0 if "Graphics Programming" in l else 2
            out.append({"id": i, "fit": fit, "level": "general"})
        return json.dumps({"books": out})


def _engine(nv):
    return SimpleNamespace(nv=nv, s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b",
                                                     llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
                                                     llm_fast_model="nvidia/nemotron-3.5-bolt-e4b"))


def _turn():
    return {"question": "History of Nvidia",
            "answer": "Nvidia was founded in 1993 by Jensen Huang [1]. It makes GPUs [1].",
            "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
                         "source": "wikipedia"}]}


def test_service_with_nvidia():
    http, seen = library()
    nv = FakeNV()
    out = asyncio.run(BooksService(http, "test", origins=FakeOrigins()).books(_engine(nv), _turn()))
    assert out["mode"] == "nvidia" and out["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert any("reranker not used" in w for w in out["warnings"])
    titles = [b["title"] for b in out["books"]]
    assert titles[0] == "The Thinking Machine" and titles.count("The Thinking Machine") == 1
    first = out["books"][0]
    assert first["fit"] == 3 and first["level"] == "general" and first["wiki"]["notes"] == 2 and first["source"] == "wikipedia"
    assert first["apa"].startswith("Witt, S. (2025). *The Thinking Machine: Jensen Huang")
    assert "The Nvidia way" in titles                                     # found by title + author
    assert "Nvidia Graphics Programming" in titles and "GPU Gems" not in titles and "Nvidia: a novel" not in titles
    s = out["summary"]
    assert s["found"] == 3 and s["unrelated"] == 1 and s["books"] == 2 and s["wiki"] == 2 and s["searched"] == 1
    assert seen == {"isbn": 1, "title": 1, "topic": 1}
    assert out["topics"] == ["Nvidia"] and [b["id"] for b in out["books"]] == [1, 2, 3]
    assert "cited in Wikipedia: Nvidia" in nv.prompts[0]


def test_service_without_nvidia():
    http, _ = library()
    out = asyncio.run(BooksService(http, "test", origins=FakeOrigins()).books(_engine(None), _turn()))
    assert out["mode"] == "words" and out["model"] is None
    assert out["books"][0]["title"] == "The Thinking Machine" and out["books"][0]["fit"] is None
    assert out["summary"]["unrelated"] == 0 and out["summary"]["borrow"] == 1


def test_library_down_keeps_wikipedia_references():
    http, _ = library(fail_isbn=True)
    out = asyncio.run(BooksService(http, "test", origins=FakeOrigins()).books(_engine(FakeNV(chat_fails=True)), _turn()))
    assert any("Open Library could not be read" in w for w in out["warnings"])
    assert any("could not rate" in w for w in out["warnings"])
    tm = next(b for b in out["books"] if b["title"] == "The Thinking Machine")
    assert tm["work"] == "" and tm["access"] == "unknown" and tm["links"]["library"].endswith("bn:9780593832691")


def test_article_down_search_still_answers():
    http, seen = library()
    out = asyncio.run(BooksService(http, "test", origins=FakeOrigins(fail=True)).books(_engine(None), _turn()))
    assert any("Could not read the books of [1] Nvidia" in w for w in out["warnings"])
    assert seen["isbn"] == 0
    assert {b["title"] for b in out["books"]} == {"The Thinking Machine", "Nvidia Graphics Programming"}
    assert all(b["source"] == "search" for b in out["books"])


def test_summary_counts():
    s = summarize([{"fit": 2, "access": "public", "wiki": {"notes": 3}, "work": "/works/1"},
                   {"fit": 0, "access": "public", "wiki": None, "work": "/works/2"},
                   {"fit": None, "access": "unknown", "wiki": {"notes": 1}, "work": ""}])
    assert s == {"books": 2, "found": 3, "unrelated": 1, "free": 1, "borrow": 0, "wiki": 2, "wiki_notes": 4, "not_in_library": 1}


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

    class Fake(BooksService):
        calls = 0

        async def books(self, engine, turn):
            Fake.calls += 1
            return {"mode": "words", "model": None, "books": [{"id": 1}], "summary": {"books": 1},
                    "warnings": [], "seconds": 0.1}

    app.state.books = Fake(None, "test")
    try:
        with TestClient(app) as c:
            assert "books" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/books", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200 and r.json()["cached"] is False
            again = c.post("/api/books", json={"turn_id": turn_id, "thread_id": tid}).json()
            assert again["cached"] is True and "_at" not in again
            assert Fake.calls == 1
            assert c.post("/api/books", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.books = None


def test_long_lists_are_rated_in_batches():
    books = [parse_doc(_doc(f"Nvidia book {i}", f"/works/OL{i}W", subject=["Nvidia"])) | {"wiki": None} for i in range(12)]
    books[10]["title"] = "The Thinking Machine"
    nv = FakeNV()
    got, model = asyncio.run(BooksService(None, "test")._judge(_engine(nv), "Nvidia", "", books, []))
    assert len(nv.prompts) == 2 and model == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert sorted(got) == list(range(12)) and got[10]["fit"] == 3 and got[0]["fit"] == 2


def test_skipped_books_are_asked_again_then_kept_aside():
    class Skipper(FakeNV):
        async def chat(self, msgs, **kw):
            self.prompts.append(msgs[1]["content"])
            lines = [l for l in msgs[1]["content"].split("BOOKS:\n")[1].splitlines() if l.strip()]
            out = [{"id": int(l.split(".", 1)[0]), "fit": 2, "level": "general"} for l in lines
                   if "Skip me" not in l and not ("Second try" in l and len(self.prompts) == 1)]
            return json.dumps({"books": out})
    books = [parse_doc(_doc(t, f"/works/OL{i}W", subject=["Nvidia"])) | {"wiki": None}
             for i, t in enumerate(["Nvidia one", "Second try", "Skip me"])]
    nv, warnings = Skipper(), []
    got, model = asyncio.run(BooksService(None, "test")._judge(_engine(nv), "Nvidia", "", books, warnings))
    assert len(nv.prompts) == 2 and "Second try" in nv.prompts[1] and "Nvidia one" not in nv.prompts[1]
    assert sorted(got) == [0, 1] and any("rated 2 of 3" in w for w in warnings)
    assert summarize([b | {"fit": got.get(i, {}).get("fit"), "unrated": i not in got} for i, b in enumerate(books)])["books"] == 2
