import asyncio
import json

import httpx
from fastapi.testclient import TestClient

from app.codecheck import (bracket_check, check_fix, clean_findings, detect_language, headline, js_checks, locate,
                           merge, parse_review, python_checks, review, secret_checks, static_checks, walkthrough)
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings

PY = """import os
import json

def add(item, bucket=[]):
    bucket.append(item)
    return bucket

def check(x):
    if x == None:
        return False
    if x is "yes":
        return True
    try:
        return eval(x)
    except:
        pass
    print(json.dumps(x))
"""

FIXED = PY.replace("import os\n", "").replace("bucket=[]):\n", "bucket=None):\n    bucket = [] if bucket is None else bucket\n") \
    .replace("x == None", "x is None").replace('x is "yes"', 'x == "yes"').replace("eval(x)", "int(x)").replace("except:\n        pass", "except ValueError:\n        return False")


def rules(findings):
    return {(f["line"], f["rule"]) for f in findings}


def test_detect_language():
    assert detect_language(PY) == "python"
    assert detect_language("const a = 1;\nconsole.log(a)") == "javascript"
    assert detect_language("let x: number = 1;\ninterface A { b: string }") == "typescript"
    assert detect_language("package main\nfunc main() {}") == "go"
    assert detect_language("#include <iostream>\nint main(){std::cout<<1;}") == "cpp"
    assert detect_language("<!doctype html><html></html>") == "html"
    assert detect_language("anything", "x.rs") == "rust"
    assert detect_language("hello world") == "other"


def test_python_rules_and_parser():
    found, parser = python_checks(PY)
    assert parser["ok"]
    r = rules(found)
    assert {(1, "unused-import"), (4, "mutable-default"), (9, "none-compare"), (11, "is-literal"),
            (14, "eval"), (15, "bare-except")} <= r
    assert (2, "unused-import") not in r                     # json is used
    assert all(f["doc"].startswith("https://") for f in found)
    found, parser = python_checks("def f(:\n    pass\n")
    assert not parser["ok"] and found[0]["rule"] == "syntax" and found[0]["line"] == 1
    more, _ = python_checks('assert (1 == 2, "msg")\nlist = [1]\nsubprocess.run(cmd, shell=True)\nprint(f"hi")\n'
                            'try:\n    x()\nexcept ValueError:\n    pass\n')
    assert {(1, "assert-tuple"), (2, "shadow-builtin"), (3, "shell-true"), (4, "fstring-no-field"),
            (7, "swallowed-exception")} <= rules(more)


def test_js_rules_skip_strings_and_comments():
    js = ('var total = 0;\nif (a == b) {}\nif (a === b) {}\nconst s = "a == b"; // x == y\n'
          'el.innerHTML = name;\nel.innerHTML = "";\neval(code);\nsetTimeout("go()", 10);\n/* a == b\n var x */\n')
    r = rules(js_checks(js))
    assert (1, "var") in r and (2, "loose-equality") in r and (5, "inner-html") in r and (7, "js-eval") in r
    assert (8, "string-timer") in r
    assert not {(3, "loose-equality"), (4, "loose-equality"), (6, "inner-html"), (9, "loose-equality"), (10, "var")} & r


def test_bracket_check():
    ok, p = bracket_check('function f() { return "}"; } // )\n/* ( */', "javascript")
    assert not ok and p["ok"]
    bad, p = bracket_check("function f() {\n  if (x) {\n    y();\n}\n", "javascript")
    assert not p["ok"] and bad[0]["line"] == 1 and "never closed" in bad[0]["title"]
    bad, p = bracket_check("a = [1, 2);\n", "javascript")
    assert not p["ok"] and "Unexpected" in bad[0]["title"]
    ok, p = bracket_check("fn f<'a>(x: &'a str) -> &'a str { x }", "rust")
    assert p["ok"]


def test_secrets():
    assert secret_checks('API_KEY = "nvapi-abcdefghijklmnopqrstuvwxyz123"')[0]["rule"] == "secret"
    assert secret_checks('password = "hunter2hunter2"')
    assert not secret_checks('API_KEY = os.getenv("NVIDIA_API_KEY")')
    assert not secret_checks('token = "your-token-here"')


def test_parse_review_and_locate():
    raw = ('Sure.\n```json\n{"summary": "Adds items.", "findings": [{"line": 4, "quote": "x"}]}\n```\n'
           'Fixed:\n```python\nprint(1)\n```')
    data, fixed = parse_review(raw)
    assert data["summary"] == "Adds items." and fixed == "print(1)"
    data, fixed = parse_review('{"summary": "bare json"}')
    assert data["summary"] == "bare json" and fixed == ""
    assert parse_review("not json at all") == ({}, "")
    lines = PY.splitlines()
    assert locate("def add(item, bucket=[]):", 4, lines) == (4, "verified")
    assert locate("  4| def add(item, bucket=[]):", 4, lines) == (4, "verified")
    assert locate("if x is \"yes\":", 3, lines) == (11, "moved")
    assert locate("return magic()", 5, lines) == (None, "not-found")
    assert locate("", 5, lines) == (5, "line-only")
    assert locate("except:\n        pass", 15, lines) == (15, "verified")
    assert locate("15|     except:\n16|         pass", 2, lines) == (15, "moved")
    assert locate("except:\n    return 1", 15, lines) == (None, "not-found")
    assert locate("", 99, lines) == (None, "not-found")


def test_clean_merge_and_headline():
    lines = PY.splitlines()
    kept, dropped = clean_findings([
        {"line": 4, "quote": "bucket=[]", "severity": "bug", "title": "Shared default list", "why": "w", "fix": "f"},
        {"line": 2, "quote": 'if x is "yes":', "severity": "weird", "title": "Identity check"},
        {"line": 7, "quote": "launch_missiles()", "severity": "security", "title": "Invented"},
        {"line": 1, "quote": "import os"},                       # no title -> ignored
        "garbage"], lines)
    assert [k["status"] for k in kept] == ["verified", "moved"] and kept[1]["line"] == 11 and kept[1]["severity"] == "bug"
    assert len(dropped) == 1 and dropped[0]["title"] == "Invented"
    static, _ = static_checks(PY, "python")
    merged = merge(kept, static)
    both = [f for f in merged if f["by"] == ["nemotron", "static"]]
    assert {f["line"] for f in both} == {4, 11} and all(f["doc"] for f in both)
    assert len(merged) == len(static)                       # twins merged, nothing duplicated
    order = ["bug", "security", "performance", "style"]
    keys = [(order.index(f["severity"]), f["line"]) for f in merged]
    assert keys == sorted(keys) and merged[0]["severity"] == "bug"
    assert headline(merged, None).startswith(f"{len(merged)} issues found: ")
    assert "security risk" in headline(merged, None)
    assert headline([], {"ok": True}) == "No problems found · parses cleanly"
    assert walkthrough([{"lines": "8-3", "text": "checks"}, {"lines": "50-60", "text": "x"}, {"lines": "", "text": "y"}], 17) \
        == [{"from": 3, "to": 8, "text": "checks"}]


def test_check_fix():
    static, _ = static_checks(PY, "python")
    fix = check_fix(PY, FIXED, "python", static)
    assert fix["parser"]["ok"] and fix["static_before"] == len(static) and fix["static_after"] == 0
    assert fix["added"] > 0 and fix["removed"] > 0 and not fix["partial"]
    assert any(r["type"] == "hunk" for r in fix["diff"])
    broken = check_fix(PY, "def add(:\n" + PY, "python", static)
    assert not broken["parser"]["ok"]
    assert check_fix(PY, "print(1)", "python", static)["partial"]
    assert check_fix(PY, PY + "\n", "python", static) is None


def nim(reply: str | None):
    def handler(req: httpx.Request):
        if reply is None:
            return httpx.Response(503, text="down")
        return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


REPLY = ("```json\n" + json.dumps({
    "language": "python", "summary": "Two helpers: one collects items, one checks a value.",
    "walkthrough": [{"lines": "4-6", "text": "add() appends to a list."}, {"lines": "8-17", "text": "check() validates x."}],
    "findings": [
        {"line": 4, "quote": "def add(item, bucket=[]):", "severity": "bug", "title": "Shared default list", "why": "w", "fix": "f"},
        {"line": 9, "quote": "return eval(x)", "severity": "security", "title": "eval on input", "why": "w", "fix": "f"},
        {"line": 3, "quote": "os.system(cmd)", "severity": "security", "title": "Command injection", "why": "w", "fix": "f"}]})
    + "\n```\n```python\n" + FIXED + "```\n")


def test_review_with_nim(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    engine = AnswerEngine(s, NvidiaClient(s, client=nim(REPLY)), {})
    r = asyncio.run(review(engine, PY))
    assert r["nvidia"] and r["model"] == s.code_model and r["language"] == "python"
    assert r["summary"].startswith("Two helpers") and len(r["walkthrough"]) == 2
    ev = next(f for f in r["findings"] if f["title"] == "eval on input")
    assert ev["line"] == 14 and ev["status"] == "moved" and ev["by"] == ["nemotron", "static"]
    assert r["verified"]["dropped"] == 1 and r["dropped"][0]["title"] == "Command injection"
    assert r["verified"]["confirmed"] == 2 and r["verified"]["moved"] == 1
    assert r["fix"]["parser"]["ok"] and r["fix"]["static_after"] == 0
    assert "issues found" in r["headline"]


def test_review_without_nvidia(tmp_path):
    s = make_settings(tmp_path)
    engine = AnswerEngine(s, NvidiaClient(s), {})
    r = asyncio.run(review(engine, "function f() {\n  var x = 1\n", "auto"))
    assert not r["nvidia"] and "unavailable" in r["note"] and r["language"] == "javascript"
    assert r["parser"]["ok"] is False and r["fix"] is None and r["summary"] == ""
    assert {f["rule"] for f in r["findings"]} == {"brackets", "var"}
    s2 = make_settings(tmp_path, key="nvapi-test")
    down = AnswerEngine(s2, NvidiaClient(s2, client=nim(None)), {})
    r = asyncio.run(review(down, PY))
    assert not r["nvidia"] and "did not return" in r["note"] and r["findings"]
    junk = AnswerEngine(s2, NvidiaClient(s2, client=nim("I can't help with that.")), {})
    assert not asyncio.run(review(junk, PY))["nvidia"]


def test_codecheck_api(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "codecheck" in c.get("/api/health").json()["features"]
        r = c.post("/api/codecheck", json={"code": PY})
        assert r.status_code == 200 and r.json()["language"] == "python" and r.json()["findings"]
        assert c.post("/api/codecheck", json={"code": PY, "language": "cobol"}).status_code == 400
        assert c.post("/api/codecheck", json={"code": "\n\n  \n"}).status_code == 400
        assert c.post("/api/codecheck", json={"code": "x = 1\n" * 500}).status_code == 413
        assert c.post("/api/codecheck", json={"code": ""}).status_code == 422
