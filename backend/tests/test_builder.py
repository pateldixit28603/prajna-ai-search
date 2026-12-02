import asyncio
import json

from fastapi.testclient import TestClient

from app.builder import (build_stream, check_html, close_truncated, extract_html, remove_bad_cites, score,
                         starter_page, _topic)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings

GOOD = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<title>T</title></head><body><h1>Hi</h1><img src="a.png" alt="a"><label>Name <input name="n"></label>'
        '<script>1</script></body></html>')


def run(gen):
    async def go():
        return [e async for e in gen]
    return asyncio.run(go())


def by_id(checks):
    return {c["id"]: c for c in checks}


def test_extract_html_fenced_bare_and_truncated():
    assert extract_html("Sure!\n```html\n<html><body>x</body></html>\n```\nEnjoy") == "<!doctype html>\n<html><body>x</body></html>"
    assert extract_html("blah <!DOCTYPE html><html></html>").startswith("<!DOCTYPE html>")
    assert extract_html("") == "" and extract_html("```html\n\n```") == ""
    cut = close_truncated("<!doctype html><html><head><style>body{color:red")
    assert cut.endswith("</html>\n") and "}</style>" in cut
    cut = close_truncated("<!doctype html><html><body><script>let a = 1")
    assert "</script>" in cut and "</body>" in cut


def test_check_html_good_and_bad():
    c = by_id(check_html(GOOD))
    assert all(c[k]["ok"] for k in ("complete", "doctype", "lang", "viewport", "title", "h1", "alt", "labels", "offline"))
    assert score(check_html(GOOD)) == 100
    bad = ('<html><head><script src="https://cdn.example.com/x.js"></script></head><body><h1>a</h1><h1>b</h1>'
           '<img src="x"><input id="z"></body></html>')
    c = by_id(check_html(bad, truncated=True))
    assert not c["complete"]["ok"] and not c["doctype"]["ok"] and not c["viewport"]["ok"]
    assert not c["h1"]["ok"] and "2 <h1>" in c["h1"]["detail"]
    assert not c["alt"]["ok"] and not c["labels"]["ok"] and not c["offline"]["ok"]
    assert score(check_html(bad, truncated=True)) < 40


def test_citation_checks_and_cleanup():
    facts = [{"n": 1}, {"n": 2}]
    doc = GOOD.replace("<h1>Hi</h1>", '<h1>Hi <sup><a href="#src-1">[1]</a></sup><sup><a href="#src-7">[7]</a></sup></h1>'
                       '<section id="sources"></section>')
    assert not by_id(check_html(doc, facts))["cites"]["ok"]
    fixed = remove_bad_cites(doc, 2)
    assert "#src-7" not in fixed and "#src-1" in fixed
    c = by_id(check_html(fixed, facts))
    assert c["cites"]["ok"] and "1 of 2" in c["cites"]["detail"] and c["sources"]["ok"]


def test_starter_page_is_valid_and_escaped():
    facts = [{"n": 1, "title": "A <b>", "url": "https://x.org/a", "domain": "x.org", "text": "Fact & more"}]
    page = starter_page("Build me a landing page about <Mars>", facts)
    assert "&lt;Mars&gt;" in page and "Fact &amp; more" in page and 'id="src-1"' in page
    assert score(check_html(page, facts)) == 100
    assert "Start here" in starter_page("make a site", [])


def test_topic_strips_build_words():
    assert _topic("Build me a modern landing page about Chandrayaan-3") == "Chandrayaan-3"
    assert _topic("website") == "website"


def test_build_stream_with_nim(online_nv):
    s, nv = online_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    evs = run(build_stream(engine, "Build a landing page about Nvidia"))
    types = [e["type"] for e in evs]
    assert types[0] == "status" and "facts" in types and "code" in types and types[-1] == "done"
    done = evs[-1]
    assert done["nvidia"] and done["models"]["code"] == s.code_model and done["facts"]
    assert done["html"].startswith("<!doctype html>") and "#src-9" not in done["html"]   # invented source dropped
    c = by_id(done["checks"])
    assert c["complete"]["ok"] and not c["alt"]["ok"] and not c["labels"]["ok"] and c["cites"]["ok"]
    assert 0 < done["score"] < 100 and done["timings"]["total"] >= 0

    cut = run(build_stream(engine, "Build a page CUTOFF", ground=False))[-1]
    assert not by_id(cut["checks"])["complete"]["ok"] and cut["html"].rstrip().endswith("</html>")

    edit = run(build_stream(engine, "make it dark", current_html=GOOD))
    assert "facts" not in [e["type"] for e in edit]
    assert edit[-1]["edited"] and "Edited page" in edit[-1]["html"]


def test_build_stream_without_nvidia(offline_nv):
    s, nv = offline_nv
    engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    done = run(build_stream(engine, "Build a page about Nvidia"))[-1]
    assert done["type"] == "done" and not done["nvidia"] and "unavailable" in done["note"]
    assert 'id="sources"' in done["html"] and done["score"] == 100
    err = run(build_stream(engine, "make it dark", current_html=GOOD))[-1]
    assert err["type"] == "error" and "unchanged" in err["message"]


def test_build_api(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "build" in c.get("/api/health").json()["features"]
        r = c.post("/api/build", json={"prompt": "A landing page about CUDA"})
        assert r.status_code == 200
        evs = [json.loads(l[6:]) for l in r.text.splitlines() if l.startswith("data: ")]
        assert evs[-1]["type"] == "done" and evs[-1]["html"].startswith("<!doctype html>")
        assert c.post("/api/build", json={"prompt": "x"}).status_code == 422
        assert c.post("/api/build", json={"prompt": "valid prompt", "kind": "nope"}).status_code == 400
