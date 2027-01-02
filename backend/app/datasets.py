"""Datasets: real open datasets to work with on the topic of an answer, with their licence, size, formats and a link.

Ask a chatbot for data on a topic and it may point you to a dataset that doesn't exist, a link that is dead or a
"free" dataset you are not allowed to use. Here every dataset is a live catalogue record, and what you need to decide
whether you can use it is shown:

   stored answer ──► NVIDIA Nemotron 3.5 Lightning (Bolt as backup) plans 1-3 short catalogue keywords and one search
                     phrase from the question (the cited Wikipedia titles and the question's words without NVIDIA)
                 ──► Hugging Face Hub (machine-learning datasets: rows, formats, tasks, licence, downloads, code),
                     and Zenodo (research data with a DOI: files, sizes, licence, access), searched at once;
                     records that share no topic word are dropped, and one uploader's series counts twice at most
                 ──► NVIDIA Nemotron Rerank 8B orders the datasets by how well their record fits the question (when
                     NVIDIA has it up); NVIDIA Nemotron 3.5 Lightning reads every record and rates how well it fits
                     (0-3), so datasets that only share a word go under "less related"

No model writes a name, a licence, a size or a link: they come from the records as they are, and the citations and the
`load_dataset` snippet are built in code. Without NVIDIA the datasets are ordered by shared words and downloads, and the
result says so. Only small JSON leaves the server (512 MB plan).
"""
from __future__ import annotations

import asyncio
import html
import json
import logging
import re
import time
from datetime import datetime, timezone

from .citecheck import answer_sentences, sigmoid
from .nvidia import served_by
from .origins import is_wikipedia, wiki_page
from .retrieval.text import tokenize
from .sources.base import err_label, polite_get

log = logging.getLogger("prajna.datasets")

HF = "https://huggingface.co"
ZENODO = "https://zenodo.org"
SOURCES = ("huggingface", "zenodo")
SOURCE_NAME = {"huggingface": "Hugging Face", "zenodo": "Zenodo"}
MAX_KEYWORDS = 3
HF_LIMIT = 12
ZENODO_LIMIT = 10
MAX_DATASETS = 18
BATCH = 9
CACHE_TTL = 3600
CACHE_MAX = 64
PLAN_TIMEOUT = 8
# question words that name no subject a catalogue could search for
GENERIC = {"history", "work", "works", "working", "world", "today", "difference", "between", "explain", "meaning", "mean",
           "means", "example", "examples", "use", "uses", "used", "best", "good", "new", "latest", "tell", "know", "happen",
           "happened", "why", "how", "vs", "versus", "compare", "list", "types", "kind", "kinds", "main", "important", "facts",
           "around", "does", "did", "first", "ever", "many", "much", "long", "old", "year", "years", "analysis", "data",
           "dataset", "datasets", "information", "system", "systems", "process", "overview", "introduction"}

OPEN_LICENCE = re.compile(r"^(?:cc0|cc-zero|cc-by(?:-sa)?(?:-\d(?:\.\d)?)?|cc-by-\d|pddl|odc-by|odbl|odc-odbl|mit|apache|bsd|"
                          r"gpl|lgpl|agpl|mpl|unlicense|etalab|ogl|openrail|llama|c-uda|cdla|other-open|public-domain|"
                          r"afl|artistic|isc|ecl|eupl|wtfpl|zlib|bsl)", re.I)
NC_LICENCE = re.compile(r"(?:^|-)nc(?:-|$)|non-?commercial", re.I)
ROWS = {"n<1K": "fewer than 1,000 rows", "1K<n<10K": "1K-10K rows", "10K<n<100K": "10K-100K rows",
        "100K<n<1M": "100K-1M rows", "1M<n<10M": "1M-10M rows", "10M<n<100M": "10M-100M rows",
        "100M<n<1B": "100M-1B rows", "1B<n<10B": "1B-10B rows", "10B<n<100B": "10B-100B rows", "100B<n<1T": "100B+ rows",
        "n>1T": "more than 1T rows"}
FILE_FORMAT = {"csv": "CSV", "tsv": "TSV", "xlsx": "Excel", "xls": "Excel", "json": "JSON", "jsonl": "JSONL",
               "parquet": "Parquet", "zip": "ZIP", "gz": "GZIP", "tar": "TAR", "nc": "NetCDF", "h5": "HDF5",
               "hdf5": "HDF5", "txt": "Text", "pdf": "PDF", "xml": "XML", "shp": "Shapefile", "geojson": "GeoJSON",
               "tif": "GeoTIFF", "tiff": "TIFF", "png": "PNG", "jpg": "JPEG", "mat": "MATLAB", "rds": "R data",
               "rdata": "R data", "sav": "SPSS", "dta": "Stata", "sql": "SQL", "db": "Database", "sqlite": "SQLite",
               "npy": "NumPy", "npz": "NumPy", "fasta": "FASTA", "wav": "WAV", "mp3": "MP3", "ods": "ODS", "docx": "Word"}
HF_FORMAT = {"csv": "CSV", "json": "JSON", "parquet": "Parquet", "optimized-parquet": "Parquet", "text": "Text",
             "imagefolder": "Images", "audiofolder": "Audio", "webdataset": "WebDataset", "arrow": "Arrow"}
BOILER = re.compile(r"Dataset Card for[^\n]*|\[More Information Needed\]|\b(?:Dataset (?:Summary|Description|Details)|"
                    r"Supported Tasks and Leaderboards|Languages|Dataset Structure)\b", re.I)


# ------------------------------------------------------------------------------------------ records (pure)
def clean_text(raw: str | None, limit: int = 320) -> str:
    """HTML or Markdown-ish catalogue text -> one plain line (no tags, no boilerplate headings)."""
    s = html.unescape(re.sub(r"<[^>]+>", " ", raw or ""))
    s = BOILER.sub(" ", s)
    s = re.sub(r"[#*_`>|]+", " ", s)
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\s+", " ", s).strip(" -:")
    if len(s) > limit:
        cut = s[:limit].rsplit(" ", 1)[0]
        s = cut.rstrip(",.;:") + "…"
    return s


def licence_kind(lic: str | None, restricted: bool = False) -> str:
    """"open" (free to reuse, with its terms), "noncommercial", "restricted" (access on request) or "unknown"."""
    if restricted:
        return "restricted"
    x = (lic or "").strip().lower()
    if not x or x in ("other", "unknown", "notspecified", "none"):
        return "unknown"
    if NC_LICENCE.search(x):
        return "noncommercial"
    return "open" if OPEN_LICENCE.match(x) else "unknown"


def human_bytes(n: int | None) -> str:
    if not n or n <= 0:
        return ""
    for unit in ("bytes", "KB", "MB", "GB", "TB"):
        if n < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "bytes" or n >= 100 else f"{n:.1f} {unit}"
        n /= 1000
    return ""  # pragma: no cover


def day(iso: str | None) -> str:
    m = re.match(r"(\d{4}-\d\d-\d\d)", iso or "")
    return m.group(1) if m else ""


def _tags(tags: list, prefix: str) -> list[str]:
    return [t.split(":", 1)[1] for t in tags or [] if isinstance(t, str) and t.startswith(prefix + ":")]


def parse_hf(d: dict) -> dict | None:
    """A Hugging Face Hub dataset listing -> a dataset (only what the record says)."""
    rid = d.get("id") or ""
    if not rid or d.get("private") or d.get("disabled"):
        return None
    tags = d.get("tags") or []
    lic = next(iter(_tags(tags, "license")), "")
    gated = bool(d.get("gated")) and d.get("gated") != "False"
    size = next(iter(_tags(tags, "size_categories")), "")
    free = [t for t in tags if isinstance(t, str) and ":" not in t][:6]
    owner, _, name = rid.partition("/")
    return {
        "source": "huggingface", "id": rid, "title": name or rid, "by": owner if name else "",
        "description": clean_text(d.get("description")), "licence": lic, "licence_kind": licence_kind(lic),
        "gated": gated, "updated": day(d.get("lastModified")), "created": day(d.get("createdAt")),
        "size": ROWS.get(size, ""), "bytes": None,
        "formats": list(dict.fromkeys(HF_FORMAT[f] for f in _tags(tags, "format") if f in HF_FORMAT)),
        "tasks": [t.replace("-", " ") for t in _tags(tags, "task_categories")][:3],
        "languages": _tags(tags, "language")[:6], "modality": _tags(tags, "modality")[:3], "keywords": free,
        "downloads": int(d.get("downloads") or 0), "likes": int(d.get("likes") or 0), "files": None,
        "doi": "", "url": f"{HF}/datasets/{rid}", "download": "",
        "code": f'from datasets import load_dataset\n\nds = load_dataset("{rid}")' if not gated else
                f'# accept the terms on {HF}/datasets/{rid} first, then log in with `huggingface-cli login`\n'
                f'from datasets import load_dataset\n\nds = load_dataset("{rid}")',
    }


def _ext(name: str) -> str:
    parts = (name or "").lower().rsplit(".", 2)
    if len(parts) >= 2 and parts[-1] in ("gz", "zip", "bz2") and parts[-2] in FILE_FORMAT and len(parts) == 3:
        return parts[-2]
    return parts[-1] if len(parts) >= 2 else ""


def parse_zenodo(h: dict) -> dict | None:
    """A Zenodo record -> a dataset."""
    md = h.get("metadata") or {}
    title = (md.get("title") or h.get("title") or "").strip()
    if not title:
        return None
    files = [f for f in h.get("files") or [] if isinstance(f, dict)]
    total = sum(int(f.get("size") or 0) for f in files)
    lic = md.get("license") or {}
    lic = lic.get("id") if isinstance(lic, dict) else lic if isinstance(lic, str) else ""
    access = (md.get("access_right") or "open").lower()
    restricted = access not in ("open",)
    links = h.get("links") or {}
    rid = h.get("id") or h.get("recid")
    download = ""
    if not restricted and files:
        download = ((files[0].get("links") or {}).get("self") or "") if len(files) == 1 else \
            (f"{ZENODO}/api/records/{rid}/files-archive" if rid else "")
    creators = [c.get("name") for c in md.get("creators") or [] if isinstance(c, dict) and c.get("name")]
    stats = h.get("stats") or {}
    return {
        "source": "zenodo", "id": str(rid or ""), "title": title[:220], "by": "; ".join(creators[:3]) + (" et al." if len(creators) > 3 else ""),
        "authors": creators[:20], "description": clean_text(md.get("description")),
        "licence": lic or "", "licence_kind": licence_kind(lic, restricted), "gated": restricted,
        "access": access, "updated": day(h.get("updated") or h.get("modified")), "created": day(md.get("publication_date")),
        "size": human_bytes(total), "bytes": total or None,
        "formats": list(dict.fromkeys(FILE_FORMAT[e] for e in (_ext(f.get("key") or "") for f in files) if e in FILE_FORMAT))[:5],
        "tasks": [], "languages": [], "modality": [],
        "keywords": [k for k in md.get("keywords") or [] if isinstance(k, str)][:6],
        "downloads": int(stats.get("unique_downloads") or stats.get("downloads") or 0), "likes": None,
        "files": len(files), "doi": h.get("doi") or md.get("doi") or "",
        "url": links.get("self_html") or (f"{ZENODO}/records/{rid}" if rid else ""), "download": download, "code": "",
    }


def apa_dataset(d: dict) -> str:
    """APA 7 reference for a data set: Author. (Year). *Title* (Version) [Data set]. Publisher. https://doi.org/..."""
    year = (d.get("created") or d.get("updated") or "")[:4] or "n.d."
    if d["source"] == "huggingface":
        who = d.get("by") or "Hugging Face"
        return f"{who}. ({year}). *{d['id']}* [Data set]. Hugging Face. {d['url']}"
    names = d.get("authors") or []
    who = ", ".join(names[:-1]) + (", & " if len(names) > 1 else "") + names[-1] if names else ""
    pub = "Zenodo"
    link = f"https://doi.org/{d['doi']}" if d.get("doi") else d.get("url") or ""
    title = d["title"].rstrip(".")
    head = f"{who.rstrip('.')}. ({year}). *{title}* [Data set]." if who else f"*{title}* [Data set]. ({year})."
    return f"{head} {pub}. {link}".strip()


def text_of(d: dict) -> str:
    return (f"{d['title']}. {d.get('description') or ''} Keywords: {', '.join(d.get('keywords') or [])}. "
            f"Tasks: {', '.join(d.get('tasks') or [])}.")[:600]


def topical(d: dict, words: set[str]) -> bool:
    have = set(tokenize(f"{d['id']} {d['title']} {d.get('description') or ''} {' '.join(d.get('keywords') or [])}"))
    return bool(words & have)


def word_score(d: dict, words: set[str]) -> float:
    title = set(tokenize(f"{d['title']} {d['id']} {' '.join(d.get('keywords') or [])}"))
    desc = set(tokenize(d.get("description") or ""))
    dl = d.get("downloads") or 0
    return round(3 * len(title & words) + len(desc & words) + min(dl, 100_000) ** 0.25 / 3
                 + (1 if d["licence_kind"] == "open" else 0) + (0.5 if d.get("description") else -1), 2)


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return {}
    try:
        out = json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}
    return out if isinstance(out, dict) else {}


def clean_plan(raw: dict) -> tuple[list[str], str]:
    """Lightning's plan -> (up to 3 short keywords, one search phrase); anything odd is dropped."""
    kws = []
    for k in raw.get("keywords") or []:
        if isinstance(k, str) and (k := re.sub(r"[^\w\s\-.]", " ", k).strip()) and len(k) <= 40 and len(k.split()) <= 3:
            if k.lower() not in (x.lower() for x in kws):
                kws.append(k)
    phrase = raw.get("search")
    phrase = re.sub(r"[^\w\s\-.]", " ", phrase).strip()[:80] if isinstance(phrase, str) else ""
    return kws[:MAX_KEYWORDS], re.sub(r"\s+", " ", phrase)


def clean_judgements(raw: dict, items: list) -> dict[int, int]:
    """{dataset index: fit 0-3}; unknown ids and bad values are dropped."""
    out: dict[int, int] = {}
    for it in (raw.get("datasets") if isinstance(raw, dict) else None) or []:
        if not isinstance(it, dict):
            continue
        try:
            k, fit = int(it.get("id")) - 1, int(it.get("fit"))
        except (TypeError, ValueError):
            continue
        if 0 <= k < len(items) and k not in out and 0 <= fit <= 3:
            out[k] = fit
    return out


def summarize(items: list[dict]) -> dict:
    shown = [d for d in items if (d.get("fit") is None and not d.get("unrated")) or (d.get("fit") or 0) > 0]
    return {"datasets": len(shown), "found": len(items), "unrelated": len(items) - len(shown),
            "open": sum(d["licence_kind"] == "open" for d in shown),
            "download": sum(bool(d.get("download") or d.get("code")) for d in shown),
            "doi": sum(bool(d.get("doi")) for d in shown),
            "by_source": {s: sum(d["source"] == s for d in shown) for s in SOURCES}}


PLAN = """You help someone find open datasets about a question in data catalogues (Hugging Face Hub, Zenodo). Catalogue
search matches words in dataset names, so give:
"keywords": 1-3 short terms (1 word if you can, 2 at most: the core subject, as datasets are usually named, in English;
never a generic word such as global, data, world, history, spread, process or plants on its own),
"search": one short English search phrase (2-5 words) for research data on the subject.
Return ONLY compact JSON: {"keywords": ["..."], "search": "..."}"""

JUDGE = """You help someone pick an open dataset to work with. You get the QUESTION and numbered DATASETS (name, what
the record says, keywords). For every dataset give "fit": 3 = data about exactly what the question asks, 2 = data on
the wider subject that covers it, 1 = only touches it, 0 = not about it (shares a word only, a test upload, an empty
card, or about something else). The data itself must be about the question's subject: for a question about a company,
a person or a place, data that only mentions a related field is 1 at most. Judge only from the record.
Return ONLY compact JSON: {"datasets": [{"id": 1, "fit": 0-3}]}"""


# ------------------------------------------------------------------------------------------ service
class DatasetsService:
    def __init__(self, http, user_agent: str, timeout: float = 12.0):
        self.http = http
        self.timeout = max(timeout, 12.0)
        self.headers = {"User-Agent": user_agent, "Accept": "application/json"}
        self.cache: dict[str, tuple[float, object]] = {}
        self.sem = asyncio.Semaphore(4)

    def _hit(self, key: str):
        hit = self.cache.get(key)
        return hit[1] if hit and time.time() - hit[0] < CACHE_TTL else None

    def _put(self, key: str, val):
        if len(self.cache) >= CACHE_MAX:
            self.cache.pop(min(self.cache, key=lambda k: self.cache[k][0]))
        self.cache[key] = (time.time(), val)

    async def _get(self, url: str, params: dict):
        key = url + "?" + json.dumps(params, sort_keys=True)
        if (hit := self._hit(key)) is not None:
            return hit
        async with self.sem:
            r = await polite_get(self.http, url, params, self.headers, self.timeout)
        data = r.json()
        self._put(key, data)
        return data

    async def huggingface(self, kw: str) -> list[dict]:
        data = await self._get(f"{HF}/api/datasets", {"search": kw, "limit": str(HF_LIMIT), "sort": "downloads",
                                                      "direction": "-1"})
        return [x for x in (parse_hf(d) for d in data if isinstance(d, dict)) if x] if isinstance(data, list) else []

    async def zenodo(self, q: str) -> list[dict]:
        data = await self._get(f"{ZENODO}/api/records", {"q": q, "type": "dataset", "size": str(ZENODO_LIMIT),
                                                         "sort": "bestmatch"})
        hits = ((data or {}).get("hits") or {}).get("hits") or []
        return [x for x in (parse_zenodo(h) for h in hits if isinstance(h, dict)) if x]

    async def _plan(self, engine, question: str, answer: str) -> tuple[list[str], str, str | None]:
        nv, s = getattr(engine, "nv", None), engine.s
        if nv is None or not getattr(nv, "enabled", False):
            return [], "", None
        msgs = [{"role": "system", "content": PLAN},
                {"role": "user", "content": f"QUESTION: {question[:300]}\n\nANSWER (start): {answer[:500]}"}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=120), PLAN_TIMEOUT)
            except Exception as e:
                log.warning("datasets plan failed on %s: %r", m, e)
                continue
            kws, phrase = clean_plan(_json_from(raw))
            kws = [k for k in kws if set(tokenize(k)) - GENERIC]          # "history" or "data" alone names no subject
            if kws:
                return kws, phrase or " ".join(kws[:2]), served_by(nv, m)
        return [], "", None

    async def _rerank(self, engine, question: str, items: list[dict]) -> bool | None:
        nv = getattr(engine, "nv", None)
        if nv is None or not getattr(nv, "enabled", False) or len(items) < 2:
            return None
        try:
            lg = await asyncio.wait_for(nv.rerank(question, [text_of(d) for d in items]), 12)
        except Exception as e:
            log.warning("datasets rerank failed: %r", e)
            return False
        for d, x in zip(items, lg):
            d["rerank"] = round(sigmoid(x), 3)
        return True

    async def _judge_batch(self, nv, s, question: str, items: list[dict]) -> tuple[dict[int, int], str | None]:
        lines = [f"{i}. {d['title'][:120]} ({SOURCE_NAME[d['source']]}{', ' + d['id'] if d['source'] == 'huggingface' else ''}) | "
                 f"{(d.get('description') or 'no description')[:220]} | keywords: "
                 f"{', '.join((d.get('keywords') or []) + (d.get('tasks') or []))[:120] or 'none'}"
                 for i, d in enumerate(items, 1)]
        msgs = [{"role": "system", "content": JUDGE},
                {"role": "user", "content": f"QUESTION: {question[:300]}\n\nDATASETS:\n" + "\n".join(lines)}]
        for m in dict.fromkeys([s.llm_model, s.llm_fast_model]):
            try:
                raw = await asyncio.wait_for(nv.chat(msgs, model=m, temperature=0.1, max_tokens=500), 25)
            except Exception as e:
                log.warning("datasets judge failed on %s: %r", m, e)
                continue
            got = clean_judgements(_json_from(raw), items)
            if got:
                return got, served_by(nv, m)
        return {}, None

    async def _judge(self, engine, question: str, items: list[dict], warnings: list[str]) -> tuple[dict[int, int], str | None]:
        nv, s = getattr(engine, "nv", None), engine.s
        if nv is None or not getattr(nv, "enabled", False) or not items:
            return {}, None
        starts = list(range(0, len(items), BATCH))
        res = await asyncio.gather(*(self._judge_batch(nv, s, question, items[i:i + BATCH]) for i in starts))
        out: dict[int, int] = {}
        model = None
        for i, (got, m) in zip(starts, res):
            out |= {i + k: v for k, v in got.items()}
            model = model or m
        missing = [i for i in range(len(items)) if i not in out]
        if model and missing:                   # a batch can time out or skip a few: ask once more for just those
            got, _ = await self._judge_batch(nv, s, question, [items[i] for i in missing[:BATCH]])
            out |= {missing[k]: v for k, v in got.items()}
        if not model:
            warnings.append("NVIDIA could not rate the datasets: they are ordered by shared words and downloads")
        elif len(out) < len(items):
            warnings.append(f"NVIDIA rated {len(out)} of {len(items)} datasets; the others are kept under “less related”")
        return out, model

    async def datasets(self, engine, turn: dict) -> dict:
        t0 = time.time()
        question = turn.get("question") or ""
        sentences = answer_sentences(turn.get("answer") or "")
        answer_start = " ".join(x["text"] for x in sentences[:4])
        warnings: list[str] = []

        kws, phrase, planner = await self._plan(engine, question, answer_start)
        if not kws:                                  # without NVIDIA: the question's subject, then cited Wikipedia titles
            words = list(dict.fromkeys(tokenize(question)))
            qset = set(words)
            titles = []
            for s in turn.get("sources") or []:
                wp = wiki_page(s.get("url") or "") if is_wikipedia(s) else None
                if wp and wp[0] == "en":
                    t = re.sub(r"\s*\([^)]*\)$", "", wp[1])
                    if (t.lower() not in (x.lower() for x in titles) and len(t.split()) <= 3
                            and qset & set(tokenize(t))):   # only titles that share a word with the question
                        titles.append(t)
            subject = [w for w in words if w not in GENERIC]
            kws = []
            for k in subject[:2] + titles[:2]:
                if k.lower() not in (x.lower() for x in kws):
                    kws.append(k)
            kws = kws[:MAX_KEYWORDS] or words[:1]
            phrase = " ".join(subject[:4] or words[:4])
        if not kws:
            return self._result(question, [], [], "", None, None, None, ["This question has no words to search catalogues for"], t0)

        jobs = [("huggingface", k, self.huggingface(k)) for k in kws]
        jobs.append(("zenodo", phrase, self.zenodo(phrase)))
        res = await asyncio.gather(*(j[2] for j in jobs), return_exceptions=True)
        words = set(tokenize(question)) | {w for k in kws for w in tokenize(k)} | set(tokenize(phrase))
        # a Hub search matches names only, so a Hugging Face dataset must name the question's own subject
        core = (set(tokenize(question)) - GENERIC) | set(tokenize(kws[0]))
        items: list[dict] = []
        seen: set[str] = set()
        failed: dict[str, str] = {}
        per_owner: dict[str, int] = {}
        for (src, q, _), r in zip(jobs, res):
            if isinstance(r, Exception):
                log.warning("datasets: %s %r failed: %r", src, q, r)
                failed.setdefault(src, err_label(r))
                continue
            for d in r:
                key = f"{d['source']}:{d['id']}"
                tkey = " ".join(tokenize(d["title"]))[:80]
                if key in seen or tkey in seen or not topical(d, words):
                    continue
                if d["source"] == "huggingface" and not core & set(tokenize(f"{d['id']} {d['title']}".replace("-", " ").replace("_", " "))):
                    continue
                if d["source"] == "huggingface" and d.get("by"):   # one uploader's near-identical series: 2 at most
                    per_owner[d["by"]] = per_owner.get(d["by"], 0) + 1
                    if per_owner[d["by"]] > 2:
                        continue
                seen |= {key, tkey}
                items.append(d | {"query": q})
        for src, label in failed.items():
            warnings.append(f"{SOURCE_NAME[src]} could not be searched ({label})")

        for d in items:
            d["score"] = word_score(d, words)
        items.sort(key=lambda d: -d["score"])
        # keep every catalogue in the list: the best of each first, then the rest by score
        picked, rest = [], []
        for src in SOURCES:
            mine = [d for d in items if d["source"] == src]
            picked += mine[:4]
            rest += mine[4:]
        items = sorted(picked, key=lambda d: -d["score"]) + sorted(rest, key=lambda d: -d["score"])
        items = items[:MAX_DATASETS]

        rerank_used = await self._rerank(engine, question, items)
        if rerank_used is False:
            warnings.append("NVIDIA reranker not used: datasets ordered by shared words and downloads")
        judged, model = await self._judge(engine, question, items, warnings)
        for i, d in enumerate(items):
            d["fit"] = judged.get(i)
            d["unrated"] = bool(model) and i not in judged
            d["apa"] = apa_dataset(d)
        items.sort(key=lambda d: (-(d["fit"] if d["fit"] is not None else (1.5 if model is None else -1)),
                                  -(d.get("rerank") or 0), -d["score"]))
        for i, d in enumerate(items, 1):
            d["n"] = i
        if not items and not failed:
            warnings.append("No open dataset in these catalogues matches this question")
        return self._result(question, items, kws, phrase, planner, model, engine.s.rerank_model if rerank_used else None,
                            warnings, t0)

    @staticmethod
    def _result(question, items, kws, phrase, planner, model, rerank, warnings, t0) -> dict:
        return {"mode": "nvidia" if planner or model or rerank else "words", "planner": planner, "model": model,
                "rerank": rerank, "question": question, "datasets": items, "keywords": kws, "search": phrase,
                "summary": summarize(items),
                "checked_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "warnings": warnings, "seconds": round(time.time() - t0, 2)}
