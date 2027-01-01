"""AI image generation: Google Gemini image models first (when GEMINI_API_KEY is set), NVIDIA FLUX as backup.

  prompt ──► (optional) prompt writer: Nemotron 3.5 Lightning (Bolt as backup) turns a short idea into THREE
             different detailed takes (faithful / another composition / another light and mood)
         ──► NVIDIA FLUX paints the takes in parallel; NVIDIA NV-CLIP (or, where it isn't offered, the
             Nemotron 3.5 Super VL vision model, judging match + visible defects) scores every image and the
             best one is shown first (the other takes stay available)
         ──► Gemini: POST {GEMINI_BASE_URL}/models/<model>:generateContent (responseModalities IMAGE)
             (much better at following the prompt, text inside images, faces and hands)
         ──► backup / no Gemini key: POST https://ai.api.nvidia.com/v1/genai/<publisher>/<model>
         ──► base64 image back to the browser as a data: URL (nothing is stored on disk)

Models are tried in order (IMAGE_MODELS); one that answers 404/403/410 (retired, or terms not accepted on
build.nvidia.com) is skipped for 30 minutes, then tried again (a passing NVIDIA hiccup must not switch Create image
off until the next restart). A model that doesn't answer in IMAGE_TIMEOUT seconds is marked "not answering" for
IMAGE_RETRY_SECONDS: requests in that window fail at once with a clear message instead of a minute of waiting. The response shape differs per model family,
so the parser accepts every known shape: artifacts[0].base64, image, data[0].b64_json.
"""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import math
import random
import re
import time
from urllib.parse import quote

import httpx

from .config import Settings

log = logging.getLogger("prajna.image")

ASPECTS = {   # name -> (width, height, aspect_ratio)
    "square": (1024, 1024, "1:1"),
    "landscape": (1344, 768, "16:9"),
    "portrait": (768, 1344, "9:16"),
}

# Style presets for Prajna Studio: appended to the (enhanced) prompt so every model gets the same look.
STYLES = {
    "none": ("No style", ""),
    "photo": ("Photo", "ultra-realistic photograph, natural light, 50mm lens, sharp focus, high detail"),
    "cinematic": ("Cinematic", "cinematic film still, dramatic lighting, anamorphic, shallow depth of field, color graded"),
    "anime": ("Anime", "anime illustration, clean line art, vibrant cel shading, detailed background"),
    "3d": ("3D render", "3D render, octane, soft global illumination, studio lighting, high detail"),
    "watercolor": ("Watercolor", "watercolor painting, soft washes, paper texture, delicate brush strokes"),
    "digital-art": ("Digital art", "digital painting, concept art, rich colors, highly detailed"),
    "pixel": ("Pixel art", "pixel art, 16-bit retro game style, crisp pixels, limited palette"),
    "minimal": ("Minimal / logo", "minimal flat vector design, simple shapes, clean background, bold colors"),
}


def apply_style(prompt: str, style: str) -> str:
    suffix = STYLES.get(style, STYLES["none"])[1]
    return f"{prompt.rstrip(' .,')}, {suffix}" if suffix else prompt


ENHANCE_SYSTEM = """You write prompts for an AI image generator.
Turn the user's idea (any language) into ONE vivid English image prompt of at most 60 words:
subject, setting, style, lighting, composition. Keep every concrete detail the user gave.
Do not add text/letters to the image unless asked; if the user wants words in the image, keep them
exactly as given, in double quotes. Output ONLY the prompt."""


TAKES_SYSTEM = """You write prompts for FLUX, a text-to-image model that follows plain, detailed descriptions.
Turn the user's idea (any language) into THREE different English image prompts of 40-70 words each.
Each prompt: start with the main subject and what it is doing, then the setting, composition and camera angle,
lighting, colours, and finally fine detail and texture. Write full sentences, no keyword lists, no "4k, masterpiece".
Keep EVERY concrete detail the user gave (who, what, where, how many, colours) and never contradict it.
Take 1: the clearest, most faithful picture of the idea. Take 2: a different composition or camera angle.
Take 3: a different light, time of day or mood.
When people or animals appear, describe natural, well-proportioned faces, hands and bodies.
Do not add text or letters unless the user asked; if they did, keep their words exactly, in double quotes.
{style}Return ONLY compact JSON: {{"subject": "the idea in plain English, max 15 words", "prompts": ["take 1", "take 2", "take 3"]}}"""


def _plain_prompt(text: str) -> str:
    out = re.sub(r"^(?:take\s*\d\s*[:.-]\s*|prompt:\s*)", "", str(text or "").strip(), flags=re.I).strip().strip('"').strip()
    return "" if len(out) <= 10 or out[:1] in "{[<" else out[:900]


def parse_takes(raw: str, n: int = 3) -> tuple[str, list[str]]:
    """(subject, prompts) from the prompt writer's JSON; ([], "") when unusable."""
    m = re.search(r"\{.*\}", raw or "", re.S)
    try:
        data = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        data = {}
    if not isinstance(data, dict) or not isinstance(data.get("prompts"), list):
        return "", []
    prompts = list(dict.fromkeys(p for p in (_plain_prompt(x) for x in data["prompts"] if isinstance(x, str)) if p))[:n]
    subject = re.sub(r"\s+", " ", str(data.get("subject") or "")).strip()[:160]
    return subject, prompts


def cosine(a: list[float], b: list[float]) -> float:
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


MAX_CLIP_B64 = 190_000     # NV-CLIP takes inline images up to ~200 KB; bigger ones are shrunk first
CLIP_SIDE = 336            # CLIP sees 224-336 px anyway, so a small copy scores the same
JUDGE_SIDE = 512           # the vision judge gets a bit more detail to spot bad hands, faces and text

JUDGE_SYSTEM = """You are a strict art director judging an AI-generated image against the idea it was made for.
Score two things from 0 to 10:
"match": does the image show everything the idea asks for (subject, action, setting, count, colours, style)?
"quality": is it clean and believable: natural anatomy, faces and hands, no melted or duplicated parts,
no garbled text, good composition and focus?
Return ONLY compact JSON: {"match": 0-10, "quality": 0-10, "flaw": "the biggest problem, max 8 words, or empty"}"""


def parse_judge(raw: str) -> tuple[float, str] | None:
    """(score 0..1, flaw) from the judge's JSON; match counts 60 %, quality 40 %."""
    m = re.search(r"\{.*?\}", raw or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else None
        match, quality = float(d["match"]), float(d["quality"])
    except (TypeError, ValueError, KeyError, json.JSONDecodeError):
        return None
    match, quality = max(0.0, min(10.0, match)), max(0.0, min(10.0, quality))
    return round((0.6 * match + 0.4 * quality) / 10, 3), str(d.get("flaw") or "").strip()[:80]


def clip_thumb(data_url: str, side: int = CLIP_SIDE) -> str:
    """A small JPEG copy of the image for NV-CLIP (the full image is what the person gets)."""
    if len(data_url) <= MAX_CLIP_B64 and data_url.startswith(("data:image/jpeg", "data:image/png")):
        return data_url
    try:
        import base64
        import io

        from PIL import Image
        im = Image.open(io.BytesIO(base64.b64decode(data_url.split(",", 1)[1])))
        im = im.convert("RGB")
        im.thumbnail((side, side))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    except Exception as e:                      # not decodable: leave it out of the ranking
        log.warning("clip thumbnail failed: %s", e)
        return ""


class ImageError(RuntimeError):
    def __init__(self, message: str, status: int = 502):
        super().__init__(message)
        self.status = status


def build_body(model: str, prompt: str, aspect: str, seed: int) -> dict:
    w, h, ratio = ASPECTS.get(aspect, ASPECTS["square"])
    if "stable-diffusion-3" in model:
        return {"prompt": prompt, "aspect_ratio": ratio, "cfg_scale": 5, "steps": 30, "seed": seed,
                "negative_prompt": "blurry, low quality, distorted, watermark"}
    # The hosted FLUX endpoints reject a "seed" field (HTTP 422 extra_forbidden, seen in nim_status.json)
    if "schnell" in model:
        return {"prompt": prompt, "width": w, "height": h, "steps": 4, "cfg_scale": 0, "mode": "base"}
    if "klein" in model:
        return {"prompt": prompt, "width": w, "height": h, "steps": 4}
    return {"prompt": prompt, "width": w, "height": h, "steps": 30, "cfg_scale": 3.5, "mode": "base"}


def parse_image(data: dict) -> tuple[str, str]:
    """Return (base64, finish_reason) from any known NVIDIA/OpenAI image response shape."""
    if isinstance(data.get("artifacts"), list) and data["artifacts"]:
        a = data["artifacts"][0]
        return a.get("base64") or "", str(a.get("finishReason") or a.get("finish_reason") or "")
    if isinstance(data.get("image"), str):
        return data["image"], str(data.get("finish_reason") or data.get("finishReason") or "")
    if isinstance(data.get("data"), list) and data["data"]:
        return data["data"][0].get("b64_json") or "", ""
    return "", ""


def mime_of(b64: str) -> str:
    if b64.startswith("iVBOR"):
        return "image/png"
    if b64.startswith("UklGR"):
        return "image/webp"
    return "image/jpeg"


GEMINI_ASPECT = {"square": "1:1", "landscape": "16:9", "portrait": "9:16"}
GEMINI_BLOCKED = {"SAFETY", "IMAGE_SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "IMAGE_PROHIBITED_CONTENT", "SPII"}


def gemini_body(prompt: str, aspect: str) -> dict:
    return {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": GEMINI_ASPECT.get(aspect, "1:1")}}}


def parse_gemini(data: dict) -> tuple[str, str, str]:
    """Return (base64, mime, block_reason) from a generateContent response."""
    block = str((data.get("promptFeedback") or {}).get("blockReason") or "")
    for cand in data.get("candidates") or []:
        for part in ((cand.get("content") or {}).get("parts") or []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                return inline["data"], inline.get("mimeType") or inline.get("mime_type") or "image/png", ""
        reason = str(cand.get("finishReason") or "")
        if reason.upper() in GEMINI_BLOCKED:
            block = block or reason
    return "", "", block


BLOCK_WINDOW = 900.0      # seconds: blocked ideas older than this no longer count


class TimedSet:
    """A set whose members drop out after `ttl` seconds (same `in` / `add` / `discard` as a set)."""

    def __init__(self, ttl: float):
        self.ttl, self.until = ttl, {}

    def add(self, item: str, ttl: float | None = None) -> None:
        self.until[item] = time.monotonic() + (self.ttl if ttl is None else ttl)

    def discard(self, item: str) -> None:
        self.until.pop(item, None)

    def __contains__(self, item: object) -> bool:
        t = self.until.get(item)          # type: ignore[arg-type]
        if t is None:
            return False
        if t <= time.monotonic():
            self.until.pop(item, None)    # type: ignore[arg-type]
            return False
        return True

    def left(self, item: str) -> int:
        return max(0, round(self.until.get(item, 0) - time.monotonic())) if item in self else 0

    def __iter__(self):
        return iter([k for k in list(self.until) if k in self])


def short_name(model: str) -> str:
    """"black-forest-labs/flux.2-klein-4b" -> "FLUX.2 klein" (for messages people read)."""
    n = model.split("/")[-1]
    if n.startswith("flux"):
        n = "FLUX" + n[4:].replace("-4b", "").replace("-", " ")
    return n


class ImageGenerator:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None):
        self.s = settings
        self._client = client or httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0))
        self.dead = TimedSet(1800)               # retired / not offered: skipped 30 min, then tried again
        self.slow = TimedSet(settings.image_retry_seconds)   # didn't answer in time: NVIDIA-side outage
        self.slow_reason: dict[str, str] = {}
        # ideas whose every take NVIDIA's filter blocked since the last image that worked: when different,
        # harmless ideas are all blocked (seen 2026-12-15: CONTENT_FILTERED for "a cup of masala chai"),
        # the filter itself is broken, so people are not told to change their idea
        self.blocked: dict[str, float] = {}
        self.clip_error = ""
        self.plain_judges: set[str] = set()     # vision judges that take no chat_template_kwargs
        self.judge_errors: dict[str, str] = {}  # model -> last error (the daily check lists every one)
        self.nv_filtering = 0.0                 # when NVIDIA's filter last blocked a picture (0: not since one came through)
        self.backup_wait = 0.0                  # the free backup asked us to wait until then (monotonic)

    @property
    def enabled(self) -> bool:
        return (bool(self.s.nvidia_api_key) or bool(self.s.gemini_api_key) or self.s.image_backup
                or "localhost" in self.s.image_base_url)

    @property
    def gemini(self) -> bool:
        return bool(self.s.gemini_api_key)

    def models(self) -> list[str]:
        return [m for m in self.s.image_models if m not in self.dead]

    def gemini_models(self) -> list[str]:
        return [m for m in self.s.gemini_image_models if m not in self.dead] if self.gemini else []

    async def _gemini(self, prompt: str, aspect: str, errors: list[str]) -> dict | None:
        """Try each Gemini image model. Returns a result, None to fall back to NVIDIA, or raises on a safety block."""
        for model in self.gemini_models():
            url = f"{self.s.gemini_base_url.rstrip('/')}/models/{model}:generateContent"
            try:
                r = await self._client.post(url, headers={"x-goog-api-key": self.s.gemini_api_key,
                                                          "Content-Type": "application/json"},
                                            json=gemini_body(prompt, aspect), timeout=90)
            except httpx.HTTPError as e:
                errors.append(f"{model}: {type(e).__name__}")
                continue
            if r.status_code in (403, 404):
                self.dead.add(model)          # not enabled for this key / retired
                errors.append(f"{model}: HTTP {r.status_code}")
                continue
            if r.status_code >= 400:           # 429 quota, 400 bad key, 5xx: let the next model / NVIDIA try
                errors.append(f"{model}: HTTP {r.status_code} {r.text[:120]}")
                continue
            b64, mime, block = parse_gemini(r.json())
            if block:
                raise ImageError("Google's safety filter blocked this image. Try a different prompt.", 400)
            if not b64:
                errors.append(f"{model}: no image in reply")
                continue
            return {"image": f"data:{mime};base64,{b64}", "model": f"google/{model}", "provider": "gemini"}
        return None

    def nvidia_blocking(self) -> bool:
        """NVIDIA's filter blocked a picture in the last BLOCK_WINDOW with none coming through since."""
        return bool(self.nv_filtering) and time.monotonic() - self.nv_filtering < BLOCK_WINDOW

    async def _backup(self, prompt: str, aspect: str, seed: int) -> dict:
        """The free backup painter (Pollinations.ai). Raises ImageError when it can't paint right now."""
        w, h, _ = ASPECTS.get(aspect, ASPECTS["square"])
        wait = self.backup_wait - time.monotonic()
        if wait > 0:
            raise ImageError(f"The free backup image service allows one picture about every 45 seconds. Please try again "
                             f"in about {max(1, math.ceil(wait))} seconds.", 429)
        params = {"width": str(w), "height": str(h), "seed": str(seed % 2_000_000_000), "nologo": "true", "safe": "true"}
        if self.s.pollinations_model:
            params["model"] = self.s.pollinations_model
        headers = {"User-Agent": "Prajna/1.0 (https://github.com/pateldixit28603/prajna-ai-search)"}
        if self.s.pollinations_api_key:
            headers["Authorization"] = f"Bearer {self.s.pollinations_api_key}"
        url = f"{self.s.pollinations_base_url.rstrip('/')}/prompt/{quote(prompt[:1500], safe='')}"
        try:
            r = await self._client.get(url, params=params, headers=headers, timeout=httpx.Timeout(90.0, connect=10.0))
        except httpx.HTTPError as e:
            raise ImageError(f"The free backup image service did not answer ({type(e).__name__}).", 502)
        if r.status_code in (402, 429):
            try:
                secs = float(r.headers.get("retry-after") or 45)
            except ValueError:
                secs = 45.0
            self.backup_wait = time.monotonic() + min(max(secs, 5.0), 300.0)
            raise ImageError(f"The free backup image service allows one picture about every 45 seconds. Please try again "
                             f"in about {max(1, math.ceil(min(max(secs, 5.0), 300.0)))} seconds.", 429)
        ctype = (r.headers.get("content-type") or "").split(";")[0].strip()
        if r.status_code != 200 or not ctype.startswith("image/") or len(r.content) < 2000:
            raise ImageError(f"The free backup image service could not paint this (HTTP {r.status_code}).", 502)
        self.backup_wait = 0.0 if self.s.pollinations_api_key else time.monotonic() + 15.0
        b64 = base64.b64encode(r.content).decode()
        model = self.s.pollinations_model or "pollinations"
        return {"image": f"data:{ctype};base64,{b64}", "model": f"pollinations/{model}", "provider": "backup",
                "seed": seed, "aspect": aspect, "width": w, "height": h}

    async def enhance(self, nv, idea: str) -> str:
        """Nemotron Bolt rewrites a short idea into a detailed prompt. Falls back to the idea itself."""
        if not nv.enabled:
            return idea
        try:
            out = await asyncio.wait_for(nv.chat(
                [{"role": "system", "content": ENHANCE_SYSTEM}, {"role": "user", "content": idea}],
                model=self.s.llm_fast_model, temperature=0.6, max_tokens=160), timeout=10)
            out = re.sub(r"^prompt:\s*", "", out.strip(), flags=re.I).strip().strip('"').strip()
            if len(out) <= 10 or out[:1] in "{[<":     # empty or not a plain-text prompt
                return idea
            return out[:900]
        except Exception as e:
            log.warning("prompt enhance failed: %s", e)
            return idea

    async def takes(self, nv, idea: str, style: str = "none", n: int | None = None) -> tuple[str, list[str], str | None]:
        """(subject, prompts, model): Nemotron writes n different takes on the idea. Falls back to one prompt."""
        n = n or self.s.image_takes
        if nv is None or not nv.enabled:
            return idea, [idea], None
        suffix = STYLES.get(style, STYLES["none"])[1]
        sys = TAKES_SYSTEM.format(style=(f"The image will be rendered as: {suffix}. Write prompts that suit this style "
                                         f"and don't ask for a different one.\n" if suffix else ""))
        if n == 1:
            sys = sys.replace("THREE different", "ONE").replace('["take 1", "take 2", "take 3"]', '["take 1"]')
        for model, limit in ((self.s.llm_model, 14), (self.s.llm_fast_model, 10)):
            try:
                raw = await asyncio.wait_for(nv.chat([{"role": "system", "content": sys}, {"role": "user", "content": idea}],
                                                     model=model, temperature=0.7, max_tokens=700), timeout=limit)
            except Exception as e:
                log.warning("image takes failed on %s: %s", model, e)
                continue
            subject, prompts = parse_takes(raw, n)
            if prompts:
                return subject or idea, prompts, model
        one = await self.enhance(nv, idea)
        return idea, [one], self.s.llm_fast_model if one != idea else None

    async def _clip(self, inputs: list[str]) -> list[list[float]]:
        r = await self._client.post(f"{self.s.clip_base_url.rstrip('/')}/embeddings",
                                    headers={"Authorization": f"Bearer {self.s.nvidia_api_key}", "Accept": "application/json"},
                                    json={"model": self.s.clip_model, "input": inputs, "encoding_format": "float"},
                                    timeout=25)
        if r.status_code in (403, 404):
            self.dead.add(self.s.clip_model)      # not offered to this key: go straight to the vision judge
        if r.status_code >= 400:
            raise ImageError(f"HTTP {r.status_code}: {r.text[:160]}")
        data = sorted(r.json()["data"], key=lambda d: d.get("index", 0))
        if len(data) != len(inputs):
            raise ImageError(f"{len(data)} embeddings for {len(inputs)} inputs")
        return [d["embedding"] for d in data]

    async def clip_scores(self, text: str, images: list[str]) -> list[float | None] | None:
        """NV-CLIP similarity of each image (data URL) to the text; None when the ranker is unavailable.
        The text and every image go in separate small requests (inline images have a size limit per request)."""
        self.clip_error = ""
        if not self.s.nvidia_api_key or not images or self.s.clip_model in self.dead:
            return None
        thumbs = await asyncio.to_thread(lambda: [clip_thumb(im) for im in images])
        ok = [i for i, t in enumerate(thumbs) if t and len(t) <= MAX_CLIP_B64]
        if not ok:
            self.clip_error = "images could not be prepared for scoring"
            return None
        res = await asyncio.gather(self._clip([text[:300]]), *(self._clip([thumbs[i]]) for i in ok), return_exceptions=True)
        errs = [e for e in res if isinstance(e, Exception)]
        if errs:
            self.clip_error = f"{type(errs[0]).__name__}: {str(errs[0])[:200]}"
            log.warning("nv-clip scoring failed: %s", self.clip_error)
        if isinstance(res[0], Exception):
            return None
        text_vec = res[0][0]
        out: list[float | None] = [None] * len(images)
        for i, v in zip(ok, res[1:]):
            if not isinstance(v, Exception):
                out[i] = round(cosine(text_vec, v[0]), 4)
        return out if any(x is not None for x in out) else None

    async def _judge_one(self, model: str, idea: str, thumb: str) -> tuple[float, str]:
        body = {"model": model, "temperature": 0.1, "max_tokens": 700,
                **({} if model in self.plain_judges else self.s.llm_extra_body),
                "messages": [{"role": "system", "content": JUDGE_SYSTEM},
                             {"role": "user", "content": [{"type": "text", "text": f"IDEA: {idea[:400]}"},
                                                          {"type": "image_url", "image_url": {"url": thumb}}]}]}
        url = f"{self.s.llm_base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.s.nvidia_api_key}", "Accept": "application/json"}
        r = await self._client.post(url, headers=headers, json=body, timeout=40)
        if r.status_code in (400, 422) and self.s.llm_extra_body and model not in self.plain_judges:
            # some vision models reject the "no thinking" template flag the Nemotron text models need: retry without it
            body = {k: v for k, v in body.items() if k not in self.s.llm_extra_body}
            r = await self._client.post(url, headers=headers, json=body, timeout=40)
            if r.status_code < 400:
                self.plain_judges.add(model)
        if r.status_code in (403, 404):
            self.dead.add(model)
        if r.status_code >= 400:
            raise ImageError(f"HTTP {r.status_code}: {r.text[:140]}")
        choice = (r.json().get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        text = re.sub(r"<think>.*?(</think>|$)", "", msg.get("content") or "", flags=re.S)
        got = parse_judge(text) or parse_judge(msg.get("reasoning_content") or msg.get("reasoning") or "")
        if got is None:
            raise ImageError(f"unreadable verdict (finish={choice.get('finish_reason')}, keys={sorted(msg)[:5]}): {text[:80]}")
        return got

    async def judge_scores(self, idea: str, images: list[str]) -> tuple[list[float | None], list[str], str] | None:
        """An NVIDIA vision model scores each take for match + visible defects. (scores, flaws, model) or None."""
        if not self.s.nvidia_api_key or not images:
            return None
        thumbs = await asyncio.to_thread(lambda: [clip_thumb(im, JUDGE_SIDE) for im in images])
        errors = []
        for model in [m for m in self.s.image_judge_models if m not in self.dead]:
            res = await asyncio.gather(*(self._judge_one(model, idea, t) if t else asyncio.sleep(0, ImageError("no thumbnail"))
                                         for t in thumbs), return_exceptions=True)
            scores = [None if isinstance(x, Exception) else x[0] for x in res]
            if sum(s is not None for s in scores) >= 2 or (len(images) == 1 and scores[0] is not None):
                return scores, ["" if isinstance(x, Exception) else x[1] for x in res], model
            why = next((str(x)[:160] for x in res if isinstance(x, Exception)), "too few verdicts")
            self.judge_errors[model] = why
            errors.append(f"{model.split('/')[-1]}: {why[:120]}")
        self.clip_error = "; ".join(filter(None, [self.clip_error] + errors))[:300]
        return None

    async def best_of(self, prompts: list[str], aspect: str = "square", subject: str = "", seed: int | None = None) -> dict:
        """Paint every take in parallel, then let NV-CLIP pick the image closest to the idea.
        Gemini (when configured) paints the first take only: it already follows prompts closely."""
        if self.gemini or len(prompts) <= 1 or self.nvidia_blocking():
            # (while NVIDIA blocks everything the free backup paints one picture: it allows one about every 45 s)
            try:
                out = await self.generate(prompts[0], aspect, seed)
            except ImageError as e:
                raise self.blocked_error(subject or prompts[0], e) if e.status == 400 else e
            return out | {"prompt": prompts[0], "takes": [], "picked_by": None, "score": None}
        res = await asyncio.gather(*(self.generate(p, aspect, seed if i == 0 else None) for i, p in enumerate(prompts)),
                                   return_exceptions=True)
        got, seen = [], set()
        for p, r in zip(prompts, res):
            if isinstance(r, Exception) or r["image"] in seen:
                continue
            seen.add(r["image"])
            got.append(r | {"prompt": p})
        if not got:
            errs = [r for r in res if isinstance(r, Exception)]
            if errs and all(isinstance(e, ImageError) and e.status == 400 for e in errs):
                raise self.blocked_error(subject or prompts[0], errs[0])   # every take was blocked by the filter
            real = [e for e in errs if isinstance(e, ImageError) and e.status != 400]
            # an outage or rate limit explains the failure better than one take that the filter blocked
            raise (min(real, key=lambda e: {503: 0, 429: 1}.get(e.status, 2)) if real
                   else ImageError("No image model answered right now.", 502))
        scores, flaws, ranker = None, [""] * len(got), None
        if len(got) > 1:
            scores = await self.clip_scores(subject or prompts[0], [g["image"] for g in got])
            ranker = self.s.clip_model if scores else None
            if not scores:
                judged = await self.judge_scores(subject or prompts[0], [g["image"] for g in got])
                if judged:
                    scores, flaws, ranker = judged
        if scores:
            order = sorted(range(len(got)), key=lambda i: -(scores[i] if scores[i] is not None else -9))
        else:
            order = list(range(len(got)))
        takes = [{"image": got[i]["image"], "prompt": got[i]["prompt"], "model": got[i]["model"],
                  "score": scores[i] if scores else None, "flaw": flaws[i]} for i in order]
        best = got[order[0]]
        return best | {"takes": takes if len(takes) > 1 else [], "picked_by": ranker,
                       "score": takes[0]["score"], "rank_error": (self.clip_error if len(got) > 1 and not ranker else "")}

    async def generate(self, prompt: str, aspect: str = "square", seed: int | None = None) -> dict:
        if not self.enabled:
            raise ImageError("Image generation needs an API key (GEMINI_API_KEY or NVIDIA_API_KEY).", 503)
        seed = seed if seed is not None else random.randint(1, 2**31 - 1)
        w, h, _ = ASPECTS.get(aspect, ASPECTS["square"])
        errors: list[str] = []
        got = await self._gemini(prompt, aspect, errors)
        if got:
            return got | {"seed": seed, "aspect": aspect, "width": w, "height": h, "fallback_from": None}
        gemini_failed = bool(errors)
        headers = {"Authorization": f"Bearer {self.s.nvidia_api_key}", "Accept": "application/json",
                   "Content-Type": "application/json"}
        candidates = self.models() if (self.s.nvidia_api_key or "localhost" in self.s.image_base_url) else []
        live = [m for m in candidates if m not in self.slow]
        if candidates and not live:
            return await self._or_backup(prompt, aspect, seed, self.outage_error(), gemini_failed)
        timeout = httpx.Timeout(self.s.image_timeout, connect=10.0)
        filtered = False
        for model in live:
            url = f"{self.s.image_base_url.rstrip('/')}/{model}"
            body = build_body(model, prompt, aspect, seed)
            try:
                r = await self._client.post(url, headers=headers, json=body, timeout=timeout)
                if r.status_code == 422:      # schema differs: retry with the minimal common body
                    w, h, _ = ASPECTS.get(aspect, ASPECTS["square"])
                    r = await self._client.post(url, headers=headers, json={"prompt": prompt, "width": w, "height": h},
                                                timeout=timeout)
                    if r.status_code == 422:
                        r = await self._client.post(url, headers=headers, timeout=timeout,
                                                    json={"prompt": prompt, "width": 1024, "height": 1024})
            except httpx.TimeoutException as e:
                self.mark_slow(model, f"no answer in {self.s.image_timeout:.0f} s ({type(e).__name__})")
                errors.append(f"{model}: {type(e).__name__}")
                continue
            except httpx.HTTPError as e:
                errors.append(f"{model}: {type(e).__name__}")
                continue
            if r.status_code == 202:          # NVCF queued the job: poll until the image is ready
                r = await self._poll(r, headers)
            if r.status_code in (401,):
                raise ImageError("NVIDIA rejected the API key for image generation.", 502)
            if r.status_code in (403, 404, 410):
                self.dead.add(model)
                errors.append(f"{model}: HTTP {r.status_code}")
                continue
            if r.status_code == 429:
                return await self._or_backup(prompt, aspect, seed, ImageError(
                    "NVIDIA image service is busy (rate limit). Try again in a minute.", 429), gemini_failed)
            if r.status_code >= 400:
                errors.append(f"{model}: HTTP {r.status_code} {r.text[:120]}")
                continue
            self.slow.discard(model)          # it answered (even a blocked image means the service is up)
            b64, finish = parse_image(r.json())
            if "FILTER" in finish.upper():
                # since 2026-12-20 FLUX.2 klein answers CONTENT_FILTERED (an all-black picture) for every prompt
                self.nv_filtering = time.monotonic()
                errors.append(f"{model}: blocked by NVIDIA's filter")
                filtered = True
                continue
            if not b64:
                errors.append(f"{model}: empty image")
                continue
            self.blocked.clear()              # an image came through: the filter works normally
            self.nv_filtering = 0.0
            if gemini_failed:
                log.warning("gemini image failed, used NVIDIA: %s", errors)
            return {"image": f"data:{mime_of(b64)};base64,{b64}", "model": model, "seed": seed, "provider": "nvidia",
                    "aspect": aspect, "width": w, "height": h,
                    "fallback_from": "gemini" if gemini_failed else None}
        log.warning("image generation failed: %s", errors)
        if filtered:
            err = ImageError("NVIDIA's safety filter blocked this image. Try a different prompt.", 400)
        elif live and all(m in self.slow for m in live):
            err = self.outage_error()
        else:
            err = ImageError("No image model answered right now. " + "; ".join(errors)[:300], 502)
        return await self._or_backup(prompt, aspect, seed, err, gemini_failed, filtered)

    async def _or_backup(self, prompt: str, aspect: str, seed: int, err: ImageError, gemini_failed: bool,
                         filtered: bool = False) -> dict:
        """NVIDIA (and Gemini) could not paint it: let the free backup paint it, or raise the clearest error."""
        if not self.s.image_backup:
            raise err
        try:
            out = await self._backup(prompt, aspect, seed)
        except ImageError as e:
            log.warning("image backup failed: %s", e)
            if e.status == 429:
                raise ImageError(("NVIDIA's image model is blocking every picture right now, so Prajna uses a free backup "
                                  "service. " if filtered or self.nvidia_blocking() else "") + str(e), 429)
            raise err
        self.blocked.clear()
        return out | {"fallback_from": "gemini" if gemini_failed else "nvidia",
                      "backup_reason": "filter" if filtered or self.nvidia_blocking() else "down"}



    def blocked_error(self, idea: str, err: ImageError) -> ImageError:
        """One blocked idea: ask for another wording. Two or more different ideas blocked in a row within
        BLOCK_WINDOW, with no image in between: NVIDIA's filter is blocking everything, so say that instead."""
        now = time.monotonic()
        self.blocked = {k: t for k, t in self.blocked.items() if now - t < BLOCK_WINDOW}
        self.blocked[idea.strip().lower()[:200]] = now
        if len(self.blocked) >= 2:
            return ImageError("NVIDIA's image model is blocking every picture right now, even harmless ones, so this "
                              "is not about your idea. It is a problem on NVIDIA's side; please try again later.", 503)
        return err

    def blocking_all(self) -> bool:
        now = time.monotonic()
        return sum(now - t < BLOCK_WINDOW for t in self.blocked.values()) >= 2

    def mark_slow(self, model: str, why: str) -> None:
        self.slow.add(model)
        self.slow_reason[model] = why
        log.warning("image model %s not answering (%s): skipped for %ss", model, why, self.s.image_retry_seconds)

    def outage_error(self) -> ImageError:
        names = sorted({short_name(m) for m in self.models() if m in self.slow}) or ["the NVIDIA image model"]
        wait = max([self.slow.left(m) for m in self.models() if m in self.slow] or [self.s.image_retry_seconds])
        mins = max(1, math.ceil(wait / 60))
        return ImageError(f"NVIDIA's image model ({', '.join(names)}) is not answering right now. This is a problem on "
                          f"NVIDIA's side, not with your idea. Prajna will try it again in about {mins} minute"
                          f"{'' if mins == 1 else 's'}.", 503)

    def status(self) -> dict:
        """For /api/health: image models NVIDIA isn't answering for, and when they will be tried again."""
        return {"not_answering": {m: {"retry_in_s": self.slow.left(m), "reason": self.slow_reason.get(m, "")}
                                  for m in self.models() if m in self.slow},
                "blocking_all": self.blocking_all() or self.nvidia_blocking(), "skipped": sorted(self.dead),
                "backup": self.s.image_backup, "backup_in_use": self.s.image_backup and self.nvidia_blocking()}

    async def _poll(self, r: httpx.Response, headers: dict, deadline: float = 80.0) -> httpx.Response:
        req_id = r.headers.get("NVCF-REQID") or r.headers.get("nvcf-reqid")
        if not req_id:
            return r
        url = f"{self.s.image_status_url.rstrip('/')}/{req_id}"
        waited = 0.0
        while waited < deadline:
            await asyncio.sleep(1.5)
            waited += 1.5
            r = await self._client.get(url, headers=headers)
            if r.status_code != 202:
                return r
        return httpx.Response(504, text="image job still queued")

    async def aclose(self) -> None:
        await self._client.aclose()
