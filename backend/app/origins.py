"""Original sources: for every sentence of an answer that cites Wikipedia, the reference Wikipedia itself gives there.

Wikipedia is a summary of other sources, and many teachers, editors and fact-checkers want the original: the
newspaper article, the book page, the paper. This panel goes one step further back than any chatbot does.

   stored answer ──► the sentences that cite a Wikipedia source (code)
                 ──► MediaWiki parse API: the article's real HTML, read once (cached 30 min), split in code into
                     the passages between footnote markers, so every passage knows which footnotes Wikipedia put
                     right after it ("... founded in 1993.[5][6]"), plus "citation needed" flags and the section
                     it sits in; footnotes are resolved to their reference (title, authors, work, date, URL,
                     archive, DOI, ISBN from the COinS metadata Wikipedia embeds), shortened footnotes
                     ("Smith 2005, p. 12") to the full book in the bibliography
                 ──► NVIDIA Nemotron Rerank 8B reads the answer sentence against the best passages of the article
                     (shortlisted by shared words), code adds the share of words in common and checks that every
                     number in the sentence is in the passage
                 ──► each sentence: *Traced* (the passage and the references Wikipedia gives for it), *No reference
                     on Wikipedia* (the passage has no footnote), *Citation needed* (Wikipedia's editors flagged it)
                     or *Not found on the page*. Sentences citing a paper are already primary sources.

No model writes anything: every reference is Wikipedia's own record. Without NVIDIA the passages are matched by
shared words and numbers only, and the result says so. Only small JSON leaves the server (512 MB plan).
"""
from __future__ import annotations

import asyncio
import logging
import re
import time
from html.parser import HTMLParser
from urllib.parse import parse_qs, quote, unquote, urlparse

import httpx

from .citecheck import answer_sentences, missing_numbers, overlap, sigmoid
from .pipeline import retrieval_reason
from .retrieval.text import tokenize
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.origins")

MAX_PAGES = 3
MAX_SENTENCES = 20
MAX_HTML = 3_000_000          # characters of article HTML read at most
WINDOW = 3                   # consecutive footnoted pieces of a paragraph tried as one passage
PART_SHARE = 0.2             # each piece of a run must hold this share of the claim's words
SHORTLIST = 10               # passages per sentence sent to the reranker
MATCH = 0.45                 # combined score for "this passage says it"
LEAD_MATCH = 0.3             # claim vs the article's opening, when the opening's sentence is then found in the body
REF_MARGIN = 0.15            # a passage with a footnote may score this much lower than the best one and still win
CACHE_TTL = 1800
CACHE_MAX = 8
W_RR = 0.5                   # combined = 0.5 * reranker strength + 0.5 * word overlap
RR_SHIFT = 2.5

VOID = {"br", "img", "hr", "wbr", "input", "meta", "link", "area", "col", "source", "track", "embed", "param"}
SKIP_CLASSES = {"mw-editsection", "mw-cite-backlink", "navbox", "reflist-upper-alpha", "noprint", "metadata",
                "mw-empty-elt", "sistersitebox", "shortdescription"}
KINDS = {"news": "news", "newspaper": "news", "web": "web", "book": "book", "journal": "journal", "magazine": "magazine",
         "thesis": "thesis", "conference": "paper", "arxiv": "paper", "report": "report", "techreport": "report",
         "press": "press release", "pressrelease": "press release", "av-media": "video", "episode": "video",
         "interview": "interview", "encyclopaedia": "encyclopedia", "podcast": "audio", "speech": "speech",
         "patent": "patent", "map": "map", "court": "court", "document": "document", "tweet": "social", "sign": "web"}
WIKI_HOST = re.compile(r"^([a-z\-]{2,12})\.(?:m\.)?wikipedia\.org$")
PAGE_REF = re.compile(r"\bpp?\.\s*[\dxivlc][\w\u2013\-–, ]{0,24}", re.I)
_WS = re.compile(r"\s+")


def _clean(text: str, limit: int = 0) -> str:
    t = _WS.sub(" ", text or "").strip()
    t = re.sub(r"\s+([.,;:!?)\]])", r"\1", t).replace("( ", "(")
    return t[:limit] if limit else t


def wiki_page(url: str) -> tuple[str, str] | None:
    """(language, title) of a Wikipedia article URL, or None."""
    try:
        u = urlparse(url or "")
    except ValueError:
        return None
    m = WIKI_HOST.match((u.hostname or "").lower())
    if not m or not u.path.startswith("/wiki/"):
        return None
    title = unquote(u.path[len("/wiki/"):]).replace("_", " ").strip()
    if not title or title.split(":", 1)[0] in {"Special", "File", "Talk", "Wikipedia", "Help", "Category", "Template"}:
        return None
    return m.group(1), title


def is_wikipedia(src: dict) -> bool:
    return (src.get("source") == "wikipedia" or "wikipedia.org" in (src.get("domain") or "")) and bool(wiki_page(src.get("url") or ""))


def is_paper(src: dict) -> bool:
    return src.get("source") in ("openalex", "arxiv") or "doi.org" in (src.get("url") or "") or "arxiv.org" in (src.get("url") or "")


# ------------------------------------------------------------------------------------------ HTML -> passages + references
class WikiHTML(HTMLParser):
    """One pass over a MediaWiki parser-output page: paragraphs split at footnote markers, footnotes, bibliography."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, str]] = []       # (tag, role)
        self.paras: list[dict] = []
        self.segs: list[dict] | None = None          # segments of the paragraph being read
        self.buf: list[str] = []
        self.section = {"id": "", "title": ""}
        self.head_buf: list[str] | None = None
        self.head_id = ""
        self.ref_href = ""
        self.ref_label: list[str] = []
        self.flag_buf: list[str] = []
        self.notes: dict[str, dict] = {}
        self.note: dict | None = None
        self.cites: dict[str, dict] = {}
        self.cite: dict | None = None
        self.last_cite: dict | None = None
        self.skip = 0

    # -- helpers
    def _roles(self) -> set[str]:
        return {r for _, r in self.stack}

    def _flush(self, notes: list[dict] | None = None, flag: str | None = None):
        if self.segs is None:
            return
        text = "".join(self.buf)
        self.buf = []
        if text.strip():
            self.segs.append({"text": text, "notes": list(notes or []), "flags": [flag] if flag else []})
        elif self.segs:
            if notes:
                self.segs[-1]["notes"].extend(n for n in notes if n not in self.segs[-1]["notes"])
            if flag and flag not in self.segs[-1]["flags"]:
                self.segs[-1]["flags"].append(flag)

    # -- parser callbacks
    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        cls = set((a.get("class") or "").split())
        role = ""
        roles = self._roles()
        if tag in ("style", "script", "table", "figure") or cls & SKIP_CLASSES and tag != "sup":
            role = "skip"
        elif tag == "sup" and "reference" in cls:
            role = "ref"
            self.ref_href, self.ref_label = "", []
        elif tag == "sup" and ("Inline-Template" in cls or "Template-Fact" in cls):
            role = "flag"
            self.flag_buf = []
        elif tag == "p" and not self.skip and "note" not in roles:
            role = "p"
            self.segs, self.buf = [], []
        elif tag in ("h2", "h3", "h4") and not self.skip:
            role = "head"
            self.head_buf, self.head_id = [], a.get("id") or ""
        elif tag == "span" and "mw-headline" in cls and self.head_buf is not None:
            self.head_id = a.get("id") or self.head_id
        elif tag == "li" and (a.get("id") or "").startswith("cite_note-"):
            role = "note"
            self.note = {"id": a["id"], "text": [], "cites": [], "links": [], "harv": []}
            self.notes[a["id"]] = self.note
        elif tag == "cite" and not self.skip:
            role = "cite"
            kind = next((KINDS[c.lower()] for c in cls if c.lower() in KINDS), "other")
            self.cite = {"id": a.get("id") or "", "kind": kind, "text": [], "links": [], "coins": ""}
            self.last_cite = self.cite
            if self.note is not None:
                self.note["cites"].append(self.cite)
            if self.cite["id"]:
                self.cites.setdefault(self.cite["id"], self.cite)
        elif tag == "span" and "Z3988" in cls:
            if self.last_cite is not None and not self.last_cite["coins"]:
                self.last_cite["coins"] = a.get("title") or ""
            role = "skip"
        elif tag == "a":
            href = a.get("href") or ""
            if "ref" in roles:
                self.ref_href = href
            elif self.cite is not None or self.note is not None:
                if href.startswith("#CITEREF") and self.note is not None and self.cite is None:
                    self.note["harv"].append(href[1:])
                elif href.startswith(("http://", "https://", "//")):
                    role = "a_ext"
                    link = {"href": ("https:" + href) if href.startswith("//") else href, "text": []}
                    (self.cite if self.cite is not None else self.note)["links"].append(link)
        if role == "skip" or role == "ref" or role == "flag":
            self.skip += 1 if role == "skip" else 0
        self.stack.append((tag, role))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        idx = next((i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag), None)
        if idx is None:
            return
        while len(self.stack) > idx:
            t, role = self.stack.pop()
            self._close(role)

    def _close(self, role: str):
        if role == "skip":
            self.skip = max(0, self.skip - 1)
        elif role == "ref":
            m = re.search(r"#(cite_note-[^\s\"']+)", self.ref_href)
            if m and self.segs is not None:
                label = re.sub(r"[^\w]", "", "".join(self.ref_label)) or "?"
                self._flush([{"id": unquote(m.group(1)), "label": label}])
        elif role == "flag":
            flag = _clean("".join(self.flag_buf)).strip("[] ").lower()
            if flag and self.segs is not None and len(flag) < 40:
                self._flush(flag=flag)
        elif role == "p":
            self._flush()
            segs = [s | {"text": _clean(s["text"], 1500)} for s in (self.segs or [])]
            segs = [s for s in segs if s["text"]]
            if sum(len(s["text"]) for s in segs) >= 40:
                self.paras.append({"section": dict(self.section), "segments": segs})
            self.segs, self.buf = None, []
        elif role == "head":
            title = _clean("".join(self.head_buf or []))
            self.section = {"id": self.head_id or title.replace(" ", "_"), "title": title}
            self.head_buf = None
        elif role == "note":
            self.note = None
        elif role == "cite":
            self.cite = None

    def handle_data(self, data):
        roles = self._roles()
        if "ref" in roles:
            self.ref_label.append(data)
            return
        if "flag" in roles:
            self.flag_buf.append(data)
            return
        if self.skip:
            return
        if self.head_buf is not None:
            self.head_buf.append(data)
            return
        if self.note is not None:
            self.note["text"].append(data)
        if self.cite is not None:
            self.cite["text"].append(data)
        if "a_ext" in roles:
            owner = self.cite if self.cite is not None else self.note
            if owner is not None and owner["links"]:
                owner["links"][-1]["text"].append(data)
        if self.segs is not None and self.note is None:
            self.buf.append(data)


def _coins(title: str) -> dict:
    """COinS (OpenURL ContextObject) metadata Wikipedia embeds after every citation template."""
    if not title:
        return {}
    q = parse_qs(title, keep_blank_values=False)
    g = lambda k: _clean((q.get(k) or [""])[0])                     # noqa: E731
    authors = [_clean(x) for x in q.get("rft.au", []) if x.strip()]
    last, first = g("rft.aulast"), g("rft.aufirst")
    if last and not any(last in x for x in authors):
        authors.insert(0, f"{first} {last}".strip())
    ids = q.get("rft_id", [])
    doi = next((x.split("info:doi/", 1)[1] for x in ids if x.startswith("info:doi/")), "")
    return {"title": g("rft.atitle") or g("rft.btitle") or g("rft.title") or g("rft.jtitle"),
            "work": g("rft.jtitle") if (g("rft.atitle") or g("rft.btitle")) else "",
            "publisher": g("rft.pub"), "date": g("rft.date"), "authors": authors[:6],
            "isbn": g("rft.isbn"), "doi": doi,
            "url": next((x for x in ids if x.startswith("http")), "")}


def _ref(cite: dict, page: str = "") -> dict:
    text = _clean("".join(cite.get("text") or []), 400)
    meta = _coins(cite.get("coins") or "")
    links = [{"href": l["href"], "text": _clean("".join(l["text"]))} for l in cite.get("links") or []]
    archive = next((l["href"] for l in links if l["text"].lower().startswith("archived") or "web.archive.org" in l["href"]
                    or "archive.today" in l["href"] or "archive.ph" in l["href"]), "")
    url = next((l["href"] for l in links if l["href"] != archive and "doi.org" not in l["href"]
                and "isbn" not in l["href"].lower() and "worldcat" not in l["href"]), "") or meta.get("url", "")
    title = meta.get("title") or next((l["text"].strip('"“”') for l in links if l["href"] == url and l["text"]), "")
    if not title:
        m = re.search(r"[\"“]([^\"”]{4,200})[\"”]", text)
        title = m.group(1) if m else text[:160]
    doi = meta.get("doi") or next((l["href"].split("doi.org/", 1)[1] for l in links if "doi.org/" in l["href"]), "")
    return {"kind": cite.get("kind") or "other", "title": title[:240], "authors": meta.get("authors") or [],
            "work": (meta.get("work") or "")[:120], "publisher": (meta.get("publisher") or "")[:120],
            "date": (meta.get("date") or "")[:20], "url": url, "archive_url": archive if archive != url else "",
            "doi": doi[:120], "isbn": (meta.get("isbn") or "")[:20], "page": page, "text": text}


def resolve_note(note: dict, cites: dict[str, dict]) -> list[dict]:
    """The reference(s) behind one footnote. Shortened footnotes point at the bibliography (#CITEREF...)."""
    text = _clean("".join(note.get("text") or []), 400)
    if note.get("cites"):
        return [_ref(c) for c in note["cites"][:3]]
    m = PAGE_REF.search(text)
    page = m.group(0).strip(" ,") if m else ""
    out = [_ref(cites[h], page) for h in note.get("harv") or [] if h in cites]
    if out:
        return out[:3]
    if not text:
        return []
    links = [{"href": l["href"], "text": _clean("".join(l["text"]))} for l in note.get("links") or []]
    url = links[0]["href"] if links else ""
    return [{"kind": "note", "title": (links[0]["text"] if links and len(links[0]["text"]) > 3 else text)[:240],
             "authors": [], "work": "", "publisher": "", "date": "", "url": url, "archive_url": "", "doi": "",
             "isbn": "", "page": "", "text": text}]


def parse_article(html: str) -> dict:
    """Article HTML -> {"passages": [...], "refs": {note id: [reference, ...]}}."""
    p = WikiHTML()
    try:
        p.feed((html or "")[:MAX_HTML])
        p.close()
    except Exception as e:                      # a broken page must not break the panel
        log.warning("wiki html parse stopped: %r", e)
    refs = {nid: resolve_note(n, p.cites) for nid, n in p.notes.items()}
    passages = []
    for pi, para in enumerate(p.paras):
        segs = para["segments"]
        # a sentence of an answer often sums up two or three footnoted pieces of one paragraph, so runs of up to
        # WINDOW consecutive pieces are candidates too (their footnotes together)
        for si in range(len(segs)):
            for w in range(1, WINDOW + 1):
                part = segs[si:si + w]
                if len(part) < w:
                    break
                notes = list({n["id"]: n for s in part for n in s["notes"]}.values())
                flags = list(dict.fromkeys(f for s in part for f in s["flags"]))
                passages.append({"para": pi, "seg": si, "len": w, "text": " ".join(s["text"] for s in part)[:1800],
                                 "parts": [s["text"] for s in part] if w > 1 else [],
                                 "notes": notes, "flags": flags, "section": para["section"]["title"],
                                 "section_id": para["section"]["id"], "lead": not para["section"]["title"]})
    # books of the bibliography and "Further reading" (cite book with an id), footnoted or not: used by Books
    bib = [_ref(c) for c in p.cites.values() if c.get("kind") == "book"][:80]
    return {"passages": passages, "refs": refs, "bib": bib, "paragraphs": len(p.paras)}


# ------------------------------------------------------------------------------------------ matching
def _key(r: dict) -> str:
    return (r.get("doi") or r.get("url") or r.get("isbn") or (r.get("title") or r.get("text") or "")[:80]).lower().strip()


def choose(claim: str, passages: list[dict], logits: list[float] | None = None) -> dict | None:
    """The passage that states the claim. logits: rerank logits aligned with `passages` (None = word overlap only).
    Prefers a passage that carries a footnote when it is almost as good as the best one (an article's opening often
    says the same thing without a footnote; the body gives the reference)."""
    scored = []
    terms = set(tokenize(claim))
    for i, ps in enumerate(passages):
        if not fits(terms, ps):
            continue
        lex, quote_ = overlap(claim, ps["text"])
        rr = None
        if logits is not None and i < len(logits) and logits[i] is not None and logits[i] == logits[i] and logits[i] != float("-inf"):
            rr = sigmoid(logits[i] + RR_SHIFT)
        score = W_RR * rr + (1 - W_RR) * lex if rr is not None else lex
        miss = missing_numbers(claim, [ps["text"]])
        if miss:
            score *= 0.8
        scored.append({"i": i, "score": round(score, 3), "overlap": lex, "rerank": None if rr is None else round(rr, 3),
                       "missing": miss, "quote": quote_})
    if not scored:
        return None
    size = lambda x: (x["score"], -passages[x["i"]].get("len", 1))      # noqa: E731  equal score: fewer pieces
    best = max(scored, key=size)
    with_ref = [x for x in scored if passages[x["i"]]["notes"]]
    best_ref = max(with_ref, key=size) if with_ref else None
    pick = best
    if best_ref and best_ref["score"] >= MATCH and best_ref["score"] >= best["score"] - REF_MARGIN:
        pick = best_ref
    return pick | {"lead_unreferenced": pick is not best and passages[best["i"]]["lead"] and not passages[best["i"]]["notes"]}


def fits(terms: set[str], passage: dict) -> bool:
    """A run of several pieces is a candidate only if every piece shares words with the claim, so a footnote of
    the next sentence is never credited to this one."""
    if not passage.get("parts"):
        return True
    return bool(terms) and all(len(set(tokenize(p)) & terms) / len(terms) >= PART_SHARE for p in passage["parts"])


def via_lead(claim: str, pick: dict, passages: list[dict]) -> dict | None:
    """An article's opening sums up its body and rarely carries footnotes. When an answer sentence matches only the
    opening, the opening's own sentence is looked up in the body, where Wikipedia gives the reference."""
    quote_ = pick.get("quote") or ""
    body = [p for p in passages if p["notes"] and not p["lead"]]
    if len(quote_.split()) < 5 or not body:
        return None
    idx = shortlist(quote_, body)
    hop = choose(quote_, [body[j] for j in idx])
    if not hop or hop["score"] < MATCH or not body[idx[hop["i"]]]["notes"]:
        return None
    found = body[idx[hop["i"]]]
    return pick | {"passage": found, "missing": missing_numbers(claim, [found["text"], quote_]),
                   "lead_unreferenced": True, "via": quote_, "hop_score": hop["score"]}


def shortlist(claim: str, passages: list[dict], k: int = SHORTLIST) -> list[int]:
    terms = set(tokenize(claim))
    ok = [i for i in range(len(passages)) if fits(terms, passages[i])]
    ranked = sorted(ok, key=lambda i: -overlap(claim, passages[i]["text"])[0])
    return ranked[:k]


def status_of(pick: dict | None, passage: dict | None) -> str:
    if not pick or not passage or pick["score"] < (LEAD_MATCH if pick.get("via") else MATCH):
        return "not_found"
    if passage["notes"]:
        return "traced"
    if any("citation needed" in f or "citation" in f for f in passage["flags"]):
        return "citation_needed"
    return "unreferenced"


def summarize(items: list[dict], originals: list[dict]) -> dict:
    count = {k: sum(1 for x in items if x["status"] == k)
             for k in ("traced", "unreferenced", "citation_needed", "not_found", "primary")}
    kinds: dict[str, int] = {}
    for o in originals:
        kinds[o["kind"]] = kinds.get(o["kind"], 0) + 1
    wiki = sum(count[k] for k in ("traced", "unreferenced", "citation_needed", "not_found"))
    return count | {"sentences": len(items), "wiki_sentences": wiki, "originals": len(originals),
                    "kinds": dict(sorted(kinds.items(), key=lambda kv: -kv[1])),
                    "with_url": sum(1 for o in originals if o["url"] or o["doi"]),
                    "score": round(100 * count["traced"] / wiki) if wiki else None}


# ------------------------------------------------------------------------------------------ service
class OriginsService:
    def __init__(self, http: httpx.AsyncClient, user_agent: str, timeout: float = 15.0):
        self.http, self.timeout = http, max(timeout, 15.0)
        self.headers = {"User-Agent": user_agent}
        self.cache: dict[str, tuple[float, dict]] = {}
        self.sem = asyncio.Semaphore(2)

    async def article(self, lang: str, title: str) -> dict:
        key = f"{lang}:{title}"
        hit = self.cache.get(key)
        if hit and time.time() - hit[0] < CACHE_TTL:
            return hit[1]
        params = {"action": "parse", "page": title, "prop": "text", "format": "json", "formatversion": "2",
                  "redirects": "1", "disableeditsection": "1", "disabletoc": "1", "disablelimitreport": "1"}
        async with self.sem:
            r = await polite_get(self.http, f"https://{lang}.wikipedia.org/w/api.php", params, self.headers, self.timeout)
        data = r.json()
        if "error" in data:
            raise RuntimeError((data["error"].get("info") or "page not found")[:120])
        html = (data.get("parse") or {}).get("text") or ""
        if isinstance(html, dict):                    # formatversion=1 shape
            html = html.get("*", "")
        parsed = await asyncio.to_thread(parse_article, html)
        parsed["title"] = (data.get("parse") or {}).get("title") or title
        if len(self.cache) >= CACHE_MAX:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), parsed)
        return parsed

    async def origins(self, engine, turn: dict) -> dict:
        t0 = time.time()
        sources = {s["n"]: s for s in (turn.get("sources") or []) if s.get("n") is not None}
        sentences = answer_sentences(turn.get("answer") or "")
        warnings: list[str] = []
        wiki_ns = [n for n, s in sources.items() if is_wikipedia(s)]
        uses = {n: sum(1 for x in sentences if n in x["cites"]) for n in wiki_ns}
        pages_ns = [n for n in sorted(wiki_ns, key=lambda n: (-uses[n], n)) if uses[n]][:MAX_PAGES]
        skipped = [n for n in wiki_ns if uses[n] and n not in pages_ns]
        if skipped:
            warnings.append(f"Read the {MAX_PAGES} most-cited Wikipedia articles; {len(skipped)} other(s) not traced")

        async def load(n: int):
            lang, title = wiki_page(sources[n]["url"])
            return await self.article(lang, title)

        loaded = await asyncio.gather(*(load(n) for n in pages_ns), return_exceptions=True)
        pages: dict[int, dict] = {}
        page_info = []
        for n, res in zip(pages_ns, loaded):
            src = sources[n]
            if isinstance(res, Exception):
                log.warning("origins: could not read %s: %r", src.get("url"), res)
                warnings.append(f"Could not read Wikipedia's page for [{n}] {src.get('title', '')} ({err_label(res)})")
                page_info.append({"n": n, "title": src.get("title") or "", "url": src.get("url") or "", "ok": False,
                                  "passages": 0, "footnotes": 0})
                continue
            pages[n] = res
            page_info.append({"n": n, "title": res.get("title") or src.get("title") or "", "url": src.get("url") or "",
                              "ok": True, "passages": res.get("paragraphs", len(res["passages"])), "footnotes": len(res["refs"])})

        # which sentences to trace, against which page
        todo = []
        items: list[dict] = []
        for i, s in enumerate(sentences):
            wn = [n for n in s["cites"] if n in pages]
            if wn:
                todo.append((i, s, wn))
            elif any(n in sources and is_paper(sources[n]) for n in s["cites"]):
                n = next(n for n in s["cites"] if n in sources and is_paper(sources[n]))
                items.append({"i": i, "text": s["text"], "cites": s["cites"], "status": "primary", "n": n})
        todo = todo[:MAX_SENTENCES]

        # NVIDIA Rerank 8B over a word-overlap shortlist of each page's passages
        nv = getattr(engine, "nv", None)
        jobs = [(i, s, n, shortlist(s["text"], pages[n]["passages"])) for i, s, wn in todo for n in wn]
        logits: dict[tuple[int, int], list[float] | None] = {}
        mode = "lexical"
        if jobs and nv is not None and getattr(nv, "enabled", False):
            sem = asyncio.Semaphore(4)

            async def rr(s, n, idx):
                async with sem:
                    return await asyncio.wait_for(nv.rerank(s["text"], [pages[n]["passages"][j]["text"] for j in idx]), 15)

            res = await asyncio.gather(*(rr(s, n, idx) for _, s, n, idx in jobs), return_exceptions=True)
            errs = [r for r in res if isinstance(r, Exception)]
            if errs and len(errs) * 2 > len(res):
                warnings.append(f"NVIDIA reranker not used ({retrieval_reason(errs[0])}): passages matched by shared words and numbers only")
            else:
                mode = "nvidia"
                if errs:
                    warnings.append(f"{len(errs)} sentence(s) matched by shared words only")
                for (i, _, n, _), r in zip(jobs, res):
                    logits[(i, n)] = None if isinstance(r, Exception) else r
        elif jobs:
            warnings.append("NVIDIA reranker not configured: passages matched by shared words and numbers only")

        originals: list[dict] = []
        okey: dict[str, int] = {}
        for i, s, wn in todo:
            best = None
            for n in wn:
                ps = pages[n]["passages"]
                idx = next((job[3] for job in jobs if job[0] == i and job[2] == n), [])
                lg = logits.get((i, n))
                pick = choose(s["text"], [ps[j] for j in idx], lg)
                if pick is None:
                    continue
                pick = pick | {"n": n, "passage": ps[idx[pick["i"]]]}
                if pick["score"] >= LEAD_MATCH and not pick["passage"]["notes"] and pick["passage"]["lead"]:
                    pick = via_lead(s["text"], pick, ps) or pick
                if best is None or (pick["score"] + (0.1 if pick["passage"]["notes"] else 0)) > (best["score"] + (0.1 if best["passage"]["notes"] else 0)):
                    best = pick
            n = best["n"] if best else wn[0]
            src = sources[n]
            passage = best["passage"] if best else None
            st = status_of(best, passage)
            item = {"i": i, "text": s["text"], "cites": s["cites"], "status": st, "n": n,
                    "page_title": pages[n].get("title") or src.get("title") or "", "page_url": src.get("url") or "",
                    "score": best["score"] if best else 0.0, "rerank": best["rerank"] if best else None,
                    "refs": [], "notes": []}
            if passage and st != "not_found":
                base = src.get("url") or ""
                item |= {"passage": passage["text"][:700], "section": passage["section"] or "Introduction",
                         "section_url": f"{base}#{quote(passage['section_id'])}" if passage["section_id"] else base,
                         "flags": passage["flags"], "missing": best["missing"],
                         "lead_unreferenced": bool(best.get("lead_unreferenced")), "lead_quote": best.get("via") or ""}
                for note in passage["notes"][:4]:
                    refs = pages[n]["refs"].get(note["id"]) or []
                    item["notes"].append({"label": note["label"], "url": f"{base}#{quote(note['id'])}"})
                    for r in refs:
                        k = _key(r)
                        if not k:
                            continue
                        if k not in okey:
                            okey[k] = len(originals)
                            originals.append(r | {"used_by": [], "page": r.get("page") or "", "n": n,
                                                  "note_label": note["label"], "note_url": f"{base}#{quote(note['id'])}"})
                        j = okey[k]
                        if i not in originals[j]["used_by"]:
                            originals[j]["used_by"].append(i)
                        if j not in item["refs"]:
                            item["refs"].append(j)
                if st == "traced" and not item["refs"]:
                    item["status"] = "unreferenced"            # footnote present but empty / unreadable
            items.append(item)
        items.sort(key=lambda x: x["i"])
        if not wiki_ns:
            warnings.append("This answer cites no Wikipedia article, so there is nothing to trace back")
        return {"mode": mode, "model": engine.s.rerank_model if mode == "nvidia" else None,
                "question": turn.get("question", ""), "items": items, "originals": originals,
                "summary": summarize(items, originals), "pages": page_info,
                "sources": [{"n": s["n"], "title": s.get("title") or "", "url": s.get("url") or "",
                             "domain": s.get("domain") or ""} for s in sources.values()],
                "warnings": warnings, "seconds": round(time.time() - t0, 2)}
