from fastapi.testclient import TestClient

from app import share as S
from app.main import app
from app.store import ThreadStore

ANSWER = ("Nvidia is an American technology company founded in 1993 by Jensen Huang [1]. "
          "CUDA is a parallel computing platform created by Nvidia in 2006 [2].\n\n"
          "```python\nprint(nums[1])\n```\n"
          "Bananas are elongated edible fruits grown in many countries. Bad citation here goes nowhere at all [9].")
SOURCES = [
    {"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org",
     "source": "wikipedia", "snippet": "Nvidia Corporation is an American technology company. " * 10, "published": "2024-05-01T00:00:00Z"},
    {"n": 2, "title": "CUDA [toolkit]", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org",
     "source": "wikipedia", "snippet": "CUDA is a parallel computing platform.", "published": None},
    {"n": 3, "title": "Evil", "url": "javascript:alert(1)", "domain": "", "source": "x", "snippet": ""},
]
TRACE = {"stages": [
    {"id": "plan", "title": "Plan searches", "kind": "nvidia", "model": "Nemotron 3.5 Bolt", "status": "ok"},
    {"id": "search", "title": "Search open data", "kind": "local", "model": None, "status": "ok"},
    {"id": "rerank", "title": "Rerank", "kind": "nvidia", "model": "Nemotron 3.5 Rerank 8B", "status": "ok"},
    {"id": "embed", "title": "Meaning match", "kind": "nvidia", "model": "Nemotron 3.5 Embed 1B", "status": "skipped"},
    {"id": "answer", "title": "Write answer", "kind": "nvidia", "model": "Nemotron 3.5 Bolt", "status": "backup"},
]}
TURN = {"id": 7, "thread_id": "t1", "question": "When was Nvidia founded?", "answer": ANSWER, "sources": SOURCES,
        "created_at": 1764806400.0,
        "meta": {"lang": "en", "focus": "all", "nvidia": True, "total": 4.26, "evidence": [{}, {}], "trace": TRACE,
                 "translations": {"hi": "एनवीडिया की स्थापना 1993 में हुई [1]।"},
                 "agreement": {"counts": {"consensus": 2, "single": 1, "disputed": 1, "contradicted": 0, "unsupported": 1},
                               "agreement": 0.75},
                 "facts": {"entity": {"label": "Nvidia"}, "check": {"match": 1, "differs": 0}}}}
KEY = S.signing_key("test-secret")


def test_citation_stats_skip_code_and_count_invalid():
    st = S.citation_stats(ANSWER, 3)
    assert st == {"sentences": 4, "cited": 2, "sources_used": 2, "invalid": 1}


def test_snapshot_shape_models_and_checks():
    snap = S.build_snapshot(TURN)
    assert snap["v"] == 1 and snap["q"] == "When was Nvidia founded?" and snap["lang"] == "en"
    assert snap["at"] == "2025-12-04T00:00Z" and snap["secs"] == 4.3 and "orig" not in snap
    assert snap["src"][0]["d"] == "2024-05-01" and "d" not in snap["src"][1]
    assert len(snap["src"][0]["x"]) == S.SNIPPET_CHARS + 1 and snap["src"][0]["x"].endswith("…")
    assert "x" not in snap["src"][2]
    # skipped stages and local stages are left out; the backup model is flagged
    assert snap["models"] == [{"step": "Plan searches", "model": "Nemotron 3.5 Bolt"},
                              {"step": "Rerank", "model": "Nemotron 3.5 Rerank 8B"},
                              {"step": "Write answer", "model": "Nemotron 3.5 Bolt", "backup": True}]
    ch = snap["checks"]
    assert ch["cited"] == 2 and ch["evidence"] == 2
    assert ch["agreement"] == {"claims": 5, "disputed": 1, "score": 0.75}
    assert ch["facts"] == {"entity": "Nvidia", "match": 1, "differs": 0}


def test_snapshot_uses_cached_translation_only():
    hi = S.build_snapshot(TURN, "hi")
    assert hi["lang"] == "hi" and hi["orig"] == "en" and hi["a"].startswith("एनवीडिया")
    es = S.build_snapshot(TURN, "es")          # not translated yet -> original
    assert es["lang"] == "en" and es["a"] == ANSWER


def test_sign_and_verify_detects_any_edit():
    snap = S.sign(S.build_snapshot(TURN), KEY)
    assert snap["sig"] and S.verify(snap, KEY) == "verified"
    assert S.verify(snap | {"a": snap["a"].replace("1993", "1991")}, KEY) == "modified"
    src = [dict(s) for s in snap["src"]]
    src[0]["u"] = "https://evil.example"
    assert S.verify(snap | {"src": src}, KEY) == "modified"
    assert S.verify(snap, S.signing_key("other")) == "modified"
    assert S.verify(snap, None) == "unknown"
    assert S.verify({k: v for k, v in snap.items() if k != "sig"}, KEY) == "unsigned"
    assert "sig" not in S.sign(snap, None)


def test_signing_key_never_is_the_api_key():
    assert S.signing_key() is None
    k = S.signing_key("", "nvapi-secret")
    assert k and b"nvapi" not in k and k != S.signing_key("nvapi-secret")


def test_markdown_links_citations_but_not_code_or_bad_urls():
    md = S.to_markdown(S.build_snapshot(TURN), "https://prajna.example/")
    assert md.startswith("# When was Nvidia founded?\n")
    assert "written by NVIDIA Nemotron 3.5 Bolt" in md and "from 3 open sources" in md
    assert "[[1]](https://en.wikipedia.org/wiki/Nvidia)" in md
    assert "print(nums[1])" in md          # code untouched
    assert "[9]" in md and "[[9]]" not in md
    assert "1. [Nvidia](https://en.wikipedia.org/wiki/Nvidia) — en.wikipedia.org · 2024-05-01" in md
    assert "2. [CUDA (toolkit)](https://en.wikipedia.org/wiki/CUDA)" in md
    assert "javascript:" not in md and "3. Evil" in md
    assert "Source agreement: 5 claims checked, 1 disputed" in md
    assert "Wikidata fact card (Nvidia): 1 match, 0 differ" in md
    assert "Write answer: NVIDIA Nemotron 3.5 Bolt (backup model)" in md
    assert md.rstrip().endswith("Shared from [Prajna](https://prajna.example/)")


def test_share_api_roundtrip(tmp_path, monkeypatch):
    from app import main as M
    monkeypatch.setattr(M.settings, "share_secret", "api-secret")
    with TestClient(app) as c:
        app.state.store = store = ThreadStore(tmp_path / "s.db")
        tid = store.create_thread("q", "all", "en")
        turn_id = store.add_turn(tid, TURN["question"], ANSWER, SOURCES, [], TURN["meta"])
        img_id = store.add_turn(tid, "cat", "", [], [], {"kind": "image"})
        assert c.post("/api/share", json={"turn_id": turn_id, "thread_id": "wrong"}).status_code == 404
        assert c.post("/api/share", json={"turn_id": img_id, "thread_id": tid}).status_code == 404
        r = c.post("/api/share", json={"turn_id": turn_id, "thread_id": tid, "lang": "hi"}).json()
        assert r["signed"] and r["snapshot"]["lang"] == "hi" and r["markdown"].startswith("# When was")
        snap = r["snapshot"]
        assert c.post("/api/share/verify", json={"snapshot": snap}).json()["status"] == "verified"
        bad = c.post("/api/share/verify", json={"snapshot": snap | {"q": "Edited?"}}).json()
        assert bad["status"] == "modified" and bad["markdown"].startswith("# Edited?")
        assert c.post("/api/share/verify", json={"snapshot": {"v": 9}}).status_code == 400
        assert "share" in c.get("/api/health").json()["features"]
