"""Perspective map: how six language editions of Wikipedia describe the same topic.

   topic ──► find the article (English Wikipedia search, or the topic's own language edition)
         ──► interlanguage links: the same article in English, Chinese, Hindi, Spanish, Arabic, Russian
         ──► the lead section of each edition, in its own language
         ──► code: which editions have the article, how long each lead is, which years each one mentions
         ──► NVIDIA Nemotron Lightning (Bolt as backup) reads all leads in ONE call and writes, in English:
             what every edition agrees on, what each edition emphasises or adds, and where they differ,
             quoting each edition in its original language
         ──► code checks every quote against that edition's text ("quote found" / "not found")

No other search engine shows this: one topic, six editions written by six different communities,
side by side, with the differences pointed out and the original words quoted.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
import unicodedata

import httpx

from .nvidia import served_by

from . import lang as L
from .sources.base import clean_text, err_label, polite_get

log = logging.getLogger("prajna.perspectives")

EDITIONS = ["en", "zh", "hi", "es", "ar", "ru"]
LEAD_CHARS = 2400
MODEL_CHARS = 1500
MAX_DIFFS = 5

SYSTEM = """You compare how different language editions of Wikipedia describe the SAME topic.
You get the lead section of each edition, labelled by language code ([en], [zh], [hi], [es], [ar], [ru]).
Write everything in English, except "quote", which must be copied EXACTLY from that edition's text in its original language (max 25 words).
Return ONLY compact JSON:
{"common": ["a fact every or most editions state, with the editions that state it, like [en][ru][hi]"],
 "editions": {"<code>": {"emphasis": "what this edition foregrounds (max 20 words)", "unique": ["a fact only this edition gives (max 20 words)"]}},
 "differences": [{"aspect": "short name of what differs (e.g. Founding date, Who is credited, Tone on X)",
                  "views": [{"lang": "<code>", "says": "English paraphrase of what this edition says (max 25 words)", "quote": "exact original words"}]}]}
Rules: 2-5 common facts. 1-3 unique facts per edition (empty list if none). 0-5 differences, each with views from at least 2 editions that really say different things (different dates, numbers, names, framing or emphasis). Use ONLY the texts; never add your own knowledge. Do not invent differences."""

_YEAR = re.compile(r"(?<!\d)(1[0-9]{3}|20[0-9]{2})(?!\d)")
_TAG = re.compile(r"\[([a-z]{2})\]")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[\"'“”‘’«»「」『』《》()\[\]]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def quote_found(quote: str, text: str) -> bool:
    q = norm(quote).strip(" .,;:…،。")
    if len(q) < 4:
        return False
    t = norm(text)
    if q in t:
        return True
    parts = [p.strip() for p in re.split(r"\s*…\s*|\.\.\.", q) if len(p.strip()) >= 4]   # "a … b" quotes
    return len(parts) > 1 and all(p in t for p in parts)


def years_of(text: str) -> list[int]:
    seen: list[int] = []
    for m in _YEAR.finditer(text or ""):
        y = int(m.group(1))
        if y not in seen:
            seen.append(y)
    return seen


def year_matrix(editions: list[dict]) -> list[dict]:
    """Years mentioned in the leads, with which editions mention each one (only years 2+ editions differ on)."""
    have = [e for e in editions if e["exists"]]
    allyears = sorted({y for e in have for y in e["years"]})
    rows = []
    for y in allyears:
        langs = [e["lang"] for e in have if y in e["years"]]
        rows.append({"year": y, "langs": langs, "all": len(langs) == len(have)})
    # keep it readable: shared years first, then the rest, max 14
    rows.sort(key=lambda r: (-len(r["langs"]), r["year"]))
    return sorted(rows[:14], key=lambda r: r["year"])


def _json_from(text: str) -> dict:
    """The JSON object in a model reply. A reply cut off by the token limit (six editions with quotes can run long)
    or with a stray trailing comma is salvaged: it is closed after its last complete item."""
    start = (text or "").find("{")
    if start < 0:
        return {}
    body = text[start:]
    end = body.rfind("}")
    for cand in ([body[:end + 1]] if end >= 0 else []):
        try:
            out = json.loads(cand)
            return out if isinstance(out, dict) else {}
        except json.JSONDecodeError:
            pass
    return repair_json(body)


def repair_json(body: str, tries: int = 60) -> dict:
    """Close a truncated JSON object after its last complete item (strings, brackets and escapes are tracked)."""
    stack, in_str, esc, cuts = [], False, False, []
    for i, ch in enumerate(body):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "{[":
            stack.append("}" if ch == "{" else "]")
        elif ch in "}]":
            if not stack:
                break
            stack.pop()
            cuts.append((i + 1, "".join(reversed(stack))))
            if not stack:
                break
        elif ch == ",":
            cuts.append((i, "".join(reversed(stack))))
    for pos, closing in reversed(cuts[-tries:]):
        try:
            out = json.loads(re.sub(r",\s*$", "", body[:pos]) + closing)
            if isinstance(out, dict):
                return out
        except json.JSONDecodeError:
            continue
    return {}


def parse_map(raw: str, editions: list[dict]) -> dict | None:
    data = _json_from(raw)
    if not isinstance(data.get("common"), list) and not isinstance(data.get("differences"), list):
        return None
    text_of = {e["lang"]: e["intro"] for e in editions if e["exists"]}
    common = []
    for c in (data.get("common") or [])[:6]:
        if not isinstance(c, str) or not c.strip():
            continue
        langs = [x for x in dict.fromkeys(_TAG.findall(c)) if x in text_of]
        common.append({"text": _TAG.sub("", c).strip().rstrip(" ,;"), "langs": langs})
    per: dict[str, dict] = {}
    for code, v in (data.get("editions") or {}).items():
        if code in text_of and isinstance(v, dict):
            per[code] = {"emphasis": str(v.get("emphasis") or "").strip()[:200],
                         "unique": [str(u).strip()[:220] for u in (v.get("unique") or []) if str(u).strip()][:3]}
    diffs = []
    for d in (data.get("differences") or []):
        if not isinstance(d, dict):
            continue
        views, seen = [], set()
        for v in d.get("views") or []:
            if not isinstance(v, dict) or v.get("lang") not in text_of or v["lang"] in seen:
                continue
            seen.add(v["lang"])
            q = str(v.get("quote") or "").strip()[:300]
            views.append({"lang": v["lang"], "says": str(v.get("says") or "").strip()[:260], "quote": q,
                          "quote_found": quote_found(q, text_of[v["lang"]]) if q else False})
        if len(views) >= 2 and str(d.get("aspect") or "").strip():
            diffs.append({"aspect": str(d["aspect"]).strip()[:80], "views": views})
        if len(diffs) >= MAX_DIFFS:
            break
    return {"common": common, "per_edition": per, "differences": diffs}


class PerspectiveService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.http, self.timeout = http, timeout
        self.headers = {"User-Agent": user_agent}

    async def _q(self, lang: str, **params) -> dict:
        params |= {"action": "query", "format": "json", "formatversion": "2"}
        r = await polite_get(self.http, f"https://{lang}.wikipedia.org/w/api.php", params, self.headers, self.timeout)
        return r.json()

    async def find(self, topic: str, lang: str) -> tuple[str, str, dict[str, str]] | None:
        """Best article for the topic in `lang`: (lang, title, {other_lang: title})."""
        j = await self._q(lang, generator="search", gsrsearch=topic[:200], gsrlimit="3", prop="langlinks|pageprops",
                          lllimit="max")
        pages = sorted((j.get("query") or {}).get("pages", []), key=lambda p: p.get("index", 99))
        pages = [p for p in pages if "disambiguation" not in (p.get("pageprops") or {})]
        if not pages:
            return None
        p = pages[0]
        links = {ll["lang"]: ll.get("title") or ll.get("*") for ll in p.get("langlinks") or [] if ll.get("lang") in EDITIONS}
        return lang, p["title"], links

    async def lead(self, lang: str, title: str) -> dict:
        j = await self._q(lang, titles=title, prop="extracts|info", exintro="1", explaintext="1",
                          exchars=str(LEAD_CHARS), inprop="url", redirects="1")
        pages = (j.get("query") or {}).get("pages", [])
        p = pages[0] if pages else {}
        if p.get("missing"):
            return {"exists": False}
        text = clean_text(p.get("extract"))
        return {"exists": bool(text), "title": p.get("title") or title, "intro": text,
                "url": p.get("fullurl") or f"https://{lang}.wikipedia.org/wiki/{title.replace(' ', '_')}",
                "length": p.get("length")}

    async def build(self, engine, topic: str) -> dict:
        t0 = time.perf_counter()
        warnings: list[str] = []
        topic = topic.strip()
        base = L.detect_language(topic)
        base = base if base in EDITIONS else "en"
        found = None
        for lang in dict.fromkeys([base, "en"]):
            try:
                found = await self.find(topic, lang)
            except Exception as e:
                warnings.append(f"{lang}.wikipedia ({err_label(e)})")
            if found:
                break
        if not found:
            if len(warnings) == len(dict.fromkeys([base, "en"])):
                raise RuntimeError("Wikipedia is unreachable right now")
            return {"topic": topic, "editions": [], "found": False, "warnings": warnings,
                    "note": "No Wikipedia article matches this topic. Try a more specific name.", "ms": _ms(t0)}
        home, home_title, links = found
        titles = {home: home_title} | {k: v for k, v in links.items() if k != home}
        leads = await asyncio.gather(*(self.lead(lang, titles[lang]) for lang in EDITIONS if lang in titles),
                                     return_exceptions=True)
        got = dict(zip([lang for lang in EDITIONS if lang in titles], leads))
        editions = []
        for lang in EDITIONS:
            info = got.get(lang)
            meta = {"lang": lang, "label": L.LANGUAGES[lang]["label"] if lang in L.LANGUAGES else lang,
                    "dir": L.LANGUAGES.get(lang, {}).get("dir", "ltr")}
            if isinstance(info, Exception):
                warnings.append(f"{lang}.wikipedia ({err_label(info)})")
                info = {"exists": False, "error": True}
            if not info or not info.get("exists"):
                editions.append(meta | {"exists": False, "title": titles.get(lang), "intro": "", "chars": 0, "years": [],
                                        "url": None, "error": bool(info and info.get("error"))})
                continue
            editions.append(meta | {"exists": True, "title": info["title"], "intro": info["intro"], "url": info["url"],
                                    "chars": len(info["intro"]), "article_bytes": info.get("length"),
                                    "years": years_of(info["intro"])})
        have = [e for e in editions if e["exists"]]
        t1 = time.perf_counter()
        result = {"topic": topic, "found": True, "title": home_title, "home": home, "editions": editions,
                  "years": year_matrix(editions), "common": [], "per_edition": {}, "differences": [],
                  "model": None, "nvidia": False, "warnings": warnings, "note": ""}
        if len(have) < 2:
            result["note"] = "Only one language edition has this article, so there is nothing to compare."
        elif engine.nv.enabled:
            texts = "\n\n".join(f"[{e['lang']}] {e['title']}\n{e['intro'][:MODEL_CHARS]}" for e in have)
            msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"TOPIC: {topic}\n\n{texts}"}]
            s = engine.s
            # main, backup, then a spare: a model that only stands in for one already tried is skipped, so with
            # Bolt down at NVIDIA a failed Lightning reply is retried on Nemotron 3 Ultra, not on Lightning again
            models, serving = [], set()
            for m in [s.llm_model, s.llm_backup_model, *(getattr(s, "llm_spare_models", []) or [])[:1]]:
                real = served_by(engine.nv, m) if m else None
                if m and real not in serving:
                    serving.add(real)
                    models.append(m)
            for model in models:
                try:
                    raw = await asyncio.wait_for(engine.nv.chat(msgs, model=model, temperature=0.1, max_tokens=2400), 60)
                except Exception as e:
                    log.warning("perspectives failed on %s: %r", model, e)
                    continue
                parsed = parse_map(raw, editions)
                if parsed:
                    result |= parsed | {"model": served_by(engine.nv, model), "nvidia": True}
                    break
                log.warning("perspectives reply unusable on %s: %.200s", model, raw)
            if not result["nvidia"]:
                result["note"] = "The NVIDIA model is unavailable right now, so only the editions themselves are shown."
        else:
            result["note"] = "The NVIDIA model is unavailable, so only the editions themselves are shown."
        for e in editions:      # leads go to the browser trimmed (the model saw them in full)
            e["intro"] = e["intro"][:LEAD_CHARS]
        diffs = result["differences"]
        result["stats"] = {"editions": len(have), "differences": len(diffs),
                           "quotes": sum(len(d["views"]) for d in diffs),
                           "quotes_found": sum(v["quote_found"] for d in diffs for v in d["views"])}
        result["timings"] = {"wikipedia": round(t1 - t0, 2), "model": round(time.perf_counter() - t1, 2)}
        result["ms"] = _ms(t0)
        return result


def _ms(t0: float) -> int:
    return int((time.perf_counter() - t0) * 1000)
