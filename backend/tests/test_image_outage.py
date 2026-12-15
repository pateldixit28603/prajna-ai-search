"""Create image when NVIDIA's image service stops answering: fail fast with a clear message, recover by itself."""
import base64
import time

import httpx
import pytest

from app.imagegen import ImageError, ImageGenerator, TimedSet, short_name
from conftest import make_settings

FLUX = "black-forest-labs/flux.2-klein-4b"
PNG = base64.b64encode(b"\x89PNG\r\n\x1a\nok").decode()


def gen_with(handler, tmp_path, **kw):
    s = make_settings(tmp_path, key="nvapi-test")
    s.image_models = [FLUX]
    s.image_timeout = kw.get("timeout", 0.2)
    s.image_retry_seconds = kw.get("retry", 120)
    return ImageGenerator(s, client=httpx.AsyncClient(transport=httpx.MockTransport(handler))), s


def test_timed_set_forgets():
    t = TimedSet(60)
    t.add("a")
    t.add("b", ttl=-1)
    assert "a" in t and "b" not in t and list(t) == ["a"] and 55 <= t.left("a") <= 60
    t.discard("a")
    assert "a" not in t
    assert short_name(FLUX) == "FLUX.2 klein"


@pytest.mark.asyncio
async def test_timeouts_mark_flux_not_answering_and_later_requests_fail_fast(tmp_path):
    calls = []

    def timeout(req):
        calls.append(req.url.path)
        raise httpx.ReadTimeout("no answer", request=req)
    gen, _ = gen_with(timeout, tmp_path)
    with pytest.raises(ImageError) as e:
        await gen.best_of(["a fox", "a fox, low angle", "a fox at dawn"], "square", "a fox")
    assert e.value.status == 503 and "FLUX.2 klein" in str(e.value) and "NVIDIA's side" in str(e.value)
    assert 1 <= len(calls) <= 3 and FLUX in gen.slow and FLUX in gen.status()["not_answering"]
    n = len(calls)
    t0 = time.perf_counter()
    with pytest.raises(ImageError) as e:
        await gen.generate("a fox")
    assert e.value.status == 503 and len(calls) == n and time.perf_counter() - t0 < 0.1   # no new call, no wait


@pytest.mark.asyncio
async def test_flux_is_tried_again_after_the_wait_and_a_success_clears_it(tmp_path):
    ok = {"on": False}

    def handler(req):
        if not ok["on"]:
            raise httpx.ReadTimeout("no answer", request=req)
        return httpx.Response(200, json={"artifacts": [{"base64": PNG, "finishReason": "SUCCESS"}]})
    gen, _ = gen_with(handler, tmp_path, retry=0.05)
    with pytest.raises(ImageError):
        await gen.generate("a fox")
    assert FLUX in gen.slow
    ok["on"] = True
    time.sleep(0.06)
    out = await gen.generate("a fox")
    assert out["image"].startswith("data:image/png") and FLUX not in gen.slow


@pytest.mark.asyncio
async def test_one_filtered_take_does_not_hide_an_outage(tmp_path):
    n = {"i": 0}

    def handler(req):
        n["i"] += 1
        if n["i"] == 1:
            return httpx.Response(200, json={"artifacts": [{"base64": "", "finishReason": "CONTENT_FILTERED"}]})
        raise httpx.ReadTimeout("no answer", request=req)
    gen, _ = gen_with(handler, tmp_path)
    with pytest.raises(ImageError) as e:
        await gen.best_of(["a", "b", "c"], "square", "x")
    assert e.value.status == 503 and "safety" not in str(e.value)

    def filtered(req):
        return httpx.Response(200, json={"artifacts": [{"base64": "", "finishReason": "CONTENT_FILTERED"}]})
    gen, _ = gen_with(filtered, tmp_path)
    with pytest.raises(ImageError) as e:
        await gen.best_of(["a", "b", "c"], "square", "x")
    assert e.value.status == 400 and "safety filter" in str(e.value)


@pytest.mark.asyncio
async def test_retired_model_is_retried_after_half_an_hour(tmp_path):
    gen, _ = gen_with(lambda r: httpx.Response(404, text="gone"), tmp_path)
    with pytest.raises(ImageError):
        await gen.generate("a fox")
    assert FLUX in gen.dead and 1790 <= gen.dead.left(FLUX) <= 1800
    gen.dead.add(FLUX, ttl=-1)
    assert FLUX in gen.models()


@pytest.mark.asyncio
async def test_filter_blocking_every_idea_is_reported_as_nvidia_problem(tmp_path):
    state = {"ok": False}

    def handler(req):
        if state["ok"]:
            return httpx.Response(200, json={"artifacts": [{"base64": PNG, "finishReason": "SUCCESS"}]})
        return httpx.Response(200, json={"artifacts": [{"base64": "", "finishReason": "CONTENT_FILTERED"}]})
    gen, _ = gen_with(handler, tmp_path)
    with pytest.raises(ImageError) as e:                       # one idea blocked: ask for another wording
        await gen.best_of(["a cup of masala chai"] * 3, "square", "a cup of masala chai")
    assert e.value.status == 400 and "Try a different prompt" in str(e.value) and not gen.blocking_all()
    with pytest.raises(ImageError) as e:                       # the same idea again doesn't change that
        await gen.best_of(["a cup of masala chai"], "square", "a cup of masala chai")
    assert e.value.status == 400
    with pytest.raises(ImageError) as e:                       # a second, different idea blocked too: NVIDIA's filter
        await gen.best_of(["a red fox in snow"] * 3, "square", "a red fox in snow")
    assert e.value.status == 503 and "blocking every picture" in str(e.value) and gen.status()["blocking_all"]
    state["ok"] = True                                         # an image that works clears it
    out = await gen.best_of(["a lighthouse"], "square", "a lighthouse")
    assert out["image"] and not gen.blocking_all()
