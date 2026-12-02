"""Prajna Build: describe a website, get one working, self-contained HTML file with a live preview.

What makes it different from asking a chatbot for a web page:

  1. Grounded content. Before writing any code, Prajna researches the site's topic in open sources
     (Wikipedia, OpenAlex, Hacker News; Nemotron Bolt plans the searches, Embed 1B + Rerank 8B pick the
     passages). The page's facts come from those passages, each marked with a numbered link to a Sources
     section at the bottom. No lorem ipsum, no invented facts.
  2. The code is checked in code. After NVIDIA Nemotron writes the file, Prajna inspects it: doctype,
     language, mobile viewport, title, one <h1>, alt text on images, labels on form fields, external
     requests, whether the file was cut off, whether every [n] link points at a real source. The checks
     are shown next to the preview, and a truncated file is closed so it still renders.
  3. Edit by talking. "Make the header sticky", "add a dark mode toggle": the current file goes back to
     the model with the instruction and comes back whole, checked again.

Without NVIDIA, Prajna still returns a clean, responsive starter page built in code from the research
(title, key facts with citations, sources), and says plainly that the AI builder is unavailable.
"""
from __future__ import annotations

import html as H
import logging
import re
import time
from typing import AsyncIterator

from .retrieval.text import tokenize

log = logging.getLogger("prajna.builder")

MAX_FACTS = 6
FACT_CHARS = 450
MAX_TOKENS = 6000
KINDS = {
    "landing": "a modern landing page",
    "portfolio": "a personal portfolio site",
    "docs": "a documentation / guide page",
    "dashboard": "an interactive dashboard-style page",
    "app": "a small interactive web app (tool, calculator, game or similar)",
    "auto": "whatever kind of page fits the request best",
}

BUILD_SYSTEM = """You are Prajna Build, a senior front-end engineer. You write ONE complete, production-quality,
self-contained HTML file for the user's request.
Hard rules:
- Start with <!doctype html>. Use <html lang="en">, <meta charset="utf-8">, a responsive viewport meta tag and a <title>.
- All CSS in one <style> block, all JavaScript in one <script> block at the end of <body>. Vanilla JS only.
- NO external resources at all: no CDN scripts, no web fonts, no remote images. Use system font stacks,
  CSS gradients, inline SVG and emoji for visuals.
- Mobile-first and responsive (works from 360px to 1440px wide), no horizontal scrolling.
- Accessible: semantic landmarks (header, nav, main, footer), exactly one <h1>, alt text on every image,
  a <label> for every form field, visible focus styles, good colour contrast.
- Polished: clear visual hierarchy, consistent spacing, CSS custom properties for colours, subtle transitions.
- Interactive features must actually work. No placeholder text, no lorem ipsum, no TODOs.
- All visible text in English unless the user asks for another language.
FACTS_RULE
Output ONLY the HTML file, inside a single ```html code block. No explanation before or after."""

FACTS_RULE = """- You are given numbered FACTS from open sources. Any factual statement about the real world on the page must
  come from these facts. Mark each with a superscript link like <sup><a href="#src-2">[2]</a></sup>, and end the
  page with a <section id="sources"> listing every source as <li id="src-N"><a href="URL">TITLE</a></li>.
  Never invent facts, numbers, dates or quotes that are not in the FACTS."""
NO_FACTS_RULE = "- Do not invent specific real-world facts (numbers, dates, quotes); keep copy generic but specific to the request."

EDIT_SYSTEM = """You are Prajna Build, a senior front-end engineer editing an existing self-contained HTML file.
Apply the user's change request to the CURRENT FILE and return the COMPLETE updated file (never a diff, never
partial). Keep everything the request doesn't touch, keep the sources section and [n] citation links, keep it
self-contained (no external resources), responsive and accessible.
Output ONLY the HTML file, inside a single ```html code block."""


# ------------------------------------------------------------------ facts
def pick_facts(res, limit: int = MAX_FACTS) -> list[dict]:
    """Best reranked passages (max one per source) as numbered facts for the page."""
    out, seen = [], set()
    for p in res.passages:
        if p.doc.id in seen:
            continue
        seen.add(p.doc.id)
        text = re.sub(r"\s+", " ", p.text).strip()
        if len(text) > FACT_CHARS:
            cut = text[:FACT_CHARS]
            text = cut[: cut.rfind(". ") + 1] if ". " in cut[200:] else cut + "…"
        out.append({"n": len(out) + 1, "title": p.doc.title, "url": p.doc.url, "source": p.doc.source,
                    "domain": p.doc.to_public()["domain"], "text": text})
        if len(out) >= limit:
            break
    return out


def facts_block(facts: list[dict]) -> str:
    return "\n".join(f"[{f['n']}] {f['title']} — {f['url']}\n{f['text']}" for f in facts)


# --------------------------------------------------------------- extract
_FENCE = re.compile(r"```(?:html|HTML)?\s*\n(.*?)(?:```|\Z)", re.S)


def extract_html(raw: str) -> str:
    """Model reply -> the HTML file (fenced or bare). Adds a doctype and closes a cut-off file."""
    text = raw or ""
    m = _FENCE.search(text)
    if m:
        text = m.group(1)
    else:
        start = re.search(r"<!doctype html|<html", text, re.I)
        text = text[start.start():] if start else text
    text = text.strip()
    if not text:
        return ""
    if not re.match(r"<!doctype html", text, re.I):
        text = "<!doctype html>\n" + text
    return close_truncated(text)


def close_truncated(doc: str) -> str:
    """If the model was cut off, close an open <style>/<script> and the document so the page still renders."""
    if re.search(r"</html>\s*$", doc, re.I):
        return doc
    tail = ""
    low = doc.lower()
    if low.rfind("<style") > low.rfind("</style>"):
        tail += "\n}</style>"
    if low.rfind("<script") > low.rfind("</script>"):
        tail += "\n</script>"
    if "<body" in low and "</body>" not in low:
        tail += "\n</body>"
    return doc + tail + "\n</html>\n"


# ----------------------------------------------------------------- checks
def check_html(doc: str, facts: list[dict] | None = None, truncated: bool = False) -> list[dict]:
    """Static checks on the generated file. Deterministic and cheap; shown next to the preview."""
    low = doc.lower()
    checks: list[dict] = []

    def add(cid: str, label: str, ok: bool, detail: str = "", level: str = "error"):
        checks.append({"id": cid, "label": label, "ok": bool(ok), "detail": detail, "level": "ok" if ok else level})

    add("complete", "Complete file", not truncated,
        "" if not truncated else "The model stopped early; Prajna closed the open tags so it renders. Ask it to finish the page.")
    add("doctype", "HTML5 doctype", low.lstrip().startswith("<!doctype html"))
    add("lang", "Page language set", bool(re.search(r"<html[^>]*\blang=", low)), "", "warn")
    add("viewport", "Mobile viewport", bool(re.search(r"<meta[^>]+name=[\"']viewport", low)),
        "" if re.search(r"<meta[^>]+name=[\"']viewport", low) else "Without it the page looks tiny on phones.")
    title = re.search(r"<title>(.*?)</title>", doc, re.S | re.I)
    add("title", "Title", bool(title and title.group(1).strip()), title.group(1).strip()[:80] if title else "", "warn")
    h1 = len(re.findall(r"<h1[\s>]", low))
    add("h1", "One main heading", h1 == 1, f"{h1} <h1> found" if h1 != 1 else "", "warn")
    imgs = re.findall(r"<img\b[^>]*>", doc, re.I)
    no_alt = [i for i in imgs if not re.search(r"\balt=", i, re.I)]
    add("alt", "Images have alt text", not no_alt, f"{len(no_alt)} of {len(imgs)} images without alt" if no_alt else "", "warn")
    fields = re.findall(r"<(?:input|select|textarea)\b[^>]*>", doc, re.I)
    fields = [f for f in fields if not re.search(r"type=[\"']?(?:hidden|submit|button|reset)", f, re.I)]
    labelled = 0
    for f in fields:
        fid = re.search(r"\bid=[\"']([^\"']+)", f)
        if re.search(r"aria-label", f, re.I) or (fid and re.search(rf"<label[^>]+for=[\"']{re.escape(fid.group(1))}", doc, re.I)):
            labelled += 1
    labelled += len(re.findall(r"<label\b(?![^>]*\bfor=)[^>]*>", doc, re.I))     # <label>text <input></label>
    labelled = min(labelled, len(fields))
    if fields:
        add("labels", "Form fields have labels", labelled == len(fields),
            f"{len(fields) - labelled} of {len(fields)} fields without a label" if labelled < len(fields) else "", "warn")
    ext = re.findall(r"<(?:script|link|img|iframe)\b[^>]*(?:src|href)=[\"'](https?:)?//", doc, re.I)
    ext += re.findall(r"@import\s+url\([\"']?https?://", doc, re.I)
    add("offline", "Self-contained (no external requests)", not ext,
        f"{len(ext)} external resource(s): they may not load in the preview" if ext else "", "warn")
    add("script", "Interactive script", "<script" in low, "" if "<script" in low else "Static page (no JavaScript).", "info")
    if facts:
        cited = {int(n) for n in re.findall(r"#src-(\d{1,2})", doc)}
        bad = sorted(n for n in cited if not 1 <= n <= len(facts))
        add("cites", "Facts cited", bool(cited) and not bad,
            (f"cites {len(cited & set(range(1, len(facts) + 1)))} of {len(facts)} sources" if cited and not bad
             else f"links to missing sources {bad}" if bad else "No [n] source links on the page."), "warn")
        add("sources", "Sources section", 'id="sources"' in low or "id='sources'" in low, "", "warn")
    kb = len(doc.encode()) / 1024
    add("size", "File size", kb < 200, f"{kb:.1f} KB", "warn")
    return checks


def score(checks: list[dict]) -> int:
    graded = [c for c in checks if c["level"] != "info" and c["id"] != "script"]
    return round(100 * sum(c["ok"] for c in graded) / len(graded)) if graded else 0


def remove_bad_cites(doc: str, n_facts: int) -> str:
    """Drop superscript links to sources that don't exist (the model invented a number)."""
    def fix(m):
        n = int(m.group(1))
        return m.group(0) if 1 <= n <= n_facts else ""
    return re.sub(r"<sup>\s*<a href=\"#src-(\d{1,2})\">\[\d{1,2}\]</a>\s*</sup>", fix, doc)


# ----------------------------------------------------------- fallback page
def starter_page(prompt: str, facts: list[dict]) -> str:
    """No-model fallback: a clean, responsive page assembled in code from the research."""
    words = re.sub(r"(?i)^(build|make|create|design)\s+(me\s+)?(a|an)?\s*", "", prompt.strip()).strip(" .")
    title = H.escape((words[:1].upper() + words[1:])[:70] or "My page")
    items = "".join(
        f'<li><p>{H.escape(f["text"])} <sup><a href="#src-{f["n"]}">[{f["n"]}]</a></sup></p></li>' for f in facts)
    srcs = "".join(f'<li id="src-{f["n"]}"><a href="{H.escape(f["url"])}">{H.escape(f["title"])}</a> '
                   f'<span>{H.escape(f["domain"])}</span></li>' for f in facts)
    body = (f'<section aria-labelledby="facts"><h2 id="facts">Key facts</h2><ul class="facts">{items}</ul></section>'
            f'<section id="sources" aria-labelledby="src-h"><h2 id="src-h">Sources</h2><ol>{srcs}</ol></section>'
            if facts else '<section><h2>Start here</h2><p>Describe what this page should contain and build it again.</p></section>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root{{--bg:#0b0f0c;--panel:#131a15;--text:#e8efe9;--muted:#9aa89d;--accent:#76b900;--line:#24302a}}
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text)}}
header{{padding:72px 20px 48px;text-align:center;background:radial-gradient(60% 80% at 50% 0%,#76b90033,transparent)}}
h1{{font-size:clamp(2rem,6vw,3.4rem);line-height:1.1;margin:0 auto;max-width:18ch}}
header p{{color:var(--muted);max-width:60ch;margin:16px auto 0}}
main{{max-width:860px;margin:0 auto;padding:0 20px 64px}}h2{{font-size:1.3rem;margin:40px 0 16px}}
.facts{{list-style:none;padding:0;display:grid;gap:12px}}.facts li{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px}}
.facts p{{margin:0}}a{{color:var(--accent)}}a:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
#sources li{{margin:6px 0}}#sources span{{color:var(--muted);font-size:.85em}}
footer{{text-align:center;color:var(--muted);font-size:.85rem;padding:24px;border-top:1px solid var(--line)}}
</style>
</head>
<body>
<header><h1>{title}</h1><p>A starter page built from open sources. Edit it, or build it again when the AI builder is back.</p></header>
<main>{body}</main>
<footer>Built with Prajna Build</footer>
</body>
</html>
"""


# --------------------------------------------------------------- pipeline
def _topic(prompt: str) -> str:
    """Search query for the page's subject: drop build verbs and page-type words."""
    t = re.sub(r"(?i)\b(build|make|create|design|generate|write|code|me|a|an|the|for|of|about|on|with|website|web ?site|"
               r"landing|page|site|portfolio|app|web ?app|html|css|js|javascript|modern|beautiful|simple|single|one)\b", " ", prompt)
    t = re.sub(r"\s+", " ", t).strip(" ,.-")
    return t if len(tokenize(t)) >= 1 else prompt


async def build_stream(engine, prompt: str, *, current_html: str = "", ground: bool = True,
                       kind: str = "auto") -> AsyncIterator[dict]:
    """Yields SSE-ready events: status, facts, code (streamed chunks), done (html, checks, models, timings)."""
    t0 = time.perf_counter()
    editing = bool(current_html.strip())
    facts: list[dict] = []
    timings: dict[str, float] = {}
    models = {"plan": None, "embed": None, "rerank": None, "code": None}
    warnings: list[str] = []

    if ground and not editing:
        yield {"type": "status", "stage": "research", "message": "Researching the topic in open sources…"}
        try:
            res = await engine.retrieve(_topic(prompt), "all", [], "en")
            facts = pick_facts(res)
            warnings = res.warnings
            timings |= {k: round(v, 2) for k, v in res.timings.items() if k in ("plan", "search", "rank")}
            models |= {"plan": engine.s.llm_fast_model if engine.nv.enabled else None,
                       "embed": engine.s.embed_model if res.timings.get("dense") else None,
                       "rerank": engine.s.rerank_model if res.timings.get("rerank") else None}
        except Exception as e:     # research is a bonus; never fail the build over it
            log.warning("build research failed: %r", e)
            warnings.append(f"research: {type(e).__name__}")
        yield {"type": "facts", "facts": facts, "warnings": warnings}

    s = engine.s
    if editing:
        messages = [{"role": "system", "content": EDIT_SYSTEM},
                    {"role": "user", "content": f"CHANGE REQUEST: {prompt}\n\nCURRENT FILE:\n```html\n{current_html}\n```"}]
    else:
        rule = FACTS_RULE if facts else NO_FACTS_RULE
        user = f"REQUEST: {prompt}\nPAGE TYPE: {KINDS.get(kind, KINDS['auto'])}"
        if facts:
            user += f"\n\nFACTS:\n{facts_block(facts)}"
        messages = [{"role": "system", "content": BUILD_SYSTEM.replace("FACTS_RULE", rule)},
                    {"role": "user", "content": user}]

    raw, model = "", ""
    t1 = time.perf_counter()
    if engine.nv.enabled:
        yield {"type": "status", "stage": "code", "message": "NVIDIA Nemotron is writing the code…"}
        chain = []
        for m in (s.code_model, s.llm_model, s.llm_backup_model):
            if m and m not in chain:
                chain.append(m)
        for m in chain:
            parts: list[str] = []
            try:
                async for tok in engine.nv.chat_stream(messages, model=m, temperature=0.2, max_tokens=MAX_TOKENS):
                    parts.append(tok)
                    yield {"type": "code", "text": tok}
            except Exception as e:
                log.warning("build failed on %s: %r", m, e)
                if parts and len("".join(parts)) > 800:     # keep a long partial file rather than starting over
                    raw, model = "".join(parts), m
                    break
                if parts:
                    yield {"type": "reset"}
                continue
            if extract_html("".join(parts)):
                raw, model = "".join(parts), m
                break
            yield {"type": "reset"}
    timings["code"] = round(time.perf_counter() - t1, 2)

    if model:
        truncated = "</html>" not in raw.lower()
        doc = remove_bad_cites(extract_html(raw), len(facts)) if facts else extract_html(raw)
        note = ""
        models["code"] = model
    elif editing:
        yield {"type": "error", "message": "The NVIDIA model is unavailable right now, so the page can't be edited. "
                                           "Your current version is unchanged; try again in a moment."}
        return
    else:
        truncated = False
        doc = starter_page(prompt, facts)
        note = ("The NVIDIA model is unavailable right now, so this is a starter page assembled from the research. "
                "Build again later for the full AI-written site.")
    checks = check_html(doc, facts, truncated)
    timings["total"] = round(time.perf_counter() - t0, 2)
    yield {"type": "done", "html": doc, "checks": checks, "score": score(checks), "facts": facts,
           "nvidia": bool(model), "note": note, "models": models, "timings": timings,
           "lines": doc.count("\n") + 1, "bytes": len(doc.encode()), "edited": editing}
