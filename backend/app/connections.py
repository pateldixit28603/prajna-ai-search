"""Connections: how the people, companies, places and works an answer names are linked, from Wikidata's record.

   stored answer ──► NVIDIA Nemotron 3.5 Bolt (Lightning as backup) lists the named things in the answer (people,
                     organisations, places, works, products, events): the exact words, the English page name and a
                     1-2 word kind ("company", "city")
                 ──► code keeps a name only if those exact words really are in the answer (no invented entities)
                 ──► Wikipedia finds each one's page and Wikidata item (Q-id); when a name is ambiguous, NVIDIA
                     Nemotron Rerank 8B reads the sentence that uses it and picks the right page (as for Key terms)
                 ──► Wikidata (CC0): every statement that links one of these items directly to another
                     ("Nvidia · founded by · Jensen Huang", "Taj Mahal · located in · Agra"), with its dates
                     (start / end / point in time). One small SPARQL query; the item API is the fallback.
                 ──► code ties each link to the answer sentence that names both ends (with its [n] sources), and
                     NVIDIA Rerank 8B orders the links by how much they matter to the question

The links are never written by the model: the model only names things, Wikidata supplies every edge.
Without NVIDIA, names are the answer's Wikipedia sources and capitalised names, and the panel says so.
Plain JSON calls and one short model call, so it fits the 512 MB plan; cached on the stored turn.
"""
from __future__ import annotations

import asyncio
import logging
import re
import time

import httpx

from .nvidia import served_by
from .codeblocks import prose
from .glossary import GlossaryService, _json_from
from .infographic import CITE, uncite
from .places import _norm, find_name, sentences
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.connections")

WD_API = "https://www.wikidata.org/w/api.php"
SPARQL = "https://query.wikidata.org/sparql"
QID = re.compile(r"^Q[1-9]\d{0,10}$")
PID = re.compile(r"^P[1-9]\d{0,6}$")
MAX_ENTITIES = 10
MAX_LINKS = 24

SYSTEM = """You list the NAMED THINGS in an ANSWER: people, organisations and companies, countries, cities and other
places, creative works, products and technologies with a proper name, events. Skip generic words, dates, numbers and
plain concepts. Return ONLY compact JSON:
{"entities": [{"name": "the name exactly as written in the answer", "en": "its usual English Wikipedia page name",
  "kind": "what it is in 1-2 English words, e.g. company, city, physicist, novel"}]}
List at most 10, the question's main subject first. "name" must be copied character for character from the ANSWER.
If the answer names nothing specific, return {"entities": []}."""

# Wikidata properties that are bookkeeping, not a real-world link between two things
SKIP_PROPS = {"P910", "P1151", "P1343", "P5008", "P8402", "P1424", "P3858", "P4224", "P7867", "P2184", "P1792",
              "P1464", "P1465", "P1740", "P1754", "P6104", "P5125", "P972", "P1687", "P1659", "P1889", "P460",
              "P2959", "P8989", "P6365", "P6186", "P1269", "P279"}
STOP_NAMES = {"the", "a", "an", "it", "this", "that", "these", "in", "on", "at", "of", "and", "or", "but", "he", "she",
              "they", "we", "i", "you", "his", "her", "its", "their", "after", "before", "during", "since", "when",
              "while", "however", "today", "also", "both", "first", "according", "unlike", "like", "as", "by", "for"}
CAPS = re.compile(r"(?<![\w])((?:[A-Z][\w'’.-]*[a-z0-9][\w'’.-]*|[A-Z]{2,6})"
                  r"(?:\s+(?:of|de|the|and|von|van|al|da)?\s*(?:[A-Z][\w'’.-]*|[A-Z]{2,6}|\d+)){0,3})")


# ------------------------------------------------------------------------------------------ names
def check_entities(data: dict, answer: str) -> tuple[list[dict], int]:
    """Keep model names whose exact words are in the answer; drop duplicates; order by first mention."""
    if not isinstance(data, dict) or not isinstance(data.get("entities"), list):
        return [], 0
    text = prose(answer or "")
    out, dropped, seen = [], 0, set()
    for e in data["entities"]:
        if not isinstance(e, dict):
            continue
        name = str(e.get("name") or "").strip().strip("\"'“”*`")[:80]
        en = str(e.get("en") or name).strip()[:100] or name
        if not name or _norm(name) in STOP_NAMES or len(_norm(name)) < 2 or re.fullmatch(r"[\d\s.,%-]+", name):
            dropped += 1
            continue
        at = find_name(name, text)
        if at < 0:
            dropped += 1                         # the model named something the answer doesn't
            continue
        keys = {_norm(name), _norm(en)}
        if keys & seen:
            continue
        seen |= keys
        out.append({"name": name, "en": en, "kind": uncite(str(e.get("kind") or "")).strip()[:30], "at": at})
        if len(out) >= MAX_ENTITIES:
            break
    return sorted(out, key=lambda c: c["at"]), dropped


def fallback_entities(answer: str, sources: list[dict]) -> list[dict]:
    """No model: the Wikipedia sources the answer names, then capitalised names used inside sentences."""
    text = prose(answer or "")
    out, seen = [], set()

    def add(name: str):
        name = name.strip(" .,:;'’\"")
        key = _norm(name)
        if not key or key in seen or key in STOP_NAMES or len(key) < 2:
            return
        at = find_name(name, text)
        if at < 0:
            return
        seen.add(key)
        out.append({"name": name, "en": name, "kind": "", "at": at})

    for s in sources or []:
        if (s.get("source") or "").startswith("wiki") or "wikipedia.org" in (s.get("url") or ""):
            add(re.sub(r"\s*\(.*?\)\s*$", "", s.get("title") or ""))
    for sent in sentences(answer):
        plain = re.sub(r"^[#>*\-\s]+", "", uncite(sent)).replace("**", "")
        for m in CAPS.finditer(plain):
            if m.start() == 0 and " " not in m.group(1):
                continue                          # a capitalised first word is usually just the sentence start
            first = m.group(1).split()[0].lower()
            if first in STOP_NAMES:
                continue
            add(m.group(1))
    return sorted(out, key=lambda c: c["at"])[:MAX_ENTITIES]


def both_named(answer: str, a: list[str], b: list[str]) -> dict | None:
    """The first answer sentence that names both ends of a link, with its [n] citations."""
    def has(names: list[str], s: str) -> bool:
        return any(n and (find_name(n, s) >= 0) for n in names)

    for s in sentences(answer):
        plain = uncite(s)
        if has(a, plain) and has(b, plain):
            cites = list(dict.fromkeys(int(n) for n in CITE.findall(s)))
            text = re.sub(r"^[#>*\-\s]+", "", plain).replace("**", "").strip()
            return {"text": text[:260] + ("…" if len(text) > 260 else ""), "cites": cites}
    return None


# ------------------------------------------------------------------------------------------ Wikidata links
def _year(v) -> int | None:
    m = re.match(r"^([+-]?)0*(\d{1,4})-", str(v or "").strip())
    if not m or m.group(1) == "-":
        return None
    y = int(m.group(2))
    return y if 0 < y < 2200 else None


def when_label(start: int | None, end: int | None, point: int | None) -> str:
    if start and end:
        return str(start) if start == end else f"{start}–{end}"
    if start:
        return f"since {start}"
    if end:
        return f"until {end}"
    return str(point) if point else ""


def _qid_of(uri: str) -> str:
    return str(uri or "").rsplit("/", 1)[-1]


def parse_sparql(j: dict, qids: set[str]) -> list[dict]:
    """SPARQL bindings -> links between two of our items (one per subject/property/object, dates merged)."""
    links: dict[tuple, dict] = {}
    for b in ((j or {}).get("results") or {}).get("bindings", []):
        a, o, p = _qid_of(b.get("a", {}).get("value")), _qid_of(b.get("b", {}).get("value")), \
            _qid_of(b.get("prop", {}).get("value"))
        if a not in qids or o not in qids or a == o or not PID.match(p) or p in SKIP_PROPS:
            continue
        key = (a, p, o)
        ln = links.setdefault(key, {"from": a, "to": o, "pid": p,
                                    "label": (b.get("propLabel") or {}).get("value") or p,
                                    "start": None, "end": None, "point": None})
        for k, field in (("start", "start"), ("end", "end"), ("point", "time")):
            y = _year((b.get(field) or {}).get("value"))
            if y and not ln[k]:
                ln[k] = y
    return list(links.values())


def parse_claims(entity: dict, qids: set[str]) -> list[dict]:
    """wbgetentities claims of one item -> links to our other items (fallback when SPARQL is down)."""
    out, seen = [], set()
    a = entity.get("id")
    for p, claims in (entity.get("claims") or {}).items():
        if p in SKIP_PROPS:
            continue
        for c in claims or []:
            if c.get("rank") == "deprecated":
                continue
            v = ((c.get("mainsnak") or {}).get("datavalue") or {}).get("value")
            o = v.get("id") if isinstance(v, dict) else None
            if not o or o == a or o not in qids or (p, o) in seen:
                continue
            seen.add((p, o))
            q = c.get("qualifiers") or {}

            def qy(pid: str) -> int | None:
                for s in q.get(pid) or []:
                    y = _year((((s.get("datavalue") or {}).get("value")) or {}).get("time"))
                    if y:
                        return y
                return None

            out.append({"from": a, "to": o, "pid": p, "label": p, "start": qy("P580"), "end": qy("P582"),
                        "point": qy("P585")})
    return out


def sparql_query(qids: list[str]) -> str:
    vals = " ".join(f"wd:{q}" for q in qids)
    return f"""SELECT ?a ?b ?prop ?propLabel ?start ?end ?time WHERE {{
  VALUES ?a {{ {vals} }} VALUES ?b {{ {vals} }}
  ?a ?p ?st . ?prop wikibase:claim ?p ; wikibase:statementProperty ?ps . ?st ?ps ?b .
  FILTER(?a != ?b)
  FILTER NOT EXISTS {{ ?st wikibase:rank wikibase:DeprecatedRank }}
  OPTIONAL {{ ?st pq:P580 ?start }} OPTIONAL {{ ?st pq:P582 ?end }} OPTIONAL {{ ?st pq:P585 ?time }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}} LIMIT 400"""


def rank_links(links: list[dict], scores: list[float] | None) -> list[dict]:
    """NVIDIA rerank order when given; otherwise links the answer states first, then by how central the ends are."""
    deg: dict[str, int] = {}
    for ln in links:
        deg[ln["from"]] = deg.get(ln["from"], 0) + 1
        deg[ln["to"]] = deg.get(ln["to"], 0) + 1
    if scores is not None and len(scores) == len(links):
        for ln, s in zip(links, scores):
            ln["score"] = round(float(s), 3)
        return sorted(links, key=lambda ln: (-ln["score"], not ln.get("in_answer")))
    return sorted(links, key=lambda ln: (not ln.get("in_answer"), -(deg[ln["from"]] + deg[ln["to"]])))


# ------------------------------------------------------------------------------------------ service
class ConnectionsService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.http, self.timeout, self.ua = http, timeout, user_agent
        self.headers = {"User-Agent": user_agent}
        self.pages = GlossaryService(http, user_agent, timeout)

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
                    log.warning("connections extraction failed on %s: %r", m, e)
                    continue
                data = _json_from(raw)
                if isinstance(data.get("entities"), list):
                    cands, dropped = check_entities(data, answer)
                    return cands, dropped, "nvidia", served_by(nv, m)
        return fallback_entities(answer, turn.get("sources") or []), 0, "lexical", None

    async def _sparql(self, qids: list[str]) -> list[dict]:
        r = await polite_get(self.http, SPARQL, {"query": sparql_query(qids), "format": "json"},
                             self.headers | {"Accept": "application/sparql-results+json"}, self.timeout + 8)
        return parse_sparql(r.json(), set(qids))

    async def _claims(self, qids: list[str]) -> list[dict]:
        """Fallback: each item's statements, one at a time (big items like countries are large; keep memory flat)."""
        links: list[dict] = []
        for q in qids:
            r = await polite_get(self.http, WD_API, {"action": "wbgetentities", "ids": q, "props": "claims",
                                                    "format": "json"}, self.headers, self.timeout)
            links += parse_claims(((r.json() or {}).get("entities") or {}).get(q) or {}, set(qids))
        pids = sorted({ln["pid"] for ln in links})[:50]
        if pids:
            r = await polite_get(self.http, WD_API, {"action": "wbgetentities", "ids": "|".join(pids), "props": "labels",
                                                    "languages": "en", "format": "json"}, self.headers, self.timeout)
            ents = (r.json() or {}).get("entities") or {}
            for ln in links:
                ln["label"] = (((ents.get(ln["pid"]) or {}).get("labels") or {}).get("en") or {}).get("value") or ln["pid"]
        return links

    async def _links(self, qids: list[str], warnings: list[str]) -> tuple[list[dict], str]:
        try:
            return await self._sparql(qids), "sparql"
        except Exception as e:
            log.warning("wikidata sparql failed: %r", e)
            first = err_label(e)
        try:
            return await self._claims(qids), "api"
        except Exception as e:
            warnings.append(f"wikidata ({first}, then {err_label(e)})")
            return [], "none"

    async def connections(self, engine, turn: dict) -> dict:
        t0 = time.perf_counter()
        warnings: list[str] = []
        answer = turn.get("answer") or ""
        question = turn.get("question", "")
        cands, dropped, mode, model = await self._candidates(engine, turn)
        nv = getattr(engine, "nv", None)
        resolved = await asyncio.gather(*(self.pages._resolve(
            nv, {"term": c["name"], "en": c["en"], "field": c["kind"], "use": c["kind"]}, answer, warnings)
            for c in cands))
        nodes, by_qid, missing, reranked = [], {}, [], False
        for cand, (hit, rr) in zip(cands, resolved):
            qid = (hit or {}).get("qid")
            if not hit or not qid or not QID.match(qid):
                missing.append(cand["name"])
                continue
            if qid in by_qid:
                by_qid[qid]["aliases"].append(cand["name"])
                continue
            reranked = reranked or rr
            node = {"qid": qid, "name": cand["name"], "title": hit["title"], "description": hit["description"],
                    "kind": cand["kind"], "aliases": [], "thumb": hit.get("thumb"),
                    "url": "https://en.wikipedia.org/wiki/" + hit["title"].replace(" ", "_"),
                    "wikidata": f"https://www.wikidata.org/wiki/{qid}"}
            by_qid[qid] = node
            nodes.append(node)

        links, via = [], "none"
        if len(nodes) >= 2:
            links, via = await self._links([n["qid"] for n in nodes], warnings)
        names = {n["qid"]: [n["name"], re.sub(r"\s*\(.*?\)\s*$", "", n["title"])] + n["aliases"] for n in nodes}
        for ln in links:
            ln["in_answer"] = both_named(answer, names[ln["from"]], names[ln["to"]])
            ln["when"] = when_label(ln.pop("start"), ln.pop("end"), ln.pop("point"))
            ln["url"] = f"https://www.wikidata.org/wiki/{ln['from']}#{ln['pid']}"

        scores, link_rerank = None, False
        if links and nv is not None and nv.enabled:
            label = {n["qid"]: n["title"] for n in nodes}
            docs = [f"{label[ln['from']]} {ln['label']} {label[ln['to']]}" + (f" ({ln['when']})" if ln["when"] else "")
                    for ln in links]
            try:
                scores = await nv.rerank(question or answer[:300], docs)
                link_rerank = True
            except Exception as e:
                log.warning("connections rerank failed: %s", e)
                warnings.append(f"rerank ({err_label(e)})")
        links = rank_links(links, scores)[:MAX_LINKS]

        degree = {n["qid"]: 0 for n in nodes}
        for ln in links:
            degree[ln["from"]] += 1
            degree[ln["to"]] += 1
        for i, n in enumerate(nodes):
            n["n"] = i + 1
            n["degree"] = degree[n["qid"]]
        for i, ln in enumerate(links):
            ln["n"] = i + 1

        stated = sum(1 for ln in links if ln["in_answer"])
        if len(nodes) < 2:
            note = "This answer doesn't name enough people, places or organisations to connect."
        elif not links and not warnings:
            note = "Wikidata records no direct link between the things this answer names."
        elif mode == "lexical":
            note = "Names were found with simple text rules because the NVIDIA model is unavailable, so some may be missing."
        else:
            note = ""
        return {"nodes": nodes, "links": links, "stated": stated,
                "unlinked": [n["qid"] for n in nodes if not degree[n["qid"]]],
                "dropped": dropped, "unmatched": len(missing), "unmatched_names": missing,
                "mode": mode, "model": model, "via": via,
                "rerank": engine.s.rerank_model if (reranked or link_rerank) else None,
                "link_rerank": link_rerank, "question": question, "note": note,
                "warnings": sorted(set(warnings)), "ms": int((time.perf_counter() - t0) * 1000),
                "attribution": "Links: Wikidata statements (CC0). Pages: Wikipedia (CC BY-SA)."}
