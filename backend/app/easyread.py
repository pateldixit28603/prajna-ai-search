"""Easy read: the same answer in plain words, with every sentence traced back to the answer and its sources.

   stored answer ──► split into numbered sentences, each with the [n] citations it carries
                 ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) rewrites them in short sentences and everyday
                     words for the chosen level, and says which answer sentence(s) each new sentence comes from
                 ──► code checks every new sentence before you see it:
                       a number that is not in the answer     -> removed (the model must not compute or invent)
                       a name that is not in the answer       -> removed
                       no answer sentence it can be traced to -> removed
                 ──► NVIDIA Nemotron Rerank 8B reads every new sentence against every answer sentence: when another
                     answer sentence matches far better than the ones the model named, the trace is corrected, and
                     its strength (plus shared words) is the "trace" score shown on hover
                 ──► each new sentence inherits the [n] citations of the sentences it comes from, so the plain
                     version stays as checkable as the original; answer sentences left out are listed
                 ──► reading level before and after is computed in code (Flesch-Kincaid grade, words per sentence,
                     share of long words), for English text

Without NVIDIA the answer's long sentences are split and their brackets removed in code, and the result says so.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re

from .citecheck import answer_sentences, sigmoid
from .pipeline import retrieval_reason
from .coverage import terms
from .infographic import NUMBER
from .lang import LANGUAGES, detect_language
from .nvidia import served_by

log = logging.getLogger("prajna.easyread")

LEVELS = {
    "simple": {"label": "Simple", "who": "a 12-year-old, or an adult still learning the language",
               "max_words": 15, "target": 7},
    "child": {"label": "For a child", "who": "an 8-year-old child", "max_words": 10, "target": 4},
}
MAX_OUT = 45                 # new sentences kept at most
TRACED = 0.45                # trace score from which a sentence counts as clearly traced
ABS_SHIFT = 2.5              # Rerank 8B logit -2.5 -> strength 0.5 (as in the citation check)
BETTER_BY = 2.0              # another answer sentence this many logits better than the named ones is added to the trace

SYSTEM = """You rewrite an answer so that {who} can read it easily. Aim for US school grade {target} or lower.
Rules:
- Split every long sentence into two or three short ones (at most {max_words} words each). Never copy an answer
  sentence as it is unless it is already short and simple.
- Use everyday words. Replace a hard word with a simple one when the meaning stays the same ("began" not
  "commenced", "chips" not "semiconductors" when that is what is meant); keep a technical name when there is no
  simple word for it.
- Keep every fact, number, date and name exactly as the ANSWER gives it. Do NOT add any fact, number, name, example
  or opinion that is not in the ANSWER, and do not calculate anything new.
- You may leave out a detail that is too hard, but keep the main points, in the same order.
- Write in {language}.
- For every sentence you write, list the numbers of the ANSWER sentences it comes from.
Example. ANSWER: "1. The Amazon River, which flows through Peru, Colombia and Brazil, discharges more water than any
other river in the world." -> {{"sentences": [{{"text": "The Amazon is a river.", "from": [1]}}, {{"text": "It flows
through Peru, Colombia and Brazil.", "from": [1]}}, {{"text": "No other river in the world carries more water.",
"from": [1]}}]}}
Return ONLY compact JSON: {{"sentences": [{{"text": "...", "from": [1]}}, ...]}}"""

_OBJ = re.compile(r'\{\s*"text"\s*:\s*"((?:[^"\\]|\\.)*)"\s*,\s*"from"\s*:\s*\[([^\]]*)\]\s*\}')
_SPLIT = re.compile(r"(?<=[.!?।。！？])\s+")
_NAME = re.compile(r"\b[A-Z][\w'’-]*[A-Za-z]")
_VOWELS = re.compile(r"[aeiouy]+")


# ---------------------------------------------------------------- reading level (English)

def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|[^laeiouy]ed|[^laeiouy]e)$", lambda m: m.group(0)[0], w)
    w = re.sub(r"^y", "", w)
    return max(1, len(_VOWELS.findall(w)))


def band(grade: float) -> str:
    return ("Easy" if grade <= 6 else "Plain" if grade <= 9 else "Fairly hard" if grade <= 12 else "Hard")


def readability(sentences: list[str], lang: str) -> dict:
    """Words, words per sentence and, for English, Flesch-Kincaid grade, share of long words (3+ syllables), band."""
    sents = [s for s in sentences if s and s.strip()]
    words = [w for s in sents for w in s.split() if re.search(r"[^\W\d_]", w)]
    n_s, n_w = len(sents), len(words)
    out = {"sentences": n_s, "words": n_w, "words_per_sentence": round(n_w / n_s, 1) if n_s else 0.0,
           "grade": None, "band": None, "long_words_pct": None}
    if lang != "en" or not n_w:
        return out
    syl = [syllables(w) for w in words]
    grade = 0.39 * n_w / n_s + 11.8 * sum(syl) / n_w - 15.59
    grade = round(max(0.0, min(18.0, grade)), 1)
    return out | {"grade": grade, "band": band(grade),
                  "long_words_pct": round(100 * sum(1 for x in syl if x >= 3) / n_w)}


# ---------------------------------------------------------------- checks

def norm_num(x: str) -> str:
    x = x.replace(",", "").rstrip(".")
    return x[:-2] if x.endswith(".0") else x


def numbers(text: str) -> set[str]:
    return {norm_num(m) for m in NUMBER.findall(text or "")}


def new_names(text: str, source: str) -> list[str]:
    """Capitalised words (not the first word) that never appear in the source text."""
    low = (source or "").lower()
    out = []
    for m in _NAME.finditer(text or ""):
        if m.start() == 0 or (m.start() >= 2 and text[m.start() - 2] in ".!?:"):
            continue                                   # sentence starts are capitalised anyway
        w = re.sub(r"['’]s?$", "", m.group(0))
        forms = {w.lower(), w.lower()[:-1] if w.lower().endswith("s") and len(w) > 3 else w.lower()}
        if w != "I" and not any(f in low for f in forms):
            out.append(w)
    return out


def lex_share(text: str, source: str) -> float:
    t = terms(text)
    return round(len(t & terms(source)) / len(t), 3) if t else 0.0


def parse_sentences(raw: str) -> list[dict]:
    """The model's {"sentences": [...]} — or every complete {"text", "from"} object of a cut-off reply."""
    m = re.search(r"\{.*\}", raw or "", re.S)
    if m:
        try:
            got = json.loads(m.group(0)).get("sentences")
            if isinstance(got, list):
                return [x for x in got if isinstance(x, dict)]
        except (json.JSONDecodeError, AttributeError):
            pass
    out = []
    for t, f in _OBJ.findall(raw or ""):
        try:
            out.append({"text": json.loads(f'"{t}"'), "from": [int(x) for x in re.findall(r"\d+", f)]})
        except (json.JSONDecodeError, ValueError):
            continue
    return out


def check(raw: list[dict], original: list[dict], logits: list[list[float] | None] | None = None) -> tuple[list[dict], list[dict]]:
    """Validate the model's sentences against the answer. Returns (kept, removed with reasons).
    `from` in the model's reply is 1-based; in the result it is 0-based. logits[j] = Rerank 8B logits of new
    sentence j (after basic cleaning, in input order) against every original sentence, or None."""
    whole = " ".join(o["text"] for o in original)
    whole_nums = numbers(whole)
    kept, removed = [], []
    for j, x in enumerate(raw[:MAX_OUT]):
        text = re.sub(r"\s+", " ", str(x.get("text") or "")).strip()
        text = re.sub(r"\[\d{1,2}\]", "", text).strip()
        if len(text) < 3:
            continue
        frm = []
        for v in x.get("from") or []:
            try:
                k = int(v) - 1
            except (TypeError, ValueError):
                continue
            if 0 <= k < len(original) and k not in frm:
                frm.append(k)
        lg = logits[j] if logits and j < len(logits) else None
        # numbers: every number must be in the answer; pull in the sentence that holds it
        missing = []
        for num in numbers(text):
            if any(num in numbers(original[k]["text"]) for k in frm):
                continue
            hit = next((k for k, o in enumerate(original) if num in numbers(o["text"])), None)
            if hit is None or num not in whole_nums:
                missing.append(num)
            else:
                frm.append(hit)
        if missing:
            removed.append({"text": text, "reason": f"has a number that is not in the answer ({', '.join(missing[:3])})"})
            continue
        names = new_names(text, whole)
        if names:
            removed.append({"text": text, "reason": f"names something the answer doesn't ({', '.join(names[:3])})"})
            continue
        # trace: the reranker's best match, if far better than the named sentences, joins the trace
        if lg and frm:
            best = max(range(len(original)), key=lambda k: lg[k] if k < len(lg) else float("-inf"))
            named = max((lg[k] for k in frm if k < len(lg)), default=float("-inf"))
            if best not in frm and lg[best] - named >= BETTER_BY:
                frm.append(best)
        if not frm:                                    # no usable trace from the model: find one, or drop
            share = [lex_share(text, o["text"]) for o in original]
            k = max(range(len(original)), key=lambda i: share[i]) if original else -1
            if lg and k >= 0 and share[k] < 0.3:       # a strong reranker match with some shared words also counts
                b = max(range(len(original)), key=lambda i: lg[i] if i < len(lg) else float("-inf"))
                if b < len(lg) and lg[b] >= -1.0 and share[b] >= 0.15:
                    k = b
                    share[k] = 0.3
            if k < 0 or share[k] < 0.3:
                removed.append({"text": text, "reason": "can't be traced to any sentence of the answer"})
                continue
            frm.append(k)
        frm.sort()
        src = " ".join(original[k]["text"] for k in frm)
        lx = lex_share(text, src)
        top = max((lg[k] for k in frm if k < len(lg)), default=None) if lg else None
        score = round(0.6 * sigmoid(top + ABS_SHIFT) + 0.4 * lx, 3) if top is not None else lx
        cites = list(dict.fromkeys(n for k in frm for n in original[k]["cites"]))
        kept.append({"i": len(kept), "text": text, "from": frm, "cites": cites, "score": score,
                     "rerank": None if top is None else round(top, 2)})
    return kept, removed


# ---------------------------------------------------------------- without NVIDIA

def plain_fallback(original: list[dict], max_words: int) -> list[dict]:
    """Code-only: drop brackets and split long sentences at ';' and ', which / , and / , but'."""
    out = []
    for k, o in enumerate(original):
        t = re.sub(r"\s*\([^)]{0,120}\)", "", o["text"]).strip()
        parts = [t]
        if len(t.split()) > max_words:
            parts = [p.strip(" ,;") for p in re.split(r";\s+|,\s+(?=(?:which|and|but|while|whereas)\s)", t) if p.strip(" ,;")]
            parts = [p[0].upper() + p[1:] for p in parts]
            parts = [p if p.endswith((".", "!", "?")) else p + "." for p in parts]
        for p in parts:
            p = re.sub(r"^(?:Which|And|But|While|Whereas)\s+", "", p)
            p = p[0].upper() + p[1:] if p else p
            if len(p) >= 3:
                out.append({"i": len(out), "text": p, "from": [k], "cites": o["cites"], "score": None, "rerank": None})
    return out


# ---------------------------------------------------------------- run

async def _rewrite(engine, original: list[dict], level: str, lang: str, warnings: list[str],
                   feedback: str = "") -> tuple[list[dict], str | None]:
    nv, s = engine.nv, engine.s
    cfg = LEVELS[level]
    language = LANGUAGES.get(lang, {}).get("name", "the language of the ANSWER")
    msgs = [{"role": "system", "content": SYSTEM.format(who=cfg["who"], max_words=cfg["max_words"], language=language, target=cfg["target"])},
            {"role": "user", "content": "ANSWER:\n" + "\n".join(f"{k + 1}. {o['text']}" for k, o in enumerate(original))
             + (f"\n\n{feedback}" if feedback else "")}]
    for m in dict.fromkeys([s.llm_model, s.llm_backup_model, s.llm_fast_model]):
        try:
            raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.4 if feedback else 0.2, max_tokens=2200), 45)
        except Exception as e:
            log.warning("easy read rewrite failed on %s: %r", m, e)
            continue
        got = parse_sentences(raw)
        if got:
            return got, served_by(nv, m)
    if not feedback:
        warnings.append("NVIDIA could not rewrite this answer right now, so Prajna only shortened its sentences in code")
    return [], None


def too_hard(raw: list[dict], before: dict, lang: str, target: int) -> float | None:
    """The grade of a rewrite that is still too hard (English only), else None."""
    if lang != "en" or before.get("grade") is None:
        return None
    g = readability([str(x.get("text") or "") for x in raw], lang)["grade"]
    return g if g is not None and g > target + 3 and g > before["grade"] - 3 else None


async def _rerank(nv, texts: list[str], original: list[dict]) -> tuple[list | None, str]:
    docs = [o["text"] for o in original]
    sem = asyncio.Semaphore(6)

    async def one(t: str):
        async with sem:
            return await asyncio.wait_for(nv.rerank(t, docs), 15)

    res = await asyncio.gather(*(one(t) for t in texts), return_exceptions=True)
    errs = [r for r in res if isinstance(r, Exception)]
    if len(errs) * 2 > len(res):
        e = errs[0]
        return None, retrieval_reason(e)
    return [None if isinstance(r, Exception) else list(r) for r in res], (f"{len(errs)} sentence(s) traced by shared words only" if errs else "")


async def easyread(engine, turn: dict, level: str = "simple") -> dict:
    level = level if level in LEVELS else "simple"
    cfg = LEVELS[level]
    answer = turn.get("answer") or ""
    original = answer_sentences(answer)
    lang = detect_language(" ".join(o["text"] for o in original)[:2000]) if original else "en"
    warnings: list[str] = []
    nv = engine.nv
    model = None
    rerank_used = False
    removed: list[dict] = []
    if original and getattr(nv, "enabled", False):
        raw, model = await _rewrite(engine, original, level, lang, warnings)
        before = readability([o["text"] for o in original], lang)
        g = too_hard(raw, before, lang, cfg["target"]) if raw else None
        if g is not None:                              # one more try, told how hard the first one still was
            again, m2 = await _rewrite(engine, original, level, lang, warnings, feedback=(
                f"Your first rewrite was still too hard (US grade {g:.0f}; the goal is grade {cfg['target']}). Write "
                f"much shorter sentences (at most {cfg['max_words']} words) and plainer words, keeping the same facts."))
            if again:
                g2 = readability([str(x.get("text") or "") for x in again], lang)["grade"]
                if g2 is not None and g2 < g:
                    raw, model = again, m2
        logits = None
        if raw:
            texts = [re.sub(r"\[\d{1,2}\]", "", str(x.get("text") or "")).strip() for x in raw[:MAX_OUT]]
            try:
                logits, note = await _rerank(nv, texts, original)
                rerank_used = logits is not None
                if not rerank_used:
                    warnings.append(f"NVIDIA reranker not used ({note}): traced by shared words only")
                elif note:
                    warnings.append(note)
            except Exception as e:                     # never fail the panel over the reranker
                log.warning("easy read rerank failed: %s", e)
                warnings.append(f"NVIDIA reranker not used ({retrieval_reason(e)}): traced by shared words only")
        sentences, removed = check(raw, original, logits) if raw else ([], [])
        if raw and not sentences:
            warnings.append("None of NVIDIA's sentences passed the checks, so Prajna only shortened the answer's sentences in code")
            model = None
    elif original:
        warnings.append("NVIDIA not configured: Prajna only shortened the answer's sentences in code")
        sentences = []
    else:
        sentences = []
    if original and not sentences:
        sentences = plain_fallback(original, cfg["max_words"])
    used = sorted({k for x in sentences for k in x["from"]})
    left_out = [k for k in range(len(original)) if k not in used]
    sources = [{"n": s["n"], "title": s.get("title") or "", "url": s.get("url") or "", "domain": s.get("domain") or ""}
               for s in (turn.get("sources") or []) if s.get("n") is not None]
    mode = "nvidia" if model and rerank_used else "partial" if model else "code"
    traced = [x for x in sentences if x["score"] is not None]
    return {
        "mode": mode, "model": model, "rerank": engine.s.rerank_model if rerank_used else None,
        "level": level, "levels": {k: v["label"] for k, v in LEVELS.items()}, "lang": lang,
        "sentences": sentences, "original": [{"i": k, "text": o["text"], "cites": o["cites"]} for k, o in enumerate(original)],
        "removed": removed, "left_out": left_out,
        "before": readability([o["text"] for o in original], lang),
        "after": readability([x["text"] for x in sentences], lang),
        "summary": {"points": len(original), "kept": len(used), "sentences": len(sentences), "removed": len(removed),
                    "traced": sum(1 for x in traced if x["score"] >= TRACED),
                    "cited": sum(1 for x in sentences if x["cites"])},
        "target_grade": cfg["target"], "threshold": TRACED, "sources": sources, "warnings": warnings,
    }
