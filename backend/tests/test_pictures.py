import asyncio
from types import SimpleNamespace

import httpx

from app.pictures import (PicturesService, best_sentence, clean_judgements, credit_line, file_name, is_junk,
                          licence_kind, parse_files, picture_kind, strip_html)


def _info(title, mime="image/jpeg", w=4000, h=3000, **meta):
    md = {"LicenseShortName": "CC BY-SA 4.0", "LicenseUrl": "https://creativecommons.org/licenses/by-sa/4.0",
          "Artist": '<a href="//commons.wikimedia.org/wiki/User:Coolcaesar">Coolcaesar</a>', "AttributionRequired": "true",
          "ImageDescription": "", "DateTimeOriginal": "2018-03-10 14:22:01"} | meta
    return {"title": title, "imageinfo": [{
        "url": f"https://upload.wikimedia.org/x/{title[5:]}", "thumburl": f"https://upload.wikimedia.org/thumb/{title[5:]}",
        "thumbwidth": 640, "thumbheight": 480, "width": w, "height": h, "mime": mime,
        "descriptionurl": f"https://commons.wikimedia.org/wiki/{title.replace(' ', '_')}",
        "extmetadata": {k: {"value": v} for k, v in md.items()}}]}


ARTICLE = {"query": {"pages": [
    _info("File:Nvidia headquarters Santa Clara.jpg", ImageDescription="<p>Endeavor building, Nvidia's headquarters in Santa Clara, California</p>"),
    _info("File:Nvidia logo.svg", mime="image/svg+xml", w=800, h=200, LicenseShortName="Non-free media", NonFree="true"),
    _info("File:Commons-logo.svg", mime="image/svg+xml", w=1024, h=1376, LicenseShortName="Public domain"),
    _info("File:Jensen Huang 2017.jpg", ImageDescription="Jensen Huang, co-founder and CEO of Nvidia, at Computex",
          LicenseShortName="CC BY 2.0", LicenseUrl="https://creativecommons.org/licenses/by/2.0"),
    _info("File:Tiny icon.png", mime="image/png", w=40, h=40),
    _info("File:GeForce RTX 4090.jpg", ImageDescription="A GeForce graphics card", LicenseShortName="Public domain",
          AttributionRequired="false"),
]}}
SEARCH = {"query": {"pages": [
    _info("File:Nvidia GTC 2024 keynote.jpg", ImageDescription="Keynote at Nvidia GTC 2024", LicenseShortName="CC0"),
    _info("File:Jensen Huang 2017.jpg"),      # also in the article: not repeated
]}}


def test_records_are_parsed_and_filtered():
    recs = parse_files(ARTICLE)
    by = {r["title"]: r for r in recs}
    hq = by["File:Nvidia headquarters Santa Clara.jpg"]
    assert hq["skip"] is None and hq["artist"] == "Coolcaesar" and hq["license_kind"] == "by-sa"
    assert hq["description"].startswith("Endeavor building") and hq["date"] == "2018-03-10"
    assert hq["thumb"].startswith("https://upload.wikimedia.org/thumb/") and hq["kind"] == "photo"
    assert by["File:Nvidia logo.svg"]["skip"] == "non-free"
    assert by["File:Commons-logo.svg"]["skip"] == "junk"
    assert by["File:Tiny icon.png"]["skip"] == "junk"
    pd = by["File:GeForce RTX 4090.jpg"]
    assert pd["license_kind"] == "public" and pd["attribution"] is False


def test_helpers():
    assert file_name("File:Taj_Mahal,_Agra.jpg") == "Taj Mahal, Agra"
    assert strip_html("<b>A</b>&amp;<br/>B") == "A& B"
    assert licence_kind("CC BY-SA 3.0") == "by-sa" and licence_kind("CC BY 4.0") == "by"
    assert licence_kind("Public domain") == "public" and licence_kind("CC0") == "public" and licence_kind("GFDL") == "other"
    assert is_junk("File:Ambox important.svg", "image/svg+xml", 600, 600)
    assert is_junk("File:Clip.ogg", "application/ogg", 600, 600)
    assert not is_junk("File:Taj Mahal.jpg", "image/jpeg", 2000, 1500)
    assert picture_kind("image/svg+xml", "File:X.svg") == "diagram"
    assert picture_kind("image/png", "File:Location map of India.png") == "diagram"


def test_credit_line_follows_the_record():
    [p] = [r for r in parse_files(ARTICLE) if r["title"].startswith("File:Jensen")]
    line = credit_line(p)
    assert line.startswith('"Jensen Huang 2017" by Coolcaesar, CC BY 2.0 (https://creativecommons.org/licenses/by/2.0)')
    assert line.endswith("via Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Jensen_Huang_2017.jpg")
    [pd] = [r for r in parse_files(ARTICLE) if r["title"].startswith("File:GeForce")]
    assert "(public domain)" in credit_line(pd)


def test_judgements_are_checked():
    pics = [r for r in parse_files(ARTICLE) if not r["skip"]]
    sents = [{"text": "Nvidia is headquartered in Santa Clara, California.", "cites": [1]},
             {"text": "Photosynthesis needs light.", "cites": [2]}]
    raw = {"pictures": [{"id": 1, "fit": 3, "s": 1}, {"id": 2, "fit": 2, "s": 2},   # 2: no shared word -> no link
                        {"id": 9, "fit": 3}, {"id": 3, "fit": 7}, {"id": "x"}]}
    got = clean_judgements(raw, pics, sents)
    assert got == {0: {"fit": 3, "s": 0}, 1: {"fit": 2, "s": None}}
    assert best_sentence(pics[0], sents) == 0 and best_sentence(pics[2], sents) is None


def commons(fail_article=False):
    seen = {"article": 0, "search": 0}

    def handler(req: httpx.Request):
        p = req.url.params
        if p.get("generator") == "images":
            seen["article"] += 1
            return httpx.Response(503 if fail_article else 200, json=ARTICLE)
        if p.get("generator") == "search":
            seen["search"] += 1
            assert "filetype:bitmap" in p["gsrsearch"]
            return httpx.Response(200, json=SEARCH)
        if p.get("prop") == "pageimages":
            return httpx.Response(200, json={"query": {"pages": [{"title": "Nvidia", "pageimage": "Nvidia_headquarters_Santa_Clara.jpg"}]}})
        return httpx.Response(404)
    return httpx.AsyncClient(transport=httpx.MockTransport(handler)), seen


class FakeNV:
    enabled = True

    def __init__(self, rerank_fails=True, chat_fails=False):
        self.rerank_fails, self.chat_fails = rerank_fails, chat_fails
        self.prompts = []

    async def rerank(self, q, docs):
        if self.rerank_fails:
            raise RuntimeError("DEGRADED")
        return [2.0 if "Huang" in d else -1.0 for d in docs]

    async def chat(self, msgs, **kw):
        if self.chat_fails:
            raise RuntimeError("down")
        self.prompts.append(msgs[1]["content"])
        lines = [l for l in msgs[1]["content"].split("PICTURES:\n")[1].splitlines() if l.strip()]
        out = []
        for l in lines:
            i = int(l.split(".", 1)[0])
            fit = 3 if "headquarters" in l else 0 if "GeForce" in l else 2
            out.append({"id": i, "fit": fit, "s": 1 if "headquarters" in l else 0})
        import json
        return json.dumps({"pictures": out})


def _engine(nv):
    return SimpleNamespace(nv=nv, s=SimpleNamespace(rerank_model="nvidia/nemotron-3.5-rerank-8b",
                                                     llm_model="nvidia/nemotron-3.5-lightning-30b-a3b",
                                                     llm_fast_model="nvidia/nemotron-3.5-bolt-e4b"))


def _turn():
    return {"question": "Where is Nvidia headquartered?",
            "answer": "Nvidia is headquartered in Santa Clara, California [1]. Jensen Huang co-founded Nvidia in 1993 [1].",
            "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
                         "source": "wikipedia"}]}


def test_service_with_nvidia():
    http, seen = commons()
    nv = FakeNV()
    out = asyncio.run(PicturesService(http, "test").pictures(_engine(nv), _turn()))
    assert out["mode"] == "nvidia" and out["model"] == "nvidia/nemotron-3.5-lightning-30b-a3b"
    assert any("reranker not used" in w for w in out["warnings"])
    assert any("1 picture in the articles is not free" in w for w in out["warnings"])
    first = out["pictures"][0]
    assert first["title"] == "File:Nvidia headquarters Santa Clara.jpg" and first["lead"] and first["fit"] == 3
    assert first["sentence"]["i"] == 0 and first["sentence"]["cites"] == [1]
    assert first["credit_text"].startswith('"Nvidia headquarters Santa Clara" by Coolcaesar, CC BY-SA 4.0')
    titles = [p["title"] for p in out["pictures"]]
    assert titles.count("File:Jensen Huang 2017.jpg") == 1 and "File:Nvidia GTC 2024 keynote.jpg" in titles
    assert "File:Nvidia logo.svg" not in titles
    s = out["summary"]
    assert s["found"] == 4 and s["unrelated"] == 1 and s["pictures"] == 3 and s["non_free_skipped"] == 1
    assert [p["id"] for p in out["pictures"]] == [1, 2, 3, 4]
    assert seen == {"article": 1, "search": 1}
    assert "Santa Clara" in nv.prompts[0]


def test_service_without_nvidia_uses_words():
    http, _ = commons()
    out = asyncio.run(PicturesService(http, "test").pictures(_engine(None), _turn()))
    assert out["mode"] == "words" and out["model"] is None
    first = out["pictures"][0]
    assert first["title"] == "File:Nvidia headquarters Santa Clara.jpg" and first["fit"] is None
    assert first["sentence"]["i"] == 0                       # linked by shared words
    assert out["summary"]["unrelated"] == 0


def test_service_model_down_falls_back():
    http, _ = commons()
    out = asyncio.run(PicturesService(http, "test").pictures(_engine(FakeNV(chat_fails=True)), _turn()))
    assert out["mode"] == "words"
    assert any("could not judge" in w for w in out["warnings"])


def test_service_article_fails_search_still_answers():
    http, _ = commons(fail_article=True)
    out = asyncio.run(PicturesService(http, "test").pictures(_engine(None), _turn()))
    assert any("Could not read the pictures of [1] Nvidia" in w for w in out["warnings"])
    assert [p["title"] for p in out["pictures"]] == ["File:Nvidia GTC 2024 keynote.jpg", "File:Jensen Huang 2017.jpg"]
    assert out["pictures"][0]["from"] is None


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

    class Fake(PicturesService):
        calls = 0

        async def pictures(self, engine, turn):
            Fake.calls += 1
            return {"mode": "words", "model": None, "pictures": [{"id": 1}], "summary": {"pictures": 1},
                    "warnings": [], "seconds": 0.1}

    app.state.pictures = Fake(None, "test")
    try:
        with TestClient(app) as c:
            assert "pictures" in c.get("/api/health").json()["features"]
            assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
            tid = c.get("/api/threads").json()[0]["id"]
            turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
            r = c.post("/api/pictures", json={"turn_id": turn_id, "thread_id": tid})
            assert r.status_code == 200 and r.json()["cached"] is False
            again = c.post("/api/pictures", json={"turn_id": turn_id, "thread_id": tid}).json()
            assert again["cached"] is True and "_at" not in again
            assert Fake.calls == 1
            assert c.post("/api/pictures", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
    finally:
        app.state.pictures = None


def test_odd_records_do_not_break():
    data = {"query": {"pages": [_info("File:Odd.jpg", ImageDescription=12345, Copyrighted=True, ObjectName=None,
                                      Artist="This image was produced by me, David Castor (user:dcastor). The pictures I submit are released.")]}}
    [r] = parse_files(data)
    assert r["description"] == "12345" and r["name"] == "Odd"
    assert r["artist"] == "This image was produced by me, David Castor (user:dcastor)"
