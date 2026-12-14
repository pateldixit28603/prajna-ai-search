"""Small talk: "How are you?", "Hi", "Thanks", "Who are you?", "Kaise ho?" get a warm, human reply.

A search engine has nothing to look up for these, so they used to end in "I couldn't find anything relevant".
Now Prajna recognises conversation first:
  1. instant rules for the common phrases (English, Hinglish, Hindi and the other answer languages);
  2. for other very short messages that don't look like a lookup, one tiny NVIDIA Nemotron Bolt call decides
     CHAT or SEARCH (3 s limit; on any doubt it searches, as before).
Conversation is answered by Nemotron (Lightning, Bolt as backup) as Prajna, in a friendly, natural voice, without
sources. Without NVIDIA a short built-in reply is used.
"""
from __future__ import annotations

import asyncio
import logging
import random
import re

from . import lang as L
from .nvidia import served_by

log = logging.getLogger("prajna.chat")

_P = r"[\s!?.,।…~]*"
_SMALL = [
    # greetings
    r"(hi|hii+|hello+|hey+|heya|hiya|yo|namaste|namaskar|salaam|salam|hola|ni ?hao|privet|good (morning|afternoon|evening|night))( (there|prajna|buddy|friend|bro|dost|ji))?",
    # how are you (+ Hinglish / Hindi)
    r"(how are (you|u)( doing)?( today)?|how('?s| is) it going|how('?s| is) (your|ur) day|how (have you|you) been|how do you do|what'?s up|wh?a?ss?up|sup)( prajna)?",
    r"(aap |tum |tu )?(kaise|kaisi|kese|kaisa) (ho|hai|hain|hu)( aap| tum)?( (prajna|bhai|dost|ji))?",
    r"(kya|kia) (haal|hal) (hai|h|he|chaal)( (bhai|dost|ji))?|(sab )?(theek|thik|badhiya|mast) (ho|hai)\??",
    r"(आप |तुम )?(कैसे|कैसी) (हो|हैं|है)|क्या हाल (है|हैं)|नमस्ते|नमस्कार",
    r"(como estas|qué tal|que tal|como te va)|(你好吗|你好|最近怎么样)|(كيف حالك|مرحبا)|(как дела|как ты|привет)",
    # thanks / bye / ok
    r"(thanks|thank (you|u)|thx|ty|shukriya|dhanyavad|dhanyawad|धन्यवाद|शुक्रिया|gracias|спасибо|谢谢|شكرا)( (so much|a lot|very much|prajna|bhai|ji))?",
    r"(bye|goodbye|good bye|see (you|ya)|later|cya|tata|alvida|good night|gn)( (prajna|bhai|friend))?",
    r"(ok|okay|okk+|cool|nice|great|awesome|wow|hmm+|haha+|lol|perfect|got it|i see|achha|accha|acha|theek hai|thik hai)( (thanks|thank you))?",
    # about the assistant
    r"(who|what) are (you|u)|what('?s| is) your name|(tum|aap) kaun ho|tumhara naam kya hai|aapka naam kya hai|are you (a )?(human|real|robot|bot|ai)|"
    r"what can you do|how can you help( me)?|can you hear me|are you there|introduce yourself|tell me about yourself",
    r"(i love you|you('?re| are) (smart|great|awesome|amazing|cool|funny|the best)|good (job|bot)|well done)( prajna)?",
    r"(tell me a joke|make me laugh|joke sunao|ek joke sunao)",
]
SMALL_TALK = re.compile(rf"^\s*(?:{'|'.join(_SMALL)}){_P}$", re.I)
# words that almost always mean the person wants information, even in a short message
_LOOKUP = re.compile(r"\b(what is|what are|who is|who was|when|where|why|how (much|many|to|does|do|did|is)|define|meaning|"
                     r"price|cost|history|vs|versus|difference|explain|kya hai|kaun hai|kab|kahan|kyun|kaise kare)\b", re.I)

CHAT_SYSTEM = """You are Prajna, an open-source AI answer engine built on NVIDIA NIM (Nemotron models) that finds
cited answers in open sources such as Wikipedia, research papers and Hacker News. Right now the person is just
chatting with you, not asking you to look something up.
Reply like a warm, friendly person would in conversation:
- 1 to 3 short sentences. Natural, relaxed, a little personality; contractions are good.
- If they ask how you are, answer naturally and positively (you're an AI, but say it lightly, e.g. "I'm doing great,
  thanks for asking!") and ask them back or offer help.
- If they ask who you are or what you can do, say you're Prajna and that you can answer questions with sources,
  fact-check claims, compare things, build timelines, and talk by voice.
- Thanks / bye / compliments: respond briefly and kindly.
- Never invent facts, never mention sources or citations, no lists, no Markdown, no emojis.
- Reply in the same language and style as the person. If they write Hindi in Roman letters (Hinglish), reply in
  natural Hinglish in Roman letters.
LANG_RULE"""

ROUTER_SYSTEM = """Classify the user's message for an AI search engine.
CHAT = greeting, small talk, feelings, thanks, goodbye, or a question about the assistant itself.
SEARCH = anything asking for information, facts, explanations, advice or a lookup, even if short.
Reply with exactly one word: CHAT or SEARCH."""

FALLBACK = {
    "greet": ["Hi! I'm Prajna. What would you like to know today?", "Hello! Ask me anything and I'll find you a cited answer."],
    "how": ["I'm doing great, thanks for asking! How about you? What can I find for you?",
            "All good here, thanks! What's on your mind today?"],
    "thanks": ["You're welcome! Happy to help anytime.", "Anytime! Ask me whenever you're curious."],
    "bye": ["Bye! Come back whenever you have a question.", "See you soon! Take care."],
    "who": ["I'm Prajna, an open-source answer engine running on NVIDIA NIM. I find answers in open sources and show you where every fact comes from."],
    "other": ["I'm here and listening. What would you like to know?"],
}
HINGLISH = {
    "greet": "Namaste! Main Prajna hoon. Bataiye, aaj kya jaanna chahenge?",
    "how": "Main bilkul badhiya hoon, poochne ke liye shukriya! Aap kaise ho? Bataiye, kya dhoondh doon?",
    "thanks": "Koi baat nahi! Jab bhi kuch poochna ho, main yahin hoon.",
    "bye": "Bye! Jab mann kare, phir aaiye.",
    "who": "Main Prajna hoon, NVIDIA NIM par chalne wala open-source answer engine. Main open sources se jawab dhoondh ke har baat ka source dikhata hoon.",
    "other": "Main sun raha hoon. Bataiye, kya jaanna hai?",
}
_HINGLISH = re.compile(r"\b(kaise|kaisi|kese|kya|haal|hai|ho|aap|tum|bhai|dost|shukriya|dhanyavad|kaun|naam|achha|accha|theek|thik|mast|badhiya|sunao)\b", re.I)


def is_small_talk(text: str) -> bool:
    return bool(SMALL_TALK.match((text or "").strip()))


_PERSONAL = re.compile(r"\b(i|i'?m|im|me|my|you|your|u|ur|we|us|main|mera|meri|mujhe|mujhko|tum|tumhe|aap|aapko|tera|tu|"
                       r"feel|feeling|bored|sad|happy|tired|sleepy|lonely|love|miss|hungry|angry|excited|nervous|"
                       r"udaas|khush|thak|bore)\b", re.I)


def maybe_chat(text: str) -> bool:
    """Short, personal-sounding messages worth asking the router about. Keyword searches ("Taj Mahal", "CUDA")
    never pay for the extra call."""
    t = (text or "").strip()
    words = t.split()
    return (0 < len(words) <= 6 and not _LOOKUP.search(t) and not re.search(r"\d", t)
            and bool(_PERSONAL.search(t)))


def intent(text: str) -> str:
    t = (text or "").lower()
    if re.search(r"thank|shukriya|dhanyav|धन्यवाद|शुक्रिया|gracias|спасибо|谢谢|شكرا", t):
        return "thanks"
    if re.search(r"\bbye\b|goodbye|see (you|ya)|later|cya|tata|alvida|good night|\bgn\b", t):
        return "bye"
    if re.search(r"who are|what are you|your name|kaun ho|naam|what can you|how can you help|human|robot|\bbot\b|yourself", t):
        return "who"
    if re.search(r"how are|how'?s it|how (have )?you been|what'?s up|wh?a?ss?up|\bsup\b|kaise|kaisi|kese|haal|कैसे|कैसी|हाल|como estas|qué tal|que tal|как дела|你好吗|كيف", t):
        return "how"
    if re.search(r"\b(hi+|hello+|hey+|heya|hiya|yo|namaste|namaskar|salaa?m|hola|privet)\b|good (morning|afternoon|evening)|नमस्|привет|你好|مرحبا", t):
        return "greet"
    return "other"


def fallback_reply(text: str) -> str:
    kind = intent(text)
    if _HINGLISH.search(text or "") and (text or "").isascii():
        return HINGLISH[kind]
    return random.choice(FALLBACK[kind])


async def route(engine, text: str) -> str:
    """'chat' or 'search'. Rules first; a tiny Bolt call only for short, ambiguous messages."""
    if is_small_talk(text):
        return "chat"
    if not maybe_chat(text) or not engine.nv.enabled:
        return "search"
    try:
        raw = await asyncio.wait_for(engine.nv.chat(
            [{"role": "system", "content": ROUTER_SYSTEM}, {"role": "user", "content": text[:200]}],
            model=engine.s.llm_fast_model, temperature=0.0, max_tokens=5), timeout=3)
    except Exception as e:
        log.info("chat router unavailable (%r); searching", e)
        return "search"
    return "chat" if re.search(r"\bCHAT\b", raw or "", re.I) and not re.search(r"\bSEARCH\b", raw or "", re.I) else "search"


def _clean(text: str) -> str:
    t = re.sub(r"\[\d{1,2}\]", "", text or "")
    t = re.sub(r"[*_#`]+", "", t)
    return re.sub(r"\s+", " ", t).strip().strip('"“”').strip()


async def chat_reply(engine, text: str, history: list[dict] | None = None, lang: str | None = None) -> tuple[str, str | None]:
    """(reply, model) for small talk. model is None when the built-in reply was used."""
    if engine.nv.enabled:
        rule = L.language_instruction(lang).replace("whole answer", "reply") if L.normalize(lang) and lang != "en" else ""
        messages = [{"role": "system", "content": CHAT_SYSTEM.replace("LANG_RULE", rule)}]
        for h in (history or [])[-3:]:
            messages += [{"role": "user", "content": h["question"]}, {"role": "assistant", "content": h["answer"][:600]}]
        messages.append({"role": "user", "content": text[:500]})
        s = engine.s
        for model in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(engine.nv.chat(messages, model=model, temperature=0.8, max_tokens=160), timeout=12)
            except Exception as e:
                log.warning("chat reply failed on %s: %r", model, e)
                continue
            reply = _clean(raw)
            if 2 <= len(reply) <= 600:
                return reply, served_by(engine.nv, model)
    return fallback_reply(text), None
