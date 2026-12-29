"""Held up? What later research says about the papers behind an answer.

An answer that cites a paper treats it as settled. But papers get retracted, corrected, questioned, replicated or
built on after they come out, and a preprint may never pass peer review. No chatbot looks forward in time from a
source. Prajna does, from the open scholarly record:

   stored answer ──► its research-paper sources (OpenAlex, arXiv), the 3 the answer cites most
                 ──► OpenAlex record of each paper (arXiv DOI or title, the published version preferred): retracted?
                     published in a journal or conference, or a preprint only? citations per year, free full text
                 ──► the works that cite it (OpenAlex `cites:` filter): the most cited, the recent ones, and the ones
                     whose title or abstract talks of retraction, correction, replication, limitations or critique
                 ──► NVIDIA Nemotron Rerank 8B picks the later works closest to what the answer uses the paper for
                 ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) reads each picked abstract and says whether it
                     confirms, builds on, questions or only mentions the paper, quoting the abstract's own words
                     (a stance whose quote is not really in the abstract is not shown)
                 ──► each paper: *Retracted*, *Questioned by later work*, *Holding up*, *Widely cited* or *Too early
                     to tell*, decided in code from the record and the counted stances

Retraction, venue, citation counts and the list of citing works come from OpenAlex itself (CC0); the model only reads
abstracts. Without NVIDIA the later works are ranked by shared words and listed without a stance, and the panel says so.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from datetime import datetime, timezone
from difflib import SequenceMatcher
from urllib.parse import quote, unquote

import httpx

from .citecheck import answer_sentences, overlap, sigmoid
from .nvidia import served_by
from .pipeline import retrieval_reason
from .retrieval.text import tokenize
from .sources.base import clean_text, err_label, polite_get
from .sources.openalex import rebuild_abstract

log = logging.getLogger("prajna.heldup")

API = "https://api.openalex.org/works"
ACADEMIC = {"openalex", "arxiv"}
MAX_PAPERS = 3
PER_QUERY = 12
PICK = 6                       # later works judged per paper
ABSTRACT = 900                 # characters of each later abstract the model reads
CACHE_TTL = 6 * 3600
CACHE_MAX = 32
STANCES = ("confirms", "builds", "questions", "mentions")
WORK_FIELDS = ("id,doi,title,publication_year,publication_date,type,cited_by_count,is_retracted,primary_location,"
               "locations,open_access,counts_by_year,authorships,abstract_inverted_index")
LATER_FIELDS = "id,doi,title,publication_year,type,cited_by_count,is_retracted,primary_location,abstract_inverted_index,authorships"
CRITIQUE = ("retraction OR retracted OR erratum OR corrigendum OR correction OR \"comment on\" OR \"reply to\" OR "
            "replication OR reproducibility OR reproduce OR limitations OR critique OR revisiting OR rethinking OR fails")
NOTICE = re.compile(r"^\s*(?:notice of\s+)?(retraction|retracted|withdrawn|withdrawal|erratum|errata|correction|corrigendum|"
                    r"expression of concern|comment(?:s|ary)? on|reply to|response to)\b", re.I)
PUBLISHED_TYPES = {"journal", "conference", "book series", "ebook platform"}
_ARXIV = re.compile(r"arxiv\.org/(?:abs|pdf)/([^\s?#]+?)(?:v\d+)?(?:\.pdf)?$", re.I)
_DOI = re.compile(r"(10\.\d{4,9}/\S+)", re.I)
_WORD = re.compile(r"\w+", re.U)


# ------------------------------------------------------------------------------------------ the paper's record
def short_id(w: dict | str | None) -> str:
    s = w.get("id") if isinstance(w, dict) else w
    return (s or "").rstrip("/").rsplit("/", 1)[-1]


def norm_title(t: str) -> str:
    return " ".join(w.lower() for w in _WORD.findall(t or ""))


def same_title(a: str, b: str) -> bool:
    a, b = norm_title(a), norm_title(b)
    return bool(a and b) and (a == b or SequenceMatcher(None, a, b).ratio() >= 0.92)


def lookup_keys(src: dict) -> dict:
    """How to find a source in OpenAlex: its OpenAlex id, its DOI, its arXiv id, and its title."""
    url = unquote(src.get("url") or "")
    out = {"title": clean_text(src.get("title") or ""), "openalex": "", "doi": "", "arxiv": ""}
    m = re.search(r"openalex\.org/(W\d+)", url, re.I)
    if m:
        out["openalex"] = m.group(1).upper()
    m = _ARXIV.search(url)
    if m:
        out["arxiv"] = m.group(1)
        out["doi"] = f"10.48550/arXiv.{m.group(1)}"
    elif "doi.org/" in url.lower():
        m = _DOI.search(url)
        if m:
            out["doi"] = m.group(1).rstrip(".")
    return out


def publication(w: dict) -> dict:
    """Retracted? Published in a journal or conference, or only on a preprint server? (from OpenAlex's locations)"""
    locs = [l for l in (w.get("locations") or []) if l] or [w.get("primary_location") or {}]
    published = None
    for l in locs:
        src = l.get("source") or {}
        if (src.get("type") or "") in PUBLISHED_TYPES and src.get("display_name"):
            published = src.get("display_name")
            break
    repo = next(((l.get("source") or {}).get("display_name") for l in locs
                 if (l.get("source") or {}).get("type") == "repository" and (l.get("source") or {}).get("display_name")), None)
    oa = w.get("open_access") or {}
    if w.get("is_retracted"):
        kind = "retracted"
    elif published:
        kind = "published"
    elif repo or (w.get("type") == "preprint"):
        kind = "preprint"
    else:
        kind = "unknown"
    return {"kind": kind, "venue": published or repo or ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
            "type": w.get("type") or "", "retracted": bool(w.get("is_retracted")),
            "oa_url": oa.get("oa_url") if oa.get("is_oa") else None}


def citation_trend(counts: list[dict], this_year: int) -> dict:
    """Citations per year (OpenAlex keeps the last ten), and a trend computed in code from the last full years."""
    have = {int(c.get("year")): int(c.get("cited_by_count") or 0) for c in counts or [] if c.get("year")}
    if not have:
        return {"years": [], "trend": "none", "last_full": None, "last_full_year": None}
    lo = max(min(have), this_year - 9)
    years = [{"year": y, "count": have.get(y, 0), "partial": y == this_year} for y in range(lo, this_year + 1)]
    full = [r for r in years if not r["partial"]]
    last = full[-1] if full else None
    prev = [r["count"] for r in full[-3:-1]]
    if not last or len(full) < 2:
        trend = "new"
    else:
        base = sum(prev) / len(prev) if prev else 0
        if last["count"] == 0 and base == 0:
            trend = "quiet"
        elif base == 0 or last["count"] >= 1.15 * base:
            trend = "rising"
        elif last["count"] <= 0.7 * base:
            trend = "fading"
        else:
            trend = "steady"
    return {"years": years, "trend": trend, "last_full": last["count"] if last else None,
            "last_full_year": last["year"] if last else None}


# ------------------------------------------------------------------------------------------ later works
def later_work(w: dict) -> dict:
    loc = w.get("primary_location") or {}
    authors = [((a.get("author") or {}).get("display_name") or "") for a in (w.get("authorships") or [])]
    authors = [a for a in authors if a]
    title = clean_text(w.get("title") or "")
    m = NOTICE.match(title)
    return {"id": short_id(w), "title": title, "year": w.get("publication_year"),
            "url": w.get("doi") or loc.get("landing_page_url") or w.get("id") or "",
            "venue": (loc.get("source") or {}).get("display_name"), "cited_by": int(w.get("cited_by_count") or 0),
            "authors": authors[:3] + (["et al."] if len(authors) > 3 else []),
            "abstract": clean_text(rebuild_abstract(w.get("abstract_inverted_index")))[:2400],
            "notice": m.group(1).lower() if m else "", "retracted": bool(w.get("is_retracted"))}


def notice_kind(n: str) -> str:
    n = (n or "").lower()
    if n.startswith(("retract", "withdraw")):
        return "retraction"
    if n in ("erratum", "errata", "correction", "corrigendum"):
        return "correction"
    if n == "expression of concern":
        return "concern"
    return "comment" if n else ""


def is_notice_for(work: dict, title: str) -> bool:
    """A retraction/correction notice usually repeats the paper's title: require most of its words."""
    a = set(norm_title(title).split())
    b = set(norm_title(work["title"]).split())
    return bool(a) and len(a & b) / len(a) >= 0.6


def quote_ok(q: str, work: dict) -> bool:
    """The stance must quote the later work's own abstract or title (at least 4 words, exactly, case and spacing aside)."""
    q = " ".join(norm_title(q).split())
    if len(q.split()) < 4:
        return False
    hay = " ".join(norm_title(f"{work['title']} {work['abstract']}").split())
    return q in hay


# ------------------------------------------------------------------------------------------ verdicts
def paper_verdict(p: dict) -> str:
    if p["status"]["retracted"] or any(x["notice_kind"] == "retraction" and x["about"] for x in p["later"]):
        return "retracted"
    c = p["stances"]
    support = c["confirms"] + c["builds"]
    if c["questions"] > support or (c["questions"] >= 2 and c["questions"] >= support):
        return "questioned"
    if support >= 2 or (support >= 1 and p["cited_by"] >= 50):
        return "holding"
    return "early" if p["cited_by"] < 10 else "cited"


def summarize(papers: list[dict]) -> dict:
    ok = [p for p in papers if p.get("ok")]
    count = {v: sum(1 for p in ok if p["verdict"] == v) for v in ("retracted", "questioned", "holding", "cited", "early")}
    if not ok:
        verdict = "none"
    elif count["retracted"]:
        verdict = "retracted"
    elif count["questioned"]:
        verdict = "questioned"
    elif count["holding"] and count["holding"] + count["cited"] == len(ok):
        verdict = "holding"
    elif count["early"] == len(ok):
        verdict = "early"
    else:
        verdict = "mixed"
    return count | {"papers": len(ok), "later_read": sum(len(p["later"]) for p in ok),
                    "citing_works": sum(p["cited_by"] for p in ok),
                    "preprints": sum(1 for p in ok if p["status"]["kind"] == "preprint"), "verdict": verdict}


SYSTEM = """You read the abstracts of later research works that CITE an earlier paper, and say what each one does
with the earlier paper's main claim or method (given with its abstract), judging ONLY from the later work's title and
abstract:
- "confirms": it reproduces or replicates the earlier paper's result, or its own findings agree with that claim;
- "builds": it extends, improves or applies the earlier paper's method or idea, so it relies on it being sound;
- "questions": it shows the earlier paper's claim or method is wrong, limited, not reproducible, fraudulent or
  refuted (only if the criticism clearly targets that claim or method, not other approaches in general);
- "mentions": anything else: background, surveys, studies about how the paper is cited, a different topic, or the
  abstract does not say.
Mind the direction: a work finding NO link where the earlier paper claimed one "questions" it.
For every stance except "mentions" give "quote": 6 to 25 words copied EXACTLY from that work's abstract or title that
show it. Do not guess beyond the text. Return ONLY compact JSON:
{"works": [{"n": 1, "stance": "builds", "quote": "..."}]} with one entry per numbered work."""


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_judgements(raw, works: list[dict]) -> dict[int, dict]:
    """Model output -> {index: {stance, quote}}; a stance other than 'mentions' needs a real quote from that work."""
    out: dict[int, dict] = {}
    for it in (raw.get("works") if isinstance(raw, dict) else None) or []:
        if not isinstance(it, dict):
            continue
        try:
            n = int(it.get("n"))
        except (TypeError, ValueError):
            continue
        if not 1 <= n <= len(works) or (n - 1) in out:
            continue
        st = str(it.get("stance") or "").strip().lower()
        st = {"confirm": "confirms", "supports": "confirms", "build": "builds", "extends": "builds",
              "question": "questions", "challenges": "questions", "contradicts": "questions"}.get(st, st)
        if st not in STANCES:
            continue
        q = re.sub(r"\s+", " ", str(it.get("quote") or "")).strip().strip("\"“”")
        if st != "mentions" and not quote_ok(q, works[n - 1]):
            out[n - 1] = {"stance": "unjudged", "quote": "", "dropped": st}
            continue
        out[n - 1] = {"stance": st, "quote": q[:300] if st != "mentions" else ""}
    return out


def hint_terms(text: str, k: int = 6) -> str:
    """A short OpenAlex search from what the answer says about the paper: its longest distinct words."""
    terms = list(dict.fromkeys(t for t in tokenize(text) if len(t) > 3 and not t.isdigit()))
    return " ".join(sorted(terms, key=len, reverse=True)[:k])


# ------------------------------------------------------------------------------------------ service
class HeldUpService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, mailto: str = "", timeout: float = 12.0, api_key: str = ""):
        self.http, self.timeout = http, max(timeout, 12.0)
        self.headers = {"User-Agent": user_agent}
        self.mailto, self.api_key = mailto, api_key
        self.cache: dict[str, tuple[float, dict]] = {}
        self.sem = asyncio.Semaphore(2)

    async def _get(self, path: str = "", **params) -> dict:
        if self.mailto:
            params["mailto"] = self.mailto
        if self.api_key:
            params["api_key"] = self.api_key
        async with self.sem:
            r = await polite_get(self.http, API + path, params, self.headers, self.timeout, retries=2)
        return r.json()

    def _remember(self, key: str, val: dict) -> dict:
        if len(self.cache) >= CACHE_MAX:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), val)
        return val

    async def find(self, src: dict) -> dict | None:
        """The OpenAlex record of a source: by id or DOI, then by title; the most-cited record with the same title wins
        (arXiv preprints and their published version are often two records)."""
        k = lookup_keys(src)
        ck = k["openalex"] or k["doi"] or norm_title(k["title"])
        hit = self.cache.get("w:" + ck)
        if hit and time.time() - hit[0] < CACHE_TTL:
            return hit[1]
        found: list[dict] = []
        titled = bool(k["title"]) and len(k["title"].split()) >= 3

        async def by_title():
            data = await self._get(search=k["title"][:200], **{"per-page": "5", "select": WORK_FIELDS})
            return [w for w in data.get("results") or [] if same_title(w.get("title") or "", k["title"])]

        if k["arxiv"] and titled:            # one search finds the preprint and its published version (fewer calls)
            found = await by_title()
        if not found:
            try:
                if k["openalex"]:
                    found.append(await self._get(f"/{k['openalex']}", select=WORK_FIELDS))
                elif k["doi"]:
                    found.append(await self._get(f"/doi:{quote(k['doi'], safe='/.:')}", select=WORK_FIELDS))
            except httpx.HTTPStatusError as e:
                if e.response.status_code != 404:
                    raise
        if titled and not found and not k["arxiv"]:
            found = await by_title()
        found = [w for w in found if w and w.get("id")]
        if not found:
            return None
        best = max(found, key=lambda w: (int(w.get("cited_by_count") or 0), not w.get("is_retracted")))
        if any(w.get("is_retracted") for w in found):
            best = dict(best) | {"is_retracted": True}
        others = [short_id(w) for w in found if short_id(w) != short_id(best)]
        return self._remember("w:" + ck, dict(best) | {"_also": list(dict.fromkeys(others))[:2]})

    async def citing(self, wid: str, also: list[str], hint: str) -> tuple[list[dict], int, list[str]]:
        """Works that cite the paper (and its other record): most cited, recent, critique/notice words, closest to the hint."""
        ids = "|".join([wid] + also)
        base = {"filter": f"cites:{ids}", "per-page": str(PER_QUERY), "select": LATER_FIELDS}
        this_year = datetime.now(timezone.utc).year
        calls = {
            "cited": self._get(sort="cited_by_count:desc", **base),
            "recent": self._get(sort="cited_by_count:desc", **(base | {"filter": f"cites:{ids},from_publication_date:{this_year - 2}-01-01"})),
            "critique": self._get(search=CRITIQUE, **base),
        }
        if hint:
            calls["topic"] = self._get(search=hint, **base)
        res = await asyncio.gather(*calls.values(), return_exceptions=True)
        warn = [f"{k} ({err_label(v)})" for k, v in zip(calls, res) if isinstance(v, Exception)]
        if len(warn) == len(calls):
            raise RuntimeError(f"OpenAlex did not list the citing works ({err_label(res[0])})")
        total = 0
        seen: dict[str, dict] = {}
        for k, r in zip(calls, res):
            if isinstance(r, Exception):
                continue
            if k == "cited":
                total = int((r.get("meta") or {}).get("count") or 0)
            for w in r.get("results") or []:
                lw = later_work(w)
                if lw["id"] and lw["title"] and lw["id"] not in seen and lw["id"] != wid:
                    seen[lw["id"]] = lw | {"found_by": k}
        return list(seen.values()), total, warn


    async def check(self, engine, turn: dict) -> dict:
        t0 = time.time()
        now = datetime.now(timezone.utc)
        sources = {s["n"]: s for s in (turn.get("sources") or []) if s.get("n") is not None}
        sentences = answer_sentences(turn.get("answer") or "")
        warnings: list[str] = []
        acad = [n for n, s in sources.items() if (s.get("source") or "") in ACADEMIC]
        uses = {n: [x | {"i": i} for i, x in enumerate(sentences) if n in x["cites"]] for n in acad}
        pick = sorted(acad, key=lambda n: (-len(uses[n]), n))[:MAX_PAPERS]
        if len(acad) > MAX_PAPERS:
            warnings.append(f"Checked the {MAX_PAPERS} research papers this answer cites most")
        nv = getattr(engine, "nv", None)
        nv_on = nv is not None and getattr(nv, "enabled", False)

        records = await asyncio.gather(*(self.find(sources[n]) for n in pick), return_exceptions=True)
        papers: list[dict] = []
        jobs = []
        for n, rec in zip(pick, records):
            src = sources[n]
            if isinstance(rec, Exception) or rec is None:
                why = "not in OpenAlex" if rec is None else err_label(rec)
                if isinstance(rec, Exception):
                    log.warning("held up: could not find %s: %r", src.get("url"), rec)
                warnings.append(f"Could not find [{n}] {src.get('title', '')[:60]} in OpenAlex ({why})")
                papers.append({"n": n, "ok": False, "title": src.get("title") or "", "url": src.get("url") or ""})
                continue
            said = " ".join(x["text"] for x in uses[n]) or src.get("snippet") or ""
            jobs.append((n, src, rec, said))

        async def later(rec, said):
            return await self.citing(short_id(rec), rec.get("_also") or [], hint_terms(said))

        lists = await asyncio.gather(*(later(rec, said) for _, _, rec, said in jobs), return_exceptions=True)

        # NVIDIA Rerank 8B: which later works are closest to what this answer uses the paper for
        rr_mode = "lexical"
        ranked: list[list[dict]] = []
        rr_errs: list[BaseException] = []
        for (n, src, rec, said), got in zip(jobs, lists):
            if isinstance(got, Exception):
                ranked.append([])
                continue
            works, _, _ = got
            query = f"{clean_text(rec.get('title') or '')}. {said}"[:1200]
            lex = [overlap(query, f"{w['title']}. {w['abstract']}")[0] for w in works]
            logits = None
            if nv_on and works:
                try:
                    logits = await asyncio.wait_for(nv.rerank(query, [f"{w['title']}. {w['abstract'][:ABSTRACT]}" for w in works]), 12)
                except Exception as e:
                    rr_errs.append(e)
            for i, w in enumerate(works):
                rel = 0.6 * sigmoid(logits[i]) + 0.4 * lex[i] if logits is not None and i < len(logits) else lex[i]
                w["score"] = round(rel, 3)
                w["rerank"] = round(logits[i], 3) if logits is not None and i < len(logits) else None
                w["notice_kind"] = notice_kind(w["notice"])
                w["about"] = bool(w["notice_kind"]) and is_notice_for(w, rec.get("title") or "")
            if logits is not None:
                rr_mode = "nvidia"
            # notices about this paper first, then the closest; at most PICK, and never a work without a title
            works.sort(key=lambda w: (not w["about"], -w["score"], -w["cited_by"]))
            ranked.append(works[:PICK])
        if rr_errs:
            warnings.append(f"NVIDIA reranker not used for {len(rr_errs)} paper{'s' if len(rr_errs) > 1 else ''} "
                            f"({retrieval_reason(rr_errs[0])}): later works ranked by shared words")
        elif jobs and not nv_on:
            warnings.append("NVIDIA is not configured: later works are listed without a stance")

        # NVIDIA Nemotron 3.5 Lightning (Bolt as backup): the stance of each picked later work, quoted from its abstract
        async def judge(rec, works) -> tuple[dict[int, dict], str | None]:
            if not nv_on or not works:
                return {}, None
            s = engine.s
            lines = [f"{i}. {w['title']} ({w['year'] or 'n.d.'})\n   ABSTRACT: {w['abstract'][:ABSTRACT] or '(no abstract)'}"
                     for i, w in enumerate(works, 1)]
            msgs = [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": f"EARLIER PAPER: {clean_text(rec.get('title') or '')} ({rec.get('publication_year') or ''})\n"
                                                f"ITS ABSTRACT: {clean_text(rebuild_abstract(rec.get('abstract_inverted_index')))[:700] or '(none)'}\n\n"
                                                f"LATER WORKS THAT CITE IT:\n" + "\n".join(lines)}]
            for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
                try:
                    raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=1500), 35)
                except Exception as e:
                    log.warning("held up judge failed on %s: %r", m, e)
                    continue
                got = clean_judgements(_json_from(raw), works)
                if got:
                    return got, served_by(nv, m)
            raise RuntimeError("no usable reply")

        verdicts = await asyncio.gather(*(judge(rec, works) for (_, _, rec, _), works in zip(jobs, ranked)), return_exceptions=True)
        model = None
        judged_any = False
        failed_judge = 0
        for (n, src, rec, said), got, works, jv in zip(jobs, lists, ranked, verdicts):
            if isinstance(got, Exception):
                warnings.append(f"OpenAlex did not list the works citing [{n}] ({err_label(got)})")
                total, warn = int(rec.get("cited_by_count") or 0), []
            else:
                _, total, warn = got
                if warn:
                    warnings.append(f"Some OpenAlex lists for [{n}] failed: {', '.join(warn)}")
            if isinstance(jv, Exception):
                failed_judge += 1
                jv = ({}, None)
            judg, m = jv
            model = model or m
            judged_any = judged_any or bool(judg)
            stances = {k: 0 for k in STANCES + ("unjudged",)}
            later = []
            for i, w in enumerate(works):
                j = judg.get(i) or {}
                st = j.get("stance") or "unjudged"
                if w["about"] and w["notice_kind"] in ("retraction", "concern"):
                    st = "questions"                       # a retraction notice or expression of concern speaks for itself
                stances[st] += 1
                later.append({k: w[k] for k in ("id", "title", "year", "url", "venue", "cited_by", "authors", "score", "rerank", "found_by")}
                             | {"stance": st, "quote": j.get("quote", ""), "notice_kind": w["notice_kind"], "about": w["about"],
                                "abstract": w["abstract"][:420] + ("…" if len(w["abstract"]) > 420 else ""),
                                "dropped": j.get("dropped", ""), "retracted": w["retracted"],
                                "openalex_url": f"https://openalex.org/{w['id']}"})
            this_year = now.year
            status = publication(rec)
            cited = max(int(rec.get("cited_by_count") or 0), total)
            authors = [((a.get("author") or {}).get("display_name") or "") for a in (rec.get("authorships") or [])]
            authors = [a for a in authors if a]
            p = {"n": n, "ok": True, "title": clean_text(rec.get("title") or src.get("title") or ""),
                 "url": src.get("url") or rec.get("doi") or "", "openalex_url": f"https://openalex.org/{short_id(rec)}",
                 "all_citing_url": "https://openalex.org/works?filter=cites:" + "%7C".join([short_id(rec)] + (rec.get("_also") or [])),
                 "year": rec.get("publication_year"), "authors": authors[:3] + (["et al."] if len(authors) > 3 else []),
                 "status": status, "cited_by": cited, "citations": citation_trend(rec.get("counts_by_year") or [], this_year),
                 "used_for": [{"i": x["i"], "text": x["text"]} for x in uses[n]][:3],
                 "later": later, "stances": stances}
            p["verdict"] = paper_verdict(p)
            papers.append(p)
        if failed_judge:
            warnings.append(f"NVIDIA could not judge the later works for {failed_judge} paper{'s' if failed_judge > 1 else ''}: they are listed without a stance")
        papers.sort(key=lambda p: pick.index(p["n"]) if p["n"] in pick else 99)
        if not acad:
            warnings.append("This answer cites no research paper, so there is no later research to check")
        limited = not any(p.get("ok") for p in papers) and any("HTTP 429" in w for w in warnings)
        mode = ("nvidia" if judged_any and rr_mode == "nvidia" else "partial" if judged_any or rr_mode == "nvidia"
                else "lexical") if jobs else "none"
        return {"mode": mode, "model": model, "rerank": engine.s.rerank_model if rr_mode == "nvidia" else None,
                "question": turn.get("question", ""), "papers": papers, "summary": summarize(papers) | {"rate_limited": limited},
                "checked_at": now.isoformat().replace("+00:00", "Z"), "warnings": warnings,
                "seconds": round(time.time() - t0, 2)}
