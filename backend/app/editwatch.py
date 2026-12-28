"""Edit watch: was the Wikipedia text behind this answer changed recently, or is it being fought over?

An answer that cites Wikipedia is only as steady as the article it read. Articles change every day: a fresh
vandal edit, a number someone updated an hour ago, a paragraph two editors keep reverting. No chatbot tells you.

   stored answer ──► the Wikipedia articles its sentences cite (the 3 most cited, code)
                 ──► MediaWiki API, per article: the last 30 days of edits (time, editor, size, edit summary,
                     revert tags), its protection level, and the wikitext of today's version and of the version
                     from 30 days ago (only when the article was edited since)
                 ──► NVIDIA Nemotron Rerank 8B finds the sentence of today's article that states each answer
                     sentence (over a shortlist by shared words); code then looks that sentence up in the version
                     from 30 days ago (word 3-gram overlap + every number)
                 ──► each sentence: *Unchanged for 30 days*, *Reworded* (with what it said before), *New in the
                     last 30 days*, or *Not found on the page*
                 ──► each article: *Quiet*, *Active*, *Busy* (a current event, many edits this week) or *Contested*
                     (edits being reverted, a dispute tag), computed in code from the edit history
                 ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) sums up what editors changed lately, only from
                     the edit summaries, each point citing the edits it comes from (checked in code)

Every status is computed from Wikipedia's own record; the model only summarises edit summaries. Without NVIDIA
the sentences are matched by shared words and the summary is the largest edits, and the result says so.
"""
from __future__ import annotations

import asyncio
import ipaddress
import json
import logging
import re
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import httpx

from .citecheck import answer_sentences, missing_numbers, overlap, sigmoid
from .nvidia import served_by
from .origins import is_wikipedia, wiki_page
from .pipeline import retrieval_reason
from .retrieval.text import tokenize
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.editwatch")

WINDOW_DAYS = 30
MAX_PAGES = 3
MAX_SENTENCES = 20
MAX_REVS = 200                # edits read per article (the API's page size is 500)
MAX_WIKITEXT = 600_000
SHORTLIST = 8
MATCH = 0.45                  # combined score for "this article sentence states it"
LEX_MATCH = 0.5               # word overlap alone, without the reranker
SAME = 0.9                    # share of the sentence's word 3-grams already there 30 days ago: unchanged
NEW = 0.35                    # below this share the sentence was not there 30 days ago
CACHE_TTL = 900
CACHE_MAX = 4
REVERT_TAGS = {"mw-undo", "mw-rollback", "mw-manual-revert"}
VANDAL_WORDS = re.compile(r"vandal|non-?constructive|unconstructive|disruptive|\bspam|test edits?\b|\brvv\b|\bHG\b|huggle|"
                          r"cluebot|interceptor|\bRW\b|\bLTA\b|sock|blanking|nonsense", re.I)
REVERT_WORDS = re.compile(r"\b(?:revert(?:ed|ing)?|rv|rvv|undid|undo|rollback|restor(?:e|ed))\b", re.I)
FLAG_TEMPLATES = {
    "current": "Current event", "current event": "Current event", "current related": "Current event",
    "recent death": "Recent death", "ongoing event": "Current event",
    "disputed": "Accuracy disputed", "disputed section": "Accuracy disputed", "dubious": "Dubious claim",
    "pov": "Neutrality disputed", "pov section": "Neutrality disputed", "npov": "Neutrality disputed",
    "update": "May be out of date", "outdated": "May be out of date", "update section": "May be out of date",
    "more citations needed": "More citations needed", "refimprove": "More citations needed",
    "unreliable sources": "Unreliable sources", "recentism": "Recentism",
}
CN_TEMPLATES = re.compile(r"\{\{\s*(?:citation needed|cn|fact)\s*[|}]", re.I)
PROTECTION = {"autoconfirmed": "Semi-protected", "extendedconfirmed": "Extended-protected",
              "templateeditor": "Template-protected", "sysop": "Fully protected"}

_SENT_SPLIT = re.compile(r"(?<=[.!?।。])\s+(?=[^\sa-z])")
_WORD = re.compile(r"\w+", re.U)


# ------------------------------------------------------------------------------------------ wikitext -> sentences
def plain_text(wikitext: str) -> list[dict]:
    """Wikitext to readable sentences, each with its section: references, templates, tables, files and markup removed."""
    t = (wikitext or "")[:MAX_WIKITEXT]
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"<ref[^>/]*/>", "", t, flags=re.I)
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.I | re.S)
    for _ in range(12):                                       # nested templates, innermost first
        t2 = re.sub(r"\{\{[^{}]*\}\}", "", t)
        if t2 == t:
            break
        t = t2
    t = re.sub(r"\{\|.*?\|\}", "", t, flags=re.S)             # tables
    for _ in range(3):                                         # files / categories (captions may hold links)
        t = re.sub(r"\[\[(?:File|Image|Category|Datei|Fichier|Archivo|चित्र|श्रेणी):(?:[^\[\]]|\[\[[^\[\]]*\]\])*\]\]", "", t, flags=re.I)
    t = re.sub(r"\[\[[^\[\]|]*\|([^\[\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[\[([^\[\]]*)\]\]", r"\1", t)
    t = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", t)
    t = re.sub(r"\[https?://[^\]]*\]", "", t)
    t = re.sub(r"'{2,}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("&nbsp;", " ").replace("&ndash;", "–").replace("&mdash;", "—").replace("&amp;", "&")
    out: list[dict] = []
    section = "Introduction"
    for line in t.split("\n"):
        line = line.strip()
        m = re.match(r"^(=+)\s*(.*?)\s*\1$", line)
        if m:
            section = m.group(2) or section
            continue
        line = line.lstrip("*#:;").strip()
        if not line or line.startswith(("|", "!", "{", "}", "__")):
            continue
        for s in _SENT_SPLIT.split(line):
            s = re.sub(r"\s+", " ", s).strip()
            s = re.sub(r"\s+([.,;:!?)])", r"\1", s).replace("( ", "(").replace("()", "").strip()
            if len(s.split()) >= 4:
                out.append({"text": s, "section": section})
    return out


def candidates(sentences: list[dict]) -> list[dict]:
    """Every sentence of the article and every pair of neighbours in the same section (an answer sentence often
    joins two), each with its set of terms for a fast first pass."""
    out = [s | {"terms": set(tokenize(s["text"]))} for s in sentences]
    for a, b in zip(sentences, sentences[1:]):
        if a["section"] == b["section"]:
            t = f"{a['text']} {b['text']}"
            out.append({"text": t, "section": a["section"], "terms": set(tokenize(t)), "pair": True})
    return out


def words(text: str) -> list[str]:
    return [w.lower() for w in _WORD.findall(text or "")]


def grams(text: str, n: int = 3) -> set[tuple[str, ...]]:
    w = words(text)
    if len(w) < n:
        return {tuple(w)} if w else set()
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def compare_then(sentence: str, before: list[dict], before_grams: set | None = None) -> dict:
    """Was this sentence of today's article already there 30 days ago? Share of its word 3-grams found then, every
    number, and the closest sentence from back then."""
    g = grams(sentence)
    pool = before_grams if before_grams is not None else set().union(*(grams(b["text"]) for b in before)) if before else set()
    share = len(g & pool) / len(g) if g else 0.0
    closest, best = "", 0.0
    if share < 0.999:
        for b in before:
            sc, _ = overlap(sentence, b["text"])
            if sc > best:
                best, closest = sc, b["text"]
    lost = missing_numbers(sentence, [closest]) if closest and share < SAME else []
    if share >= SAME and not lost:
        status = "unchanged"
    elif share < NEW and best < 0.5:
        status, lost = "new", []
    else:
        status = "reworded"
    return {"status": status, "kept": round(share, 3),
            "before": closest[:500] if status == "reworded" and best >= 0.35 else "",
            "numbers_changed": lost}


# ------------------------------------------------------------------------------------------ edit history -> activity
def _ts(s: str) -> datetime | None:
    try:
        return datetime.fromisoformat((s or "").replace("Z", "+00:00"))
    except ValueError:
        return None


def is_ip(user: str) -> bool:
    try:
        ipaddress.ip_address(user)
        return True
    except ValueError:
        return False


def is_vandal_fix(rev: dict) -> bool:
    """A revert of vandalism or spam: routine on any popular page, not a sign that editors disagree."""
    return is_revert(rev) and bool(VANDAL_WORDS.search(rev.get("comment") or ""))


def clean_comment(c: str) -> str:
    """An edit summary as plain text: section markers and wiki links made readable."""
    c = re.sub(r"/\*\s*(.*?)\s*\*/", r"\1:", c or "")
    c = re.sub(r"\[\[(?:[^\[\]|]*\|)?([^\[\]]*)\]\]", r"\1", c)
    return re.sub(r"\s+", " ", c).strip(" :")


def is_revert(rev: dict) -> bool:
    return bool(set(rev.get("tags") or []) & REVERT_TAGS) or bool(REVERT_WORDS.search(rev.get("comment") or ""))


def activity(revs: list[dict], now: datetime, wikitext: str = "", protection: list | None = None) -> dict:
    """Edit statistics of the last 30 days and a verdict computed in code: quiet / active / busy / contested."""
    revs = sorted(revs, key=lambda r: r.get("timestamp") or "", reverse=True)
    week = now - timedelta(days=7)
    day = now - timedelta(days=1)
    stamps = [(_ts(r.get("timestamp")), r) for r in revs]
    in7 = [r for t, r in stamps if t and t >= week]
    reverts = [r for r in revs if is_revert(r)]
    vandal = [r for r in reverts if is_vandal_fix(r)]
    disputes = [r for r in reverts if not is_vandal_fix(r)]           # one editor undoing another's content
    disputes7 = [r for r in in7 if is_revert(r) and not is_vandal_fix(r)]
    editors = {r.get("user") or "?" for r in revs}
    anon = sum(1 for r in revs if r.get("anon") or is_ip(r.get("user") or ""))
    flags: list[str] = []
    for m in re.finditer(r"\{\{\s*([^|{}\n]+?)\s*[|}]", (wikitext or "")[:MAX_WIKITEXT]):
        lab = FLAG_TEMPLATES.get(m.group(1).strip().lower().replace("_", " "))
        if lab and lab not in flags:
            flags.append(lab)
    cn = len(CN_TEMPLATES.findall(wikitext or ""))
    prot = ""
    for p in protection or []:
        if p.get("type") == "edit":
            prot = PROTECTION.get(p.get("level") or "", "Protected")
    disputed = any(f in ("Accuracy disputed", "Neutrality disputed") for f in flags)
    if len(disputes) >= 6 or len(disputes7) >= 3 or disputed:
        verdict = "contested"
    elif "Current event" in flags or "Recent death" in flags or len(in7) >= 15:
        verdict = "busy"
    elif len(revs) >= 5:
        verdict = "active"
    else:
        verdict = "quiet"
    last = stamps[0][0] if stamps and stamps[0][0] else None
    return {"edits": len(revs), "edits_7d": len(in7), "edits_1d": sum(1 for t, _ in stamps if t and t >= day),
            "editors": len(editors) if revs else 0, "anon": anon, "reverts": len(reverts), "vandalism": len(vandal), "disputes": len(disputes), "disputes_7d": len(disputes7),
            "bytes": sum(int(r.get("delta") or 0) for r in revs), "truncated": len(revs) >= MAX_REVS,
            "last_edit": last.isoformat().replace("+00:00", "Z") if last else None,
            "flags": flags, "citation_needed": cn, "protection": prot, "verdict": verdict}


def notable_edits(revs: list[dict], k: int = 6) -> list[dict]:
    """The edits worth a look: reverts first, then the largest changes with an edit summary."""
    def size(r):
        return abs(int(r.get("delta") or 0))
    pick = sorted(revs, key=lambda r: (is_vandal_fix(r), not is_revert(r), not (r.get("comment") or "").strip(), -size(r)))[:k]
    return sorted(pick, key=lambda r: r.get("timestamp") or "", reverse=True)


# ------------------------------------------------------------------------------------------ summary of edit summaries
SYSTEM = """You summarise what Wikipedia editors changed in an article recently, ONLY from the numbered edit summaries
given (date, bytes added or removed, the editor's own summary, whether it reverted something). Do not guess what an
edit changed beyond its summary. Write in plain English for a reader. Return ONLY compact JSON:
{"points": [{"text": "...", "edits": [3, 7]}]} with 1 to 3 points, max 22 words each; "edits" are the numbers of
the edit summaries the point comes from. If the summaries say nothing useful, return {"points": []}."""


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_points(raw, n_edits: int) -> list[dict]:
    out = []
    for p in raw if isinstance(raw, list) else []:
        if not isinstance(p, dict):
            continue
        text = re.sub(r"\s+", " ", str(p.get("text") or "")).strip()
        ids = []
        for e in p.get("edits") or []:
            try:
                e = int(e)
            except (TypeError, ValueError):
                continue
            if 1 <= e <= n_edits and e not in ids:
                ids.append(e)
        if text and ids and len(text.split()) <= 40:
            out.append({"text": text[:260], "edits": ids})
    return out[:3]


# ------------------------------------------------------------------------------------------ verdicts
def summarize(items: list[dict], pages: list[dict]) -> dict:
    count = {k: sum(1 for x in items if x["status"] == k) for k in ("unchanged", "reworded", "new", "not_found")}
    checked = count["unchanged"] + count["reworded"] + count["new"]
    ok_pages = [p for p in pages if p.get("ok")]
    worst = "quiet"
    for v in ("active", "busy", "contested"):
        if any(p["activity"]["verdict"] == v for p in ok_pages):
            worst = v
    if not ok_pages:
        verdict = "none"
    elif worst == "contested":
        verdict = "contested"
    elif count["reworded"] or count["new"]:
        verdict = "changed"
    elif worst == "busy":
        verdict = "busy"
    else:
        verdict = "stable"
    return count | {"sentences": len(items), "checked": checked, "pages": len(ok_pages),
                    "edits": sum(p["activity"]["edits"] for p in ok_pages),
                    "reverts": sum(p["activity"]["reverts"] for p in ok_pages),
                    "disputes": sum(p["activity"].get("disputes", 0) for p in ok_pages),
                    "score": round(100 * count["unchanged"] / checked) if checked else None,
                    "verdict": verdict}


def _since(now: datetime) -> str:
    return (now - timedelta(days=WINDOW_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------------------------------ service
class EditWatchService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 15.0):
        self.http, self.timeout = http, max(timeout, 15.0)
        self.headers = {"User-Agent": user_agent}
        self.cache: dict[str, tuple[float, dict]] = {}
        self.sem = asyncio.Semaphore(2)

    async def _api(self, lang: str, params: dict) -> dict:
        async with self.sem:
            r = await polite_get(self.http, f"https://{lang}.wikipedia.org/w/api.php",
                                 {"format": "json", "formatversion": "2", **params}, self.headers, self.timeout)
        data = r.json()
        if "error" in data:
            raise RuntimeError((data["error"].get("info") or "API error")[:120])
        return data

    async def page(self, lang: str, title: str, now: datetime | None = None) -> dict:
        """The article's last 30 days: edits, protection, today's text and the text of 30 days ago (cached 15 min)."""
        key = f"{lang}:{title}"
        hit = self.cache.get(key)
        if hit and time.time() - hit[0] < CACHE_TTL:
            return hit[1]
        now = now or datetime.now(timezone.utc)
        since = _since(now)
        hist = await self._api(lang, {"action": "query", "titles": title, "redirects": "1", "prop": "revisions|info",
                                      "inprop": "protection", "rvprop": "ids|timestamp|user|comment|size|tags|flags",
                                      "rvlimit": str(MAX_REVS), "rvend": since})
        pg = ((hist.get("query") or {}).get("pages") or [{}])[0]
        if pg.get("missing") or pg.get("invalid"):
            raise RuntimeError("page not found")
        title = pg.get("title") or title
        revs = pg.get("revisions") or []
        latest = pg.get("lastrevid") or (revs[0]["revid"] if revs else None)
        # the version that was live 30 days ago (the newest edit at or before that moment)
        base = None
        if revs:
            old = await self._api(lang, {"action": "query", "titles": title, "prop": "revisions",
                                         "rvprop": "ids|timestamp|size", "rvlimit": "1", "rvstart": since})
            ob = ((old.get("query") or {}).get("pages") or [{}])[0].get("revisions") or []
            base = ob[0] if ob else None
        ids = [str(latest)] + ([str(base["revid"])] if base and base.get("revid") != latest else [])
        texts: dict[int, str] = {}
        if latest:
            cont = await self._api(lang, {"action": "query", "revids": "|".join(ids), "prop": "revisions",
                                          "rvprop": "ids|content", "rvslots": "main"})
            for p in (cont.get("query") or {}).get("pages") or []:
                for rv in p.get("revisions") or []:
                    texts[rv.get("revid")] = (((rv.get("slots") or {}).get("main") or {}).get("content") or "")
        # sizes -> bytes added/removed by each edit
        sizes = [r.get("size") or 0 for r in revs] + [(base or {}).get("size") or (revs[-1].get("size") if revs else 0)]
        for i, r in enumerate(revs):
            r["delta"] = (r.get("size") or 0) - sizes[i + 1]
        now_text = texts.get(latest, "")
        then_text = texts.get(base["revid"], now_text) if base else now_text
        out = {"title": title, "lang": lang, "revs": revs, "latest": latest,
               "base": {"revid": base.get("revid"), "timestamp": base.get("timestamp")} if base else None,
               "now": await asyncio.to_thread(lambda: candidates(plain_text(now_text))),
               "then": await asyncio.to_thread(plain_text, then_text) if base and base.get("revid") != latest else None,
               "activity": activity(revs, now, now_text, pg.get("protection") or [])}
        if len(self.cache) >= CACHE_MAX:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), out)
        return out

    async def _summary(self, engine, title: str, revs: list[dict], warnings: list[str]) -> tuple[list[dict], str | None]:
        nv, s = getattr(engine, "nv", None), engine.s
        withc = [r for r in revs if (r.get("comment") or "").strip()][:40]
        if len(withc) < 2 or not getattr(nv, "enabled", False):
            return [], None
        lines = [f"{i}. {r.get('timestamp', '')[:10]} {int(r.get('delta') or 0):+d} bytes"
                 f"{' REVERT' if is_revert(r) else ''}: {clean_comment(r.get('comment') or '')[:160]}" for i, r in enumerate(withc, 1)]
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"ARTICLE: {title}\nEDIT SUMMARIES (newest first):\n" + "\n".join(lines)}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=400), 20)
            except Exception as e:
                log.warning("edit watch summary failed on %s: %r", m, e)
                continue
            pts = clean_points(_json_from(raw).get("points"), len(withc))
            for p in pts:
                p["edits"] = [{"revid": withc[e - 1].get("revid"), "timestamp": withc[e - 1].get("timestamp"),
                               "comment": clean_comment(withc[e - 1].get("comment") or "")[:200]} for e in p["edits"]]
            return pts, served_by(nv, m)
        warnings.append(f"NVIDIA could not sum up the edits to {title}: the largest edits are listed instead")
        return [], None

    async def watch(self, engine, turn: dict) -> dict:
        t0 = time.time()
        now = datetime.now(timezone.utc)
        sources = {s["n"]: s for s in (turn.get("sources") or []) if s.get("n") is not None}
        sentences = answer_sentences(turn.get("answer") or "")
        warnings: list[str] = []
        wiki_ns = [n for n, s in sources.items() if is_wikipedia(s)]
        uses = {n: sum(1 for x in sentences if n in x["cites"]) for n in wiki_ns}
        pages_ns = [n for n in sorted(wiki_ns, key=lambda n: (-uses[n], n)) if uses[n]][:MAX_PAGES]
        if [n for n in wiki_ns if uses[n] and n not in pages_ns]:
            warnings.append(f"Watched the {MAX_PAGES} most-cited Wikipedia articles")

        async def load(n: int):
            lang, title = wiki_page(sources[n]["url"])
            return await self.page(lang, title, now)

        loaded = await asyncio.gather(*(load(n) for n in pages_ns), return_exceptions=True)
        pages: dict[int, dict] = {}
        for n, res in zip(pages_ns, loaded):
            if isinstance(res, Exception):
                log.warning("edit watch: could not read %s: %r", sources[n].get("url"), res)
                warnings.append(f"Could not read the edit history of [{n}] {sources[n].get('title', '')} ({err_label(res)})")
            else:
                pages[n] = res

        todo = [(i, s, [n for n in s["cites"] if n in pages]) for i, s in enumerate(sentences)]
        todo = [t for t in todo if t[2]][:MAX_SENTENCES]

        # which sentence of today's article states each answer sentence: NVIDIA Rerank 8B over a shortlist
        def short(text: str, n: int) -> list[int]:
            cand = pages[n]["now"]
            terms = set(tokenize(text))
            if not terms:
                return []
            first = sorted(range(len(cand)), key=lambda j: -len(terms & cand[j]["terms"]))[:SHORTLIST * 3]
            scored = sorted(first, key=lambda j: -overlap(text, cand[j]["text"])[0])
            return [j for j in scored[:SHORTLIST] if overlap(text, cand[j]["text"])[0] > 0.15]

        needs = [(i, s, n) for i, s, wn in todo for n in wn if pages[n]["then"] is not None]
        jobs = [(i, s, n, short(s["text"], n)) for i, s, n in needs]
        logits: dict[tuple[int, int], list[float] | None] = {}
        nv = getattr(engine, "nv", None)
        mode = "lexical"
        if jobs and nv is not None and getattr(nv, "enabled", False):
            sem = asyncio.Semaphore(4)

            async def rr(s, n, idx):
                if not idx:
                    return []
                async with sem:
                    return await asyncio.wait_for(nv.rerank(s["text"], [pages[n]["now"][j]["text"] for j in idx]), 12)

            res = await asyncio.gather(*(rr(s, n, idx) for _, s, n, idx in jobs), return_exceptions=True)
            errs = [r for r in res if isinstance(r, Exception)]
            if errs and len(errs) * 2 > len(res):
                warnings.append(f"NVIDIA reranker not used ({retrieval_reason(errs[0])}): sentences matched by shared words only")
            else:
                mode = "nvidia"
                for (i, _, n, _), r in zip(jobs, res):
                    logits[(i, n)] = None if isinstance(r, Exception) else r
        elif jobs:
            warnings.append("NVIDIA reranker not configured: sentences matched by shared words only")
        elif pages and not needs:
            mode = "history"                 # no article was edited in 30 days: nothing to match, nothing changed

        then_grams = {n: set().union(*(grams(b["text"]) for b in p["then"])) if p["then"] else set()
                      for n, p in pages.items()}
        items: list[dict] = []
        for i, s, wn in todo:
            quiet = [n for n in wn if pages[n]["then"] is None]
            best = None
            for n in wn:
                if pages[n]["then"] is None:
                    continue
                idx = next((j[3] for j in jobs if j[0] == i and j[2] == n), [])
                lg = logits.get((i, n))
                for k, j in enumerate(idx):
                    sent = pages[n]["now"][j]
                    lx, _ = overlap(s["text"], sent["text"])
                    if lg is not None and k < len(lg):
                        sc, ok = 0.5 * sigmoid(lg[k] + 2.5) + 0.5 * lx, None
                        ok = sc >= MATCH
                    else:
                        sc, ok = lx, lx >= LEX_MATCH
                    if ok and (best is None or sc > best["score"]):
                        best = {"n": n, "j": j, "score": round(sc, 3), "rerank": round(lg[k], 3) if lg is not None and k < len(lg) else None}
            if best is None and quiet:
                n = quiet[0]
                items.append({"i": i, "text": s["text"], "cites": s["cites"], "n": n, "status": "unchanged",
                              "quiet_page": True, "page_title": pages[n]["title"]})
                continue
            if best is None:
                n = wn[0]
                items.append({"i": i, "text": s["text"], "cites": s["cites"], "n": n, "status": "not_found",
                              "page_title": pages[n]["title"]})
                continue
            n = best["n"]
            sent = pages[n]["now"][best["j"]]
            cmp = compare_then(sent["text"], pages[n]["then"], then_grams[n])
            items.append({"i": i, "text": s["text"], "cites": s["cites"], "n": n, "status": cmp["status"],
                          "page_title": pages[n]["title"], "now": sent["text"][:500], "section": sent["section"],
                          "before": cmp["before"], "kept": cmp["kept"], "numbers_changed": cmp["numbers_changed"],
                          "score": best["score"], "rerank": best["rerank"]})

        # per article: activity, notable edits, and what editors changed (NVIDIA Nemotron over the edit summaries)
        summaries = await asyncio.gather(*(self._summary(engine, pages[n]["title"], pages[n]["revs"], warnings)
                                           for n in pages), return_exceptions=True)
        page_out = []
        model = None
        for (n, p), sm in zip(pages.items(), summaries):
            pts, m = ([], None) if isinstance(sm, Exception) else sm
            model = model or m
            lang, title = p["lang"], p["title"]
            base = f"https://{lang}.wikipedia.org/w/index.php?title={quote(title.replace(' ', '_'))}"
            page_out.append({
                "n": n, "ok": True, "title": title, "url": sources[n].get("url") or "",
                "history_url": f"{base}&action=history",
                "diff_url": f"{base}&diff=cur&oldid={p['base']['revid']}" if p["base"] and p["then"] is not None else "",
                "since": p["base"]["timestamp"] if p["base"] else None,
                "activity": p["activity"], "summary": pts,
                "edits": [{"revid": r.get("revid"), "timestamp": r.get("timestamp"), "user": r.get("user") or "",
                           "anon": bool(r.get("anon")) or is_ip(r.get("user") or ""), "delta": int(r.get("delta") or 0),
                           "comment": clean_comment(r.get("comment") or "")[:200], "revert": is_revert(r),
                           "vandalism": is_vandal_fix(r),
                           "url": f"https://{lang}.wikipedia.org/w/index.php?diff={r.get('revid')}"}
                          for r in notable_edits(p["revs"])],
                "sentences": sum(1 for x in items if x["n"] == n)})
        for n in pages_ns:
            if n not in pages:
                page_out.append({"n": n, "ok": False, "title": sources[n].get("title") or "", "url": sources[n].get("url") or ""})
        items.sort(key=lambda x: x["i"])
        if not wiki_ns:
            warnings.append("This answer cites no Wikipedia article, so there is no edit history to watch")
        return {"mode": mode, "model": model, "rerank": engine.s.rerank_model if mode == "nvidia" and jobs else None,
                "question": turn.get("question", ""), "window_days": WINDOW_DAYS, "items": items, "pages": page_out,
                "summary": summarize(items, page_out), "checked_at": now.isoformat().replace("+00:00", "Z"),
                "warnings": warnings, "seconds": round(time.time() - t0, 2)}
