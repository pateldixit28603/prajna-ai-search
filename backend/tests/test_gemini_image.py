import json

import httpx
import pytest

from app.imagegen import ImageError, ImageGenerator, gemini_body, parse_gemini
from conftest import make_settings

PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="


def test_gemini_body_and_parse():
    b = gemini_body("a cat", "landscape")
    assert b["generationConfig"]["responseModalities"] == ["IMAGE"]
    assert b["generationConfig"]["imageConfig"]["aspectRatio"] == "16:9"
    ok = {"candidates": [{"content": {"parts": [{"text": "Here"}, {"inlineData": {"mimeType": "image/png", "data": PNG}}]},
                          "finishReason": "STOP"}]}
    assert parse_gemini(ok) == (PNG, "image/png", "")
    assert parse_gemini({"promptFeedback": {"blockReason": "SAFETY"}})[2] == "SAFETY"
    assert parse_gemini({"candidates": [{"finishReason": "IMAGE_SAFETY"}]})[2] == "IMAGE_SAFETY"
    assert parse_gemini({}) == ("", "", "")


def transport(seen, gemini="ok"):
    def handler(req: httpx.Request):
        seen.append(req.url.path)
        if "generativelanguage" in req.url.host:
            assert req.headers["x-goog-api-key"] == "gem-key"
            body = json.loads(req.content)
            assert body["contents"][0]["parts"][0]["text"]
            if gemini == "quota":
                return httpx.Response(429, json={"error": {"status": "RESOURCE_EXHAUSTED"}})
            if gemini == "blocked":
                return httpx.Response(200, json={"promptFeedback": {"blockReason": "PROHIBITED_CONTENT"}})
            if "missing" in req.url.path:
                return httpx.Response(404, json={})
            return httpx.Response(200, json={"candidates": [{"content": {"parts": [
                {"inlineData": {"mimeType": "image/png", "data": PNG}}]}}]})
        return httpx.Response(200, json={"artifacts": [{"base64": PNG, "finishReason": "SUCCESS"}]})
    return httpx.MockTransport(handler)


def gen_with(tmp_path, seen, gemini="ok", nv_key="nvapi-test"):
    s = make_settings(tmp_path, key=nv_key)
    s.gemini_api_key = "gem-key"
    s.gemini_base_url = "https://generativelanguage.googleapis.com/v1beta"
    s.gemini_image_models = ["missing-model", "gemini-2.5-flash-image"]
    s.image_models = ["black-forest-labs/flux.2-klein-4b"]
    return ImageGenerator(s, client=httpx.AsyncClient(transport=transport(seen, gemini)))


@pytest.mark.asyncio
async def test_gemini_first_and_skips_missing_model(tmp_path):
    seen = []
    gen = gen_with(tmp_path, seen)
    out = await gen.generate("a poster that says PRAJNA", "portrait")
    assert out["provider"] == "gemini" and out["model"] == "google/gemini-2.5-flash-image"
    assert out["image"].startswith("data:image/png;base64,") and out["fallback_from"] is None
    assert "missing-model" in gen.dead and not any("genai" in p for p in seen)


@pytest.mark.asyncio
async def test_gemini_quota_falls_back_to_nvidia(tmp_path):
    seen = []
    out = await gen_with(tmp_path, seen, gemini="quota").generate("a robot")
    assert out["provider"] == "nvidia" and out["fallback_from"] == "gemini"
    assert out["model"] == "black-forest-labs/flux.2-klein-4b"


@pytest.mark.asyncio
async def test_gemini_safety_block_is_reported(tmp_path):
    with pytest.raises(ImageError) as e:
        await gen_with(tmp_path, [], gemini="blocked").generate("x")
    assert e.value.status == 400 and "safety" in str(e.value)


@pytest.mark.asyncio
async def test_gemini_only_key_works_and_fails_cleanly(tmp_path):
    seen = []
    gen = gen_with(tmp_path, seen, nv_key="")
    assert gen.enabled
    assert (await gen.generate("x"))["provider"] == "gemini"
    gen = gen_with(tmp_path, [], gemini="quota", nv_key="")
    with pytest.raises(ImageError) as e:
        await gen.generate("x")
    assert e.value.status == 502 and "429" in str(e.value)
