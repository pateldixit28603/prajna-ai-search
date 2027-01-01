import json
import re
import sys
from pathlib import Path

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.nvidia import NvidiaClient  # noqa: E402
from app.sources.base import Document  # noqa: E402


class FakeSource:
    def __init__(self, name, docs):
        self.name, self.label, self.docs = name, name, docs
        self.calls = []

    async def search(self, query, limit):
        self.calls.append(query)
        return self.docs[:limit]


class BrokenSource:
    name = label = "broken"

    async def search(self, query, limit):
        raise httpx.ConnectError("down")


DOCS = [
    Document(title="NVIDIA", url="https://en.wikipedia.org/wiki/Nvidia", source="wikipedia",
             content="Nvidia Corporation is an American technology company headquartered in Santa Clara, California. "
                     "It was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem. "
                     "Nvidia designs graphics processing units for gaming and professional markets."),
    Document(title="CUDA", url="https://en.wikipedia.org/wiki/CUDA", source="wikipedia",
             content="CUDA is a parallel computing platform and programming model created by Nvidia in 2006. "
                     "It allows software developers to use a GPU for general purpose processing."),
    Document(title="Banana", url="https://en.wikipedia.org/wiki/Banana", source="wikipedia",
             content="A banana is an elongated edible fruit produced by several kinds of large herbaceous plants."),
]


def make_settings(tmp_path, key=""):
    s = Settings()
    s.nvidia_api_key = key
    s.llm_base_url = "https://nim.test/v1"
    s.embed_base_url = "https://nim.test/v1"
    s.rerank_url = "https://nim.test/v1/ranking"
    s.data_dir = tmp_path
    s.gemini_api_key = ""
    s.image_backup = False          # tests never call the real free backup image service
    return s


def nim_transport():
    """Fake NVIDIA NIM: chat (stream + non-stream), embeddings, ranking."""
    def handler(req: httpx.Request):
        body = json.loads(req.content or b"{}")
        if req.url.path.endswith("/embeddings"):
            vecs = []
            for t in body["input"]:
                t = t.lower()
                vecs.append([t.count("nvidia") + t.count("founded"), t.count("cuda"), t.count("banana"), 0.1])
            return httpx.Response(200, json={"data": [{"index": i, "embedding": v} for i, v in enumerate(vecs)]})
        if req.url.path.endswith("/ranking"):
            ranks = [{"index": i, "logit": (5.0 if "founded" in p["text"] else -1.0 * i)}
                     for i, p in enumerate(body["passages"])]
            return httpx.Response(200, json={"rankings": sorted(ranks, key=lambda r: -r["logit"])})
        if req.url.path.endswith("/chat/completions"):
            sys_prompt = body["messages"][0]["content"]
            if body.get("stream") and "Prajna Build" in sys_prompt:
                user = body["messages"][1]["content"]
                if "CHANGE REQUEST" in user:
                    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                            '<title>Edited</title></head><body class="dark"><h1>Edited page</h1></body></html>')
                else:
                    page = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
                            '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Nvidia</title>'
                            '<style>body{margin:0}</style></head><body><header><h1>Nvidia</h1></header><main>'
                            '<p>Founded in 1993 <sup><a href="#src-1">[1]</a></sup> <sup><a href="#src-9">[9]</a></sup></p>'
                            '<img src="x.png"><label for="q">Search</label><input id="q"><input name="nolabel">'
                            '</main><section id="sources"><ol><li id="src-1"><a href="https://en.wikipedia.org/wiki/Nvidia">Nvidia</a></li></ol></section>'
                            '<script>document.title += "!"</script></body></html>')
                    if "CUTOFF" in user:
                        page = page[:page.index("<script>") + 20]
                parts = ["Here you go:\n```html\n"] + [page[i:i + 80] for i in range(0, len(page), 80)] + ["\n```"]
                lines = "".join(f"data: {json.dumps({'choices': [{'delta': {'content': p}}]})}\n\n" for p in parts)
                return httpx.Response(200, text=lines + "data: [DONE]\n\n", headers={"content-type": "text/event-stream"})
            if body.get("stream"):
                parts = ["<think>hidden reasoning</think>", "Nvidia was ", "founded in 1993 ", "[1]."]
                lines = "".join(
                    f"data: {json.dumps({'choices': [{'delta': {'content': p}}]})}\n\n" for p in parts)
                return httpx.Response(200, text=lines + "data: [DONE]\n\n",
                                      headers={"content-type": "text/event-stream"})
            if "translator" in sys_prompt:
                # simulate a sloppy translation: drops [1], invents a non-existent source [9]
                src = body["messages"][1]["content"]
                out = src.replace("Nvidia was founded in 1993", "Nvidia fue fundada en 1993")
                out = out.replace("[1]", "[9]")
                return httpx.Response(200, json={"choices": [{"message": {"content": out}}]})
            if "CHECKABLE FACTUAL CLAIMS" in sys_prompt:
                user = body["messages"][1]["content"]
                rows = []
                if "1993" in user:
                    rows.append({"quote": "Nvidia was founded in  1993", "claim": "Nvidia was founded in 1993 [1]."})
                if "2001" in user:
                    rows.append({"quote": "It was founded in 2001", "claim": "Nvidia was founded in 2001."})
                rows += [{"quote": "Nvidia was founded on the Moon by robots", "claim": "Nvidia was founded on the Moon."},
                         {"quote": "Nvidia was founded in 1993", "claim": "Nvidia was founded in 1993."}, "junk", {"claim": "short"}]
                return httpx.Response(200, json={"choices": [{"message": {"content": "Claims: " + json.dumps({"claims": rows})}}]})
            if "fact-checker" in sys_prompt:
                user = body["messages"][1]["content"]
                claim = user.split("\n", 1)[0]
                rows = []
                for m in re.finditer(r"^\[(\d+)\] (.*?)(?=^\[\d+\] |\Z)", user, re.M | re.S):
                    block = m.group(2)
                    st = "neutral"
                    if "founded in 1993" in block:
                        st = "supports" if "1993" in claim else "contradicts"
                    rows.append({"n": int(m.group(1)), "stance": st, "reason": "fake reason"})
                rows.append({"n": 99, "stance": "supports", "reason": "invented passage"})
                content = json.dumps({"stances": rows, "summary": "Founding year per [1]; bogus [42]."})
                return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})
            if "side-by-side comparison" in sys_prompt:
                content = json.dumps({"rows": [
                    {"aspect": "What it is", "a": "A GPU company [1]", "b": "A computing platform [3]"},
                    {"aspect": "Founded", "a": "1993 [1][42]", "b": "Not in sources"},
                    {"aspect": "Made by", "a": "Jensen Huang and others", "b": "Nvidia [3]"},
                    {"aspect": "Empty", "a": "n/a", "b": "Not in sources"},
                    {"aspect": "what it is", "a": "duplicate [1]", "b": "dup [2]"}],
                    "summary": "Nvidia makes GPUs [1]; CUDA runs on them [3] [77]."})
                return httpx.Response(200, json={"choices": [{"message": {"content": "Here: " + content}}]})
            if "You compare CLAIMS" in sys_prompt:
                user = body["messages"][1]["content"]
                rows = []
                for m in re.finditer(r"^C(\d+): (.*)$", user, re.M):
                    c, text = int(m.group(1)), m.group(2)
                    srcs = [int(n) for n, blk in re.findall(r"^\[(\d+)\] (.*?)(?=^\[\d+\] |\Z)", user.split("SOURCES:", 1)[1], re.M | re.S)
                            if ("1993" in blk and "1993" in text) or ("2006" in blk and "2006" in text)]
                    row = {"c": c, "supports": srcs + [99], "contradicts": []}
                    if "1993" in text:
                        row["contradicts"] = [{"n": 3, "says": "Founded in 1991, says this passage."}, {"n": srcs[0] if srcs else 1, "says": "both sides"}]
                    rows.append(row)
                rows.append({"c": 42, "supports": [1]})
                return httpx.Response(200, json={"choices": [{"message": {"content": "OK " + json.dumps({"claims": rows})}}]})
            if "Classify the user's message" in sys_prompt:
                word = "CHAT" if "feeling" in body["messages"][1]["content"] else "SEARCH"
                return httpx.Response(200, json={"choices": [{"message": {"content": word}}]})
            if "the person is just\nchatting with you" in sys_prompt:
                content = '"I\'m doing great, thanks for asking! **What** can I find for you? [1]"'
                return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})
            if "talking with someone out loud" in sys_prompt:
                content = "Spoken text: Nvidia was **founded** in 1993 [1], by Jensen Huang and two others [2]."
                return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})
            if "goes out of date" in sys_prompt:
                user = body["messages"][1]["content"]
                sens = [{"s": int(n), "why": "Office holders change"} for n, t in re.findall(r"^S(\d+): (.*)$", user, re.M)
                        if "CEO" in t] + [{"s": 77, "why": "invented"}, "junk"]
                vol = "fast" if "CEO" in user.split("STATEMENTS:")[0] else "stable"
                content = json.dumps({"volatility": vol, "why": "Leadership can change", "sensitive": sens})
                return httpx.Response(200, json={"choices": [{"message": {"content": "Sure. " + content}}]})
            if "COMPLETE, honest answer" in sys_prompt:
                content = json.dumps({"aspects": ["When was Nvidia founded?", "Who founded Nvidia?",
                                                  "What are the main criticisms of Nvidia?"]})
                return httpx.Response(200, json={"choices": [{"message": {"content": "Aspects: " + content}}]})
            if "chronological timeline" in sys_prompt:
                content = json.dumps({"events": [
                    {"date": "2006", "title": "CUDA released", "detail": "Nvidia creates CUDA [2].", "cites": [2]},
                    {"date": "April 5, 1993", "title": "Nvidia founded", "detail": "By Jensen Huang and others.", "cites": [1, 42]},
                    {"date": "1999", "title": "GeForce 256 launched", "detail": "Claimed first GPU.", "cites": [1]},
                    {"date": "2010", "title": "Something uncited", "detail": "No source.", "cites": []},
                    {"date": "sometime", "title": "Bad date", "cites": [1]},
                    {"date": "1993-04-05", "title": "Nvidia founded!", "cites": [1]}],
                    "summary": "From a 1993 start [1] to CUDA [2] [88]."})
                return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})
            content = ('{"queries": ["nvidia founding year"]}' if "search queries" in sys_prompt
                       else '{"questions": ["Who founded Nvidia?", "What is CUDA?", "Nvidia GPUs?"]}')
            return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})
        return httpx.Response(404)
    return httpx.MockTransport(handler)


@pytest.fixture
def docs():
    return DOCS


@pytest.fixture
def offline_nv(tmp_path):
    s = make_settings(tmp_path)
    return s, NvidiaClient(s)


@pytest.fixture
def online_nv(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    return s, NvidiaClient(s, client=httpx.AsyncClient(transport=nim_transport()))


@pytest.fixture(autouse=True)
def _fresh_rate_limits():
    """Each test starts with empty rate-limit windows (the API limiters are module-level and shared)."""
    from app import main
    from app.ratelimit import RateLimiter
    for v in vars(main).values():
        if isinstance(v, RateLimiter):
            v.hits.clear()
    yield
