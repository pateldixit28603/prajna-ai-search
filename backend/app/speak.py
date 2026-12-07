"""Voice mode: turn a cited, Markdown answer into a short reply that sounds natural when read aloud.

NVIDIA Nemotron 3.5 Bolt rewrites the answer as 2-4 spoken sentences in the answer's language (no citation
numbers, lists, tables or code). Code then strips anything that would be read out as symbols. If NVIDIA is
unavailable, the first sentences of the answer itself are used, cleaned the same way. The browser does the
actual speaking, so no audio passes through the server.
"""
from __future__ import annotations

import asyncio
import logging
import re

from . import lang as L

log = logging.getLogger("prajna.speak")

MAX_WORDS = 90
SPEAK_SYSTEM = """You turn a written, cited answer into what a friendly voice assistant would SAY out loud.
Rules:
- 2 to 4 short sentences, at most 70 words. Lead with the direct answer.
- Plain spoken language: no citation numbers like [1], no Markdown, no lists, no tables, no code, no URLs.
- Use ONLY facts from the answer. Do not add anything.
- If the answer contains code, say in one sentence what it does and that the example is on screen.
- Write numbers and years the way they are normally written; the voice will pronounce them.
Reply with the spoken text only.
LANG_RULE"""

_CODE = re.compile(r"```.*?```", re.S)


def clean_spoken(text: str) -> str:
    t = _CODE.sub(" ", text or "")
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\((?:https?:)?[^)]*\)", r"\1", t)
    t = re.sub(r"\s*\[\d{1,2}\](?:\s*\[\d{1,2}\])*", "", t)
    t = re.sub(r"^\s*\|.*\|\s*$", " ", t, flags=re.M)
    t = re.sub(r"^\s{0,3}#{1,6}\s*(.+?)[.:]?\s*$", r"\1.", t, flags=re.M)
    t = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+(.+?)[.;,]?\s*$", r"\1.", t, flags=re.M)
    t = re.sub(r"(\*\*|__|\*|~~)(.+?)\1", r"\2", t)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"^\s*(?:Spoken(?: text)?|Answer)\s*:\s*", "", t.strip(), flags=re.I)
    t = re.sub(r"\s+", " ", t).strip().strip('"“”').strip()
    return re.sub(r"\s+([,.;:!?])", r"\1", t)


def extractive(answer: str, max_words: int = 60) -> str:
    """No-model fallback: the answer's opening sentences, cleaned for speech."""
    text = clean_spoken(answer)
    sents = re.findall(r"[^.!?।。؟]+[.!?।。؟]?", text)
    out, words = [], 0
    for s in sents:
        s = s.strip()
        if not s:
            continue
        n = len(s.split())
        if out and words + n > max_words:
            break
        out.append(s)
        words += n
    return " ".join(out).strip()


def usable(text: str) -> bool:
    return 3 <= len(text.split()) <= MAX_WORDS * 2 or (len(text) >= 8 and not text.isascii())


async def spoken(engine, answer: str, lang: str | None) -> dict:
    if not (answer or "").strip():
        return {"text": "", "mode": "empty", "model": None}
    if engine.nv.enabled:
        rule = (L.language_instruction(lang).replace("whole answer", "spoken reply") if lang in L.LANGUAGES
                else "Reply in the same language as the written answer.")
        messages = [{"role": "system", "content": SPEAK_SYSTEM.replace("LANG_RULE", rule)},
                    {"role": "user", "content": f"WRITTEN ANSWER:\n{answer[:4000]}"}]
        s = engine.s
        for model in dict.fromkeys([s.llm_fast_model, s.llm_model]):
            try:
                raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.3, max_tokens=260),
                                             timeout=15)
            except Exception as e:
                log.warning("spoken reply failed on %s: %r", model, e)
                continue
            text = clean_spoken(raw)
            if usable(text):
                words = text.split()
                if len(words) > MAX_WORDS:
                    text = " ".join(words[:MAX_WORDS]).rstrip(",;:") + "…"
                return {"text": text, "mode": "nvidia", "model": model}
            log.warning("spoken reply unusable on %s: %.200s", model, raw)
    return {"text": extractive(answer), "mode": "extractive", "model": None}
