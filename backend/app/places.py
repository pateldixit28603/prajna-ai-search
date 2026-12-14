"""Places map: every real place an answer names, pinned on a map, each tied to the sentence (and source) that names it.

   stored answer ──► NVIDIA Nemotron 3.5 Bolt (Lightning as backup) lists the places the answer names:
                     the exact words used in the answer, an English lookup name, the country, and why it matters
                 ──► code keeps a place only if those exact words really are in the answer (no invented places)
                 ──► Wikipedia search (CC BY-SA) for each place returns a few candidate pages with coordinates
                 ──► NVIDIA Nemotron Rerank 8B picks the right page when a name is ambiguous
                     ("Paris, France" vs "Paris, Texas", read against the sentence that names it)
                 ──► code: sanity-checks coordinates, computes distances (haversine) and the span,
                     and links every pin to the sentence that names it and that sentence's [n] sources

Without NVIDIA, places are taken from the answer's Wikipedia sources and from "in/at/near <Name>" phrases,
and the first search hit with coordinates is used. The map itself is drawn in the browser from
OpenStreetMap tiles; the server only returns JSON, so this fits the 512 MB plan.
"""
from __future__ import annotations

import asyncio
import json
import logging
import math
import re
import time

import httpx

from .nvidia import served_by
from .codeblocks import prose
from .infographic import CITE, uncite
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.places")

WP_API = "https://en.wikipedia.org/w/api.php"
MAX_PLACES = 8
MAX_HITS = 4

SYSTEM = """You find the real geographic places named in an ANSWER: countries, states, cities, towns, regions,
landmarks, buildings, monuments, mountains, rivers, lakes, seas, islands, parks, sites, campuses.
Not people, companies, organisations, products, events, books or abstract things.
Return ONLY compact JSON:
{"places": [{"name": "the place exactly as written in the answer", "en": "its usual English name",
  "country": "country it is in (English), or empty for a country/sea/continent", "why": "why it matters in the answer, max 8 words, English"}]}
Include the main subject when it is a place (a building, monument or site counts, e.g. "Taj Mahal").
List at most 8 places, most important first. "name" must be copied character for character from the ANSWER.
If the answer names no places, return {"places": []}."""

STOP_NAMES = {"the", "a", "an", "this", "that", "it", "he", "she", "they", "we", "you", "i", "in", "at", "on",
              "january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
              "november", "december", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"}
PREP = re.compile(r"\b(?:in|at|near|from|to|across|outside|inside|around|between)\s+"
                  r"((?:the\s+)?[A-Z][\w'’-]+(?:\s+(?:of|de|del|la|le|upon|on)\s+[A-Z][\w'’-]+|\s+[A-Z][\w'’-]+){0,3})")


# ------------------------------------------------------------------------------------------ helpers
def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def _norm(s: str) -> str:
    s = (s or "").lower().replace("’", "'")
    return re.sub(r"[^\w']+", " ", s).strip()


def _tokens(s: str) -> set[str]:
    return {w for w in _norm(s).split() if len(w) > 2 and w not in STOP_NAMES}


def sentences(answer: str) -> list[str]:
    text = prose(answer or "")
    return [s.strip() for s in re.split(r"(?<=[.!?।。])\s+|\n+", text) if s.strip()]


def find_name(name: str, text: str) -> int:
    """Index of `name` in `text` as a whole word/phrase (case-insensitive), else -1."""
    name = (name or "").strip()
    if len(name) < 2:
        return -1
    pat = r"\s+".join(re.escape(w) for w in name.split())
    m = re.search(r"(?<![\w])" + pat + r"(?![\w])", text or "", re.I)
    return m.start() if m else -1


def mentions(answer: str, name: str, limit: int = 2) -> list[dict]:
    """The answer sentences that name the place, with their [n] citations."""
    out = []
    for s in sentences(answer):
        if find_name(name, uncite(s)) < 0 and find_name(name, s) < 0:
            continue
        cites = list(dict.fromkeys(int(n) for n in CITE.findall(s)))
        text = re.sub(r"^[#>*\-\s]+", "", uncite(s)).replace("**", "").strip()
        out.append({"text": text[:240] + ("…" if len(text) > 240 else ""), "cites": cites})
        if len(out) >= limit:
            break
    return out


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * math.asin(min(1.0, math.sqrt(h)))


def valid_coord(lat, lon) -> bool:
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError):
        return False
    return -90 <= lat <= 90 and -180 <= lon <= 180 and not (lat == 0 and lon == 0)


# ------------------------------------------------------------------------------------------ candidates
def check_candidates(data: dict, answer: str) -> tuple[list[dict], int]:
    """Keep model places whose exact words are in the answer; dedupe; order by first mention."""
    if not isinstance(data, dict) or not isinstance(data.get("places"), list):
        return [], 0
    text = prose(answer or "")
    out, dropped, seen = [], 0, set()
    for p in data["places"]:
        if not isinstance(p, dict):
            continue
        name = str(p.get("name") or "").strip().strip("\"'“”")[:80]
        en = str(p.get("en") or name).strip()[:80] or name
        if not name or _norm(name) in STOP_NAMES:
            dropped += 1
            continue
        at = find_name(name, text)
        if at < 0:
            dropped += 1                     # the model named a place the answer doesn't
            continue
        key = _norm(en)
        if key in seen:
            continue
        seen.add(key)
        out.append({"name": name, "en": en, "country": str(p.get("country") or "").strip()[:60],
                    "why": uncite(str(p.get("why") or "")).strip()[:80], "at": at})
        if len(out) >= MAX_PLACES:
            break
    return sorted(out, key=lambda c: c["at"]), dropped


def fallback_candidates(answer: str, sources: list[dict]) -> list[dict]:
    """No model: Wikipedia source titles the answer names, then "in/at/near <Name>" phrases."""
    text = prose(answer or "")
    out, seen = [], set()

    def add(name: str):
        name = re.sub(r"^the\s+", "", name.strip(" .,'’"), flags=re.I)
        key = _norm(name)
        if not key or key in seen or key in STOP_NAMES or len(key) < 3:
            return
        at = find_name(name, text)
        if at < 0:
            return
        seen.add(key)
        out.append({"name": name, "en": name, "country": "", "why": "", "at": at})

    for s in sources or []:
        if (s.get("source") or "").startswith("wiki") or "wikipedia.org" in (s.get("url") or ""):
            add(re.sub(r"\s*\(.*?\)\s*$", "", s.get("title") or ""))
    for m in PREP.finditer(uncite(text)):
        add(m.group(1))
    return sorted(out, key=lambda c: c["at"])[:MAX_PLACES]


def merge_missed(cands: list[dict], answer: str, sources: list[dict]) -> list[dict]:
    """Small models sometimes skip the subject itself ("The Taj Mahal is a mausoleum in Agra" -> only Agra).
    Wikipedia source titles the answer names but the model left out are added as strict candidates: they are
    kept only if Wikipedia files a page with coordinates under exactly that name (so people and things drop out)."""
    have = {_norm(c["en"]) for c in cands} | {_norm(c["name"]) for c in cands}
    extra = [c | {"strict": True} for c in fallback_candidates(answer, sources)
             if _norm(c["en"]) not in have and any((s.get("source") or "").startswith("wiki") or "wikipedia.org" in (s.get("url") or "")
                                                   for s in sources if _norm(re.sub(r"\s*\(.*?\)\s*$", "", s.get("title") or "")) == _norm(c["en"]))]
    return sorted(cands + extra, key=lambda c: c["at"])[:MAX_PLACES]


def title_matches(title: str, cand: dict) -> bool:
    """The page must be about the named place: it shares a real word with the English or the answer's name."""
    t = _tokens(re.sub(r"\(.*?\)", "", title))
    return bool(t & (_tokens(cand["en"]) | _tokens(cand["name"])))


def _base(title: str) -> str:
    return _norm(re.sub(r"\(.*?\)", "", title or ""))


def pick_hit(hits: list[dict], cand: dict, scores: list[float] | None = None,
             avoid: set[str] | frozenset = frozenset()) -> dict | None:
    """The best page with coordinates. The page Wikipedia itself files under the place's exact name wins
    (a direct title lookup, redirects followed); otherwise the highest rerank score if given, else search order.
    The title must match the place, and a page that is exactly ANOTHER named place's page is never used
    (the Taj Mahal must not land on the "Agra" pin just because the model wrote "Taj Mahal, Agra")."""
    own = {_norm(cand["en"]), _norm(cand["name"])}
    ok = [h for h in hits if valid_coord(h.get("lat"), h.get("lon")) and title_matches(h.get("title", ""), cand)
          and not (_base(h.get("title", "")) in avoid and _base(h.get("title", "")) not in own)]
    if not ok:
        return None
    direct = [h for h in ok if h.get("exact")]
    if direct:
        return direct[0]
    if scores is not None:
        by = {h["title"]: s for h, s in zip(hits, scores)}
        return max(ok, key=lambda h: (by.get(h["title"], -1e9), -h.get("index", 99)))
    exact = [h for h in ok if _norm(re.sub(r"\(.*?\)", "", h["title"])) == _norm(cand["en"])]
    return (exact or ok)[0]


def parse_search(j: dict) -> list[dict]:
    pages = sorted(((j or {}).get("query") or {}).get("pages", []), key=lambda p: p.get("index", 99))
    hits = []
    for p in pages:
        co = [c for c in (p.get("coordinates") or []) if (c.get("globe") or "earth") == "earth"]
        c = co[0] if co else {}
        if p.get("missing") or "disambiguation" in (p.get("pageprops") or {}):
            continue
        hits.append({"title": p.get("title", ""), "index": p.get("index", 99), "description": p.get("description", ""),
                     "lat": c.get("lat"), "lon": c.get("lon"),
                     "qid": (p.get("pageprops") or {}).get("wikibase_item"),
                     "thumb": (p.get("thumbnail") or {}).get("source")})
    return hits


# ------------------------------------------------------------------------------------------ service
class PlacesService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.http, self.timeout = http, timeout
        self.headers = {"User-Agent": user_agent}
        self.sem = asyncio.Semaphore(4)

    async def _search(self, q: str) -> list[dict]:
        params = {"action": "query", "format": "json", "formatversion": "2", "generator": "search",
                  "gsrsearch": q[:200], "gsrlimit": str(MAX_HITS), "gsrnamespace": "0",
                  "prop": "coordinates|pageprops|description|pageimages", "coprimary": "primary",
                  "ppprop": "wikibase_item", "piprop": "thumbnail", "pithumbsize": "160"}
        async with self.sem:
            r = await polite_get(self.http, WP_API, params, self.headers, self.timeout)
        return parse_search(r.json())

    async def _lookup(self, title: str) -> list[dict]:
        """The page Wikipedia files under exactly this name (redirects followed, disambiguation pages skipped)."""
        params = {"action": "query", "format": "json", "formatversion": "2", "titles": title[:200], "redirects": "1",
                  "prop": "coordinates|pageprops|description|pageimages", "coprimary": "primary",
                  "ppprop": "wikibase_item|disambiguation", "piprop": "thumbnail", "pithumbsize": "160"}
        async with self.sem:
            r = await polite_get(self.http, WP_API, params, self.headers, self.timeout)
        return [h | {"index": 0, "exact": True} for h in parse_search(r.json())]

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
                    log.warning("places extraction failed on %s: %r", m, e)
                    continue
                data = _json_from(raw)
                if isinstance(data.get("places"), list):
                    cands, dropped = check_candidates(data, answer)
                    return merge_missed(cands, answer, turn.get("sources") or []), dropped, "nvidia", served_by(nv, m)
        return fallback_candidates(answer, turn.get("sources") or []), 0, "lexical", None

    async def _resolve(self, nv, cand: dict, answer: str, warnings: list[str],
                       avoid: frozenset = frozenset()) -> tuple[dict | None, bool]:
        q = cand["en"] + (f" {cand['country']}" if cand["country"] and _norm(cand["country"]) not in _norm(cand["en"]) else "")
        try:
            exact, hits = await asyncio.gather(self._lookup(cand["en"]), self._search(q), return_exceptions=True)
            if isinstance(hits, Exception) and isinstance(exact, Exception):
                raise hits
            exact = [] if isinstance(exact, Exception) else exact
            hits = [] if isinstance(hits, Exception) else hits
            if not any(valid_coord(h["lat"], h["lon"]) for h in exact + hits) and q != cand["en"]:
                hits = await self._search(cand["en"])
        except Exception as e:
            warnings.append(f"wikipedia ({err_label(e)})")
            return None, False
        titles = {h["title"] for h in exact}
        hits = exact + [h for h in hits if h["title"] not in titles]
        direct = pick_hit(exact, cand, avoid=avoid) if exact else None
        if direct or cand.get("strict"):
            return direct, False
        with_coords = [h for h in hits if valid_coord(h["lat"], h["lon"]) and title_matches(h["title"], cand)]
        if nv is not None and nv.enabled and len(with_coords) > 1:
            ment = mentions(answer, cand["name"], 1)
            query = f"{cand['en']}{', ' + cand['country'] if cand['country'] else ''}. " + (ment[0]["text"] if ment else "")
            try:
                scores = await nv.rerank(query, [f"{h['title']}: {h['description']}" for h in hits])
                return pick_hit(hits, cand, scores, avoid), True
            except Exception as e:
                log.warning("places rerank failed: %s", e)
                warnings.append(f"rerank ({err_label(e)})")
        return pick_hit(hits, cand, avoid=avoid), False

    async def places(self, engine, turn: dict) -> dict:
        t0 = time.perf_counter()
        warnings: list[str] = []
        answer = turn.get("answer") or ""
        cands, dropped, mode, model = await self._candidates(engine, turn)
        nv = getattr(engine, "nv", None)
        names = {_norm(c["en"]) for c in cands} | {_norm(c["name"]) for c in cands}
        resolved = await asyncio.gather(*(self._resolve(nv, c, answer, warnings,
                                                        frozenset(names - {_norm(c["en"]), _norm(c["name"])}))
                                          for c in cands))
        out, seen, reranked, unmatched, missing = [], set(), False, 0, []
        for cand, (hit, rr) in zip(cands, resolved):
            if not hit and cand.get("strict"):
                continue                     # a source title that isn't a place: quietly left out
            if not hit:
                unmatched += 1
                missing.append(cand["name"])
                continue
            if hit["title"] in seen:
                continue
            seen.add(hit["title"])
            reranked = reranked or rr
            lat, lon = round(float(hit["lat"]), 5), round(float(hit["lon"]), 5)
            out.append({
                "name": cand["name"], "title": hit["title"], "description": hit.get("description", ""),
                "why": cand["why"], "country": cand["country"], "lat": lat, "lon": lon,
                "url": "https://en.wikipedia.org/wiki/" + hit["title"].replace(" ", "_"),
                "wikidata": f"https://www.wikidata.org/wiki/{hit['qid']}" if hit.get("qid") else None,
                "osm": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=11/{lat}/{lon}",
                "thumb": hit.get("thumb"), "mentions": mentions(answer, cand["name"]),
            })
        for i, p in enumerate(out):
            p["n"] = i + 1
            p["km_from_first"] = round(haversine_km((out[0]["lat"], out[0]["lon"]), (p["lat"], p["lon"]))) if i else 0
        span = max((haversine_km((a["lat"], a["lon"]), (b["lat"], b["lon"])) for a in out for b in out), default=0)
        cited = sorted({n for p in out for m in p["mentions"] for n in m["cites"]})
        srcs = [{"n": s["n"], "title": s.get("title", ""), "url": s.get("url", ""), "domain": s.get("domain", "")}
                for s in turn.get("sources") or [] if s.get("n") in cited]
        note = ""
        if not out:
            note = "This answer doesn't name any places that can be put on a map."
        elif mode == "lexical":
            note = "Places were found with simple text rules because the NVIDIA model is unavailable, so some may be missing."
        return {"places": out, "dropped": dropped, "unmatched": unmatched, "unmatched_names": missing,
                "candidates": [c["name"] for c in cands], "span_km": round(span),
                "mode": mode, "model": model, "rerank": engine.s.rerank_model if reranked else None,
                "sources": srcs, "question": turn.get("question", ""), "note": note,
                "warnings": sorted(set(warnings)), "ms": int((time.perf_counter() - t0) * 1000),
                "attribution": "Coordinates: Wikipedia (CC BY-SA). Map tiles: © OpenStreetMap contributors."}
