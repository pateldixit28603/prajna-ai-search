"""Key terms: the hard words in an answer, each explained by a quote from Wikipedia, not from the model's memory.

   stored answer ──► NVIDIA Nemotron 3.5 Bolt (Lightning as backup) lists the technical or uncommon terms a
                     newcomer might not know: the exact words used in the answer, the English page name to look up,
                     the field it belongs to ("machine learning") and how the answer uses it
                 ──► code keeps a term only if those exact words really are in the answer (no invented terms)
                 ──► Wikipedia: the page filed under the term's exact name (redirects followed, so "GPU" finds
                     "Graphics processing unit") plus a search for "<term> <field>", each with its opening sentences
                 ──► NVIDIA Nemotron Rerank 8B reads the sentence in the answer that uses the term and picks the
                     right page ("Transformer" in an AI answer is the deep-learning architecture, not the electrical device)
                 ──► the definition shown is Wikipedia's own opening sentences (CC BY-SA), quoted, with a link

Without NVIDIA, terms are the answer's acronyms, **bold** words and the Wikipedia sources it names, and the page
Wikipedia files under that name is used. Only JSON leaves the server, so this fits the 512 MB plan.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time

import httpx

from .nvidia import served_by
from .codeblocks import prose
from .infographic import CITE, uncite
from .places import _norm, find_name, sentences
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.glossary")

WP_API = "https://en.wikipedia.org/w/api.php"
MAX_TERMS = 8
MAX_HITS = 4
MAX_DEF = 360

SYSTEM = """You pick the KEY TERMS in an ANSWER that a curious non-expert might not know: technical words, jargon,
acronyms, scientific or legal concepts, named methods, algorithms, technologies, historical or cultural concepts.
Skip everyday words, plain places, people's names, dates and numbers, and the exact words of the question's main subject
unless it is itself jargon. Return ONLY compact JSON:
{"terms": [{"term": "the term exactly as written in the answer", "en": "its usual English Wikipedia page name",
  "field": "the field it belongs to in this answer, 1-3 English words", "use": "how the answer uses it, max 10 words, English"}]}
List at most 8 terms, most useful first. "term" must be copied character for character from the ANSWER.
If the answer has no such terms, return {"terms": []}."""

STOP_TERMS = {"i", "a", "an", "the", "it", "ok", "us", "uk", "eu", "un", "ad", "bc", "ce", "bce", "am", "pm", "vs", "etc",
              "ii", "iii", "iv", "vi", "vii", "viii", "ix", "xi", "xii", "faq", "tl", "dr", "usa", "id"}
ACRONYM = re.compile(r"(?<![\w])([A-Z][A-Z0-9]{1,5})(?:s)?(?![\w])")
BOLD = re.compile(r"\*\*([^*\n]{2,40}?)\*\*")
JUNK_PARENS = re.compile(r"\s*\((?:[^()]*?(?:listen|pronounced|;|/[^/]+/)[^()]*?|\s*[,;]?\s*)\)")


# ------------------------------------------------------------------------------------------ helpers
def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def _words(s: str) -> set[str]:
    return {w for w in _norm(s).split() if len(w) > 1 and w not in STOP_TERMS}


def clean_extract(text: str) -> str:
    """Wikipedia's opening sentences without pronunciation brackets and empty parentheses, cut to a readable length."""
    t = JUNK_PARENS.sub("", text or "")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([,.;:])", r"\1", t)
    if len(t) > MAX_DEF:
        cut = t[:MAX_DEF]
        dot = cut.rfind(". ")
        t = (cut[:dot + 1] if dot > 120 else cut.rsplit(" ", 1)[0] + "…")
    return t


def usage(answer: str, term: str) -> dict | None:
    """The first answer sentence that uses the term, with its [n] citations."""
    for s in sentences(answer):
        if find_name(term, uncite(s)) < 0 and find_name(term, s) < 0:
            continue
        cites = list(dict.fromkeys(int(n) for n in CITE.findall(s)))
        text = re.sub(r"^[#>*\-\s]+", "", uncite(s)).replace("**", "").strip()
        return {"text": text[:240] + ("…" if len(text) > 240 else ""), "cites": cites}
    return None


# ------------------------------------------------------------------------------------------ candidates
def check_terms(data: dict, answer: str, question: str = "") -> tuple[list[dict], int]:
    """Keep model terms whose exact words are in the answer; drop dupes and everyday words; order by first use."""
    if not isinstance(data, dict) or not isinstance(data.get("terms"), list):
        return [], 0
    text = prose(answer or "")
    out, dropped, seen = [], 0, set()
    for t in data["terms"]:
        if not isinstance(t, dict):
            continue
        term = str(t.get("term") or "").strip().strip("\"'“”*`")[:60]
        en = str(t.get("en") or term).strip()[:80] or term
        if not term or _norm(term) in STOP_TERMS or len(_norm(term)) < 2 or re.fullmatch(r"[\d\s.,%-]+", term):
            dropped += 1
            continue
        at = find_name(term, text)
        if at < 0:
            dropped += 1                     # the model named a term the answer doesn't use
            continue
        key = _norm(en)
        if key in seen or _norm(term) in seen:
            continue
        seen.update({key, _norm(term)})
        out.append({"term": term, "en": en, "field": uncite(str(t.get("field") or "")).strip()[:40],
                    "use": uncite(str(t.get("use") or "")).strip()[:90], "at": at})
        if len(out) >= MAX_TERMS:
            break
    return sorted(out, key=lambda c: c["at"]), dropped


def fallback_terms(answer: str, sources: list[dict]) -> list[dict]:
    """No model: acronyms, **bold** words and the Wikipedia sources the answer names."""
    text = prose(answer or "")
    plain = uncite(text)
    out, seen = [], set()

    def add(term: str):
        term = term.strip(" .,:;'’\"")
        key = _norm(term)
        if not key or key in seen or key in STOP_TERMS or len(key) < 2:
            return
        at = find_name(term, text)
        if at < 0:
            return
        seen.add(key)
        out.append({"term": term, "en": term, "field": "", "use": "", "at": at})

    for m in ACRONYM.finditer(plain):
        add(m.group(1))
    for m in BOLD.finditer(plain):
        add(m.group(1))
    for s in sources or []:
        if (s.get("source") or "").startswith("wiki") or "wikipedia.org" in (s.get("url") or ""):
            add(re.sub(r"\s*\(.*?\)\s*$", "", s.get("title") or ""))
    return sorted(out, key=lambda c: c["at"])[:MAX_TERMS]


# ------------------------------------------------------------------------------------------ pages
def parse_pages(j: dict, exact: bool = False) -> list[dict]:
    pages = sorted(((j or {}).get("query") or {}).get("pages", []), key=lambda p: p.get("index", 99))
    hits = []
    for p in pages:
        if p.get("missing") or "disambiguation" in (p.get("pageprops") or {}):
            continue
        definition = clean_extract(p.get("extract") or "")
        if len(definition) < 25 or " may refer to" in definition[:120]:
            continue
        hits.append({"title": p.get("title", ""), "index": 0 if exact else p.get("index", 99), "exact": exact,
                     "description": p.get("description", ""), "definition": definition,
                     "qid": (p.get("pageprops") or {}).get("wikibase_item"),
                     "thumb": (p.get("thumbnail") or {}).get("source")})
    return hits


def page_matches(hit: dict, cand: dict) -> bool:
    """The page must be about the term: Wikipedia's own title for it (redirects) or a shared real word."""
    if hit.get("exact"):
        return True
    t = _words(re.sub(r"\(.*?\)", "", hit.get("title", "")))
    return bool(t & (_words(cand["en"]) | _words(cand["term"])))


def pick_page(hits: list[dict], cand: dict, scores: list[float] | None = None) -> dict | None:
    """Rerank score wins when given; otherwise a page that names the term's field, then the exact title, then search order."""
    ok = [h for h in hits if page_matches(h, cand)]
    if not ok:
        return None
    if scores is not None:
        by = {h["title"]: s for h, s in zip(hits, scores)}
        return max(ok, key=lambda h: (by.get(h["title"], -1e9), h.get("exact", False)))
    field = _words(cand.get("field", ""))
    if field:
        fit = [h for h in ok if field & _words(h["title"] + " " + h["description"])]
        if fit:
            return fit[0]
    exact = [h for h in ok if h.get("exact")]
    return (exact or ok)[0]


# ------------------------------------------------------------------------------------------ service
class GlossaryService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.http, self.timeout = http, timeout
        self.headers = {"User-Agent": user_agent}
        self.sem = asyncio.Semaphore(4)

    PROPS = {"prop": "extracts|pageprops|description|pageimages", "exintro": "1", "explaintext": "1",
             "exsentences": "2", "exlimit": "max", "ppprop": "wikibase_item|disambiguation",
             "piprop": "thumbnail", "pithumbsize": "160"}

    async def _search(self, q: str) -> list[dict]:
        params = {"action": "query", "format": "json", "formatversion": "2", "generator": "search",
                  "gsrsearch": q[:200], "gsrlimit": str(MAX_HITS), "gsrnamespace": "0"} | self.PROPS
        async with self.sem:
            r = await polite_get(self.http, WP_API, params, self.headers, self.timeout)
        return parse_pages(r.json())

    async def _lookup(self, title: str) -> list[dict]:
        params = {"action": "query", "format": "json", "formatversion": "2", "titles": title[:200],
                  "redirects": "1"} | self.PROPS
        async with self.sem:
            r = await polite_get(self.http, WP_API, params, self.headers, self.timeout)
        return parse_pages(r.json(), exact=True)

    async def _candidates(self, engine, turn: dict) -> tuple[list[dict], int, str, str | None]:
        answer = turn.get("answer") or ""
        nv = getattr(engine, "nv", None)
        if nv is not None and nv.enabled and answer:
            s = engine.s
            msgs = [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": f"QUESTION: {turn.get('question', '')}\n\nANSWER:\n{answer[:3500]}"}]
            for m in dict.fromkeys([s.llm_fast_model, s.llm_model]):
                try:
                    raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=700), 25)
                except Exception as e:
                    log.warning("glossary extraction failed on %s: %r", m, e)
                    continue
                data = _json_from(raw)
                if isinstance(data.get("terms"), list):
                    cands, dropped = check_terms(data, answer, turn.get("question", ""))
                    return cands, dropped, "nvidia", served_by(nv, m)
        return fallback_terms(answer, turn.get("sources") or []), 0, "lexical", None

    async def _resolve(self, nv, cand: dict, answer: str, warnings: list[str]) -> tuple[dict | None, bool]:
        lookups = [self._lookup(cand["en"])]
        if _norm(cand["term"]) != _norm(cand["en"]):
            lookups.append(self._lookup(cand["term"]))
        if cand["field"]:
            lookups.append(self._search(f"{cand['en']} {cand['field']}"))
        try:
            res = await asyncio.gather(*lookups, return_exceptions=True)
            if all(isinstance(r, Exception) for r in res):
                raise res[0]
        except Exception as e:
            warnings.append(f"wikipedia ({err_label(e)})")
            return None, False
        hits, seen = [], set()
        for r in res:
            for h in ([] if isinstance(r, Exception) else r):
                if h["title"] not in seen:
                    seen.add(h["title"])
                    hits.append(h)
        ok = [h for h in hits if page_matches(h, cand)]
        if nv is not None and nv.enabled and len(ok) > 1:
            use = usage(answer, cand["term"])
            query = (f"{cand['term']}" + (f" ({cand['field']})" if cand["field"] else "") + ": "
                     + (use["text"] if use else cand["use"]))
            try:
                scores = await nv.rerank(query, [f"{h['title']}: {h['description']}. {h['definition'][:300]}" for h in hits])
                return pick_page(hits, cand, scores), True
            except Exception as e:
                log.warning("glossary rerank failed: %s", e)
                warnings.append(f"rerank ({err_label(e)})")
        return pick_page(hits, cand), False

    async def glossary(self, engine, turn: dict) -> dict:
        t0 = time.perf_counter()
        warnings: list[str] = []
        answer = turn.get("answer") or ""
        cands, dropped, mode, model = await self._candidates(engine, turn)
        nv = getattr(engine, "nv", None)
        resolved = await asyncio.gather(*(self._resolve(nv, c, answer, warnings) for c in cands))
        out, seen, reranked, missing = [], set(), False, []
        for cand, (hit, rr) in zip(cands, resolved):
            if not hit:
                missing.append(cand["term"])
                continue
            if hit["title"] in seen:
                continue
            seen.add(hit["title"])
            reranked = reranked or rr
            out.append({
                "term": cand["term"], "title": hit["title"], "description": hit["description"],
                "definition": hit["definition"], "field": cand["field"], "use": cand["use"],
                "url": "https://en.wikipedia.org/wiki/" + hit["title"].replace(" ", "_"),
                "wikidata": f"https://www.wikidata.org/wiki/{hit['qid']}" if hit.get("qid") else None,
                "thumb": hit.get("thumb"), "usage": usage(answer, cand["term"]),
            })
        for i, t in enumerate(out):
            t["n"] = i + 1
        note = ""
        if not out:
            note = "This answer doesn't use any specialist terms that need explaining."
        elif mode == "lexical":
            note = "Terms were found with simple text rules because the NVIDIA model is unavailable, so some may be missing."
        return {"terms": out, "dropped": dropped, "unmatched": len(missing), "unmatched_terms": missing,
                "candidates": [c["term"] for c in cands], "mode": mode, "model": model,
                "rerank": engine.s.rerank_model if reranked else None, "question": turn.get("question", ""),
                "note": note, "warnings": sorted(set(warnings)), "ms": int((time.perf_counter() - t0) * 1000),
                "attribution": "Definitions: the opening sentences of Wikipedia articles (CC BY-SA)."}
