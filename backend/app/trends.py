"""Trends: the numbers behind an answer, charted over time from Wikidata's record, each point with its source.

   stored answer ──► candidate entities: the Wikidata items of the Wikipedia pages the answer read
                     (a Wikipedia search for the question when there are none)
                 ──► NVIDIA Nemotron Rerank 8B picks the entity the question is about; when the question names
                     two or three of them ("India vs China population") all of them are drawn on one chart
                 ──► Wikidata (CC0): every dated statement ("point in time") of the measures that change over time:
                     population, revenue, profit, employees, GDP, inflation, life expectancy, visitors, ...
                     each point keeps the reference Wikidata gives for it (World Bank, an annual report, a census)
                 ──► Rerank 8B orders the measures by how well they fit the question ("How big is Nvidia?" puts
                     revenue and employees first); a measure the question names always comes first
                 ──► code computes the trend (change, yearly growth, peak) and checks the answer's own numbers
                     against the record for the same year: "matches Wikidata" or "differs".

No model writes a number: every point on the chart is a Wikidata statement. Without NVIDIA the entity and the order
are chosen by word overlap, and the panel says so. Plain JSON calls, cached on the answer, so it fits the 512 MB plan.
"""
from __future__ import annotations

import datetime as dt
import logging
import re
import time

import httpx

from .facts import (QID, WD_API, WP_API, _STOP, FactsService, _picked, _tokens, fmt_number, lexical_score,
                    mentioned, reference)
from .infographic import uncite
from .places import find_name, sentences
from .sources.base import domain_of, err_label

log = logging.getLogger("prajna.trends")

MAX_CANDIDATES = 5
MAX_ENTITIES = 3
MAX_MEASURES = 6
MIN_POINTS = 3
MAX_POINTS = 240
MAX_CHECKS = 3
TOLERANCE = 0.05          # an answer's rounded figure ("about 1.4 billion") still matches

# (property, label, words that name it in a question or answer)
SERIES: list[tuple[str, str, str]] = [
    ("P1082", "Population", r"population|inhabitants|residents|people live|populous"),
    ("P2131", "GDP (nominal)", r"gdp|gross domestic product|economy|economic size"),
    ("P2132", "GDP per person", r"per capita|per person|gdp per"),
    ("P4010", "GDP (PPP)", r"ppp|purchasing power"),
    ("P2219", "GDP growth rate", r"growth rate|grew|growth"),
    ("P1279", "Inflation rate", r"inflation|prices rose|consumer prices"),
    ("P1198", "Unemployment rate", r"unemployment|jobless"),
    ("P2250", "Life expectancy", r"life expectancy|live to|lifespan"),
    ("P4841", "Fertility rate", r"fertility|births per woman|children per woman"),
    ("P1081", "Human Development Index", r"human development|hdi"),
    ("P2139", "Revenue", r"revenue|sales|turnover"),
    ("P2295", "Net profit", r"net (?:profit|income)|profit|earnings"),
    ("P3362", "Operating income", r"operating (?:income|profit)"),
    ("P2403", "Total assets", r"total assets|assets"),
    ("P2137", "Total equity", r"equity"),
    ("P2226", "Market value", r"market (?:cap(?:italization|italisation)?|value)|valuation|valued|worth"),
    ("P1128", "Employees", r"employ(?:ees|s|ed)?|staff|workforce|workers|headcount"),
    ("P2218", "Net worth", r"net worth|wealth|fortune|worth|richest"),
    ("P1174", "Visitors per year", r"visitors|tourists|visited|footfall"),
    ("P2196", "Students", r"students|enrol(?:l)?ment|enrolled"),
    ("P2124", "Members", r"members|membership"),
]
SERIES_LABEL = {p: label for p, label, _ in SERIES}
KEYWORDS = {p: re.compile(r"\b(?:" + kw + r")", re.I) for p, _, kw in SERIES}

# unit -> (symbol, is_prefix, kind)   kind: money | percent | years | count
UNITS: dict[str, tuple[str, bool, str]] = {
    "1": ("", False, "count"),
    "Q11229": ("%", False, "percent"), "Q577": ("years", False, "years"), "Q24564698": ("years", False, "years"),
    "Q4917": ("US$", True, "money"), "Q4916": ("€", True, "money"), "Q25224": ("£", True, "money"),
    "Q8146": ("¥", True, "money"), "Q80524": ("₹", True, "money"), "Q39099": ("CN¥", True, "money"),
    "Q1104069": ("C$", True, "money"), "Q259502": ("A$", True, "money"), "Q25344": ("CHF ", True, "money"),
    "Q202040": ("₩", True, "money"), "Q173117": ("R$", True, "money"), "Q41044": ("₽", True, "money"),
}
_NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?:\s*(thousand|million|billion|trillion|lakh|crore)\b)?(\s*%| percent)?", re.I)
_MULT = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12, "lakh": 1e5, "crore": 1e7}
_YEAR = re.compile(r"(?<![\d$€£₹.,])((?:18|19|20)\d\d)(?!\d|,\d|\s*%|\.\d)")


# ------------------------------------------------------------------------------------------ formatting
def unit_of(v: dict) -> str:
    return (v.get("unit") or "1").rsplit("/", 1)[-1]


def unit_info(unit: str, labels: dict[str, str]) -> tuple[str, bool, str]:
    if unit in UNITS:
        return UNITS[unit]
    return labels.get(unit, ""), False, "count"      # e.g. "1.2 billion Kenyan shilling"


def fmt_value(x: float, unit: str, labels: dict[str, str]) -> str:
    sym, prefix, kind = unit_info(unit, labels)
    if kind == "percent":
        return f"{x:.1f}%".replace(".0%", "%") if abs(x) >= 10 else f"{x:.2f}".rstrip("0").rstrip(".") + "%"
    if kind == "years":
        return f"{x:.1f} years".replace(".0 years", " years")
    if abs(x) < 10 and x != int(x):
        num = f"{x:.3f}".rstrip("0").rstrip(".")
    else:
        num = fmt_number(x)
    if not sym:
        return num
    return f"{sym}{num}" if prefix else f"{num} {sym}"


def decimal_year(iso: str) -> tuple[float, int, str] | None:
    """'+2023-07-01T00:00:00Z' -> (2023.5, 2023, '2023-07-01')."""
    m = re.match(r"\+(\d{3,4})-(\d\d)-(\d\d)", iso or "")
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    t = y + ((max(mo, 1) - 1) + (max(d, 1) - 1) / 31) / 12
    return round(t, 4), y, f"{y:04d}-{mo:02d}-{d:02d}"


def date_text(iso: str, precision: int) -> str:
    m = re.match(r"\+(\d{3,4})-(\d\d)-(\d\d)", iso or "")
    if not m:
        return ""
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if precision >= 11 and mo and d:
        return f"{d} {dt.date(2000, mo, 1):%b} {y}"
    if precision == 10 and mo:
        return f"{dt.date(2000, mo, 1):%b} {y}"
    return str(y)


def ref_of(c: dict, labels: dict[str, str]) -> dict | None:
    r, _ = reference(c)
    if not r:
        return None
    if r.get("url"):
        return {"label": labels.get(r.get("stated_in") or "") or domain_of(r["url"]), "url": r["url"]}
    if r.get("stated_in"):
        return {"label": labels.get(r["stated_in"]) or r["stated_in"], "url": f"https://www.wikidata.org/wiki/{r['stated_in']}"}
    return None


# ------------------------------------------------------------------------------------------ series
def series_ids_needed(claims: dict) -> set[str]:
    """Unit and reference items whose English names the chart needs."""
    ids: set[str] = set()
    for pid in SERIES_LABEL:
        for c in claims.get(pid, []):
            v = ((c.get("mainsnak") or {}).get("datavalue") or {}).get("value")
            if isinstance(v, dict):
                u = unit_of(v)
                if u not in UNITS:
                    ids.add(u)
            _, stated = reference(c)
            ids.update(stated)
    return {i for i in ids if QID.match(i)}


def extract_series(claims: dict, labels: dict[str, str]) -> dict[str, dict]:
    """pid -> {unit, points}: every dated, non-deprecated value of a measure, one point per date.
    The most used unit wins (a company may report revenue in two currencies); per date a preferred
    statement beats a normal one, and a referenced one beats one without a reference."""
    out: dict[str, dict] = {}
    for pid in SERIES_LABEL:
        by_unit: dict[str, dict[str, tuple[tuple, dict]]] = {}
        for c in claims.get(pid, []):
            snak = c.get("mainsnak") or {}
            if c.get("rank") == "deprecated" or snak.get("snaktype") != "value":
                continue
            v = (snak.get("datavalue") or {}).get("value")
            if not isinstance(v, dict):
                continue
            try:
                amount = float(v.get("amount"))
            except (TypeError, ValueError):
                continue
            iso = ""
            prec = 9
            for q in (c.get("qualifiers") or {}).get("P585", []):
                tv = (q.get("datavalue") or {}).get("value")
                if isinstance(tv, dict) and tv.get("time"):
                    iso, prec = tv["time"], int(tv.get("precision") or 9)
                    break
            if not iso or prec < 9:
                continue
            dy = decimal_year(iso)
            if not dy:
                continue
            t, year, key = dy
            if prec == 9:
                t, key = float(year), f"{year:04d}"
            unit = unit_of(v)
            ref = ref_of(c, labels)
            rank = (c.get("rank") == "preferred", ref is not None)
            pt = {"t": t, "year": year, "date": date_text(iso, prec), "value": amount,
                  "text": fmt_value(amount, unit, labels), "ref": ref}
            slot = by_unit.setdefault(unit, {})
            if key not in slot or rank > slot[key][0]:
                slot[key] = (rank, pt)
        if not by_unit:
            continue
        unit = max(by_unit, key=lambda u: (len(by_unit[u]), u in UNITS))
        pts = sorted((p for _, p in by_unit[unit].values()), key=lambda p: p["t"])
        if len(pts) < MIN_POINTS:
            continue
        pts = pts[-MAX_POINTS:]
        sym, prefix, kind = unit_info(unit, labels)
        out[pid] = {"unit": unit, "unit_label": sym.strip(), "unit_kind": kind, "points": pts,
                    "other_units": sorted(u for u in by_unit if u != unit)}
    return out


def summarize(points: list[dict], unit: str, labels: dict[str, str]) -> dict:
    """The trend in numbers and one plain sentence, computed in code (no model)."""
    first, last = points[0], points[-1]
    hi = max(points, key=lambda p: p["value"])
    lo = min(points, key=lambda p: p["value"])
    change = last["value"] - first["value"]
    pct = (change / abs(first["value"]) * 100) if first["value"] else None
    span = last["t"] - first["t"]
    kind = unit_info(unit, labels)[2]
    cagr = None
    if kind not in ("percent",) and span >= 2 and first["value"] > 0 and last["value"] > 0:
        cagr = ((last["value"] / first["value"]) ** (1 / span) - 1) * 100
    if kind == "percent":
        diff = change
        direction = "flat" if abs(diff) < 0.25 else ("up" if diff > 0 else "down")
        delta = f"{abs(diff):.1f} points".replace(".0 points", " points")
    else:
        direction = "flat" if pct is not None and abs(pct) < 2 else ("up" if change > 0 else "down")
        delta = (f"{abs(pct):,.0f}%" if pct is not None and abs(pct) >= 10 else
                 f"{abs(pct):.1f}%" if pct is not None else fmt_value(abs(change), unit, labels))
    verb = {"up": "rose", "down": "fell", "flat": "stayed about level"}[direction]
    text = (f"{verb.capitalize()} from {first['text']} ({first['date']}) to {last['text']} ({last['date']})"
            if direction == "flat" else
            f"{verb.capitalize()} {delta}, from {first['text']} ({first['date']}) to {last['text']} ({last['date']})")
    if cagr is not None and direction != "flat" and span >= 3:
        text += f", about {abs(cagr):.1f}% a year"
    text += "."
    peak = None
    if hi is not last and hi is not first and hi["value"] > last["value"]:
        peak = {"text": hi["text"], "date": hi["date"]}
        text += f" Highest: {hi['text']} in {hi['date']}."
    return {"first": first["text"], "first_date": first["date"], "last": last["text"], "last_date": last["date"],
            "change_pct": round(pct, 2) if pct is not None else None, "cagr": round(cagr, 2) if cagr is not None else None,
            "direction": direction, "peak": peak, "low": {"text": lo["text"], "date": lo["date"]},
            "points": len(points), "referenced": sum(1 for p in points if p["ref"]), "text": text}


# ------------------------------------------------------------------------------------------ answer check
def numbers_in(sentence: str, percent: bool, near: re.Pattern | None = None) -> list[tuple[float, str]]:
    """Figures in a sentence (closest to a word of `near` first). Years and small counts are skipped."""
    kws = [m.start() for m in near.finditer(sentence)] if near else []
    out = []
    for m in _NUM.finditer(sentence):
        whole, frac, word, pc = m.group(1), m.group(2), m.group(3), m.group(4)
        if bool(pc) != percent:
            continue
        if not word and not pc and "," not in whole and len(whole) == 4 and 1700 <= int(whole) <= 2100 and not frac:
            continue                         # a bare year
        x = float(whole.replace(",", "") + ("." + frac if frac else ""))
        x *= _MULT.get((word or "").lower(), 1)
        if not percent and x < 100 and not word:
            continue                         # small counts are rarely the measure ("3 founders")
        dist = min((abs(m.start() - k) for k in kws), default=0)
        out.append((dist, x, m.group(0).strip()))
    return [(x, t) for _, x, t in sorted(out, key=lambda o: o[0])]


def check_answer(answer: str, pid: str, points: list[dict], kind: str, names: list[str] | None = None,
                 others: list[str] | None = None) -> list[dict]:
    """The answer's own figures for this measure, compared with Wikidata's figure for the same year
    (or the latest figure when the sentence gives no year). With several items on one chart, a sentence is
    checked against an item only if it names that item before any other charted item."""
    kw = KEYWORDS[pid]
    by_year: dict[int, dict] = {}
    for p in points:
        by_year[p["year"]] = p          # the last point of a year stands for that year
    latest = points[-1]
    out: list[dict] = []
    for s in sentences(answer):
        plain = uncite(s)
        if not kw.search(plain):
            continue
        if others:
            mine = [i for i in (find_name(n, plain) for n in names or []) if i >= 0]
            theirs = [i for i in (find_name(n, plain) for n in others) if i >= 0]
            if not mine or (theirs and min(theirs) < min(mine)):
                continue
        nums = numbers_in(plain, kind == "percent", kw)
        if not nums:
            continue
        years = [int(y) for y in _YEAR.findall(plain)]
        ref = next((by_year[y] for y in years if y in by_year), None)
        x, said = nums[0]
        if ref is None:
            if years:
                continue                 # the sentence is about a year Wikidata has no figure for
            ref = latest
        if kind == "percent":
            ok = abs(x - ref["value"]) <= 0.35
        else:
            ok = abs(x - ref["value"]) <= TOLERANCE * abs(ref["value"]) if ref["value"] else x == 0
        out.append({"text": plain[:280], "cites": [int(c) for c in re.findall(r"\[(\d+)\]", s)],
                    "says": said, "says_value": x, "t": ref["t"], "status": "match" if ok else "differs",
                    "wikidata": ref["text"], "wikidata_date": ref["date"]})
        if len(out) >= MAX_CHECKS:
            break
    return out


# words that are never the name of the thing to chart
NOT_NAMES = set("""vs versus compare comparison compared between over time trend trends changed change changes since grow grown
growing much many big large largest biggest current currently latest today now year years annual yearly data figure figures
chart graph show statistics stats number numbers total rate per country countries city cities company companies people""".split())


def question_names(question: str, limit: int = 12) -> list[str]:
    """Runs of words in the question that may name a thing: capitalised words when the question uses capitals,
    otherwise every word that is not a stop word or a measure ("india vs china population" -> India, China)."""
    words = re.findall(r"[\w'’.&-]+", question or "")
    capitals = any(w[:1].isupper() for w in words[1:])
    runs: list[list[str]] = [[]]
    for i, w in enumerate(words):
        bare = w.strip(".'’").removesuffix("'s").removesuffix("’s")
        low = bare.lower()
        skip = (low in _STOP or low in NOT_NAMES or len(bare) < 2 or bare.isdigit()
                or any(k.fullmatch(low) for k in KEYWORDS.values())
                or (capitals and not bare[:1].isupper()))
        if skip:
            runs.append([])
        else:
            runs[-1].append(bare)
    names: list[str] = []
    for r in runs:
        for size in range(min(3, len(r)), 0, -1):
            for k in range(len(r) - size + 1):
                n = " ".join(r[k:k + size])
                n = n[:1].upper() + n[1:]
                if n not in names:
                    names.append(n)
    return names[:limit]


# ------------------------------------------------------------------------------------------ picking
def named_in(question: str, label: str) -> bool:
    """Every word of the entity's name (without a bracketed qualifier) is in the question."""
    lab = _tokens(re.sub(r"\s*\(.*?\)", "", label))
    if not lab or all(w in NOT_NAMES or any(k.fullmatch(w) for k in KEYWORDS.values()) for w in lab):
        return False            # "Population (United States)" is a measure word, not a thing the question names
    return lab <= _tokens(question)


def asked_measures(question: str) -> list[str]:
    return [p for p, _, _ in SERIES if KEYWORDS[p].search(question or "")]


class TrendsService(FactsService):
    async def _titles(self, names: list[str]) -> dict[str, str]:
        """Exact Wikipedia pages for names from the question (redirects followed): name -> Wikidata id."""
        if not names:
            return {}
        j = await self._get(WP_API, action="query", formatversion="2", titles="|".join(names), redirects="1",
                            prop="pageprops", ppprop="wikibase_item|disambiguation")
        qd = j.get("query") or {}
        hop = {x.get("from"): x.get("to") for x in (qd.get("normalized") or []) + (qd.get("redirects") or [])}
        pages = {p.get("title"): p for p in qd.get("pages") or []}
        out = {}
        for n in names:
            t = n
            for _ in range(3):
                t = hop.get(t, t)
            pp = (pages.get(t) or {}).get("pageprops") or {}
            if pp.get("wikibase_item") and "disambiguation" not in pp and QID.match(pp["wikibase_item"]):
                out[n] = pp["wikibase_item"]
        return out

    async def _candidates(self, question: str, answer: str, sources: list[dict], warnings: list[str]) -> tuple[list[dict], str]:
        # 1. the things the question names, looked up by their exact Wikipedia title ("India", "China")
        named: dict[str, str] = {}
        try:
            found = await self._titles(question_names(question))
            # "United States" found: its parts "United" and "States" are not separate things
            named = {n: q for n, q in found.items()
                     if not any(o != n and re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", o) for o in found)}
        except Exception as e:
            warnings.append(f"wikipedia ({err_label(e)})")
        qids: list[str] = list(dict.fromkeys(named.values()))
        # 2. the Wikidata items of the pages the answer read
        for src in sources:
            q = ((src.get("extra") or {}).get("wikidata") or "")
            if QID.match(q) and q not in qids:
                qids.append(q)
        origin = "question" if named else "sources"
        # 3. a Wikipedia search for the question
        if len(qids) < 2:
            try:
                for q in await self._search_wikipedia(question):
                    if QID.match(q) and q not in qids:
                        qids.append(q)
                origin = origin if qids[:1] and (named or sources) else "search"
            except Exception as e:
                if f"wikipedia ({err_label(e)})" not in warnings:
                    warnings.append(f"wikipedia ({err_label(e)})")
        qids = qids[:MAX_CANDIDATES]
        if not qids:
            return [], origin
        j = await self._get(WD_API, action="wbgetentities", ids="|".join(qids),
                            props="labels|descriptions|aliases", languages="en", languagefallback="1")
        said = {}
        for n, q in named.items():
            said.setdefault(q, n)
        cands = []
        for i, q in enumerate(qids):
            e = (j.get("entities") or {}).get(q) or {}
            label = ((e.get("labels") or {}).get("en") or {}).get("value")
            if not label:
                continue
            desc = ((e.get("descriptions") or {}).get("en") or {}).get("value", "")
            aliases = [a.get("value", "") for a in ((e.get("aliases") or {}).get("en") or [])][:12]
            if q in said:
                aliases.insert(0, said[q])          # the words the question used for it
            cands.append({"id": q, "label": label, "description": desc, "order": i, "aliases": aliases,
                          "lexical": lexical_score(question, answer, label, desc)})
        return cands, origin

    async def trends(self, engine, turn: dict) -> dict:
        t0 = time.perf_counter()
        warnings: list[str] = []
        question, answer = turn.get("question") or "", turn.get("answer") or ""
        nv = getattr(engine, "nv", None)
        rerank_model = engine.s.rerank_model
        base = {"entities": [], "measures": [], "mode": "lexical", "rerank": None, "picked_by": None,
                "question": question, "warnings": warnings, "source": "Wikidata (CC0)",
                "attribution": "Figures: Wikidata (CC0), with the reference Wikidata gives for each one."}
        cands, origin = await self._candidates(question, answer, turn.get("sources") or [], warnings)
        if not cands:
            return base | {"note": "No Wikidata item found for this question, so there are no figures to chart.", "ms": _ms(t0)}

        mode = "lexical"
        if nv is not None and nv.enabled and len(cands) > 1:
            try:
                scores = await nv.rerank(question, [f"{c['label']}: {c['description']}" for c in cands])
                for c, s in zip(cands, scores):
                    c["score"] = round(s, 3)
                mode = "nvidia"
            except Exception as e:
                log.warning("trends entity rerank failed: %s", e)
                warnings.append(f"rerank ({err_label(e)})")
        key = (lambda c: (c["score"], -c["order"])) if mode == "nvidia" else (lambda c: (c["lexical"], -c["order"]))
        ranked = sorted(cands, key=key, reverse=True)
        named = [c for c in ranked if any(named_in(question, n) for n in [c["label"], *c["aliases"]])]
        pool = [c for c in ranked if c in named or mentioned(question, answer, c["label"])]
        if len(named) >= 2:
            chosen = named[:MAX_ENTITIES]          # "India vs China": draw both
        else:
            chosen = pool[:1]                      # the reranker decides: "Apple's market cap" is Apple Inc., not the fruit
        picked = _picked(mode, rerank_model, cands, chosen[0]["id"] if chosen else "", origin)
        if not chosen:
            return base | {"mode": mode, "picked_by": picked, "ms": _ms(t0),
                           "note": "This question isn't about one specific thing, so there are no figures to chart."}

        # if the chosen item has no dated figures, the next likely items are tried (same request)
        spare = [c for c in pool if c not in chosen][:2] if len(chosen) == 1 else []
        j = await self._get(WD_API, action="wbgetentities", ids="|".join(c["id"] for c in chosen + spare),
                            props="claims|sitelinks/urls", sitefilter="enwiki")
        ents = j.get("entities") or {}

        def has_series(c: dict) -> bool:
            cl = (ents.get(c["id"]) or {}).get("claims") or {}
            return any(len(cl.get(p, [])) >= MIN_POINTS for p in SERIES_LABEL)
        if spare and not has_series(chosen[0]):
            chosen = next(([c] for c in spare if has_series(c)), chosen)
            picked["chosen"] = chosen[0]["id"]
        need: set[str] = set()
        for c in chosen:
            need |= series_ids_needed((ents.get(c["id"]) or {}).get("claims") or {})
        labels: dict[str, str] = {}
        if need:
            try:
                labels = await self._labels(sorted(need)[:150])
            except Exception as ex:
                warnings.append(f"wikidata labels ({err_label(ex)})")

        entities, per_entity = [], {}
        for c in chosen:
            e = ents.get(c["id"]) or {}
            per_entity[c["id"]] = extract_series(e.get("claims") or {}, labels)
            # the name the question uses ("China", not "People's Republic of China") reads better on the chart
            shown = next((n for n in [c["label"], *c.get("aliases", [])] if named_in(question, n)), c["label"])
            entities.append({"id": c["id"], "label": shown, "official": c["label"], "description": c["description"],
                             "url": f"https://www.wikidata.org/wiki/{c['id']}",
                             "wikipedia": (((e.get("sitelinks") or {}).get("enwiki") or {}).get("url")),
                             "has_data": bool(per_entity[c["id"]])})

        names = {c["id"]: [re.sub(r"\s*\(.*?\)", "", n) for n in [c["label"], *c.get("aliases", [])] if n] for c in chosen}
        measures = []
        for pid, label, _ in SERIES:
            lines, unit, skipped = [], None, []
            for ent in entities:
                ser = per_entity[ent["id"]].get(pid)
                if not ser:
                    continue
                if unit is None:
                    unit = ser
                elif ser["unit"] != unit["unit"]:
                    skipped.append(ent["label"])    # another currency: one axis, one unit
                    continue
                lines.append({"entity": ent["id"], "label": ent["label"], "points": ser["points"],
                              "summary": summarize(ser["points"], ser["unit"], labels),
                              "checks": check_answer(answer, pid, ser["points"], ser["unit_kind"], names[ent["id"]],
                                                     [n for e2 in entities if e2["id"] != ent["id"] for n in names[e2["id"]]]
                                                     if len(entities) > 1 else None)})
            if lines and unit:
                measures.append({"pid": pid, "label": label, "unit": unit["unit_label"], "unit_kind": unit["unit_kind"],
                                 "lines": lines, "skipped": skipped, "asked": False, "score": None,
                                 "url": f"https://www.wikidata.org/wiki/{lines[0]['entity']}#{pid}"})
        if not measures:
            names = ", ".join(e["label"] for e in entities)
            return base | {"entities": entities, "mode": mode, "picked_by": picked, "ms": _ms(t0),
                           "note": f"Wikidata has no dated figures for {names}, so there is nothing to chart over time."}

        asked = asked_measures(question)
        for m in measures:
            m["asked"] = m["pid"] in asked
        reranked = False
        if nv is not None and nv.enabled and len(measures) > 1:
            names = " and ".join(e["label"] for e in entities)
            try:
                scores = await nv.rerank(question, [f"{m['label']} of {names} over time" for m in measures])
                for m, s in zip(measures, scores):
                    m["score"] = round(s, 3)
                reranked = True
            except Exception as e:
                log.warning("trends measure rerank failed: %s", e)
                warnings.append(f"rerank ({err_label(e)})")
        order = {p: i for i, (p, _, _) in enumerate(SERIES)}
        measures.sort(key=lambda m: (not m["asked"], -(m["score"] if m["score"] is not None else -99),
                                     -len(m["lines"]), order[m["pid"]]))
        measures = measures[:MAX_MEASURES]
        checks = [c for m in measures for ln in m["lines"] for c in ln["checks"]]
        note = ""
        if mode == "lexical" and not reranked:
            note = "The NVIDIA reranker is unavailable, so the item and the order of the charts were chosen by word overlap."
        return base | {
            "entities": entities, "measures": measures, "mode": "nvidia" if (mode == "nvidia" or reranked) else "lexical",
            "rerank": rerank_model if (mode == "nvidia" or reranked) else None, "picked_by": picked,
            "check": {"match": sum(c["status"] == "match" for c in checks),
                      "differs": sum(c["status"] == "differs" for c in checks)},
            "note": note, "ms": _ms(t0),
        }


def _ms(t0: float) -> int:
    return int((time.perf_counter() - t0) * 1000)
