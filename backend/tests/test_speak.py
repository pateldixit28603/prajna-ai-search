import asyncio

from fastapi.testclient import TestClient

from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.speak import clean_spoken, extractive, spoken
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings

ANSWER = """## Nvidia
Nvidia was founded in **1993** [1][2]. It makes GPUs, see [the site](https://nvidia.com) [3].

- CUDA came in 2006 [2]
| a | b |
|---|---|

```python
print("hi")
```
Its CEO is `Jensen Huang`."""


def test_clean_spoken_strips_everything_unspeakable():
    t = clean_spoken(ANSWER)
    assert "[" not in t and "**" not in t and "print" not in t and "|" not in t and "http" not in t and "#" not in t
    assert "Nvidia was founded in 1993." in t and "see the site." in t and "CUDA came in 2006" in t
    assert clean_spoken('Answer: "Hello there."') == "Hello there."


def test_extractive_limits_words():
    long = "One two three four five six. " * 30
    out = extractive(long, max_words=20)
    assert len(out.split()) <= 20 and out.endswith(".")
    assert extractive(ANSWER).startswith("Nvidia. Nvidia was founded in 1993.")


def test_spoken_with_nim(online_nv):
    s, nv = online_nv
    out = asyncio.run(spoken(AnswerEngine(s, nv, {}), ANSWER, "en"))
    assert out == {"text": "Nvidia was founded in 1993, by Jensen Huang and two others.", "mode": "nvidia",
                   "model": s.llm_fast_model}


def test_spoken_without_nvidia(tmp_path):
    s = make_settings(tmp_path)
    eng = AnswerEngine(s, NvidiaClient(s), {})
    out = asyncio.run(spoken(eng, "Paris is the capital of France [1]. It is on the Seine [2].", "en"))
    assert out["mode"] == "extractive" and out["text"] == "Paris is the capital of France. It is on the Seine."
    assert asyncio.run(spoken(eng, "  ", "en"))["mode"] == "empty"


def test_speak_api_caches(tmp_path, online_nv):
    s, nv = online_nv
    s.data_dir = tmp_path
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "voice" in c.get("/api/health").json()["features"]
        c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"})
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/speak", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["mode"] == "nvidia" and j["text"].startswith("Nvidia was founded") and not j["cached"] and j["lang"] == "en"
        assert c.post("/api/speak", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/speak", json={"turn_id": turn_id, "thread_id": "x"}).status_code == 404
