"""Books: real books to read next on the topic of an answer, with where to read or borrow them for free.

Ask a chatbot for books and it may invent a title, give the wrong author, or recommend a book you can't get. Here
every book is a real library record, and the reasons to trust it are shown:

   stored answer ──► the Wikipedia articles it cites (the 3 most cited, code), read with Originals' parser: the books
                     Wikipedia's editors cite in footnotes (counted) or list in the bibliography / Further reading
                 ──► Open Library (Internet Archive), one search for those books' ISBNs (and a title search for the
                     ones without): cover, first published, editions, pages, subjects, and whether the book can be
                     read free (public domain scan), borrowed free (Internet Archive lending) or not read online
                 ──► Open Library search for the topics (the cited articles' titles): other books on the subject,
                     kept only if the topic is in their title or subjects (code)
                 ──► NVIDIA Nemotron Rerank 8B orders the books by how well their record fits the question (when
                     NVIDIA has it up); NVIDIA Nemotron 3.5 Lightning (Bolt as backup) reads every record and rates how
                     well it covers the question (0-3) and its level (introduction, general, specialist, reference)

No model writes a title, an author, a year or a link: those come from the records as they are, and the citations are
built in code. Without NVIDIA the books are ordered by the Wikipedia citations and shared words, and the result says
so. Only small JSON leaves the server; covers load in the browser from covers.openlibrary.org (512 MB plan).
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from datetime import datetime, timezone

from .cite import initials, split_name
from .citecheck import answer_sentences, sigmoid
from .nvidia import served_by
from .origins import PAGE_REF, is_wikipedia, wiki_page
from .retrieval.text import tokenize
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.books")

OL = "https://openlibrary.org"
MAX_PAGES = 3
MAX_WIKI = 12
MAX_TITLE_LOOKUPS = 4
MAX_TOPICS = 2
TOPIC_LIMIT = 15
MAX_BOOKS = 18
BATCH = 9
CACHE_TTL = 3600
CACHE_MAX = 48
FIELDS = ("key,title,subtitle,author_name,first_publish_year,edition_count,ebook_access,ia,cover_i,subject,isbn,"
          "number_of_pages_median,want_to_read_count,ratings_average,ratings_count,language,publisher,first_sentence")
ACCESS = ("public", "borrowable", "printdisabled", "no_ebook")
LEVELS = ("intro", "general", "specialist", "reference")
FICTION = re.compile(r"\b(?:fiction|novels?|juvenile fiction|comic books|short stories|poetry|drama)\b", re.I)


# ------------------------------------------------------------------------------------------ records (pure)
def norm_isbn(raw: str | None) -> str:
    """"978-0-393-86681-0" -> "9780393866810"; an ISBN-10 becomes its ISBN-13, so both spellings match.
    Anything that isn't a valid-looking ISBN gives ""."""
    s = re.sub(r"[^0-9Xx]", "", raw or "").upper()
    if len(s) == 10 and s[:9].isdigit():
        core = "978" + s[:9]
        check = (10 - sum((1 if i % 2 == 0 else 3) * int(d) for i, d in enumerate(core)) % 10) % 10
        return core + str(check)
    if len(s) == 13 and s.isdigit() and s.startswith(("978", "979")):
        return s
    return ""


def first_isbn(raw: str | None) -> str:
    """Wikipedia's COinS can hold "978-1-324-08671-0 ; 1324086718": the first valid one."""
    for part in re.split(r"[;,/]|\s(?=\d{9,})", raw or ""):
        if (i := norm_isbn(part)):
            return i
    return ""


def title_key(title: str) -> str:
    return " ".join(tokenize(re.split(r"[:.]\s", title or "", maxsplit=1)[0]))[:80]


def year_of(date: str | None) -> int | None:
    m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", date or "")
    return int(m.group(1)) if m else None


def wiki_books(parsed: dict, n: int, title: str, url: str) -> list[dict]:
    """The books one Wikipedia article rests on: cited in its footnotes (counted, with the pages cited) or listed in
    its bibliography / Further reading."""
    books: dict[str, dict] = {}

    def add(ref: dict, note_id: str | None):
        if ref.get("kind") != "book" or not (ref.get("title") or "").strip():
            return
        isbn = first_isbn(ref.get("isbn"))
        key = isbn or title_key(ref["title"])
        if not key:
            return
        b = books.setdefault(key, {"key": key, "title": ref["title"].strip().strip('"“”')[:200],
                                   "authors": list(ref.get("authors") or [])[:6], "publisher": ref.get("publisher") or "",
                                   "year": year_of(ref.get("date")), "isbn": isbn, "notes": set(), "pages": [],
                                   "url": ref.get("url") or ""})
        if note_id:
            b["notes"].add(note_id)
            m = None if ref.get("page") else PAGE_REF.search(ref.get("text") or "")
            page = ref.get("page") or (m.group(0).strip(" ,.") if m else "")
            if page and page not in b["pages"] and len(b["pages"]) < 4:
                b["pages"].append(page)
        if isbn and not b["isbn"]:
            b["isbn"] = isbn

    for note_id, refs in (parsed.get("refs") or {}).items():
        for r in refs or []:
            add(r, note_id)
    for r in parsed.get("bib") or []:
        add(r, None)
    out = []
    for b in books.values():
        out.append(b | {"notes": len(b["notes"]),
                        "wiki": {"n": n, "title": title, "url": url, "notes": len(b["notes"]), "pages": b["pages"]}})
    out.sort(key=lambda b: (-b["notes"], not b["isbn"], b["title"]))
    return out


def parse_doc(doc: dict) -> dict:
    """An Open Library search record -> a book (only what the record says)."""
    ia = [x for x in doc.get("ia") or [] if isinstance(x, str)]
    access = doc.get("ebook_access") if doc.get("ebook_access") in ACCESS else "no_ebook"
    isbns = [i for i in (norm_isbn(x) for x in doc.get("isbn") or []) if i]
    subjects = [s for s in doc.get("subject") or [] if isinstance(s, str) and len(s) < 60 and not re.search(r"\d{3}|--", s)]
    first = doc.get("first_sentence")
    first = (first[0] if isinstance(first, list) and first else first if isinstance(first, str) else "") or ""
    key = doc.get("key") or ""
    return {
        "work": key, "title": (doc.get("title") or "").strip()[:200], "subtitle": (doc.get("subtitle") or "").strip()[:200],
        "authors": [a for a in doc.get("author_name") or [] if isinstance(a, str)][:6],
        "year": doc.get("first_publish_year") if isinstance(doc.get("first_publish_year"), int) else None,
        "editions": int(doc.get("edition_count") or 0), "pages": doc.get("number_of_pages_median") or None,
        "publisher": next((p for p in doc.get("publisher") or [] if isinstance(p, str)), ""),
        "subjects": list(dict.fromkeys(subjects))[:8], "first_sentence": first.strip()[:300],
        "languages": [x for x in doc.get("language") or [] if isinstance(x, str)][:6],
        "access": access, "ia": ia[0] if ia and access in ("public", "borrowable") else "",
        "isbns": isbns, "isbn": isbns[0] if isbns else "",
        "cover": f"https://covers.openlibrary.org/b/id/{doc['cover_i']}-M.jpg" if isinstance(doc.get("cover_i"), int) and doc["cover_i"] > 0 else "",
        "want": int(doc.get("want_to_read_count") or 0),
        "rating": round(float(doc["ratings_average"]), 1) if doc.get("ratings_average") and int(doc.get("ratings_count") or 0) >= 5 else None,
        "ratings": int(doc.get("ratings_count") or 0),
        "ol_url": f"{OL}{key}" if key.startswith("/works/") else "",
    }


def links(b: dict) -> dict:
    """Where to read, borrow or find the book (all built from record ids)."""
    isbn = b.get("isbn") or ""
    read = f"https://archive.org/details/{b['ia']}" if b.get("ia") else ""
    return {"read": read, "openlibrary": b.get("ol_url") or "",
            "library": f"https://search.worldcat.org/search?q=bn:{isbn}" if isbn else
            (f"https://search.worldcat.org/search?q={'+'.join(tokenize(b['title'])[:8])}" if b.get("title") else "")}


def topic_match(book: dict, topic: str) -> bool:
    """Keep a searched book only if every word of the topic is in its title, subtitle or subjects."""
    words = set(tokenize(topic))
    if not words:
        return False
    have = set(tokenize(f"{book['title']} {book.get('subtitle', '')} {' '.join(book.get('subjects') or [])}"))
    return words <= have


def is_fiction(book: dict) -> bool:
    return any(FICTION.search(s) for s in book.get("subjects") or [])


def title_match(a: str, b: str) -> bool:
    """Is Open Library's title the book Wikipedia cites? (most of the words of the shorter main title)"""
    x, y = set(tokenize(title_key(a))), set(tokenize(title_key(b)))
    if not x or not y:
        return False
    return len(x & y) >= max(1, round(0.7 * min(len(x), len(y))))


def apa_book(b: dict) -> str:
    """APA 7 reference for a book, from the record: Author, A. A., & Author, B. (Year). *Title: Subtitle*. Publisher."""
    names = []
    for a in (b.get("authors") or [])[:20]:
        g, f = split_name(a)
        names.append(f"{f}, {initials(g)}".rstrip(", ") if g else f)
    who = ", ".join(names[:-1]) + (", & " if len(names) > 1 else "") + names[-1] if names else ""
    title = b["title"].rstrip(".") + (f": {b['subtitle'].rstrip('.')}" if b.get("subtitle") else "")
    pub = f" {b['publisher'].rstrip('.')}." if b.get("publisher") else ""
    year = b.get("year") or "n.d."
    ref = f"{who.rstrip('.')}. ({year}). *{title}*.{pub}" if who else f"*{title}*. ({year}).{pub}"
    return ref + (f" https://openlibrary.org{b['work']}" if b.get("work") else "")


def text_of(b: dict) -> str:
    return (f"{b['title']}{': ' + b['subtitle'] if b.get('subtitle') else ''}. By {', '.join(b.get('authors') or [])}. "
            f"Subjects: {', '.join((b.get('subjects') or [])[:6])}. {b.get('first_sentence') or ''}")[:500]


def word_score(b: dict, q_words: set[str]) -> float:
    w = set(tokenize(f"{b['title']} {b.get('subtitle', '')} {' '.join(b.get('subjects') or [])}"))
    return round(2 * len(w & q_words) + 3 * min((b.get("wiki") or {}).get("notes", 0), 5)
                 + (1 if b.get("wiki") else 0) + min(b.get("editions") or 0, 30) / 15 + min(b.get("want") or 0, 200) / 100, 2)


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_judgements(raw: dict, books: list[dict]) -> dict[int, dict]:
    """{book index: {"fit": 0-3, "level": one of LEVELS or None}}; unknown ids and bad values are dropped."""
    out: dict[int, dict] = {}
    for it in (raw.get("books") if isinstance(raw, dict) else None) or []:
        if not isinstance(it, dict):
            continue
        try:
            k, fit = int(it.get("id")) - 1, int(it.get("fit"))
        except (TypeError, ValueError):
            continue
        if not 0 <= k < len(books) or k in out or not 0 <= fit <= 3:
            continue
        lv = str(it.get("level") or "").lower().strip()
        out[k] = {"fit": fit, "level": lv if lv in LEVELS else None}
    return out


def summarize(books: list[dict]) -> dict:
    shown = [b for b in books if (b.get("fit") is None and not b.get("unrated")) or (b.get("fit") or 0) > 0]
    return {"books": len(shown), "found": len(books), "unrelated": len(books) - len(shown),
            "free": sum(b["access"] == "public" for b in shown), "borrow": sum(b["access"] == "borrowable" for b in shown),
            "wiki": sum(bool(b.get("wiki")) for b in shown),
            "wiki_notes": sum((b.get("wiki") or {}).get("notes", 0) for b in shown),
            "not_in_library": sum(not b.get("work") for b in shown)}


SYSTEM = """You help a reader pick books to read next. You get the QUESTION, the start of the ANSWER and numbered
BOOKS (title, authors, first published, subjects, first sentence). For every book give:
"fit": 3 = a book about exactly what the question asks, 2 = covers it as a large part of a wider subject,
1 = only touches it, 0 = not about it (a novel, a different topic, a book that only shares a word, a company\nreport or a low-effort self-published guide) or a book known for promoting a debunked fringe theory.
"level": "intro" (for beginners or young readers), "general" (for any curious adult), "specialist" (textbook,
monograph, for students or experts) or "reference" (handbook, dictionary, atlas, collection of papers).
Judge only from the record; don't guess about a book you don't recognise from it.
Return ONLY compact JSON: {"books": [{"id": 1, "fit": 0-3, "level": "general"}]}"""


# ------------------------------------------------------------------------------------------ service
class BooksService:
    def __init__(self, http, user_agent: str, timeout: float = 12.0, origins=None):
        self.http = http
        self.timeout = max(timeout, 12.0)
        self.headers = {"User-Agent": user_agent}
        self.origins = origins                      # OriginsService: shares its parsed-article cache
        self.cache: dict[str, tuple[float, object]] = {}
        self.sem = asyncio.Semaphore(3)

    def _hit(self, key: str):
        hit = self.cache.get(key)
        return hit[1] if hit and time.time() - hit[0] < CACHE_TTL else None

    def _put(self, key: str, val):
        if len(self.cache) >= CACHE_MAX:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), val)

    async def search(self, params: dict) -> list[dict]:
        """Open Library search (cached an hour) -> parsed books."""
        key = "s:" + json.dumps(params, sort_keys=True)
        if (hit := self._hit(key)) is not None:
            return hit
        async with self.sem:
            r = await polite_get(self.http, f"{OL}/search.json", params | {"fields": FIELDS}, self.headers, self.timeout)
        out = [parse_doc(d) for d in (r.json().get("docs") or []) if isinstance(d, dict) and d.get("title")]
        self._put(key, out)
        return out

    async def by_isbn(self, isbns: list[str]) -> dict[str, dict]:
        """One search for many ISBNs -> {isbn13: book}."""
        if not isbns:
            return {}
        docs = await self.search({"q": " OR ".join(f"isbn:{i}" for i in isbns), "limit": str(len(isbns) + 5)})
        found: dict[str, dict] = {}
        for d in docs:
            for i in d["isbns"]:
                if i in isbns and i not in found:
                    found[i] = d
        return found

    async def by_title(self, wb: dict) -> dict | None:
        params = {"title": title_key(wb["title"]) or wb["title"][:80], "limit": "3"}
        if wb.get("authors"):
            params["author"] = split_name(wb["authors"][0])[1] or wb["authors"][0]
        for d in await self.search(params):
            if title_match(d["title"], wb["title"]):
                return d
        return None

    async def _articles(self, pages: list[tuple], warnings: list[str]) -> list[dict]:
        if self.origins is None:
            return []
        res = await asyncio.gather(*(self.origins.article(lang, title) for _, lang, title, _ in pages), return_exceptions=True)
        out: dict[str, dict] = {}
        for (n, _, title, url), r in zip(pages, res):
            if isinstance(r, Exception):
                log.warning("books: article %s failed: %r", title, r)
                warnings.append(f"Could not read the books of [{n}] {title} ({err_label(r)})")
                continue
            for b in wiki_books(r, n, r.get("title") or title, url):
                have = out.get(b["key"])
                if have is None:
                    out[b["key"]] = b
                elif b["notes"] > have["notes"]:
                    out[b["key"]] = b | {"also": [have["wiki"]] + have.get("also", [])}
                else:
                    have.setdefault("also", []).append(b["wiki"])
        books = sorted(out.values(), key=lambda b: (-b["notes"], not b["isbn"], b["title"]))
        return books[:MAX_WIKI]

    async def _rerank(self, engine, question: str, books: list[dict]) -> bool | None:
        nv = getattr(engine, "nv", None)
        if nv is None or not getattr(nv, "enabled", False) or len(books) < 2:
            return None
        try:
            lg = await asyncio.wait_for(nv.rerank(question, [text_of(b) for b in books]), 12)
        except Exception as e:
            log.warning("books rerank failed: %r", e)
            return False
        for b, x in zip(books, lg):
            b["rerank"] = round(sigmoid(x), 3)
        return True

    async def _judge_batch(self, nv, s, question: str, answer: str, books: list[dict]) -> tuple[dict[int, dict], str | None]:
        lines = [f"{i}. {b['title'][:120]}{': ' + b['subtitle'][:80] if b.get('subtitle') else ''} | "
                 f"{', '.join(b.get('authors') or [])[:80] or 'unknown author'} | {b.get('year') or 'year unknown'} | "
                 f"subjects: {', '.join((b.get('subjects') or [])[:6])[:160] or 'none'}"
                 f"{' | first sentence: ' + b['first_sentence'][:160] if b.get('first_sentence') else ''}"
                 f"{' | cited in Wikipedia: ' + b['wiki']['title'] if b.get('wiki') else ''}"
                 for i, b in enumerate(books, 1)]
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"QUESTION: {question[:300]}\n\nANSWER (start): {answer[:700]}\n\nBOOKS:\n"
                 + "\n".join(lines)}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=700), 25)
            except Exception as e:
                log.warning("books judge failed on %s: %r", m, e)
                continue
            got = clean_judgements(_json_from(raw), books)
            if got:
                return got, served_by(nv, m)
        return {}, None

    async def _judge(self, engine, question: str, answer: str, books: list[dict],
                     warnings: list[str]) -> tuple[dict[int, dict], str | None]:
        """Rate the books in small batches at once (short JSON each, so a long list is never cut off)."""
        nv, s = getattr(engine, "nv", None), engine.s
        if nv is None or not getattr(nv, "enabled", False) or not books:
            return {}, None
        starts = list(range(0, len(books), BATCH))
        res = await asyncio.gather(*(self._judge_batch(nv, s, question, answer, books[i:i + BATCH]) for i in starts))
        out: dict[int, dict] = {}
        model = None
        for i, (got, m) in zip(starts, res):
            out |= {i + k: v for k, v in got.items()}
            model = model or m
        missing = [i for i in range(len(books)) if i not in out]
        if model and missing:                   # a model sometimes skips a few: ask once more for just those
            got, _ = await self._judge_batch(nv, s, question, answer, [books[i] for i in missing[:BATCH]])
            out |= {missing[k]: v for k, v in got.items()}
        if not model:
            warnings.append("NVIDIA could not rate the books: they are ordered by Wikipedia citations and shared words")
        elif len(out) < len(books):
            warnings.append(f"NVIDIA rated {len(out)} of {len(books)} books; the others are kept under “less related”")
        return out, model

    async def books(self, engine, turn: dict) -> dict:
        t0 = time.time()
        question = turn.get("question") or ""
        sources = {s["n"]: s for s in (turn.get("sources") or []) if s.get("n") is not None}
        sentences = answer_sentences(turn.get("answer") or "")
        warnings: list[str] = []
        wiki_ns = [n for n, s in sources.items() if is_wikipedia(s)]
        uses = {n: sum(1 for x in sentences if n in x["cites"]) for n in wiki_ns}
        cited = sorted([n for n in wiki_ns if uses[n]], key=lambda n: (-uses[n], n))
        pages = []
        for n in (cited or sorted(wiki_ns))[:MAX_PAGES]:
            wp = wiki_page(sources[n].get("url") or "")
            if wp:
                pages.append((n, wp[0], wp[1], sources[n].get("url")))

        # topics for the library search: the cited articles' titles (English ones), else the question's words
        topics = [re.sub(r"\s*\([^)]*\)$", "", t) for _, lang, t, _ in pages if lang == "en"][:MAX_TOPICS]
        if not topics:
            words = tokenize(question)
            topics = [" ".join(list(dict.fromkeys(words))[:3])] if words else []
        topic_jobs = [self.search({"q": t, "limit": str(TOPIC_LIMIT)}) for t in topics]
        wiki_task = asyncio.ensure_future(self._articles(pages, warnings))
        topic_res = await asyncio.gather(*topic_jobs, return_exceptions=True)
        wiki = await wiki_task

        # Wikipedia's books -> their library records (ISBN first, then title + author)
        books: list[dict] = []
        seen: set[str] = set()
        isbn_hits: dict[str, dict] = {}
        try:
            isbn_hits = await self.by_isbn([b["isbn"] for b in wiki if b["isbn"]])
        except Exception as e:
            log.warning("books: isbn lookup failed: %r", e)
            warnings.append(f"Open Library could not be read for the books Wikipedia cites ({err_label(e)})")
        missing = [b for b in wiki if not (b["isbn"] and b["isbn"] in isbn_hits)][:MAX_TITLE_LOOKUPS]
        title_res = await asyncio.gather(*(self.by_title(b) for b in missing), return_exceptions=True)
        title_hits = {id(b): r for b, r in zip(missing, title_res) if isinstance(r, dict)}
        for wb in wiki:
            rec = isbn_hits.get(wb["isbn"]) if wb["isbn"] else None
            rec = rec or title_hits.get(id(wb))
            extra = {"wiki": wb["wiki"], "also": wb.get("also", [])}
            if rec:
                if rec["work"] in seen:
                    continue
                seen |= {rec["work"], f"{title_key(rec['title'])}|{(rec['authors'] or [''])[0].lower()}"}
                books.append(rec | extra | {"isbn": wb["isbn"] or rec["isbn"], "source": "wikipedia"})
            else:                                    # not in Open Library: still a real reference, from Wikipedia
                books.append({"work": "", "title": wb["title"], "subtitle": "", "authors": wb["authors"], "year": wb["year"],
                              "editions": 0, "pages": None, "publisher": wb["publisher"], "subjects": [], "first_sentence": "",
                              "languages": [], "access": "unknown", "ia": "", "isbns": [wb["isbn"]] if wb["isbn"] else [],
                              "isbn": wb["isbn"], "cover": "", "want": 0, "rating": None, "ratings": 0, "ol_url": "",
                              "source": "wikipedia"} | extra)

        searched = 0
        for t, r in zip(topics, topic_res):
            if isinstance(r, Exception):
                log.warning("books: search %s failed: %r", t, r)
                warnings.append(f"Open Library search for “{t}” could not be read ({err_label(r)})")
                continue
            for d in r:
                same = f"{title_key(d['title'])}|{(d['authors'] or [''])[0].lower()}"
                if (d["work"] in seen or same in seen or not topic_match(d, t)
                        or (is_fiction(d) and "fiction" not in question.lower())):
                    continue
                seen |= {d["work"], same}
                books.append(d | {"wiki": None, "also": [], "source": "search", "topic": t})
                searched += 1

        qs = set(tokenize(question)) | {w for t in topics for w in tokenize(t)}
        for b in books:
            b["score"] = word_score(b, qs)
        books.sort(key=lambda b: -b["score"])
        books = books[:MAX_BOOKS]

        rerank_used = await self._rerank(engine, question, books)
        if rerank_used is False:
            warnings.append("NVIDIA reranker not used: books ordered by Wikipedia citations and shared words")
        answer_start = " ".join(x["text"] for x in sentences[:5])
        judged, model = await self._judge(engine, question, answer_start, books, warnings)
        for i, b in enumerate(books):
            j = judged.get(i)
            b["fit"] = j["fit"] if j else None
            b["level"] = j["level"] if j else None
            b["unrated"] = bool(model) and not j             # NVIDIA rated the list but not this one
            b["links"] = links(b)
            b["apa"] = apa_book(b)
        books.sort(key=lambda b: (-(b["fit"] if b["fit"] is not None else (1.5 if model is None else -1)),
                                  -min((b.get("wiki") or {}).get("notes", 0), 3), -(b.get("rerank") or 0), -b["score"]))
        for i, b in enumerate(books, 1):
            b["id"] = i
            b.pop("isbns", None)

        if not wiki_ns:
            warnings.append("This answer cites no Wikipedia article: books come from a library search only")
        elif pages and not wiki and not any(w.startswith("Could not") for w in warnings):
            warnings.append("The Wikipedia articles behind this answer cite no books")
        mode = "nvidia" if model or rerank_used else "words"
        return {"mode": mode, "model": model, "rerank": engine.s.rerank_model if rerank_used else None,
                "question": question, "books": books, "topics": topics,
                "articles": [{"n": n, "title": t, "url": u} for n, _, t, u in pages],
                "summary": summarize(books) | {"searched": searched},
                "checked_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "warnings": warnings, "seconds": round(time.time() - t0, 2)}
