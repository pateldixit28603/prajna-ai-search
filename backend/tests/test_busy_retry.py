"""A busy NVIDIA endpoint (429/502-504, dropped connection) gets one more try; sources with no hit retry shorter."""
import asyncio
import json

import httpx

from app.nvidia import NvidiaClient, NvidiaError, retry_after
from app.sources.arxiv import ArxivSource
from app.sources.hackernews import HackerNewsSource, optional_words
from conftest import make_settings

MAIN = "nvidia/nemotron-3.5-lightning-30b-a3b"


def client(tmp_path, codes: list, calls: list):
    s = make_settings(tmp_path, key="nvapi-test")
    s.llm_retry_delay = 0.01

    def handler(req: httpx.Request):
        body = json.loads(req.content)
        calls.append(body["model"])
        code = codes.pop(0) if codes else 200
        if code == "drop":
            raise httpx.ConnectError("reset")
        if code != 200:
            return httpx.Response(code, text='{"status":%d,"title":"Too Many Requests"}' % code,
                                  headers={"retry-after": "0"})
        if body.get("stream"):
            sse = f'data: {json.dumps({"choices": [{"delta": {"content": "ok"}}]})}\n\ndata: [DONE]\n\n'
            return httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})
        return httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]})

    return NvidiaClient(s, httpx.AsyncClient(transport=httpx.MockTransport(handler)))


async def collect(nv):
    return "".join([t async for t in nv.chat_stream([{"role": "user", "content": "q"}], model=MAIN)])


def test_stream_retries_once_on_429_and_502(tmp_path):
    for first in (429, 502, "drop"):
        calls = []
        nv = client(tmp_path, [first], calls)
        assert asyncio.run(collect(nv)) == "ok"
        assert calls == [MAIN, MAIN]


def test_stream_gives_up_after_second_busy_reply(tmp_path):
    calls = []
    nv = client(tmp_path, [429, 429], calls)
    try:
        asyncio.run(collect(nv))
        raise AssertionError("expected NvidiaError")
    except NvidiaError as e:
        assert "429" in str(e)
    assert calls == [MAIN, MAIN] and not nv.is_down(MAIN)     # busy is not "down"


def test_chat_retries_once_and_not_on_bad_request(tmp_path):
    calls = []
    nv = client(tmp_path, [503], calls)
    assert asyncio.run(nv.chat([{"role": "user", "content": "q"}], model=MAIN, fallback=False)) == "ok"
    assert calls == [MAIN, MAIN]
    calls = []
    nv = client(tmp_path, [400], calls)
    try:
        asyncio.run(nv.chat([{"role": "user", "content": "q"}], model=MAIN, fallback=False))
    except NvidiaError:
        pass
    assert calls == [MAIN]


def test_retry_after_is_capped():
    assert retry_after(httpx.Response(429, headers={"retry-after": "30"}), 1.0) == 4.0
    assert retry_after(httpx.Response(429, headers={"retry-after": "2"}), 1.0) == 2.0
    assert retry_after(httpx.Response(502), 1.2) == 1.2


def test_hn_retries_with_optional_words():
    seen = []

    def handler(req: httpx.Request):
        seen.append(dict(req.url.params))
        hits = [{"objectID": "1", "title": "Rust in the Linux kernel", "author": "a", "points": 5}] \
            if "optionalWords" in req.url.params else []
        return httpx.Response(200, json={"hits": hits})

    src = HackerNewsSource(httpx.AsyncClient(transport=httpx.MockTransport(handler)), "test")
    docs = asyncio.run(src.search("Rust Linux kernel developer opinions", 6))
    assert docs and docs[0].title.startswith("Rust")
    assert seen[1]["optionalWords"] == "developer opinions"
    assert optional_words("Rust kernel") == ""


def test_arxiv_retries_with_first_three_terms():
    seen = []
    empty = '<feed xmlns="http://www.w3.org/2005/Atom"></feed>'
    one = ('<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/1</id>'
           '<title>Rust for Linux</title><summary>Kernel drivers in Rust.</summary></entry></feed>')

    def handler(req: httpx.Request):
        q = req.url.params["search_query"]
        seen.append(q)
        return httpx.Response(200, text=one if q.count("AND") == 2 else empty)

    src = ArxivSource(httpx.AsyncClient(transport=httpx.MockTransport(handler)), "test")
    docs = asyncio.run(src.search("Rust Linux kernel developer opinions", 6))
    assert docs and seen[-1] == "all:Rust AND all:Linux AND all:kernel"
