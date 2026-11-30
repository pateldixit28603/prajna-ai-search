import asyncio

from fastapi.testclient import TestClient

from app.compare import cell, compare, coverage, parse_table, split_pair
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, make_settings

NVIDIA, CUDA, BANANA = DOCS


class SideSource:
    """Returns the CUDA article for CUDA queries, the Nvidia article otherwise (plus a shared off-topic doc)."""
    name = label = "wikipedia"

    async def search(self, query, limit):
        return ([CUDA, BANANA] if "cuda" in query.lower() else [NVIDIA, BANANA])[:limit]


def test_split_pair():
    assert split_pair("Rust vs Go") == ("Rust", "Go")
    assert split_pair("CUDA vs. OpenCL?") == ("CUDA", "OpenCL")
    assert split_pair("nuclear power versus solar power") == ("nuclear power", "solar power")
    assert split_pair("Compare Python and JavaScript") == ("Python", "JavaScript")
    assert split_pair("What is the difference between TCP and UDP?") == ("TCP", "UDP")
    assert split_pair("iPhone compared to the Pixel") == ("iPhone", "Pixel")
    assert split_pair("Tom and Jerry") is None            # no compare cue: not a comparison
    assert split_pair("What is CUDA?") is None
    assert split_pair("Go vs go") is None


def test_cell_and_parse_table_are_defensive():
    assert cell("Founded 1993 [1] [9]", 3) == {"text": "Founded 1993 [1]", "cites": [1], "status": "cited"}
    assert cell("Not in sources.", 3)["status"] == "missing"
    assert cell("", 3)["status"] == "missing"
    assert cell("A claim with no citation", 3)["status"] == "uncited"
    raw = ('ok {"rows": [{"aspect": "Speed", "a": "fast [1]", "b": "slow [2]"}, {"aspect": "speed", "a": "dup", "b": "x"},'
           ' {"aspect": "Empty", "a": "N/A", "b": "Not in sources"}, "junk", {"aspect": "", "a": "x"}], "summary": "See [1] [9]."}')
    rows, summary = parse_table(raw, 2)
    assert [r["aspect"] for r in rows] == ["Speed"] and summary == "See [1]."
    assert coverage(rows) == {"cited": 2, "uncited": 0, "missing": 0, "total": 2}
    assert parse_table("no json", 3) is None and parse_table('{"rows": []}', 3) is None


def test_compare_with_nim(online_nv):
    s, nv = online_nv
    s.use_query_rewrite = False
    engine = AnswerEngine(s, nv, {"wikipedia": SideSource()})
    out = asyncio.run(compare(engine, "Nvidia", "CUDA", "wiki"))
    assert out["nvidia"] and out["models"]["write"] == s.llm_model
    sides = [e["side"] for e in out["evidence"]]
    assert sides == sorted(sides) and "a" in sides and "b" in sides        # A's passages first, then B's
    assert [e["n"] for e in out["evidence"]] == list(range(1, len(sides) + 1))
    assert len({(e["url"], e["passage"]) for e in out["evidence"]}) == len(sides)   # shared doc not repeated
    b_cuda = next(e["n"] for e in out["evidence"] if e["title"] == "CUDA")
    assert b_cuda == 3
    aspects = [r["aspect"] for r in out["rows"]]
    assert aspects == ["What it is", "Founded", "Made by"]                  # empty + duplicate rows dropped
    founded = out["rows"][1]
    assert founded["a"]["text"] == "1993 [1]" and founded["b"]["status"] == "missing"
    assert out["rows"][2]["a"]["status"] == "uncited"
    assert out["coverage"] == {"cited": 4, "uncited": 1, "missing": 1, "total": 6}
    assert "[77]" not in out["summary"] and "[3]" in out["summary"]


def test_compare_without_nvidia_quotes_passages(offline_nv):
    s, nv = offline_nv
    engine = AnswerEngine(s, nv, {"wikipedia": SideSource()})
    out = asyncio.run(compare(engine, "Nvidia", "CUDA", "wiki"))
    assert not out["nvidia"] and out["models"]["write"] is None
    assert out["rows"] and out["rows"][0]["aspect"] == "Overview"
    assert all(c["status"] in ("cited", "missing") for r in out["rows"] for c in (r["a"], r["b"]))
    assert "CUDA" in out["rows"][0]["b"]["text"] and "unavailable" in out["summary"]


def test_compare_api(tmp_path):
    s = make_settings(tmp_path)
    app.state.engine = AnswerEngine(s, NvidiaClient(s), {"wikipedia": SideSource()})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "compare" in c.get("/api/health").json()["features"]
        r = c.post("/api/compare", json={"query": "Nvidia vs CUDA", "focus": "wiki"})
        assert r.status_code == 200
        j = r.json()
        assert (j["a"], j["b"]) == ("Nvidia", "CUDA") and j["rows"] and j["evidence"][0]["url"].startswith("https://")
        assert c.post("/api/compare", json={"a": "Nvidia", "b": "CUDA"}).status_code == 200
        assert c.post("/api/compare", json={"query": "just one thing"}).status_code == 400
        assert c.post("/api/compare", json={"a": "Go", "b": "go"}).status_code == 400
        assert c.post("/api/compare", json={"a": "x", "b": "y", "focus": "nope"}).status_code == 400
