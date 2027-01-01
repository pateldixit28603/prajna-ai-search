"""The free backup painter: used when NVIDIA's FLUX.2 klein blocks every picture (since 2026-12-20) or fails."""
import httpx
import pytest
from conftest import make_settings

from app.imagegen import ImageError, ImageGenerator

JPEG = b"\xff\xd8\xff\xe0" + b"x" * 5000


def transport(seen, nvidia="filtered", backup="ok", retry="44"):
    def handler(req: httpx.Request):
        seen.append(req.url.host)
        if req.url.host == "image.pollinations.ai":
            assert req.url.path.startswith("/prompt/") and req.url.params["safe"] == "true"
            assert req.url.params["nologo"] == "true" and req.url.params["width"] == "1344"
            if backup == "limit":
                return httpx.Response(402, headers={"retry-after": retry}, json={"error": "rate limit"})
            if backup == "down":
                return httpx.Response(500, text="oops")
            return httpx.Response(200, headers={"content-type": "image/jpeg"}, content=JPEG)
        if nvidia == "filtered":
            return httpx.Response(200, json={"artifacts": [{"base64": "AAAA", "finishReason": "CONTENT_FILTERED"}]})
        if nvidia == "busy":
            return httpx.Response(429, json={"detail": "rate"})
        return httpx.Response(200, json={"artifacts": [{"base64": "iVBOR" + "A" * 3000, "finishReason": "SUCCESS"}]})
    return httpx.MockTransport(handler)


def gen(tmp_path, seen, **kw):
    s = make_settings(tmp_path, key="nvapi-test")
    s.image_models = ["black-forest-labs/flux.2-klein-4b"]
    s.image_backup = True
    return ImageGenerator(s, client=httpx.AsyncClient(transport=transport(seen, **kw)))


@pytest.mark.asyncio
async def test_nvidia_filter_blocks_everything_backup_paints(tmp_path):
    seen = []
    g = gen(tmp_path, seen)
    out = await g.generate("a red apple on a wooden table", "landscape", seed=7)
    assert out["provider"] == "backup" and out["model"] == "pollinations/pollinations"
    assert out["image"].startswith("data:image/jpeg;base64,") and out["fallback_from"] == "nvidia"
    assert out["backup_reason"] == "filter" and seen == ["ai.api.nvidia.com", "image.pollinations.ai"]
    assert g.nvidia_blocking() and g.status()["backup_in_use"] is True


@pytest.mark.asyncio
async def test_while_nvidia_blocks_only_one_take_is_painted(tmp_path):
    seen = []
    g = gen(tmp_path, seen)
    g.nv_filtering = __import__("time").monotonic()
    out = await g.best_of(["take one", "take two", "take three"], "landscape", "an apple")
    assert out["prompt"] == "take one" and out["takes"] == [] and seen.count("image.pollinations.ai") == 1


@pytest.mark.asyncio
async def test_backup_rate_limit_is_explained(tmp_path):
    seen = []
    g = gen(tmp_path, seen, backup="limit", retry="30")
    with pytest.raises(ImageError) as e:
        await g.generate("x", "landscape")
    assert e.value.status == 429 and "30 seconds" in str(e.value) and "blocking every picture" in str(e.value)
    seen.clear()
    with pytest.raises(ImageError) as e:               # waits without calling the backup again
        await g.generate("y", "landscape")
    assert e.value.status == 429 and seen == ["ai.api.nvidia.com"]


@pytest.mark.asyncio
async def test_backup_down_keeps_the_nvidia_error(tmp_path):
    g = gen(tmp_path, [], backup="down")
    with pytest.raises(ImageError) as e:
        await g.generate("x", "landscape")
    assert e.value.status == 400 and "safety filter" in str(e.value)


@pytest.mark.asyncio
async def test_nvidia_busy_uses_backup_and_nvidia_image_clears_the_flag(tmp_path):
    out = await gen(tmp_path, [], nvidia="busy").generate("x", "landscape")
    assert out["provider"] == "backup" and out["backup_reason"] == "down"
    g = gen(tmp_path, [], nvidia="ok")
    g.nv_filtering = __import__("time").monotonic()
    out = await g.generate("x", "landscape")
    assert out["provider"] == "nvidia" and not g.nvidia_blocking()


@pytest.mark.asyncio
async def test_backup_can_be_turned_off(tmp_path):
    seen = []
    g = gen(tmp_path, seen)
    g.s.image_backup = False
    with pytest.raises(ImageError) as e:
        await g.generate("x", "landscape")
    assert e.value.status == 400 and "image.pollinations.ai" not in seen
