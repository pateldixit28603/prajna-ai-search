"""Free pictures: real, freely licensed images for an answer, each with the credit line its licence asks for.

A chatbot can describe a thing, but it can't hand you a photo or a diagram you are allowed to put in your slides,
essay or blog post, with the author and the licence right. Wikimedia Commons can: every file there has its author,
licence and source on record.

   stored answer ──► the Wikipedia articles it cites (the 3 most cited, code)
                 ──► MediaWiki API, per article: the files the article shows (generator=images) with their Commons
                     record (author, licence, licence URL, description, date: extmetadata) and a 640 px thumbnail,
                     plus each article's lead image (pageimages)
                 ──► Wikimedia Commons search for the question's words, for pictures the articles don't show
                 ──► code: keep only files free to reuse (no "non-free" / fair-use files such as most logos), real
                     pictures (no icons, flags of the page furniture, tiny files, audio, video or PDFs), and build the
                     credit line (title, author, source, licence: the TASL rule) from the record
                 ──► NVIDIA Nemotron Rerank 8B orders the pictures by how well their description fits the question
                     (when NVIDIA has it up); NVIDIA Nemotron 3.5 Lightning (Bolt as backup) reads every picture's
                     record against the answer's sentences: how well it illustrates the question (0-3) and which
                     sentence it shows. Code keeps a sentence link only if the picture's record and the sentence
                     share a word, so nothing is linked on the model's word alone.

The model never writes a credit, a licence or an author: those come from Commons as recorded. Without NVIDIA the
pictures are ordered and linked by shared words, and the result says so. Only small JSON leaves the server; the
browser loads the thumbnails from upload.wikimedia.org (512 MB plan).
"""
from __future__ import annotations

import asyncio
import html
import json
import logging
import re
import time
from datetime import datetime, timezone
from urllib.parse import quote

from .citecheck import answer_sentences, sigmoid
from .nvidia import served_by
from .origins import is_wikipedia, wiki_page
from .retrieval.text import tokenize
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.pictures")

MAX_PAGES = 3
MAX_PICTURES = 24
MAX_JUDGED = 24
THUMB = 640
MIN_W, MIN_H = 300, 200
CACHE_TTL = 3600
CACHE_MAX = 32
META = ("ImageDescription|Artist|Credit|LicenseShortName|LicenseUrl|UsageTerms|AttributionRequired|Copyrighted|"
        "NonFree|DateTimeOriginal|ObjectName|Restrictions")
OK_MIME = {"image/jpeg", "image/png", "image/webp", "image/gif", "image/svg+xml", "image/tiff"}
# page furniture, project logos and maintenance icons that articles show but nobody wants in a slide
JUNK = re.compile(r"(?:^|[\s_\-(])(?:commons[\s_-]?logo|wiki(?:pedia|quote|source|data|species|books|news|versity|"
                  r"voyage|tionary)[\s_-]?logo|wiktionary|ambox|question[\s_-]?book|edit[\s_-]?clear|padlock|oojs|"
                  r"portal|folder|crystal[\s_]clear|nuvola|gnome|disambig|text[\s_-]document|increase\d?|decrease\d?|"
                  r"steady\d?|symbol[\s_](?:support|oppose|keep|delete|question|neutral)|red[\s_]pog|blue[\s_]pog|"
                  r"lock[\s_-](?:green|gray|grey|red|yellow)|semi[\s_-]protection|loudspeaker|sound[\s_-]icon|"
                  r"speaker[\s_-]icon|people[\s_]icon|office[\s_-]?building[\s_-]?icon|star[\s_-]of[\s_-]life|"
                  r"pictogram|icon)(?=$|[\s_\-.,)])", re.I)
FLAG_ONLY = re.compile(r"^(?:file:)?flag[\s_]of[\s_]", re.I)


# ------------------------------------------------------------------------------------------ records (pure)
def strip_html(text: str | None) -> str:
    """Commons metadata comes as HTML snippets: plain text, one line."""
    if not isinstance(text, str):
        text = "" if text is None else str(text)
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</li>", " ", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"\s+", " ", t).strip()


def file_name(title: str) -> str:
    """"File:Nvidia HQ, Santa Clara.jpg" -> "Nvidia HQ, Santa Clara"."""
    t = re.sub(r"^(?:File|Image|Datei|Fichier|Archivo|Файл|文件|ملف|चित्र):", "", title or "", flags=re.I)
    return re.sub(r"\.(?:jpe?g|png|gif|svg|webp|tiff?)$", "", t, flags=re.I).replace("_", " ").strip()


def licence_kind(short: str, copyrighted: str = "") -> str:
    """public (public domain / CC0), by (CC BY), by-sa (CC BY-SA) or other (GFDL, FAL...): all free to reuse."""
    s = (short or "").lower()
    if re.search(r"public\s*domain|\bpd\b|^pd[-\s]|cc0|cc-zero|no restrictions", s) or str(copyrighted).lower() == "false":
        return "public"
    if re.search(r"\bcc[\s-]by[\s-]sa\b|by-sa", s):
        return "by-sa"
    if re.search(r"\bcc[\s-]by\b", s):
        return "by"
    return "other"


def is_non_free(meta: dict) -> bool:
    """A "non-free" file (fair use on one wiki only, e.g. most company logos) can't be reused: never offered."""
    if str(meta.get("NonFree", "")).lower() == "true":
        return True
    lic = f"{meta.get('LicenseShortName', '')} {meta.get('UsageTerms', '')}".lower()
    return bool(re.search(r"fair use|non-free|nonfree|copyrighted, used with permission", lic))


def is_junk(title: str, mime: str, width: int, height: int) -> bool:
    if mime not in OK_MIME:
        return True                                    # audio, video, PDF, DjVu
    if width < MIN_W or height < MIN_H:
        return True                                    # icons and bullets
    if width / max(height, 1) > 6 or height / max(width, 1) > 6:
        return True                                    # banners, dividers
    return bool(JUNK.search(file_name(title)) or JUNK.search(title))


def picture_kind(mime: str, title: str) -> str:
    """photo (camera pictures), diagram (drawings, charts, maps: SVG/PNG), other."""
    n = file_name(title).lower()
    if re.search(r"\b(?:map|chart|diagram|graph|plot|schema|scheme|timeline|logo|locator|location)\b", n) or mime == "image/svg+xml":
        return "diagram"
    if mime in ("image/jpeg", "image/tiff", "image/webp"):
        return "photo"
    return "diagram" if mime in ("image/png", "image/gif") else "other"


def credit_line(p: dict) -> str:
    """The credit its licence asks for, from the record (TASL: title, author, source, licence)."""
    author = p.get("artist") or "Unknown author"
    if p["license_kind"] == "public":
        lic = "public domain" if not re.search(r"cc0", p.get("license") or "", re.I) else "CC0"
        return f'"{p["name"]}" by {author} ({lic}), via Wikimedia Commons, {p["page"]}'
    lic = p.get("license") or "see the file page"
    url = f" ({p['license_url']})" if p.get("license_url") else ""
    return f'"{p["name"]}" by {author}, {lic}{url}, via Wikimedia Commons, {p["page"]}'


def credit_html(p: dict) -> str:
    e = html.escape
    author = e(p.get("artist") or "Unknown author")
    lic = ("public domain" if p["license_kind"] == "public" else e(p.get("license") or "see the file page"))
    if p.get("license_url") and p["license_kind"] != "public":
        lic = f'<a href="{e(p["license_url"])}">{lic}</a>'
    return f'<a href="{e(p["page"])}">“{e(p["name"])}”</a> by {author}, {lic}, via Wikimedia Commons'


def parse_files(data: dict) -> list[dict]:
    """MediaWiki query result (pages with imageinfo + extmetadata) -> picture records, in the API's order.
    Non-free and junk files are returned with `skip` set, so the caller can count them."""
    out = []
    pages = (data.get("query") or {}).get("pages") or []
    if isinstance(pages, dict):
        pages = list(pages.values())
    for pg in sorted(pages, key=lambda x: x.get("index", 0)):
        info = (pg.get("imageinfo") or [None])[0]
        if not info:
            continue
        meta = {k: (v or {}).get("value", "") if isinstance(v, dict) else v for k, v in (info.get("extmetadata") or {}).items()}
        title = pg.get("title") or ""
        mime = info.get("mime") or ""
        w, h = int(info.get("width") or 0), int(info.get("height") or 0)
        skip = "non-free" if is_non_free(meta) else "junk" if is_junk(title, mime, w, h) else None
        lic = strip_html(meta.get("LicenseShortName")) or strip_html(meta.get("UsageTerms"))
        name = strip_html(meta.get("ObjectName")) or file_name(title)
        artist = strip_html(meta.get("Artist"))
        artist = re.sub(r"\s*\(talk\)\s*", " ", artist).strip()
        if len(artist) > 70 and (cut := re.search(r"[.;](?:\s|$)", artist[12:])):
            artist = artist[:12 + cut.start()]           # "Produced by me, D. Castor. The pictures I submit..." -> first sentence
        artist = artist[:140]
        date = strip_html(meta.get("DateTimeOriginal"))[:40]
        rec = {
            "title": title, "name": name[:160], "description": strip_html(meta.get("ImageDescription"))[:400],
            "thumb": info.get("thumburl") or info.get("url") or "", "thumb_w": info.get("thumbwidth"),
            "thumb_h": info.get("thumbheight"), "url": info.get("url") or "",
            "page": info.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{quote(title.replace(' ', '_'))}",
            "width": w, "height": h, "mime": mime, "kind": picture_kind(mime, title),
            "artist": artist, "source_note": strip_html(meta.get("Credit"))[:200], "license": lic[:80],
            "license_url": (meta.get("LicenseUrl") or "").strip() or None,
            "license_kind": licence_kind(lic, meta.get("Copyrighted", "")),
            "attribution": str(meta.get("AttributionRequired", "true")).lower() != "false",
            "restrictions": strip_html(meta.get("Restrictions"))[:120],
            "date": re.sub(r"\s+\d{1,2}:\d{2}(?::\d{2})?$", "", date), "skip": skip,
        }
        if rec["license_kind"] == "public":
            rec["attribution"] = False
        out.append(rec)
    return out


def text_of(p: dict) -> str:
    return f"{p['name']} {p.get('description', '')}"


def word_score(p: dict, q_words: set[str], a_words: set[str]) -> float:
    """How well a picture's record fits the question, by shared words (fallback ranking, and a tie-breaker)."""
    w = set(tokenize(text_of(p)))
    return round(2 * len(w & q_words) + 0.5 * len(w & a_words) + (2 if p.get("lead") else 0)
                 + (1 if p.get("from") else 0), 2)


def best_sentence(p: dict, sentences: list[dict], min_shared: int = 2) -> int | None:
    """Index of the answer sentence that shares the most words with the picture's record (at least min_shared)."""
    w = set(tokenize(text_of(p)))
    best, best_n = None, min_shared - 1
    for i, s in enumerate(sentences):
        n = len(w & set(tokenize(s["text"])))
        if n > best_n:
            best, best_n = i, n
    return best


def shares_word(p: dict, sentence: str) -> bool:
    return bool(set(tokenize(text_of(p))) & set(tokenize(sentence)))


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def clean_judgements(raw: dict, pics: list[dict], sentences: list[dict]) -> dict[int, dict]:
    """{picture index: {"fit": 0-3, "s": sentence index or None}} from the model's JSON. A sentence link is kept only
    if the picture's record and that sentence share a word; unknown ids and bad values are dropped."""
    out: dict[int, dict] = {}
    for it in (raw.get("pictures") if isinstance(raw, dict) else None) or []:
        if not isinstance(it, dict):
            continue
        try:
            k = int(it.get("id")) - 1
            fit = int(it.get("fit"))
        except (TypeError, ValueError):
            continue
        if not 0 <= k < len(pics) or k in out or not 0 <= fit <= 3:
            continue
        s = it.get("s")
        try:
            s = int(s) - 1 if s not in (None, "", 0, "0") else None
        except (TypeError, ValueError):
            s = None
        if s is not None and not (0 <= s < len(sentences) and shares_word(pics[k], sentences[s]["text"])):
            s = None
        out[k] = {"fit": fit, "s": s}
    return out


def summarize(pics: list[dict], skipped_non_free: int) -> dict:
    shown = [p for p in pics if (p.get("fit") is None or p["fit"] > 0)]
    return {"pictures": len(shown), "found": len(pics), "unrelated": len(pics) - len(shown),
            "public": sum(p["license_kind"] == "public" for p in shown),
            "by": sum(p["license_kind"] == "by" for p in shown), "by_sa": sum(p["license_kind"] == "by-sa" for p in shown),
            "other": sum(p["license_kind"] == "other" for p in shown),
            "photos": sum(p["kind"] == "photo" for p in shown), "diagrams": sum(p["kind"] == "diagram" for p in shown),
            "illustrating": sum(p.get("sentence") is not None for p in shown), "non_free_skipped": skipped_non_free}


SYSTEM = """You pick pictures for an answer. You get the QUESTION, the ANSWER's numbered sentences and numbered
PICTURES (each: file name, description, the article it appears in). For every picture give:
"fit": 3 = shows exactly what the question is about, 2 = shows something the answer talks about,
1 = only loosely related, 0 = unrelated or useless here (an icon, a signature, a random flag, a different topic).
"s": the number of the ONE answer sentence the picture illustrates best, or 0 if none.
Judge only from the file name and description; don't guess what an unnamed picture shows.
Return ONLY compact JSON: {"pictures": [{"id": 1, "fit": 0-3, "s": 0}]}"""


# ------------------------------------------------------------------------------------------ service
class PicturesService:
    def __init__(self, http, user_agent: str, timeout: float = 12.0):
        self.http = http
        self.timeout = timeout
        self.headers = {"User-Agent": user_agent}
        self.cache: dict[str, tuple[float, object]] = {}
        self.sem = asyncio.Semaphore(3)

    def _hit(self, key: str):
        hit = self.cache.get(key)
        return hit[1] if hit and time.time() - hit[0] < CACHE_TTL else None

    def _put(self, key: str, val):
        if len(self.cache) >= CACHE_MAX:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), val)

    async def _get(self, url: str, params: dict) -> dict:
        async with self.sem:
            r = await polite_get(self.http, url, params, self.headers, self.timeout)
        return r.json()

    @staticmethod
    def _info_params() -> dict:
        return {"action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata", "iiurlwidth": str(THUMB), "iiextmetadatafilter": META,
                "iiextmetadatalanguage": "en", "iiextmetadatamultilang": "0"}

    async def article_files(self, lang: str, title: str) -> list[dict]:
        """The files a Wikipedia article shows, with their Commons records (cached an hour)."""
        key = f"art:{lang}:{title}"
        if (hit := self._hit(key)) is not None:
            return hit
        data = await self._get(f"https://{lang}.wikipedia.org/w/api.php",
                               self._info_params() | {"titles": title, "generator": "images", "gimlimit": "50",
                                                      "redirects": "1"})
        out = parse_files(data)
        self._put(key, out)
        return out

    async def lead_images(self, lang: str, titles: list[str]) -> set[str]:
        """The lead picture of each article (what Wikipedia shows at the top), as file names."""
        data = await self._get(f"https://{lang}.wikipedia.org/w/api.php", {
            "action": "query", "format": "json", "formatversion": "2", "prop": "pageimages", "piprop": "name",
            "titles": "|".join(titles), "redirects": "1"})
        return {p["pageimage"].replace("_", " ") for p in (data.get("query") or {}).get("pages") or [] if p.get("pageimage")}

    async def commons_search(self, words: str) -> list[dict]:
        key = f"cs:{words}"
        if (hit := self._hit(key)) is not None:
            return hit
        data = await self._get("https://commons.wikimedia.org/w/api.php",
                               self._info_params() | {"generator": "search", "gsrsearch": f"{words} filetype:bitmap",
                                                      "gsrnamespace": "6", "gsrlimit": "10"})
        out = parse_files(data)
        self._put(key, out)
        return out

    async def _rerank(self, engine, question: str, pics: list[dict]) -> bool | None:
        nv = getattr(engine, "nv", None)
        if nv is None or not getattr(nv, "enabled", False) or len(pics) < 2:
            return None
        try:
            lg = await asyncio.wait_for(nv.rerank(question, [text_of(p)[:400] for p in pics]), 12)
        except Exception as e:
            log.warning("pictures rerank failed: %r", e)
            return False
        for p, x in zip(pics, lg):
            p["rerank"] = round(sigmoid(x), 3)
        return True

    async def _judge(self, engine, question: str, pics: list[dict], sentences: list[dict],
                     warnings: list[str]) -> tuple[dict[int, dict], str | None]:
        nv, s = getattr(engine, "nv", None), engine.s
        if nv is None or not getattr(nv, "enabled", False) or not pics:
            return {}, None
        lines = [f"{i}. {p['name'][:120]} | {p.get('description', '')[:220] or 'no description'} | "
                 f"{'article: ' + p['from']['title'] if p.get('from') else 'found on Commons'}"
                 for i, p in enumerate(pics, 1)]
        sents = [f"{i}. {x['text'][:240]}" for i, x in enumerate(sentences, 1)]
        msgs = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"QUESTION: {question[:300]}\n\nANSWER:\n" + "\n".join(sents)
                 + "\n\nPICTURES:\n" + "\n".join(lines)}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=900), 25)
            except Exception as e:
                log.warning("pictures judge failed on %s: %r", m, e)
                continue
            got = clean_judgements(_json_from(raw), pics, sentences)
            if got:
                return got, served_by(nv, m)
        warnings.append("NVIDIA could not judge the pictures: they are ordered and linked by shared words")
        return {}, None

    async def pictures(self, engine, turn: dict) -> dict:
        t0 = time.time()
        question = turn.get("question") or ""
        sources = {s["n"]: s for s in (turn.get("sources") or []) if s.get("n") is not None}
        sentences = answer_sentences(turn.get("answer") or "")
        warnings: list[str] = []
        wiki_ns = [n for n, s in sources.items() if is_wikipedia(s)]
        uses = {n: sum(1 for x in sentences if n in x["cites"]) for n in wiki_ns}
        cited = sorted([n for n in wiki_ns if uses[n]], key=lambda n: (-uses[n], n))
        pages_ns = (cited or sorted(wiki_ns))[:MAX_PAGES]
        pages = [(n, *wiki_page(sources[n]["url"])) for n in pages_ns]

        by_lang: dict[str, list[str]] = {}
        for _, lang, title in pages:
            by_lang.setdefault(lang, []).append(title)
        q_words = tokenize(question)
        search_words = " ".join(dict.fromkeys(q_words))[:80]
        jobs = [self.article_files(lang, title) for _, lang, title in pages]
        jobs += [self.lead_images(lang, titles) for lang, titles in by_lang.items()]
        jobs.append(self.commons_search(search_words) if search_words else asyncio.sleep(0, []))
        res = await asyncio.gather(*jobs, return_exceptions=True)
        art_res, lead_res, search_res = res[:len(pages)], res[len(pages):-1], res[-1]

        leads: set[str] = set()
        for r in lead_res:
            if not isinstance(r, Exception):
                leads |= r
        lead_names = {file_name(x) for x in leads}
        seen: set[str] = set()
        pics: list[dict] = []
        non_free = 0
        articles = []
        for (n, lang, title), r in zip(pages, art_res):
            if isinstance(r, Exception):
                log.warning("pictures: %s failed: %r", title, r)
                warnings.append(f"Could not read the pictures of [{n}] {title} ({err_label(r)})")
                articles.append({"n": n, "title": title, "url": sources[n].get("url"), "ok": False, "files": 0, "kept": 0})
                continue
            kept = 0
            for p in r:
                if p["skip"] == "non-free":
                    non_free += p["title"] not in seen
                    seen.add(p["title"])
                if p["skip"] or p["title"] in seen:
                    continue
                seen.add(p["title"])
                lead = file_name(p["title"]) in lead_names
                pics.append(p | {"from": {"n": n, "title": title, "url": sources[n].get("url")}, "lead": lead})
                kept += 1
            articles.append({"n": n, "title": title, "url": sources[n].get("url"), "ok": True, "files": len(r), "kept": kept})
        if isinstance(search_res, Exception):
            log.warning("pictures: commons search failed: %r", search_res)
            warnings.append(f"Wikimedia Commons search could not be read ({err_label(search_res)})")
        else:
            for p in search_res:
                if p["skip"] or p["title"] in seen:
                    continue
                seen.add(p["title"])
                pics.append(p | {"from": None, "lead": False})

        a_words = set(tokenize(" ".join(x["text"] for x in sentences)))
        qs = set(q_words)
        for p in pics:
            p["score"] = word_score(p, qs, a_words)
        pics.sort(key=lambda p: -p["score"])
        pics = pics[:MAX_PICTURES]

        rerank_used = await self._rerank(engine, question, pics)
        if rerank_used is False:
            warnings.append("NVIDIA reranker not used: pictures ordered by shared words")
        judged_pics = pics[:MAX_JUDGED]
        judged, model = await self._judge(engine, question, judged_pics, sentences, warnings)
        for i, p in enumerate(pics):
            j = judged.get(i) if i < len(judged_pics) else None
            p["fit"] = j["fit"] if j else None
            si = j["s"] if j else (None if model else best_sentence(p, sentences))
            p["sentence"] = ({"i": si, "text": sentences[si]["text"], "cites": sentences[si]["cites"]}
                             if si is not None else None)
            p["credit_text"] = credit_line(p)
            p["credit_html"] = credit_html(p)
            p.pop("skip", None)
        pics.sort(key=lambda p: (-(p["fit"] if p["fit"] is not None else (1.5 if model is None else -1)),
                                 -(p.get("rerank") or 0), -p["score"]))
        for i, p in enumerate(pics, 1):
            p["id"] = i

        if not wiki_ns:
            warnings.append("This answer cites no Wikipedia article: pictures come from a Commons search only")
        if non_free:
            warnings.append(f"{non_free} picture{'s' if non_free != 1 else ''} in the articles {'are' if non_free != 1 else 'is'} "
                            "not free to reuse (such as logos used under fair use) and left out")
        mode = "nvidia" if model or rerank_used else "words"
        return {"mode": mode, "model": model, "rerank": engine.s.rerank_model if rerank_used else None,
                "question": question, "pictures": pics, "articles": articles, "search": search_words,
                "summary": summarize(pics, non_free),
                "checked_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "warnings": warnings, "seconds": round(time.time() - t0, 2)}
