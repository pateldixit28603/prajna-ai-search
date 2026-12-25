import asyncio
import json
from types import SimpleNamespace

import httpx
from fastapi.testclient import TestClient

from app.main import app
from app.quotecheck import (QuoteService, decide, diff_segments, norm_tokens, parse_entries, section_kind,
                            similarity, split_input, strip_markup)

EINSTEIN = """{{Wikipedia}}
[[File:Einstein 1921.jpg|thumb|Einstein]]
'''[[w:Albert Einstein|Albert Einstein]]''' (1879 – 1955) was a theoretical physicist.

== Quotes ==
=== 1920s ===
* I am enough of the artist to draw freely upon my imagination. Imagination is more important than knowledge. Knowledge is limited. Imagination encircles the world.<ref>interview</ref>
** "What Life Means to Einstein", ''[[w:The Saturday Evening Post|The Saturday Evening Post]]'' (26 October 1929), p. 117
* God does not play dice with the universe.
** Letter to Max Born (1926)

== Disputed ==
* Two things are infinite: the universe and human stupidity; and I'm not sure about the universe.
** No source is known before 1947.

== Misattributed ==
* Insanity is doing the same thing over and over again and expecting different results.
** No known source in Einstein's writings; it appears in [[Narcotics Anonymous]] literature (1981) and in [[Rita Mae Brown]]'s ''Sudden Death'' (1983).

== Quotes about Einstein ==
* Einstein was a giant. His head was in the clouds, but his feet were on the ground.
** [[Richard Feynman]]

== See also ==
* [[Physics]]
"""

BROWN = """'''Rita Mae Brown''' (born 1944) is an American writer.
== Quotes ==
=== Sudden Death (1983) ===
* Unfortunately, Susan didn't remember what Jensen had told her about insanity. Insanity is doing the same thing over and over again, but expecting different results.
** Ch. 4, p. 68
"""

PAGES = {"Albert Einstein": EINSTEIN, "Rita Mae Brown": BROWN}


def wikiquote(search_hits=None, fail=False):
    calls = []

    def handler(req: httpx.Request):
        p = dict(req.url.params)
        calls.append(p)
        if fail:
            return httpx.Response(503)
        if p.get("action") == "parse":
            title = {"einstein": "Albert Einstein"}.get(p["page"].lower(), p["page"])
            if title not in PAGES:
                return httpx.Response(200, json={"error": {"code": "missingtitle"}})
            return httpx.Response(200, json={"parse": {"title": title, "wikitext": PAGES[title]}})
        hits = search_hits if search_hits is not None else ["Albert Einstein", "Rita Mae Brown"]
        return httpx.Response(200, json={"query": {"search": [{"title": t} for t in hits]}})

    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), calls


class FakeNV:
    enabled = True

    def __init__(self, judge="same", rerank_fails=True):
        self.judge, self.rerank_fails, self.asked = judge, rerank_fails, []

    async def chat(self, msgs, model=None, **kw):
        self.asked.append(msgs[0]["content"][:20])
        if "look up a QUOTE" in msgs[0]["content"]:
            return '{"pages": ["Rita Mae Brown", "Albert Einstein"]}'
        return json.dumps({"relation": self.judge, "note": "Popular version of the line."})

    async def rerank(self, q, passages):
        if self.rerank_fails:
            raise RuntimeError("Nemotron 3.5 Rerank 8B is unavailable at NVIDIA right now")
        return [5.0 - i for i in range(len(passages))]

    def serving(self, m):
        return m


def engine(nv=None):
    s = SimpleNamespace(llm_model="nvidia/nemotron-3.5-lightning-30b-a3b", llm_fast_model="nvidia/nemotron-3.5-bolt-e4b",
                        rerank_model="nvidia/nemotron-3.5-rerank-8b")
    return SimpleNamespace(nv=nv, s=s)


def run(quote, author=None, nv=None, **kw):
    http, calls = wikiquote(**kw)
    svc = QuoteService(http, "test")
    return asyncio.run(svc.check(engine(nv), quote, author)), calls


# ------------------------------------------------------------------------------------- pure code
def test_strip_markup():
    assert strip_markup("'''[[w:Albert Einstein|Albert Einstein]]''' said<ref>x</ref> {{citation needed}} hi") == \
        "Albert Einstein said hi"
    assert strip_markup("[[Rita Mae Brown]]'s ''Sudden Death'' [http://x.org book]") == "Rita Mae Brown's Sudden Death book"
    assert strip_markup("a<br/>b &amp; c") == "a b & c"


def test_section_kind():
    assert section_kind(["Quotes", "1920s"]) == "sourced"
    assert section_kind(["Misattributed"]) == "misattributed"
    assert section_kind(["Disputed"]) == section_kind(["Attributed"]) == section_kind(["Unsourced"]) == "disputed"
    assert section_kind(["Quotes about Einstein"]) == "about"
    assert section_kind(["See also"]) is None


def test_parse_entries_sections_and_notes():
    e = parse_entries(EINSTEIN)
    kinds = [(x["kind"], x["text"][:20]) for x in e]
    assert kinds == [("sourced", "I am enough of the a"), ("sourced", "God does not play di"),
                     ("disputed", "Two things are infin"), ("misattributed", "Insanity is doing th"),
                     ("about", "Einstein was a giant")]
    assert e[0]["notes"][0].startswith('"What Life Means to Einstein", The Saturday Evening Post')
    assert e[0]["section"] == "1920s" and e[3]["anchor"] == "Misattributed"
    assert "Rita Mae Brown's Sudden Death (1983)" in e[3]["notes"][0]


def test_similarity_runs_not_scattered_words():
    q = norm_tokens("Imagination is more important than knowledge.")
    assert similarity(q, norm_tokens(EINSTEIN.split("\n")[6])) == 1.0
    # same common words, scattered: no runs of 2+ in a row -> low
    assert similarity(q, norm_tokens("knowledge of the past is important, more than imagination")) < 0.45
    assert similarity([], ["a"]) == 0.0


def test_diff_segments_marks_changed_words():
    segs = diff_segments("Be the change that you wish to see in the world.",
                         norm_tokens("Be the change you wish to see in the world"), window=False)
    assert "".join(s["t"] for s in segs) == "Be the change that you wish to see in the world."
    assert [s["t"] for s in segs if not s["same"]] == ["that"]


def test_split_input():
    assert split_input('"Imagination is more important than knowledge." — Albert Einstein', None) == \
        ("Imagination is more important than knowledge.", "Albert Einstein")
    assert split_input("Stay hungry, stay foolish - Steve Jobs", "") == ("Stay hungry, stay foolish", "Steve Jobs")
    assert split_input("It was the best of times", " Charles Dickens ") == ("It was the best of times", "Charles Dickens")
    assert split_input("No dash in this quote at all", None) == ("No dash in this quote at all", None)


def test_decide_headlines():
    m = lambda page, kind, sim=1.0, section="Disputed": {"page": page, "kind": kind, "similarity": sim, "section": section,
                                                          "wording": "exact", "notes": []}
    # a video game from 2012 quotes the line too: the earliest dated source is named, not the closest wording
    d = decide([m("Albert Einstein", "misattributed"), m("Far Cry 3", "sourced", 1.0, "Vaas (2012)"),
                m("Rita Mae Brown", "sourced", 0.95, "Sudden Death (1983)")], "Albert Einstein", "Albert Einstein")
    assert d["verdict"] == "misattributed"
    assert d["headline"] == ("Wikiquote lists this quote as misattributed to Albert Einstein. "
                             "The earliest source Wikiquote records for it is on the page \u201cRita Mae Brown\u201d (1983).")
    assert decide([m("Rita Mae Brown", "sourced")], "Mark Twain", None)["verdict"] == "elsewhere"
    assert decide([], "Mark Twain", "Mark Twain")["verdict"] == "not_found"
    assert decide([m("Albert Einstein", "sourced")], None, None)["speaker"] == "Albert Einstein"


# ------------------------------------------------------------------------------------- service
def test_sourced_quote_with_source_line():
    out, _ = run("Imagination is more important than knowledge.", "Albert Einstein")
    assert out["verdict"] == "sourced" and out["label"] == "Sourced quote"
    best = out["matches"][0]
    assert best["best"] and best["on_author_page"] and best["wording"] == "exact"
    assert best["notes"][0].startswith('"What Life Means to Einstein"')
    assert best["url"] == "https://en.wikiquote.org/wiki/Albert_Einstein#1920s"
    assert out["mode"] == "code" and out["author_page"]["title"] == "Albert Einstein"


def test_misattribution_found_with_real_origin():
    out, _ = run("Insanity is doing the same thing over and over again and expecting different results — Einstein")
    assert out["author"] == "Einstein" and out["author_page"]["title"] == "Albert Einstein"
    assert out["verdict"] == "misattributed" and out["label"] == "Misattributed"
    assert "on the page \u201cRita Mae Brown\u201d (1983)" in out["headline"]
    pages = [m["page"] for m in out["matches"]]
    assert pages[0] == "Albert Einstein" and "Rita Mae Brown" in pages


def test_disputed_and_about():
    out, _ = run("Two things are infinite: the universe and human stupidity", "Albert Einstein")
    assert out["verdict"] == "disputed" and "no reliable source ties it to Albert Einstein" in out["headline"]
    out, _ = run("His head was in the clouds, but his feet were on the ground", "Albert Einstein")
    assert out["verdict"] == "about"


def test_not_on_author_page_and_not_found():
    out, _ = run("Insanity is doing the same thing over and over again but expecting different results", "Mark Twain")
    assert out["verdict"] == "elsewhere" and out["label"] == "Not found under Mark Twain"
    assert "Wikiquote has no page for Mark Twain" in out["headline"]
    out, _ = run("Bananas are the secret engine of all modern physics", "Albert Einstein", search_hits=[])
    assert out["verdict"] == "not_found" and out["matches"] == []


def test_nvidia_hints_judge_and_rerank_fallback():
    nv = FakeNV(judge="reworded")
    # only the Einstein page comes back from search; Nemotron's hint brings in Rita Mae Brown's page
    out, calls = run("Insanity means doing the same things again and again and expecting a different result",
                     "Albert Einstein", nv=nv, search_hits=["Albert Einstein"])
    assert any(c.get("page") == "Rita Mae Brown" for c in calls)
    assert out["models"]["hints"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert out["models"]["rerank"] is None and any("reranker not used" in w for w in out["warnings"])
    assert out["verdict"] == "misattributed" and out["matches"][0]["wording"] == "reworded"
    assert out["matches"][0]["note"] == "Popular version of the line." and out["mode"] == "nvidia"


def test_judge_can_reject_a_loose_match():
    out, _ = run("Insanity means doing the same things again and again and expecting a different result",
                 "Albert Einstein", nv=FakeNV(judge="different", rerank_fails=False), search_hits=["Albert Einstein"])
    assert out["verdict"] == "not_found" and out["models"]["rerank"] == "nvidia/nemotron-3.5-rerank-8b"


def test_wikiquote_down_raises_clear_error():
    try:
        run("Imagination is more important than knowledge.", None, fail=True)
    except RuntimeError as e:
        assert "Wikiquote did not answer (HTTP 503)" in str(e)
    else:
        raise AssertionError("expected an error")


def test_api_route():
    http, _ = wikiquote()
    with TestClient(app) as c:
        app.state.quotes = QuoteService(http, "test")
        r = c.post("/api/quotecheck", json={"quote": "God does not play dice with the universe.", "author": "Albert Einstein"})
        assert r.status_code == 200 and r.json()["verdict"] == "sourced"
        assert c.post("/api/quotecheck", json={"quote": "hi"}).status_code == 422
        assert c.post("/api/quotecheck", json={"quote": "a b ... !!!"}).status_code == 400
        assert "quotecheck" in c.get("/api/health").json()["features"]
