"""Best-of-N images: Nemotron writes different takes, FLUX paints them, NVIDIA NV-CLIP picks the best match."""
import base64
import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.imagegen import ImageError, ImageGenerator, cosine, parse_takes
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport


def png(tag: str) -> str:
    return base64.b64encode(b"\x89PNG\r\n\x1a\n" + tag.encode()).decode()


TAKES = {"subject": "A tiger in Mumbai rain at night",
         "prompts": ["Take 1: A tiger walks down a rainy Mumbai street at night, neon signs reflected in puddles.",
                     "A low-angle view of a tiger under a dripping Mumbai flyover, taxis blurred behind it.",
                     "A tiger in soft blue dawn light after the monsoon rain, Mumbai skyline in mist."]}


def studio_transport(seen: list, clip: str = "ok", fail_take: int | None = None):
    """FLUX paints a different picture per prompt; NV-CLIP likes the 'low-angle' take best."""
    def handler(req: httpx.Request):
        path = req.url.path
        body = json.loads(req.content) if req.content else {}
        seen.append(path)
        if path.endswith("/embeddings"):
            assert body["model"] == "nvidia/nvclip" and len(body["input"]) == 1     # one small request per input
            if clip == "down":
                return httpx.Response(500, json={"detail": "busy"})
            vecs = []
            for im in body["input"]:
                if not im.startswith("data:"):
                    assert im == TAKES["subject"]
                    vecs.append([1.0, 0.0])
                    continue
                raw = base64.b64decode(im.split(",", 1)[1])
                vecs.append([0.9, 0.1] if b"low-angle" in raw else [0.2, 0.8])
            return httpx.Response(200, json={"data": [{"index": i, "embedding": v} for i, v in enumerate(vecs)]})
        if path.endswith("/chat/completions"):
            if "THREE different" in body["messages"][0]["content"]:
                return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(TAKES)}}]})
            return nim_transport().handler(req)
        prompt = body["prompt"]
        idx = next((i for i, p in enumerate(TAKES["prompts"]) if prompt.startswith(p.split(": ", 1)[-1][:30])), 0)
        if fail_take is not None and idx == fail_take:
            return httpx.Response(500, text="boom")
        tag = "low-angle" if "low-angle" in prompt else prompt[:20]
        return httpx.Response(200, json={"artifacts": [{"base64": png(tag), "finishReason": "SUCCESS"}]})
    return httpx.MockTransport(handler)


def settings(tmp_path):
    s = make_settings(tmp_path, key="nvapi-test")
    s.image_models = ["black-forest-labs/flux.2-klein-4b"]
    s.gemini_api_key = ""
    return s


def test_parse_takes_and_cosine():
    subject, prompts = parse_takes("Sure!\n" + json.dumps(TAKES))
    assert subject == TAKES["subject"] and len(prompts) == 3
    assert prompts[0].startswith("A tiger walks")                  # "Take 1:" label removed
    assert parse_takes('{"prompts": ["x", "{bad}", "A fine long prompt about a cat"]}') == ("", ["A fine long prompt about a cat"])
    assert parse_takes("no json") == ("", [])
    assert parse_takes(json.dumps(TAKES), 2)[1] == prompts[:2]
    assert cosine([1, 0], [1, 0]) == 1.0 and cosine([1, 0], [0, 1]) == 0.0 and cosine([0, 0], [1, 1]) == 0.0


@pytest.mark.asyncio
async def test_takes_fall_back_to_one_prompt(tmp_path):
    s = settings(tmp_path)
    gen = ImageGenerator(s)

    class Down:
        enabled = True

        async def chat(self, *a, **k):
            raise RuntimeError("down")
    assert await gen.takes(Down(), "a cat") == ("a cat", ["a cat"], None)
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=studio_transport([])))
    subject, prompts, model = await gen.takes(nv, "tiger mumbai rain", "cinematic")
    assert subject == TAKES["subject"] and len(prompts) == 3 and model == s.llm_model


@pytest.mark.asyncio
async def test_best_of_picks_the_clip_winner_and_keeps_the_other_takes(tmp_path):
    s = settings(tmp_path)
    seen: list = []
    gen = ImageGenerator(s, client=httpx.AsyncClient(transport=studio_transport(seen)))
    out = await gen.best_of(TAKES["prompts"], "square", TAKES["subject"])
    assert "low-angle" in out["prompt"] and out["picked_by"] == "nvidia/nvclip"
    assert len(out["takes"]) == 3 and out["takes"][0]["image"] == out["image"]
    assert out["takes"][0]["score"] > out["takes"][1]["score"] and out["score"] == out["takes"][0]["score"]
    assert sum(p.endswith("/embeddings") for p in seen) == 4 and out["rank_error"] == ""


@pytest.mark.asyncio
async def test_best_of_survives_a_failed_take_and_a_down_ranker(tmp_path):
    s = settings(tmp_path)
    gen = ImageGenerator(s, client=httpx.AsyncClient(transport=studio_transport([], clip="down", fail_take=1)))
    out = await gen.best_of(TAKES["prompts"], "square", TAKES["subject"])
    assert out["picked_by"] is None and len(out["takes"]) == 2 and out["prompt"] == TAKES["prompts"][0]
    assert out["takes"][0]["score"] is None and "HTTP 500" in out["rank_error"]

    def all_fail(req):
        return httpx.Response(429, text="slow down")
    gen = ImageGenerator(s, client=httpx.AsyncClient(transport=httpx.MockTransport(all_fail)))
    with pytest.raises(ImageError) as e:
        await gen.best_of(TAKES["prompts"], "square", "x")
    assert e.value.status == 429


@pytest.mark.asyncio
async def test_identical_images_are_one_take(tmp_path):
    s = settings(tmp_path)

    def same(req):
        return httpx.Response(200, json={"artifacts": [{"base64": png("same"), "finishReason": "SUCCESS"}]})
    gen = ImageGenerator(s, client=httpx.AsyncClient(transport=httpx.MockTransport(same)))
    out = await gen.best_of(["a cat on a mat, version one", "a cat on a mat, version two"], "square", "cat")
    assert out["takes"] == [] and out["picked_by"] is None


def test_api_image_best_of_three(tmp_path):
    s = settings(tmp_path)
    seen: list = []
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=studio_transport(seen)))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    app.state.images = ImageGenerator(s, client=httpx.AsyncClient(transport=studio_transport(seen)))
    try:
        with TestClient(app) as c:
            r = c.post("/api/image", json={"prompt": "tiger mumbai rain", "style": "cinematic"})
            assert r.status_code == 200, r.text
            j = r.json()
            assert j["picked_by"] == "nvidia/nvclip" and len(j["takes"]) == 3 and j["enhanced"]
            assert "low-angle" in j["prompt"] and j["prompt"].endswith("color graded")      # style kept on every take
            assert j["writer"] == s.llm_model and j["subject"] == TAKES["subject"]
            t = c.get(f"/api/threads/{j['thread_id']}").json()
            assert len(t["turns"][0]["meta"]["takes"]) == 3
            h = c.get("/api/health").json()
            assert h["image_takes"] == 3 and h["image_ranker"] == "nvidia/nvclip"
    finally:
        app.state.images = None


def test_clip_thumb_shrinks_big_images():
    import io

    from PIL import Image

    from app.imagegen import MAX_CLIP_B64, clip_thumb
    noise = Image.effect_noise((1024, 1024), 90).convert("RGB")
    buf = io.BytesIO()
    noise.save(buf, "PNG")
    big = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    assert len(big) > MAX_CLIP_B64
    small = clip_thumb(big)
    assert small.startswith("data:image/jpeg;base64,") and len(small) < MAX_CLIP_B64
    assert max(Image.open(io.BytesIO(base64.b64decode(small.split(",", 1)[1]))).size) == 336
    tiny = "data:image/png;base64," + png("x")
    assert clip_thumb(tiny) == tiny                               # already small: sent as it is
    assert clip_thumb("data:image/webp;base64," + "A" * 300_000) == ""   # not an image: left out
