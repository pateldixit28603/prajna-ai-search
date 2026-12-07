"""Neural voice: NVIDIA Magpie TTS Multilingual (hosted NIM) turns text into natural, human-sounding speech.

The hosted model is called over plain HTTPS (multipart form -> WAV), so no gRPC client or GPU is needed:
    POST https://<function-id>.invocation.api.nvcf.nvidia.com/v1/audio/synthesize
         text, language, voice, encoding=LINEAR_PCM, sample_rate_hz

The browser asks for one sentence at a time and pre-fetches the next while the current one plays, so a
long answer starts speaking after the first sentence is ready. Recent clips are kept in a small in-memory
cache (repeated phrases such as "Let me look that up" are instant). Languages Magpie doesn't speak
(Russian) return 422 and the browser uses its own voice instead.
"""
from __future__ import annotations

import logging
import os
import re
import struct
from collections import OrderedDict

import httpx

log = logging.getLogger("prajna.tts")

FUNCTION_ID = os.getenv("TTS_FUNCTION_ID", "877104f7-e885-42b9-8de8-f6e4c6303969")
TTS_URL = os.getenv("TTS_URL", f"https://{FUNCTION_ID}.invocation.api.nvcf.nvidia.com/v1/audio/synthesize")
SAMPLE_RATE = 22050
MAX_CHARS = 600
CACHE_ITEMS = 80

# answer language -> (language codes to try, {voice style: Magpie voice})
VOICES: dict[str, tuple[list[str], dict[str, str]]] = {
    "en": (["en-US"], {"female": "Magpie-Multilingual.EN-US.Aria", "male": "Magpie-Multilingual.EN-US.Leo"}),
    "hi": (["hi-IN"], {"female": "Magpie-Multilingual.HI-IN.Aria", "male": "Magpie-Multilingual.HI-IN.Leo"}),
    "zh": (["zh-CN"], {"female": "Magpie-Multilingual.ZH-CN.Siwei", "male": "Magpie-Multilingual.ZH-CN.HouZhen"}),
    "es": (["es-US"], {"female": "Magpie-Multilingual.ES-US.Isabela", "male": "Magpie-Multilingual.ES-US.Diego"}),
    "ar": (["ar-AR", "ar-XA"], {"female": "Magpie-Multilingual.AR-XA.Sofia", "male": "Magpie-Multilingual.AR-XA.Ray"}),
}
STYLES = ("female", "male")
MODEL = "nvidia/magpie-tts-multilingual"


class TTSUnavailable(Exception):
    """Neural voice can't be used for this request (no key, unsupported language, or the service failed)."""


def clean_for_tts(text: str) -> str:
    t = re.sub(r"\s*\[\d{1,2}\]", "", text or "")
    t = re.sub(r"[*_`#|<>]+", " ", t)
    t = re.sub(r"https?://\S+", "", t)
    return re.sub(r"\s+", " ", t).strip()[:MAX_CHARS]


def wav_from_pcm(pcm: bytes, rate: int = SAMPLE_RATE) -> bytes:
    """Wrap raw 16-bit mono PCM in a WAV header (used if the service returns headerless audio)."""
    header = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVE" + b"fmt " + struct.pack(
        "<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16) + b"data" + struct.pack("<I", len(pcm))
    return header + pcm


class NeuralVoice:
    def __init__(self, client: httpx.AsyncClient, api_key: str, url: str = TTS_URL, timeout: float = 20.0):
        self.client = client
        self.api_key = api_key
        self.url = url
        self.timeout = timeout
        self.cache: OrderedDict[tuple, bytes] = OrderedDict()
        self.failures = 0

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def supports(self, lang: str | None) -> bool:
        return (lang or "en") in VOICES

    async def synthesize(self, text: str, lang: str | None = "en", style: str = "female") -> bytes:
        lang = lang or "en"
        if not self.enabled:
            raise TTSUnavailable("NVIDIA_API_KEY is not set")
        if lang not in VOICES:
            raise TTSUnavailable(f"No neural voice for language '{lang}'")
        text = clean_for_tts(text)
        if not text:
            raise TTSUnavailable("Nothing to say")
        style = style if style in STYLES else "female"
        key = (lang, style, text)
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        codes, voices = VOICES[lang]
        last = ""
        for code in codes:
            form = {"text": (None, text), "language": (None, code), "voice": (None, voices[style]),
                    "encoding": (None, "LINEAR_PCM"), "sample_rate_hz": (None, str(SAMPLE_RATE))}
            try:
                r = await self.client.post(self.url, files=form, timeout=self.timeout,
                                           headers={"Authorization": f"Bearer {self.api_key}", "Accept": "audio/wav, */*"})
            except httpx.HTTPError as e:
                last = type(e).__name__
                break
            if r.status_code == 200 and len(r.content) > 200:
                audio = r.content if r.content[:4] == b"RIFF" else wav_from_pcm(r.content)
                self.cache[key] = audio
                while len(self.cache) > CACHE_ITEMS:
                    self.cache.popitem(last=False)
                self.failures = 0
                return audio
            last = f"HTTP {r.status_code}: {r.text[:160]}"
            if r.status_code not in (400, 404, 422):     # only a bad language code is worth another try
                break
        self.failures += 1
        log.warning("neural voice failed (%s, %s): %s", lang, style, last)
        raise TTSUnavailable(last or "no audio")
