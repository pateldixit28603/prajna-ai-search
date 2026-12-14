"""Quiz me: a short multiple-choice quiz on a stored answer, where every correct option is proven by a source.

   stored answer + its passages ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) writes up to 5 questions,
                                    each with 4 options, the source [n] that settles it and the exact words
                                    from that source that prove the right option
                                ──► code checks every question: the proof quote must really be in the cited
                                    passage, the right option must be backed by that passage (every number in it
                                    must appear there), options must be distinct; failures are dropped and counted
                                ──► code shuffles the options (so the right one isn't always A) and the browser
                                    reveals the proof, with a link to the source, after each pick

Without NVIDIA the quiz is built in code: numbers and years in the answer's cited sentences become
fill-in-the-blank questions, with nearby numbers as the wrong options.
"""
from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import zlib

from .nvidia import served_by
from .agreement import source_texts
from .codeblocks import prose
from .infographic import CITE, digits, number_in, uncite

log = logging.getLogger("prajna.quiz")

MAX_QUESTIONS = 5
MIN_QUESTIONS = 2

SYSTEM = """You write a short multiple-choice quiz that tests whether a reader understood an answer.
Use ONLY facts stated in the numbered SOURCES. Return ONLY compact JSON:
{"questions": [{"q": "the question, max 20 words",
  "options": ["the correct option", "wrong but plausible", "wrong but plausible", "wrong but plausible"],
  "answer": 0,
  "cite": 2,
  "quote": "words copied EXACTLY from source [2] that prove the correct option, 6-25 words",
  "why": "one sentence explaining the correct option, max 25 words"}]}
Write 5 questions on different key facts (who, what, when, how many, why). 4 short options each (max 10 words),
only one correct, wrong options must be clearly wrong according to the sources but believable to a novice.
"answer" is the index of the correct option. Never ask about the answer's wording or the sources themselves.
Write the questions in the answer's language."""

STOP = set("""a an the of in on at to for from by with and or but is are was were be been being it its this that
these those as which who whom what when where why how than then there their they them he she his her you your
not no do does did has have had will would can could should may might into over under about after before
also more most such very""".split())


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def norm(s: str) -> str:
    """Lowercase, unify quotes and dashes, keep letters/digits of any script, collapse spaces."""
    s = (s or "").lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"(?<=\d),(?=\d)", "", s)
    return re.sub(r"[^\w]+", " ", s).strip()


def words(s: str) -> list[str]:
    return [w for w in norm(s).split() if (len(w) > 2 or w.isdigit()) and w not in STOP]


def quote_span(quote: str, passage: str) -> tuple[int, int] | None:
    """Where the quote sits in the passage (case/punctuation-insensitive), else None.

    An exact match wins. Otherwise the quote's words must appear, in order, inside a window of the passage
    no more than 1.5x the quote's length (tolerates a dropped comma or a reworded article, not paraphrase)."""
    q = norm(quote)
    if len(q.split()) < 3:
        return None
    raw = passage or ""
    m = re.search(r"\W+".join(re.escape(w) for w in q.split()), raw, re.I)
    if m:
        return m.start(), m.end()
    toks = [(t.group(0).lower().replace(",", ""), t.start(), t.end()) for t in re.finditer(r"\d[\d,]*\d|\w+", raw)]
    qw = q.split()
    limit = int(len(qw) * 1.5) + 1
    for i, (w, a, _) in enumerate(toks):
        if w != qw[0]:
            continue
        j, k = 0, i
        while k < len(toks) and k - i < limit and j < len(qw):
            if toks[k][0] == qw[j]:
                j += 1
            k += 1
        if j == len(qw):
            return a, toks[k - 1][2]
    return None


def option_backed(option: str, passage: str) -> bool:
    """The correct option must be backed by its passage: all its numbers appear there and most of its key words."""
    if digits(option) and not number_in(option, passage):
        return False
    ws = words(option)
    if not ws:
        return bool(digits(option))
    hay = set(norm(passage).split())
    hit = sum(1 for w in ws if w in hay or any(h.startswith(w[:5]) for h in hay if len(w) > 5))
    return hit / len(ws) >= 0.5


def shuffle(options: list[str], answer: int, key: str) -> tuple[list[str], int]:
    """Deterministic shuffle so the right option isn't always first (same question -> same order)."""
    order = list(range(len(options)))
    random.Random(zlib.crc32(key.encode("utf-8"))).shuffle(order)
    return [options[i] for i in order], order.index(answer)


def check_quiz(data: dict, texts: dict[int, str]) -> dict | None:
    """Validate a model quiz against the passages. None if fewer than MIN_QUESTIONS survive."""
    if not isinstance(data, dict) or not isinstance(data.get("questions"), list):
        return None
    out, dropped, seen = [], 0, set()
    for item in data["questions"]:
        if not isinstance(item, dict):
            continue
        q = uncite(str(item.get("q") or "")).strip()[:220]
        opts = [uncite(str(o)).strip()[:120] for o in (item.get("options") or []) if str(o).strip()]
        try:
            ans, n = int(item.get("answer", 0)), int(item.get("cite"))
        except (TypeError, ValueError):
            dropped += 1
            continue
        if not q or norm(q) in seen or not 3 <= len(opts) <= 4 or len({norm(o) for o in opts}) != len(opts) \
                or not 0 <= ans < len(opts) or n not in texts:
            dropped += 1
            continue
        quote = str(item.get("quote") or "").strip().strip('"“”')
        span = quote_span(quote, texts[n])
        if not span or not option_backed(opts[ans], texts[n]):
            dropped += 1
            continue
        seen.add(norm(q))
        options, answer = shuffle(opts, ans, q)
        a, b = span
        out.append({"q": q, "options": options, "answer": answer, "cite": n,
                    "quote": texts[n][a:b], "why": uncite(str(item.get("why") or "")).strip()[:220]})
        if len(out) >= MAX_QUESTIONS:
            break
    if len(out) < MIN_QUESTIONS:
        return None
    return {"questions": out, "dropped": dropped}


# --------------------------------------------------------------------------- no-model fallback
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w])")


def _fmt(v: float, like: str) -> str:
    if "." in like:
        dec = len(like.split(".")[1])
        return f"{v:.{dec}f}"
    v = int(round(v))
    return f"{v:,}" if "," in like else str(v)


def distractors(value: str, pool: list[str]) -> list[str]:
    """Three plausible wrong numbers: other numbers of the same kind from the sources, else nearby values."""
    x = float(value.replace(",", ""))
    is_year = re.fullmatch(r"1[0-9]{3}|20[0-9]{2}", value) is not None
    same = []
    for p in pool:
        y = float(p.replace(",", ""))
        if p == value or p in same or y == x:
            continue
        if is_year and re.fullmatch(r"1[0-9]{3}|20[0-9]{2}", p) and abs(y - x) <= 60:
            same.append(p)
        elif not is_year and x and 0.2 <= y / x <= 5 and ("." in p) == ("." in value):
            same.append(p)
    out = same[:3]
    steps = [-3, 4, -7, 9, 12] if is_year else [0.5, 2, 1.5, 0.75, 3]
    for st in steps:
        if len(out) >= 3:
            break
        c = str(int(x + st)) if is_year else _fmt(x * st, value)
        if c != value and c not in out and float(c.replace(",", "")) > 0:
            out.append(c)
    return out[:3]


def extractive_quiz(answer: str, texts: dict[int, str]) -> dict:
    """Fill-in-the-blank questions from numbers in cited sentences that also appear in the cited passage."""
    text = prose(answer)
    sents = [s.strip() for s in re.split(r"(?<=[.!?।。])\s+|\n+", text) if len(s.strip()) > 20]
    pool = list(dict.fromkeys(m.group(1) for t in texts.values() for m in NUM.finditer(t)))
    out, used = [], set()
    for s in sents:
        cites = [int(n) for n in CITE.findall(s) if int(n) in texts]
        plain = re.sub(r"^[#>*\-\s\d.]+(?=[A-Za-z])", "", uncite(s)).replace("**", "").strip()
        if not cites or not plain:
            continue
        for m in NUM.finditer(plain):
            val = m.group(1)
            n = cites[0]
            if val in used or len(val.replace(",", "")) < 2 or not number_in(val, texts[n]):
                continue
            wrong = distractors(val, pool)
            if len(wrong) < 3:
                continue
            q = plain[:m.start()] + "____" + plain[m.end():]
            options, answer_i = shuffle([val] + wrong, 0, q)
            passage = texts[n]
            quote = ""
            hit = re.search(r"(?<![\d,])" + r",?".join(re.escape(c) for c in val.replace(",", "")) + r"(?![\d])", passage)
            if hit:
                dot = passage.rfind(". ", 0, hit.start())
                e = passage.find(". ", hit.end())
                quote = passage[dot + 2 if dot >= 0 else 0:(e + 1 if e >= 0 else len(passage))][:240].strip()
            out.append({"q": f"Fill in the blank: {q}", "options": options, "answer": answer_i, "cite": n,
                        "quote": quote, "why": ""})
            used.add(val)
            break
        if len(out) >= MAX_QUESTIONS:
            break
    return {"questions": out, "dropped": 0}


async def quiz(engine, turn: dict) -> dict:
    srcs = source_texts(turn, limit=10)
    texts = {s["n"]: s["text"] for s in srcs}
    sources = [{"n": s["n"], "title": s["title"], "domain": s["domain"], "url": s["url"]} for s in srcs]
    result, model = None, None
    if engine.nv.enabled and texts and turn.get("answer"):
        block = "\n\n".join(f"[{s['n']}] {s['title']}\n{s['text']}" for s in srcs)
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"QUESTION: {turn['question']}\n\nANSWER:\n{turn['answer'][:3000]}\n\nSOURCES:\n{block}"}]
        s = engine.s
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(engine.nv.chat(msgs, model=m, temperature=0.3, max_tokens=1400), 45)
            except Exception as e:
                log.warning("quiz failed on %s: %r", m, e)
                continue
            result = check_quiz(_json_from(raw), texts)
            if result:
                model = served_by(engine.nv, m)
                break
    mode = "nvidia" if result else "extractive"
    if not result:
        result = extractive_quiz(turn.get("answer", ""), texts)
    used = {q["cite"] for q in result["questions"]}
    note = ""
    if mode == "extractive":
        note = ("Fill-in-the-blank questions built in code from the answer's cited numbers (NVIDIA model unavailable)."
                if result["questions"] else "Not enough checkable facts in this answer for a quiz yet.")
    return result | {"question": turn.get("question", ""), "sources": [x for x in sources if x["n"] in used],
                     "mode": mode, "model": model, "note": note}
