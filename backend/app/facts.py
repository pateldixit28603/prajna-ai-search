"""Fact card: a Wikidata infobox for the entity an answer is about, checked against the answer.

   stored answer ──► candidate entities: the Wikidata items of the Wikipedia pages the answer read
                     (falls back to a Wikipedia search for the question when there are none)
                 ──► NVIDIA Nemotron Rerank 8B picks the entity the question is about
                     ("label: description" of each candidate vs the question; word overlap without NVIDIA)
                 ──► Wikidata (CC0) statements for a curated set of properties: founded, born, CEO,
                     headquarters, population, elevation, developer, license, ... each with its
                     reference (the source Wikidata cites) and its "as of" date
                 ──► code checks the answer against the card: dates and numbers the answer gives
                     for founded / born / launched / population / height / ... are marked
                     "matches Wikidata" or "differs from Wikidata" (answer says X, Wikidata says Y).

Chatbots give a number with no source. The card shows the structured record, which statement has a
reference, how old the figure is, and whether the answer agrees with it.
Plain JSON calls, no model generation, so it fits the 512 MB plan; cached on the stored turn.
"""
from __future__ import annotations

import datetime as dt
import logging
import re
import time
from urllib.parse import quote

import httpx

from .codeblocks import prose
from .sources.base import domain_of, err_label, polite_get

log = logging.getLogger("prajna.facts")

WD_API = "https://www.wikidata.org/w/api.php"
WP_API = "https://en.wikipedia.org/w/api.php"
QID = re.compile(r"^Q[1-9]\d{0,10}$")
MAX_CANDIDATES = 5
MAX_VALUES = 3
MIN_FACTS = 2

# (property, label, max values, kind)  kind: entity | time | quantity | string | url | coord
# Order = display order. "series" quantities keep only the latest value (by "point in time").
PROPS: list[tuple[str, str, int, str]] = [
    ("P31", "Instance of", 3, "entity"),
    ("P569", "Born", 1, "time"),
    ("P19", "Place of birth", 1, "entity"),
    ("P570", "Died", 1, "time"),
    ("P20", "Place of death", 1, "entity"),
    ("P27", "Citizenship", 2, "entity"),
    ("P106", "Occupation", 3, "entity"),
    ("P69", "Educated at", 3, "entity"),
    ("P571", "Founded", 1, "time"),
    ("P112", "Founded by", 4, "entity"),
    ("P169", "CEO", 1, "entity"),
    ("P159", "Headquarters", 1, "entity"),
    ("P452", "Industry", 2, "entity"),
    ("P1128", "Employees", 1, "series"),
    ("P2139", "Revenue", 1, "series"),
    ("P414", "Stock exchange", 2, "entity"),
    ("P36", "Capital", 1, "entity"),
    ("P35", "Head of state", 1, "entity"),
    ("P6", "Head of government", 1, "entity"),
    ("P1082", "Population", 1, "series"),
    ("P2046", "Area", 1, "quantity"),
    ("P2044", "Elevation", 1, "quantity"),
    ("P2048", "Height", 1, "quantity"),
    ("P37", "Official language", 3, "entity"),
    ("P38", "Currency", 1, "entity"),
    ("P17", "Country", 1, "entity"),
    ("P131", "Located in", 1, "entity"),
    ("P625", "Coordinates", 1, "coord"),
    ("P84", "Architect", 2, "entity"),
    ("P149", "Architectural style", 2, "entity"),
    ("P61", "Discoverer or inventor", 3, "entity"),
    ("P575", "Discovered", 1, "time"),
    ("P50", "Author", 3, "entity"),
    ("P123", "Publisher", 1, "entity"),
    ("P178", "Developer", 3, "entity"),
    ("P277", "Written in", 3, "entity"),
    ("P275", "License", 2, "entity"),
    ("P348", "Latest version", 1, "string"),
    ("P577", "First released", 1, "time"),
    ("P619", "Launch date", 1, "time"),
    ("P137", "Operator", 2, "entity"),
    ("P2130", "Cost", 1, "quantity"),
    ("P576", "Dissolved", 1, "time"),
    ("P166", "Awards", 3, "entity"),
]
PROP_LABEL = {p: label for p, label, _, _ in PROPS}

# well-known units: (symbol, is_prefix)
UNITS = {
    "Q11573": ("m", False), "Q828224": ("km", False), "Q712226": ("km²", False), "Q25343": ("m²", False),
    "Q3710": ("ft", False), "Q11570": ("kg", False), "Q174728": ("cm", False), "Q35852": ("ha", False),
    "Q4917": ("US$", True), "Q4916": ("€", True), "Q25224": ("£", True), "Q8146": ("¥", True),
    "Q80524": ("₹", True), "Q39099": ("CN¥", True),
}

# answer cross-check: which words introduce the fact, and how close a number must be to count as a match
CHECKS: dict[str, tuple[str, str, float]] = {
    "P571": (r"found(?:ed|ing)|establish(?:ed|ment)|formed|incorporated|set up|started|creat(?:ed|ion)|built|inception|construct(?:ed|ion)|commission(?:ed)?", "year", 0),
    "P569": (r"born|birth", "year", 0),
    "P570": (r"died|death|passed away|killed|assassinated", "year", 0),
    "P577": (r"released|release|published|launched|introduced|debuted|first version", "year", 0),
    "P619": (r"launch(?:ed)?|lift(?:ed)? off|blast(?:ed)? off", "year", 0),
    "P575": (r"discover(?:ed|y)", "year", 0),
    "P576": (r"dissolved|defunct|shut down|closed|disbanded|ceased", "year", 0),
    "P1082": (r"population|inhabitants|residents|people live", "number", 0.15),
    "P1128": (r"employ(?:ees|s|ed)?|staff|workforce|workers", "number", 0.15),
    "P2044": (r"elevation|above sea level|tall|high|height|summit", "number", 0.02),
    "P2048": (r"height|tall|high", "number", 0.03),
    "P2046": (r"area|square|km²|sq", "number", 0.03),
    "P2139": (r"revenue|sales|turnover", "number", 0.15),
}
_MULT = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12, "lakh": 1e5, "crore": 1e7}
_NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?:\s*(thousand|million|billion|trillion|lakh|crore)\b)?", re.I)
_CITE = re.compile(r"\[\d+\]")
_WORD = re.compile(r"[a-z0-9]+")
_STOP = set("the a an of and or in on at to for is was are were what who when where how why which did does do "
            "tell me about explain history its it this that with from by as be".split())


# ------------------------------------------------------------------------------------------ formatting
def fmt_time(v: dict) -> tuple[str, int | None]:
    """Wikidata time value -> ("5 April 1993", 1993). Negative years are BC."""
    m = re.match(r"([+-])(\d+)-(\d\d)-(\d\d)", v.get("time") or "")
    if not m:
        return "", None
    sign, y, mo, d = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
    p = int(v.get("precision") or 9)
    year = -y if sign == "-" else y
    era = " BC" if sign == "-" else ""
    if p >= 11 and mo and d:
        return f"{d} {dt.date(2000, mo, 1):%B} {y}{era}", year
    if p == 10 and mo:
        return f"{dt.date(2000, mo, 1):%B} {y}{era}", year
    if p == 8:
        return f"{y - y % 10}s{era}", year
    if p <= 7:
        c = (y - 1) // 100 + 1
        suf = "th" if 10 <= c % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(c % 10, "th")
        return f"{c}{suf} century{era}", year
    return f"{y}{era}", year


def fmt_number(x: float) -> str:
    a = abs(x)
    for word, n in (("trillion", 1e12), ("billion", 1e9), ("million", 1e6)):
        if a >= n:
            s = f"{x / n:.2f}".rstrip("0").rstrip(".")
            return f"{s} {word}"
    if x == int(x):
        return f"{int(x):,}"
    return f"{x:,.2f}".rstrip("0").rstrip(".")


def fmt_quantity(v: dict, labels: dict[str, str]) -> tuple[str, float | None]:
    try:
        amount = float(v.get("amount"))
    except (TypeError, ValueError):
        return "", None
    unit = (v.get("unit") or "1").rsplit("/", 1)[-1]
    num = fmt_number(amount)
    if unit == "1":
        return num, amount
    sym, prefix = UNITS.get(unit, (labels.get(unit, ""), False))
    if not sym:
        return num, amount
    return (f"{sym}{num}" if prefix else f"{num} {sym}"), amount


def commons_thumb(filename: str, width: int = 360) -> str:
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{quote(filename.replace(' ', '_'))}?width={width}"


# ------------------------------------------------------------------------------------------ statements
def best_statements(claims: list[dict]) -> list[dict]:
    """Preferred rank if any, else normal; current values (no end time) before ended ones."""
    claims = [c for c in claims if c.get("rank") != "deprecated" and (c.get("mainsnak") or {}).get("snaktype") == "value"]
    pref = [c for c in claims if c.get("rank") == "preferred"]
    out = pref or claims
    current = [c for c in out if "P582" not in (c.get("qualifiers") or {})]
    return current or out


def _qual_time(c: dict, pid: str) -> tuple[str, int | None, str]:
    for q in (c.get("qualifiers") or {}).get(pid, []):
        dv = (q.get("datavalue") or {}).get("value")
        if isinstance(dv, dict) and dv.get("time"):
            text, year = fmt_time(dv)
            return text, year, dv["time"]
    return "", None, ""


def reference(c: dict) -> tuple[dict | None, list[str]]:
    """The first real reference of a statement. 'imported from Wikimedia project' (P143) does not count."""
    for ref in c.get("references") or []:
        snaks = ref.get("snaks") or {}
        url = next(((s.get("datavalue") or {}).get("value") for s in snaks.get("P854", []) if s.get("datavalue")), None)
        stated = next((((s.get("datavalue") or {}).get("value") or {}).get("id") for s in snaks.get("P248", [])
                       if s.get("datavalue")), None)
        if url or stated:
            return {"url": url, "stated_in": stated}, [stated] if stated else []
    return None, []


def entity_ids_needed(claims: dict) -> set[str]:
    ids: set[str] = set()
    for pid, _, n, kind in PROPS:
        for c in best_statements(claims.get(pid, []))[: max(n, 6)]:
            v = c["mainsnak"]["datavalue"]["value"]
            if kind == "entity" and isinstance(v, dict) and v.get("id"):
                ids.add(v["id"])
            if kind in ("quantity", "series") and isinstance(v, dict):
                u = (v.get("unit") or "1").rsplit("/", 1)[-1]
                if u != "1" and u not in UNITS:
                    ids.add(u)
            _, stated = reference(c)
            ids.update(stated)
    return {i for i in ids if QID.match(i)}


def extract_facts(claims: dict, labels: dict[str, str]) -> list[dict]:
    facts = []
    for pid, label, n, kind in PROPS:
        stmts = best_statements(claims.get(pid, []))
        if not stmts:
            continue
        if kind == "series":                   # latest figure wins
            stmts = sorted(stmts, key=lambda c: _qual_time(c, "P585")[2] or "", reverse=True)[:1]
        elif kind == "time" and pid in ("P577", "P571", "P575", "P619"):    # earliest date wins
            def _year(c: dict) -> int:
                y = fmt_time(c["mainsnak"]["datavalue"]["value"])[1]
                return y if y is not None else 10 ** 6
            stmts = sorted(stmts, key=_year)
        values, refs, raw = [], [], []
        for c in stmts:
            v = c["mainsnak"]["datavalue"]["value"]
            item: dict = {}
            if kind == "entity":
                qid = (v or {}).get("id") if isinstance(v, dict) else None
                name = labels.get(qid or "")
                if not name:
                    continue                    # no English label: skip rather than show a bare Q-number
                item = {"text": name, "qid": qid, "url": f"https://www.wikidata.org/wiki/{qid}"}
            elif kind == "time":
                text, year = fmt_time(v)
                if not text:
                    continue
                item = {"text": text}
                raw.append(year)
            elif kind in ("quantity", "series"):
                text, amount = fmt_quantity(v, labels)
                if not text:
                    continue
                item = {"text": text}
                raw.append(amount)
            elif kind == "coord":
                lat, lon = v.get("latitude"), v.get("longitude")
                if lat is None or lon is None:
                    continue
                item = {"text": f"{abs(lat):.4f}° {'N' if lat >= 0 else 'S'}, {abs(lon):.4f}° {'E' if lon >= 0 else 'W'}",
                        "url": f"https://www.openstreetmap.org/?mlat={lat:.5f}&mlon={lon:.5f}#map=12/{lat:.4f}/{lon:.4f}"}
            elif kind == "string":
                if not isinstance(v, str) or not v.strip():
                    continue
                item = {"text": v.strip()[:80]}
            if not item:
                continue
            values.append(item)
            r, _ = reference(c)
            if r:
                refs.append(r)
            if len(values) >= n:
                break
        if not values:
            continue
        more = max(0, len(stmts) - len(values)) if kind == "entity" else 0
        as_of = _qual_time(stmts[0], "P585")[0] if kind == "series" else ""
        ref = None
        if refs:
            r = refs[0]
            if r.get("url"):
                ref = {"label": labels.get(r.get("stated_in") or "") or domain_of(r["url"]), "url": r["url"]}
            elif r.get("stated_in"):
                ref = {"label": labels.get(r["stated_in"]) or r["stated_in"],
                       "url": f"https://www.wikidata.org/wiki/{r['stated_in']}"}
        facts.append({"pid": pid, "label": label, "values": values, "more": more, "as_of": as_of,
                      "ref": ref, "referenced": bool(refs), "raw": [x for x in raw if x is not None],
                      "kind": "number" if kind in ("quantity", "series") else kind, "check": None})
    return facts


# ------------------------------------------------------------------------------------------ answer check
def _sentences(answer: str) -> list[str]:
    text = _CITE.sub("", prose(answer or ""))
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def _years_near(sentence: str, kw: re.Pattern) -> list[int]:
    out = []
    kws = [m.start() for m in kw.finditer(sentence)]
    if not kws:
        return out
    this_year = dt.date.today().year
    for m in re.finditer(r"(?<![\d,.$€£₹])(\d{3,4})(?:\s*(BC|BCE)\b)?(?!\d|,\d|\.\d|\s*%)", sentence):
        y = int(m.group(1))
        if m.group(2):
            y = -y
        elif not (500 <= y <= this_year + 1):
            continue
        if min(abs(m.start() - k) for k in kws) <= 80:
            out.append(y)
    return out


def _numbers_near(sentence: str, kw: re.Pattern) -> list[tuple[float, str]]:
    kws = [m.start() for m in kw.finditer(sentence)]
    if not kws:
        return []
    out = []
    for m in _NUM.finditer(sentence):
        whole, frac, word = m.group(1), m.group(2), m.group(3)
        if not word and "," not in whole and len(whole) == 4 and 1000 <= int(whole) <= 2100 and not frac:
            continue                           # a bare year, not a quantity
        x = float(whole.replace(",", "") + ("." + frac if frac else ""))
        x *= _MULT.get((word or "").lower(), 1)
        if x < 10 and not word:
            continue
        if min(abs(m.start() - k) for k in kws) <= 80:
            out.append((x, m.group(0).strip()))
    return out


def check_answer(answer: str, facts: list[dict]) -> dict:
    """Mark each checkable fact as 'match' / 'differs' with the answer, in place. Returns counts."""
    sents = _sentences(answer)
    counts = {"match": 0, "differs": 0}
    for f in facts:
        rule = CHECKS.get(f["pid"])
        if not rule or not f["raw"]:
            continue
        kw = re.compile(r"\b(?:" + rule[0] + r")", re.I)
        kind, tol = rule[1], rule[2]
        said: list[str] = []
        status = None
        for s in sents:
            if kind == "year":
                ys = _years_near(s, kw)
                if any(y in f["raw"] for y in ys):
                    status = "match"
                    break
                said += [f"{-y} BC" if y < 0 else str(y) for y in ys]
            else:
                ns = _numbers_near(s, kw)
                if any(abs(x - r) <= tol * abs(r) for x, _ in ns for r in f["raw"] if r):
                    status = "match"
                    break
                said += [t for _, t in ns]
        if status is None and said:
            status = "differs"
        if status:
            f["check"] = {"status": status, "answer_says": said[0] if status == "differs" else None}
            counts[status] += 1
    return counts


# ------------------------------------------------------------------------------------------ picking
def _tokens(s: str) -> set[str]:
    return {w for w in _WORD.findall((s or "").lower()) if w not in _STOP and len(w) > 1}


def lexical_score(question: str, answer: str, label: str, description: str) -> float:
    lab = _tokens(label)
    if not lab:
        return 0.0
    q, a = _tokens(question), _tokens(answer[:400])
    return len(lab & q) / len(lab) * 2 + len(lab & a) / len(lab) * 0.5 + len(_tokens(description) & q) * 0.1


def mentioned(question: str, answer: str, label: str) -> bool:
    lab = _tokens(label)
    hay = _tokens(question) | _tokens(answer[:600])
    return bool(lab) and len(lab & hay) / len(lab) >= 0.5


class FactsService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 12.0):
        self.http, self.timeout = http, timeout
        self.headers = {"User-Agent": user_agent}

    async def _get(self, url: str, **params) -> dict:
        params.setdefault("format", "json")
        r = await polite_get(self.http, url, params, self.headers, self.timeout)
        return r.json()

    async def _search_wikipedia(self, question: str) -> list[str]:
        j = await self._get(WP_API, action="query", formatversion="2", generator="search", gsrsearch=question[:250],
                            gsrlimit="4", prop="pageprops", ppprop="wikibase_item")
        pages = sorted((j.get("query") or {}).get("pages", []), key=lambda p: p.get("index", 99))
        return [(p.get("pageprops") or {}).get("wikibase_item") for p in pages if (p.get("pageprops") or {}).get("wikibase_item")]

    async def _labels(self, ids: list[str]) -> dict[str, str]:
        out: dict[str, str] = {}
        for i in range(0, len(ids), 50):
            j = await self._get(WD_API, action="wbgetentities", ids="|".join(ids[i:i + 50]), props="labels",
                                languages="en", languagefallback="1")
            for qid, e in (j.get("entities") or {}).items():
                lab = ((e.get("labels") or {}).get("en") or {}).get("value")
                if lab:
                    out[qid] = lab
        return out

    async def card(self, nv, rerank_model: str, question: str, answer: str, sources: list[dict]) -> dict:
        t0 = time.perf_counter()
        warnings: list[str] = []
        qids: list[str] = []
        for s in sources:
            q = ((s.get("extra") or {}).get("wikidata") or "")
            if QID.match(q) and q not in qids:
                qids.append(q)
        origin = "sources"
        if not qids:
            origin = "search"
            try:
                qids = [q for q in await self._search_wikipedia(question) if QID.match(q)]
            except Exception as e:
                warnings.append(f"wikipedia ({err_label(e)})")
        qids = qids[:MAX_CANDIDATES]
        base = {"entity": None, "facts": [], "check": None, "picked_by": None, "warnings": warnings,
                "source": "Wikidata (CC0)"}
        if not qids:
            return base | {"note": "No Wikidata item found for this question.", "ms": _ms(t0)}

        j = await self._get(WD_API, action="wbgetentities", ids="|".join(qids), props="labels|descriptions",
                            languages="en", languagefallback="1")
        cands = []
        for i, q in enumerate(qids):
            e = (j.get("entities") or {}).get(q) or {}
            label = ((e.get("labels") or {}).get("en") or {}).get("value")
            if not label:
                continue
            desc = ((e.get("descriptions") or {}).get("en") or {}).get("value", "")
            cands.append({"id": q, "label": label, "description": desc, "order": i,
                          "lexical": lexical_score(question, answer, label, desc)})
        if not cands:
            return base | {"note": "No Wikidata item found for this question.", "ms": _ms(t0)}

        mode = "lexical"
        if nv is not None and nv.enabled and len(cands) > 1:
            try:
                scores = await nv.rerank(question, [f"{c['label']}: {c['description']}" for c in cands])
                for c, s in zip(cands, scores):
                    c["score"] = round(s, 3)
                mode = "nvidia"
            except Exception as e:
                log.warning("facts rerank failed: %s", e)
                warnings.append(f"rerank ({err_label(e)})")
        if mode == "nvidia":
            # the reranker decides, but only among entities the question or answer actually names
            named = [c for c in cands if mentioned(question, answer, c["label"])] or cands
            best = max(named, key=lambda c: (c["score"], -c["order"]))
        else:
            best = max(cands, key=lambda c: (c["lexical"], -c["order"]))
        if not mentioned(question, answer, best["label"]):
            return base | {"note": "This question isn't about one specific thing, so there is no fact card.",
                           "picked_by": _picked(mode, rerank_model, cands, best["id"], origin), "ms": _ms(t0)}

        e = ((await self._get(WD_API, action="wbgetentities", ids=best["id"], props="labels|descriptions|claims|sitelinks/urls",
                              languages="en", languagefallback="1", sitefilter="enwiki")).get("entities") or {}).get(best["id"]) or {}
        claims = e.get("claims") or {}
        labels = {}
        need = sorted(entity_ids_needed(claims))
        if need:
            try:
                labels = await self._labels(need)
            except Exception as ex:
                warnings.append(f"wikidata labels ({err_label(ex)})")
        facts = extract_facts(claims, labels)

        def first(pid: str):
            st = best_statements(claims.get(pid, []))
            return st[0]["mainsnak"]["datavalue"]["value"] if st else None

        img = first("P18") or first("P154")
        site = first("P856")
        entity = {
            "id": best["id"], "label": best["label"], "description": best["description"],
            "url": f"https://www.wikidata.org/wiki/{best['id']}",
            "wikipedia": (((e.get("sitelinks") or {}).get("enwiki") or {}).get("url")),
            "image": commons_thumb(img) if isinstance(img, str) else None,
            "image_page": f"https://commons.wikimedia.org/wiki/File:{quote(img.replace(' ', '_'))}" if isinstance(img, str) else None,
            "website": site if isinstance(site, str) else None,
        }
        picked = _picked(mode, rerank_model, cands, best["id"], origin)
        if len(facts) < MIN_FACTS:
            return base | {"entity": entity, "facts": facts, "picked_by": picked,
                           "note": "Wikidata has too few facts on this item for a card.", "ms": _ms(t0)}
        counts = check_answer(answer, facts)
        for f in facts:
            f.pop("raw", None)
        n_ref = sum(f["referenced"] for f in facts)
        return base | {
            "entity": entity, "facts": facts, "picked_by": picked,
            "check": counts | {"checked": counts["match"] + counts["differs"]},
            "referenced": n_ref, "note": "", "ms": _ms(t0),
        }


def _picked(mode: str, model: str, cands: list[dict], chosen: str, origin: str) -> dict:
    return {"mode": mode, "model": model if mode == "nvidia" else None, "origin": origin, "chosen": chosen,
            "candidates": [{"id": c["id"], "label": c["label"], "description": c["description"],
                            "score": c.get("score")} for c in cands]}


def _ms(t0: float) -> int:
    return int((time.perf_counter() - t0) * 1000)
