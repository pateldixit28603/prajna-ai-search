"""Find sources: paste a sentence from your writing, get real references you can cite.

Chatbots asked for references often invent them: a plausible title, real-sounding authors, a DOI
that goes nowhere. Prajna never writes a reference. Every one comes from a record that exists:

   your sentence ──► the normal retrieval pipeline (Nemotron plans the searches; Wikipedia,
                     OpenAlex and arXiv are searched; Embed 1B + Rerank 8B pick the passages
                     when NVIDIA has them up)
                 ──► Nemotron Lightning labels every passage: does it back the sentence,
                     say otherwise, or only touch the topic? (the fact-check judge)
                 ──► references are grouped per source and formatted HERE, in code, from the
                     record's own metadata (authors, year, title, venue, DOI, edit date):
                     APA 7, MLA 9, Chicago (author-date), Harvard and BibTeX

The model never writes a title, an author or a DOI, so a citation can't be made up. Without
NVIDIA the closest sources are still listed with their passages and ready citations; the page
says they were not judged.
"""
from __future__ import annotations

import re
import time
import unicodedata
from datetime import date, datetime

from . import lang as L
from .factcheck import judge, pick_evidence

MAX_TEXT = 600
MAX_REFS = 6
CITABLE = ("openalex", "arxiv", "wikipedia")
STYLES = {"apa": "APA 7", "mla": "MLA 9", "chicago": "Chicago", "harvard": "Harvard", "bibtex": "BibTeX"}
SUPPORT = {
    "backs": "Backs your sentence",
    "mixed": "Backs part, disputes part",
    "related": "On the topic",
    "disagrees": "Says otherwise",
    "unjudged": "Not judged",
}
STATUS = {
    "backed": "Sources found",
    "contested": "Sources disagree",
    "related_only": "Only related sources",
    "none": "No sources found",
    "unjudged": "Sources found, not judged",
}
_PARTICLES = {"van", "von", "der", "den", "de", "del", "della", "di", "da", "du", "la", "le", "bin", "al", "ter", "ten", "dos", "das"}
_SUFFIXES = {"jr", "jr.", "sr", "sr.", "ii", "iii", "iv"}
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
           "October", "November", "December"]
_MLA_MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
_CITE_MARKS = re.compile(r"\s*\[(?:\d{1,3}|citation needed|who\?|when\?|according to whom\?)\]", re.I)


def clean_input(text: str) -> str:
    """Drop wiki-style markers like [1] or [citation needed] and squeeze whitespace."""
    return re.sub(r"\s+", " ", _CITE_MARKS.sub("", text or "")).strip()


# ----------------------------------------------------------------- names
def split_name(name: str) -> tuple[str, str]:
    """'Ashish Vaswani' -> ('Ashish', 'Vaswani'); 'Ludwig van Beethoven' -> ('Ludwig', 'van Beethoven');
    'Vaswani, Ashish' -> ('Ashish', 'Vaswani'). A single word is a family name."""
    name = re.sub(r"\s+", " ", (name or "").strip())
    if not name:
        return "", ""
    if "," in name:
        fam, _, giv = name.partition(",")
        return giv.strip(), fam.strip()
    parts = name.split(" ")
    suffix = ""
    if len(parts) > 2 and parts[-1].lower() in _SUFFIXES:
        suffix = " " + parts.pop()
    if len(parts) == 1:
        return "", parts[0] + suffix
    i = len(parts) - 1
    while i > 1 and parts[i - 1].lower() in _PARTICLES:
        i -= 1
    return " ".join(parts[:i]), " ".join(parts[i:]) + suffix


def initials(given: str) -> str:
    """'Ashish' -> 'A.'; 'Jean-Paul' -> 'J.-P.'; 'J. R. R.' -> 'J. R. R.'"""
    out = []
    for word in given.split():
        bits = [b for b in word.split("-") if b]
        out.append("-".join(f"{b[0].upper()}." for b in bits if b[0].isalpha()))
    return " ".join(x for x in out if x)


def _join(items: list[str], last: str, comma_before_last: bool = True) -> str:
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]}{',' if comma_before_last and last == '&' else ''} {last} {items[1]}"
    return ", ".join(items[:-1]) + f"{',' if comma_before_last else ''} {last} {items[-1]}"


# ----------------------------------------------------------------- metadata
def _doi_of(url: str) -> str:
    m = re.search(r"doi\.org/(10\.\S+)", url or "", re.I)
    return m.group(1).rstrip(".") if m else ""


def _arxiv_id(url: str) -> str:
    m = re.search(r"arxiv\.org/(?:abs|pdf)/([\w.\-/]+?)(?:v\d+)?(?:\.pdf)?$", url or "", re.I)
    return m.group(1) if m else ""


def _parse_day(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")[:25]).date()
    except ValueError:
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None


def reference_meta(doc, today: date) -> dict:
    """Everything a citation needs, taken only from the source's own record."""
    extra = doc.extra or {}
    if doc.source == "wikipedia":
        edited = _parse_day(extra.get("edited"))
        lang = extra.get("lang", "en")
        return {"kind": "encyclopedia", "authors": [], "title": doc.title, "year": str(edited.year) if edited else "",
                "date": edited.isoformat() if edited else "", "venue": "Wikipedia", "publisher": "Wikimedia Foundation",
                "doi": "", "url": doc.url, "accessed": today.isoformat(), "lang": lang, "cited_by": None, "arxiv": ""}
    authors = list(extra.get("authors_full") or doc.authors or [])
    total = int(extra.get("author_count") or len(authors))
    year = (doc.published or "")[:4] if re.match(r"^\d{4}", doc.published or "") else ""
    if doc.source == "arxiv":
        aid = _arxiv_id(doc.url)
        return {"kind": "preprint", "authors": authors, "more_authors": total > len(authors), "title": doc.title,
                "year": year, "date": (doc.published or "")[:10], "venue": "arXiv", "publisher": "",
                "doi": f"10.48550/arXiv.{aid}" if aid else "", "url": f"https://arxiv.org/abs/{aid}" if aid else doc.url,
                "accessed": today.isoformat(), "arxiv": aid, "cited_by": None, "lang": ""}
    doi = _doi_of(doc.url)
    venue = (extra.get("venue") or "").strip()
    return {"kind": "article", "authors": authors, "more_authors": total > len(authors), "title": doc.title,
            "year": year, "date": year, "venue": venue, "publisher": "", "doi": doi,
            "url": f"https://doi.org/{doi}" if doi else doc.url, "accessed": today.isoformat(), "arxiv": "",
            "cited_by": extra.get("cited_by"), "lang": ""}


# ----------------------------------------------------------------- formatting
# Titles of whole works (journals, Wikipedia) are wrapped in *...* for italics. The UI renders
# them and copies both plain text and rich text, so they paste correctly into Word or Docs.

def _end(s: str) -> str:
    s = s.strip()
    return s if s.endswith((".", "?", "!")) else s + "."


def _long(d: str) -> str:
    x = _parse_day(d)
    return f"{_MONTHS[x.month - 1]} {x.day}, {x.year}" if x else ""


def _apa_authors(meta: dict) -> str:
    names = []
    for a in meta["authors"][:20]:
        g, f = split_name(a)
        names.append(f"{f}, {initials(g)}".rstrip(", ") if g else f)
    if not names:
        return ""
    if meta.get("more_authors"):
        return ", ".join(names) + ", et al."
    return _join(names, "&")


def apa(meta: dict) -> str:
    link = f"https://doi.org/{meta['doi']}" if meta["doi"] else meta["url"]
    if meta["kind"] == "encyclopedia":
        d = _parse_day(meta["date"])
        when = f"{d.year}, {_MONTHS[d.month - 1]} {d.day}" if d else "n.d."
        return f"{_end(meta['title'])} ({when}). In *Wikipedia*. Retrieved {_long(meta['accessed'])}, from {meta['url']}"
    who = _apa_authors(meta)
    year = meta["year"] or "n.d."
    title = meta["title"].rstrip(".")
    if meta["kind"] == "preprint":
        num = f" (arXiv:{meta['arxiv']})" if meta["arxiv"] else ""
        body = f"{title}{num}. *arXiv*."
    else:
        body = _end(title) + (f" *{meta['venue']}*." if meta["venue"] else "")
    if who:
        return f"{_end(who)} ({year}). {body} {link}"
    venue = f" *{meta['venue']}*." if meta["venue"] and meta["kind"] != "preprint" else (" *arXiv*." if meta["kind"] == "preprint" else "")
    return f"{_end(title)} ({year}).{venue} {link}"


def _full(a: str, inverted: bool) -> str:
    g, f = split_name(a)
    if not g:
        return f
    return f"{f}, {g}" if inverted else f"{g} {f}"


def mla(meta: dict) -> str:
    link = (f"https://doi.org/{meta['doi']}" if meta["doi"] else meta["url"])
    link = re.sub(r"^https?://", "", link) if not meta["doi"] else link
    if meta["kind"] == "encyclopedia":
        d, acc = _parse_day(meta["date"]), _parse_day(meta["accessed"])
        when = f", {d.day} {_MLA_MONTHS[d.month - 1]} {d.year}" if d else ""
        return (f"\u201c{meta['title']}.\u201d *Wikipedia*, Wikimedia Foundation{when}, {link}. "
                f"Accessed {acc.day} {_MLA_MONTHS[acc.month - 1]} {acc.year}.")
    a = meta["authors"]
    if not a:
        who = ""
    elif len(a) == 1 and not meta.get("more_authors"):
        who = _full(a[0], True)
    elif len(a) == 2 and not meta.get("more_authors"):
        who = f"{_full(a[0], True)}, and {_full(a[1], False)}"
    else:
        who = f"{_full(a[0], True)}, et al"
    venue = "arXiv" if meta["kind"] == "preprint" else meta["venue"]
    parts = [f"\u201c{meta['title'].rstrip('.')}.\u201d"]
    tail = ", ".join(x for x in [f"*{venue}*" if venue else "", meta["year"], link] if x)
    return (f"{_end(who)} " if who else "") + parts[0] + (f" {tail}." if tail else "")


def chicago(meta: dict) -> str:
    link = f"https://doi.org/{meta['doi']}" if meta["doi"] else meta["url"]
    if meta["kind"] == "encyclopedia":
        last = f" Last modified {_long(meta['date'])}." if meta["date"] else ""
        return f"Wikipedia. {meta['year'] or 'n.d.'}. \u201c{meta['title']}.\u201d{last} {meta['url']}."
    a = meta["authors"]
    names = [_full(x, i == 0) for i, x in enumerate(a)]
    if len(names) > 10 or (meta.get("more_authors") and names):
        who = ", ".join(names[:7]) + ", et al"
    elif len(names) == 2:
        who = f"{names[0]}, and {names[1]}"     # Chicago: comma after the inverted first name
    else:
        who = _join(names, "and")
    year = meta["year"] or "n.d."
    venue = "arXiv" if meta["kind"] == "preprint" else meta["venue"]
    v = f" *{venue}*." if venue else ""
    if meta["kind"] == "preprint" and meta["arxiv"]:
        v = f" Preprint, arXiv:{meta['arxiv']}."
    head = f"{_end(who)} {year}." if who else f"{meta['title'].rstrip('.')}. {year}."
    title = f" \u201c{meta['title'].rstrip('.')}.\u201d" if who else ""
    return f"{head}{title}{v} {link}."


def harvard(meta: dict) -> str:
    acc = _parse_day(meta["accessed"])
    accessed = f"(Accessed: {acc.day} {_MONTHS[acc.month - 1]} {acc.year})"
    if meta["kind"] == "encyclopedia":
        return (f"Wikipedia ({meta['year'] or 'no date'}) *{meta['title']}*. "
                f"Available at: {meta['url']} {accessed}.")
    names = []
    for x in meta["authors"]:
        g, f = split_name(x)
        names.append(f"{f}, {initials(g)}" if g else f)
    if len(names) >= 4 or (meta.get("more_authors") and names):
        who = f"{names[0]} et al."
    else:
        who = _join(names, "and", comma_before_last=False)
    year = meta["year"] or "no date"
    venue = "arXiv" if meta["kind"] == "preprint" else meta["venue"]
    v = f", *{venue}*" if venue else ""
    if meta["kind"] == "preprint" and meta["arxiv"]:
        v = f", *arXiv* [Preprint] arXiv:{meta['arxiv']}"
    link = f"doi: {meta['doi']}" if meta["doi"] and meta["kind"] == "article" else f"Available at: {meta['url']} {accessed}"
    head = f"{who} ({year})" if who else f"*{meta['title']}* ({year})"
    title = f" \u2018{meta['title'].rstrip('.')}\u2019" if who else ""
    return f"{head}{title}{v}. {link}."


def _ascii(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def bibtex_key(meta: dict) -> str:
    first = meta["authors"][0] if meta["authors"] else ""
    fam = split_name(first)[1] if first else ("wiki" if meta["kind"] == "encyclopedia" else "")
    word = next((w for w in re.findall(r"[A-Za-z]+", _ascii(meta["title"])) if len(w) > 3
                 and w.lower() not in {"with", "from", "into", "that", "this", "their", "about"}), "ref")
    key = re.sub(r"[^a-z0-9]", "", _ascii(fam).lower()) + (meta["year"] or "") + word.lower()
    return key or "ref"


def _bib(s: str) -> str:
    return s.replace("\\", "").replace("{", "").replace("}", "").replace("&", r"\&").replace("%", r"\%")


def bibtex(meta: dict) -> str:
    key = bibtex_key(meta)
    if meta["kind"] == "encyclopedia":
        fields = [("title", "{" + _bib(meta["title"]) + "}"), ("author", "{Wikipedia contributors}"),
                  ("howpublished", r"\url{" + meta["url"] + "}"), ("year", meta["year"]),
                  ("note", f"Wikipedia, The Free Encyclopedia. Accessed {meta['accessed']}")]
        typ = "misc"
    else:
        names = []
        for x in meta["authors"]:
            g, f = split_name(x)
            names.append(f"{f}, {g}" if g else f)
        if meta.get("more_authors"):
            names.append("others")
        fields = [("author", " and ".join(_bib(n) for n in names)), ("title", "{" + _bib(meta["title"]) + "}"),
                  ("year", meta["year"])]
        if meta["kind"] == "preprint":
            typ = "misc"
            fields += [("eprint", meta["arxiv"]), ("archivePrefix", "arXiv" if meta["arxiv"] else "")]
        else:
            typ = "article"
            fields += [("journal", _bib(meta["venue"]))]
        fields += [("doi", meta["doi"]), ("url", meta["url"])]
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields if v)
    return f"@{typ}{{{key},\n{body}\n}}"


def short_title(title: str) -> str:
    """APA-style short title: drop a trailing '(...)' and keep the first few words."""
    base = re.sub(r"\s*\([^)]*\)\s*$", "", title).strip() or title
    words, out = base.split(), []
    for w in words:
        if out and len(" ".join(out + [w])) > 30:
            break
        out.append(w)
    return " ".join(out)


def in_text(meta: dict, style: str) -> str:
    """Short in-text citation, e.g. (Vaswani et al., 2017)."""
    a = meta["authors"]
    fams = [split_name(x)[1] for x in a]
    many = len(fams) > 2 or (meta.get("more_authors") and fams)
    year = meta["year"] or ("n.d." if style in ("apa", "chicago") else "no date")
    if meta["kind"] == "encyclopedia":
        short = short_title(meta["title"])
        if style == "apa":
            return f"(\u201c{short},\u201d {year})"
        if style == "mla":
            return f"(\u201c{short}\u201d)"
        if style == "chicago":
            return f"(Wikipedia {year})"
        return f"(Wikipedia, {year})"
    if not fams:
        who = meta["title"][:28]
    elif many:
        who = f"{fams[0]} et al."
    elif len(fams) == 2:
        who = f"{fams[0]} {'&' if style == 'apa' else 'and'} {fams[1]}"
    else:
        who = fams[0]
    if style == "mla":
        return f"({who})"
    if style == "chicago":
        return f"({who} {year})"
    return f"({who}, {year})"


def format_all(meta: dict) -> dict:
    return {"apa": apa(meta), "mla": mla(meta), "chicago": chicago(meta), "harvard": harvard(meta),
            "bibtex": bibtex(meta)}


def cite_sentence(text: str, refs: list[dict], style: str) -> str:
    """The user's text with in-text citations of the backing references added at the end."""
    if not refs:
        return text
    if style == "bibtex":
        mark = r" \cite{" + ",".join(r["key"] for r in refs) + "}"
    else:
        cites = [r["in_text"][style].strip("()") for r in refs]
        mark = " (" + "; ".join(cites) + ")"
    body = text.rstrip()
    end = ""
    if body and body[-1] in ".!?":
        body, end = body[:-1], body[-1]
    return f"{body}{mark}{end or '.'}"


# ----------------------------------------------------------------- grouping
def group_references(items: list[dict], docs: dict, today: date, judged: bool) -> list[dict]:
    """Passages -> one reference per source, with the best passage and how it relates to the text."""
    by_url: dict[str, dict] = {}
    for it in items:
        doc = docs.get(it["url"])
        if doc is None or doc.source not in CITABLE:
            continue
        ref = by_url.get(it["url"])
        if ref is None:
            ref = by_url[it["url"]] = {"doc": doc, "passages": [], "best_score": it["score"] or 0.0, "order": len(by_url)}
        ref["passages"].append(it)
    refs = []
    for ref in by_url.values():
        st = [p["stance"] for p in ref["passages"]]
        if not judged:
            support = "unjudged"
        elif "supports" in st and "contradicts" in st:
            support = "mixed"
        elif "supports" in st:
            support = "backs"
        elif "contradicts" in st:
            support = "disagrees"
        else:
            support = "related"
        rank = {"backs": 0, "mixed": 1, "related": 2, "unjudged": 2, "disagrees": 3}[support]
        pref = {"supports": 0, "contradicts": 1}
        best = sorted(ref["passages"], key=lambda p: pref.get(p["stance"], 2))[0]
        meta = reference_meta(ref["doc"], today)
        refs.append({
            "_rank": (rank, ref["order"]), "support": support, "support_label": SUPPORT[support],
            "kind": meta["kind"], "source": ref["doc"].source, "title": meta["title"], "authors": meta["authors"],
            "more_authors": bool(meta.get("more_authors")), "year": meta["year"], "venue": meta["venue"],
            "doi": meta["doi"], "url": meta["url"], "domain": best["domain"], "cited_by": meta["cited_by"],
            "passage": best["passage"], "highlight": best["highlight"], "cut_before": best["cut_before"],
            "cut_after": best["cut_after"], "reason": best["reason"], "stance": best["stance"],
            "score": best["score"], "key": bibtex_key(meta),
            "citations": format_all(meta), "in_text": {s: in_text(meta, s) for s in STYLES},
            "references_url": (meta["url"] + "#References") if meta["kind"] == "encyclopedia" else None,
        })
    refs.sort(key=lambda r: r.pop("_rank"))
    refs = refs[:MAX_REFS]
    seen: dict[str, int] = {}
    for i, r in enumerate(refs):          # unique BibTeX keys
        k = r["key"]
        if k in seen:
            r["key"] = k + "abcdefghij"[min(seen[k], 9)]
            r["citations"]["bibtex"] = r["citations"]["bibtex"].replace("{" + k + ",", "{" + r["key"] + ",", 1)
        seen[k] = seen.get(k, 0) + 1
        r["n"] = i + 1
    return refs


def overall(refs: list[dict], judged: bool) -> tuple[str, str]:
    backs = sum(r["support"] in ("backs", "mixed") for r in refs)
    against = sum(r["support"] in ("disagrees", "mixed") for r in refs)
    if not refs:
        return "none", "Prajna found no source it can cite for this text. Try a shorter sentence or other words."
    if not judged:
        return "unjudged", (f"{len(refs)} {'source' if len(refs) == 1 else 'sources'} on this topic, with ready citations. "
                            "NVIDIA could not judge them right now, so read each passage before you cite it.")
    papers = sum(r["kind"] != "encyclopedia" and r["support"] in ("backs", "mixed") for r in refs)
    if backs and against:
        return "contested", (f"{backs} {'source backs' if backs == 1 else 'sources back'} your text and "
                             f"{against} {'says' if against == 1 else 'say'} otherwise. Check the wording before you cite it.")
    if backs:
        tail = f", {papers} of them research {'paper' if papers == 1 else 'papers'}" if papers else ""
        return "backed", f"{backs} {'source backs' if backs == 1 else 'sources back'} your text{tail}."
    if against:
        return "contested", (f"No source backs this text, and {against} {'says' if against == 1 else 'say'} otherwise. "
                             "It may need rewording before it can be cited.")
    return "related_only", ("No source states this directly. The sources below are on the topic, so you may need "
                            "to reword the sentence to match what they say.")


async def find_sources(engine, text: str, focus: str = "all", lang: str | None = None,
                       today: date | None = None) -> dict:
    t0 = time.perf_counter()
    text = clean_input(text)[:MAX_TEXT]
    if len(text) < 12:
        raise ValueError("Paste a full sentence (at least a few words) to find sources for.")
    if focus not in ("all", "academic", "wiki"):
        focus = "all"
    today = today or date.today()
    lang = lang or L.detect_language(text)
    res = await engine.retrieve(text, focus, [], lang)
    docs = {d.url: d for d in res.sources}
    items = [it for it in pick_evidence(res, limit=10) if docs.get(it["url"]) and docs[it["url"]].source in CITABLE]
    for i, it in enumerate(items):
        it["n"] = i + 1
    t1 = time.perf_counter()
    summary, model = await judge(engine, text, items, lang)
    t2 = time.perf_counter()
    refs = group_references(items, docs, today, judged=bool(model))
    status, headline = overall(refs, bool(model))
    backing = [r for r in refs if r["support"] in ("backs", "mixed")][:3]
    skipped = sum(1 for d in res.sources if d.source not in CITABLE)
    return {
        "text": text, "lang": lang, "focus": focus, "status": status, "label": STATUS[status], "headline": headline,
        "references": refs, "styles": STYLES,
        "cited_text": {s: cite_sentence(text, backing, s) for s in STYLES} if backing else None,
        "counts": {k: sum(r["support"] == k for r in refs) for k in SUPPORT},
        "skipped": skipped, "queries": res.queries, "sources": len(res.sources), "warnings": res.warnings,
        "nvidia": bool(model), "accessed": today.isoformat(),
        "models": {"plan": engine.s.llm_fast_model if engine.nv.enabled else None,
                   "embed": engine.s.embed_model if res.timings.get("dense") else None,
                   "rerank": engine.s.rerank_model if res.timings.get("rerank") else None,
                   "judge": model or None},
        "timings": {k: round(v, 2) for k, v in res.timings.items() if k in ("plan", "search", "rank")}
                   | {"judge": round(t2 - t1, 2), "total": round(t2 - t0, 2)},
    }
