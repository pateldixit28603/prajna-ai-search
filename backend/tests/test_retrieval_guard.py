"""NVIDIA Embed 1B / Rerank 8B that are DEGRADED or hanging no longer make every answer wait."""
import asyncio
import time

import httpx
import pytest

from app.nvidia import ModelUnavailable, NvidiaClient, NvidiaError
from app.pipeline import AnswerEngine as Engine, retrieval_reason
from conftest import DOCS, make_settings

DEGRADED = ('{"status":400,"title":"Bad Request","detail":"Function id \'9bca3841\': '
            'DEGRADED function cannot be invoked"}')


def client(tmp_path, embed="ok", rerank="ok", calls=None, **cfg):
    """embed / rerank: 'ok' | 'degraded' | 'hang' | 'bad' (a plain 400 about the request)."""
    s = make_settings(tmp_path, key="nvapi-test")
    s.embed_timeout, s.rerank_timeout = 0.05, 0.05
    for k, v in cfg.items():
        setattr(s, k, v)
    calls = calls if calls is not None else []

    async def handler(req: httpx.Request):
        kind = "embed" if req.url.path.endswith("/embeddings") else "rerank"
        calls.append(kind)
        how = embed if kind == "embed" else rerank
        if how == "hang":
            await asyncio.sleep(2)
        if how == "degraded":
            return httpx.Response(400, text=DEGRADED)
        if how == "bad":
            return httpx.Response(400, text='{"detail":"input too long"}')
        body = __import__("json").loads(req.content)
        if kind == "embed":
            return httpx.Response(200, json={"data": [{"index": i, "embedding": [1.0, float(i)]}
                                                      for i, _ in enumerate(body["input"])]})
        return httpx.Response(200, json={"rankings": [{"index": i, "logit": -float(i)}
                                                      for i, _ in enumerate(body["passages"])]})

    return NvidiaClient(s, httpx.AsyncClient(transport=httpx.MockTransport(handler))), calls


def test_degraded_reranker_is_skipped_without_calling_nvidia_again(tmp_path):
    nv, calls = client(tmp_path, rerank="degraded")
    with pytest.raises(ModelUnavailable) as e1:
        asyncio.run(nv.rerank("q", ["a", "b"]))
    assert "Rerank 8B is unavailable at NVIDIA right now" in str(e1.value) and "{" not in str(e1.value)
    with pytest.raises(ModelUnavailable):
        asyncio.run(nv.rerank("q", ["a", "b"]))
    assert calls == ["rerank"]                    # the second call never reached NVIDIA
    down = nv.status()["down"]
    assert down[nv.s.rerank_model]["reason"] == "unavailable"
    assert down[nv.s.rerank_model]["retry_in_s"] > 500
    # embeddings are not affected
    assert len(asyncio.run(nv.embed(["x"], input_type="query"))) == 1


def test_hanging_embedder_times_out_fast_and_is_skipped_after_two_strikes(tmp_path):
    nv, calls = client(tmp_path, embed="hang")
    t0 = time.perf_counter()
    for _ in range(2):
        with pytest.raises(NvidiaError, match="did not answer"):
            asyncio.run(nv.embed(["x"]))
    assert time.perf_counter() - t0 < 1.0         # 2 x 0.05 s, not 2 x 60 s
    assert nv.retrieval_down("embed") == "slow"
    with pytest.raises(NvidiaError, match="too slow at NVIDIA"):
        asyncio.run(nv.embed(["x"]))
    assert calls == ["embed", "embed"]
    assert nv.status()["down"][nv.s.embed_model]["reason"] == "slow"


def test_a_plain_bad_request_is_not_treated_as_down_and_success_clears_strikes(tmp_path):
    nv, calls = client(tmp_path, rerank="bad")
    with pytest.raises(NvidiaError, match="Rerank HTTP 400"):
        asyncio.run(nv.rerank("q", ["a"]))
    assert nv.retrieval_down("rerank") is None
    nv.ret_strikes["embed"] = [time.monotonic()]
    asyncio.run(nv.embed(["x"]))
    assert "embed" not in nv.ret_strikes


def test_cool_down_ends_and_the_model_is_tried_again(tmp_path):
    nv, calls = client(tmp_path, rerank="degraded")
    with pytest.raises(ModelUnavailable):
        asyncio.run(nv.rerank("q", ["a"]))
    nv.ret_down["rerank"] = (time.monotonic() - 1, "unavailable")
    with pytest.raises(ModelUnavailable):
        asyncio.run(nv.rerank("q", ["a"]))
    assert calls == ["rerank", "rerank"]


def test_answers_fall_back_to_keywords_quickly_with_a_readable_glassbox_note(tmp_path):
    nv, calls = client(tmp_path, embed="hang", rerank="degraded")
    eng = Engine(nv.s, nv, {})

    async def go():
        t0 = time.perf_counter()
        out = [await eng.rank("When was Nvidia founded?", [], DOCS) for _ in range(3)]
        return out, time.perf_counter() - t0

    out, took = asyncio.run(go())
    assert took < 1.0
    passages, info = out[-1]
    assert passages and not info["dense"] and not info["rerank"]
    trace = info["trace"]
    assert trace["dense"]["status"] == "fallback" and "too slow at NVIDIA" in trace["dense"]["note"]
    assert "Rerank 8B is unavailable at NVIDIA right now" in trace["rerank"]["note"]
    assert "{" not in trace["rerank"]["note"]
    assert calls.count("rerank") == 1             # later answers skip the DEGRADED reranker at once


def test_retrieval_reason_hides_raw_json():
    assert retrieval_reason(NvidiaError('Rerank HTTP 400: {"status":400}')) == "NvidiaError"
    assert retrieval_reason(NvidiaError("Embed 1B did not answer within 10 s")) == "Embed 1B did not answer within 10 s"
    assert retrieval_reason(asyncio.TimeoutError()) == "TimeoutError"
