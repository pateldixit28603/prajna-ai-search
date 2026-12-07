import asyncio

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.tts import NeuralVoice, TTSUnavailable, clean_for_tts, wav_from_pcm

WAV = wav_from_pcm(b"\x00\x01" * 400)


def nvcf(calls, status=200, body=WAV, bad_codes=()):
    def handler(req: httpx.Request):
        form = req.content.decode("latin-1")
        calls.append(form)
        assert req.headers["authorization"] == "Bearer nvapi-test"
        if any(f'\r\n\r\n{c}\r\n' in form for c in bad_codes):
            return httpx.Response(400, text="bad language")
        return httpx.Response(status, content=body if status == 200 else b"down")
    return httpx.MockTransport(handler)


def test_clean_and_wav_header():
    assert clean_for_tts("It's **1993** [1][2], see https://x.y | ok") == "It's 1993 , see ok"
    w = wav_from_pcm(b"\x00" * 100)
    assert w[:4] == b"RIFF" and w[8:12] == b"WAVE" and len(w) == 144


def test_synthesize_sends_magpie_form_and_caches():
    calls = []
    v = NeuralVoice(httpx.AsyncClient(transport=nvcf(calls)), "nvapi-test", url="https://tts.test/v1/audio/synthesize")
    audio = asyncio.run(v.synthesize("Hello there [1].", "en", "male"))
    assert audio[:4] == b"RIFF" and len(calls) == 1
    form = calls[0]
    for field in ("Hello there.", "en-US", "Magpie-Multilingual.EN-US.Leo", "LINEAR_PCM", "22050"):
        assert field in form
    asyncio.run(v.synthesize("Hello there [1].", "en", "male"))
    assert len(calls) == 1                                  # served from cache
    asyncio.run(v.synthesize("Hola", "es", "robot"))       # unknown style -> female voice
    assert "Magpie-Multilingual.ES-US.Isabela" in calls[-1]


def test_headerless_pcm_is_wrapped_and_language_codes_retried():
    calls = []
    v = NeuralVoice(httpx.AsyncClient(transport=nvcf(calls, body=b"\x01\x02" * 300, bad_codes=("ar-AR",))), "nvapi-test")
    audio = asyncio.run(v.synthesize("مرحبا بكم", "ar"))
    assert audio[:4] == b"RIFF" and len(calls) == 2 and "ar-XA" in calls[1]


def test_unavailable_cases():
    calls = []
    with pytest.raises(TTSUnavailable):
        asyncio.run(NeuralVoice(httpx.AsyncClient(transport=nvcf(calls)), "").synthesize("hi", "en"))
    v = NeuralVoice(httpx.AsyncClient(transport=nvcf(calls)), "nvapi-test")
    with pytest.raises(TTSUnavailable):
        asyncio.run(v.synthesize("Привет", "ru"))
    with pytest.raises(TTSUnavailable):
        asyncio.run(v.synthesize("[1] **", "en"))
    down = NeuralVoice(httpx.AsyncClient(transport=nvcf(calls, status=503)), "nvapi-test")
    with pytest.raises(TTSUnavailable):
        asyncio.run(down.synthesize("Hello", "en"))
    assert down.failures == 1
    assert len(calls) == 1                                   # only the 503 case reached the service
    assert v.supports("hi") and not v.supports("ru")


def test_tts_api(tmp_path):
    calls = []
    with TestClient(app) as c:
        app.state.tts = NeuralVoice(httpx.AsyncClient(transport=nvcf(calls)), "nvapi-test")
        r = c.post("/api/tts", json={"text": "Jensen Huang leads Nvidia.", "lang": "en"})
        assert r.status_code == 200 and r.headers["content-type"] == "audio/wav" and r.content[:4] == b"RIFF"
        assert r.headers["x-voice-model"] == "nvidia/magpie-tts-multilingual"
        assert c.post("/api/tts", json={"text": "Привет", "lang": "ru"}).status_code == 422
        app.state.tts = NeuralVoice(httpx.AsyncClient(transport=nvcf(calls, status=500)), "nvapi-test")
        assert c.post("/api/tts", json={"text": "Hello", "lang": "en"}).status_code == 503
        assert c.post("/api/tts", json={"text": "x" * 700, "lang": "en"}).status_code == 422
    app.state.tts = None
