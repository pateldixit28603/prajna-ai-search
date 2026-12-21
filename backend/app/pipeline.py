"""The answer-engine pipeline.

   question ──► 1. query planning (NIM LLM rewrites into search queries)
            ──► 2. parallel fan-out to open-data sources (Wikipedia, arXiv, OpenAlex, HN, local index)
            ──► 3. chunk documents into passages
            ──► 4. hybrid first-stage ranking  (BM25 ⊕ NeMo Retriever embeddings, RRF fusion)
            ──► 5. NeMo Retriever reranker (cross-encoder) picks the best passages
            ──► 6. grounded, cited answer streamed from the NIM LLM
            ──► 7. follow-up question suggestions
Each stage degrades gracefully if NVIDIA is unavailable, so the engine never hard-fails.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import json
import logging
import re
import time
from dataclasses import dataclass, field
from typing import AsyncIterator

from .config import Settings
from . import lang as L
from .fallback import extractive_answer, heuristic_followups
from .nvidia import NvidiaClient, NvidiaError, served_by  # noqa: F401  (served_by re-exported)
from .prompts import ANSWER_SYSTEM, ANSWER_USER, CODE_RULE, FOLLOWUP_SYSTEM, REWRITE_SYSTEM
from .retrieval.bm25 import BM25
from .retrieval.fusion import argsort_desc, cosine, rrf
from .retrieval.text import chunk_text
from .sources.base import Document, err_label

log = logging.getLogger("prajna.pipeline")

FOCUS_MODES: dict[str, dict] = {
    "all":      {"label": "All",      "sources": ["wikipedia", "openalex", "arxiv", "hackernews", "local"]},
    "wiki":     {"label": "Encyclopedia", "sources": ["wikipedia", "local"]},
    "academic": {"label": "Academic", "sources": ["openalex", "arxiv"]},
    "tech":     {"label": "Tech news", "sources": ["hackernews", "arxiv"]},
    "code":     {"label": "Code",     "sources": ["mdn", "stackoverflow", "wikipedia"]},
    "local":    {"label": "My index", "sources": ["local"]},
}


CODE_SOURCES = ["mdn", "stackoverflow"]
_CODE_WORDS = re.compile(
    r"\b(python|javascript|typescript|js|ts|node(?:\.?js)?|npm|pip|java(?:script)?|kotlin|swift|golang|rust(?:lang)?|c\+\+|c#|"
    r"php|ruby|sql|mysql|postgres(?:ql)?|sqlite|regex|regexp|css|html|dom|react|vue|angular|svelte|next\.?js|django|flask|"
    r"fastapi|pandas|numpy|git|docker|kubernetes|bash|shell script|powershell|json|yaml|api|async|await|promise|"
    r"fetch\(?|array|dict(?:ionary)?|hashmap|for loop|while loop|function|method|class|constructor|lambda|"
    r"compile|compiler|syntax error|exception|traceback|stack trace|segfault|null pointer|undefined is not|"
    r"typeerror|valueerror|keyerror|indexerror|referenceerror|syntaxerror|nullpointerexception|flexbox|css grid)\b",
    re.I)
_CODE_TOKENS = re.compile(r"`[^`]+`|\w+\.\w+\(|\w+\(\)|=>|::|</?\w+>|\berror:|\$ \w+")


def is_code_question(q: str) -> bool:
    """Programming questions also search the official docs (MDN) and Stack Overflow accepted answers."""
    q = q or ""
    return bool(_CODE_TOKENS.search(q)) or len(_CODE_WORDS.findall(q)) >= 1 and bool(
        re.search(r"\b(how|why|what|fix|error|use|write|convert|difference|example|code|implement|create|make|"
                  r"get|set|remove|sort|parse|read|check|best way|vs|center|align|install|run|debug|call|return|import|loop)\b", q, re.I))


@dataclass
class Passage:
    doc: Document
    text: str
    score: float = 0.0


@dataclass
class SearchResult:
    question: str
    queries: list[str]
    sources: list[Document]
    passages: list[Passage]
    warnings: list[str] = field(default_factory=list)
    timings: dict[str, float] = field(default_factory=dict)
    # raw, per-stage record of what the pipeline did (models, timings, scores) for Glass-box mode;
    # filled by retrieve/answer_stream/followups and shaped for the UI by glassbox.build_trace
    trace: dict = field(default_factory=dict)


def retrieval_reason(e: BaseException) -> str:
    """A short, readable reason an Embed / Rerank call failed (for Glass-box and panel warnings)."""
    msg = str(e).strip()
    if isinstance(e, NvidiaError) and msg and "{" not in msg:
        return msg[:140]
    return type(e).__name__


def stand_in_note(asked: str, used: str, why: str = "unavailable") -> str:
    from .glassbox import model_name
    if used == asked:
        return ""
    if why == "slow":
        return f"{model_name(asked)} is too slow at NVIDIA right now, so {model_name(used)} answered instead"
    return f"{model_name(asked)} is unavailable at NVIDIA right now, so {model_name(used)} stood in"


def answered_by(nv, asked: str) -> tuple[str, str]:
    """(model that really answered the last request for `asked`, 'slow' | 'unavailable')."""
    used = (getattr(nv, "last_served", None) or {}).get(asked) or served_by(nv, asked)
    why_fn = getattr(nv, "why_down", None)
    try:
        why = why_fn(asked) if callable(why_fn) and getattr(nv, "is_down", lambda m: False)(asked) else "slow"
    except Exception:
        why = "unavailable"
    return used, why


def _json_from(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


class AnswerEngine:
    def __init__(self, settings: Settings, nvidia: NvidiaClient, sources: dict):
        self.s = settings
        self.nv = nvidia
        self.sources = sources          # name -> SearchSource
        self.last_llm_ok = False        # did the most recent answer really come from the LLM?
        self.last_llm_error = ""

    def _hedge(self) -> dict:
        """Ask the stand-in too if the fast model is silent this long (only for the real NVIDIA client)."""
        secs = float(getattr(self.s, "llm_hedge_seconds", 0) or 0)
        return {"hedge": secs} if secs > 0 and isinstance(self.nv, NvidiaClient) else {}

    # ------------------------------------------------------------ 1. planning
    async def plan_queries(self, question: str, history: list[dict], trace: dict | None = None) -> list[str]:
        tr = trace if trace is not None else {}
        if not (self.s.use_query_rewrite and self.nv.enabled):
            tr["plan"] = {"status": "skipped", "model": None,
                          "note": "query planning needs NVIDIA NIM" if not self.nv.enabled else "query planning is off"}
            return [question]
        hist = "\n".join(f"User: {h['question']}\nAssistant: {h['answer'][:300]}" for h in history[-2:])
        msg = f"History:\n{hist or '(none)'}\n\nLatest message: {question}"
        try:
            raw = await asyncio.wait_for(self.nv.chat(
                [{"role": "system", "content": REWRITE_SYSTEM}, {"role": "user", "content": msg}],
                model=self.s.llm_fast_model, temperature=0.0, max_tokens=120,
                **self._hedge()), timeout=8)
            qs = [q.strip() for q in _json_from(raw).get("queries", []) if isinstance(q, str) and q.strip()]
            used, why = answered_by(self.nv, self.s.llm_fast_model)
            tr["plan"] = {"status": "ok" if qs else "fallback", "model": used,
                          "note": stand_in_note(self.s.llm_fast_model, used, why) if qs
                          else "model reply had no queries; searched the question as typed"}
            return qs[:3] or [question]
        except Exception as e:
            log.warning("query rewrite failed: %s", e)
            tr["plan"] = {"status": "fallback", "model": self.s.llm_fast_model,
                          "note": f"{type(e).__name__}; searched the question as typed"}
            return [question]

    # ------------------------------------------------------------ 2. fan-out
    async def gather(self, queries: list[str], focus: str,
                     native: tuple[str, str] | None = None,
                     stats: dict | None = None, code: bool = False) -> tuple[list[Document], list[str]]:
        """Fan out to every source. `native` = (wiki edition, original question): for a non-English
        answer language, the matching Wikipedia edition (ru.wikipedia.org, …) is searched too.
        `code`: a programming question in the All focus also searches the code sources."""
        names = list(FOCUS_MODES.get(focus, FOCUS_MODES["all"])["sources"])
        if code and focus == "all":
            names += [n for n in CODE_SOURCES if n not in names]
        names = [n for n in names if n in self.sources]
        warnings: list[str] = []
        stats = stats if stats is not None else {}

        def note(key: str, label: str, t0: float, found: int, err: str = "") -> None:
            st = stats.setdefault(key, {"name": key, "label": label, "calls": 0, "docs": 0, "ms": 0.0, "errors": []})
            st["calls"] += 1
            st["docs"] += found
            st["ms"] = max(st["ms"], (time.perf_counter() - t0) * 1000)   # calls run in parallel
            if err:
                st["errors"].append(err)

        async def run(name: str, q: str):
            t0 = time.perf_counter()
            label = getattr(self.sources[name], "label", name)
            try:
                out = await asyncio.wait_for(self.sources[name].search(q, self.s.per_source_limit),
                                             timeout=self.s.http_timeout)
                note(name, label, t0, len(out))
                return out
            except Exception as e:
                warnings.append(f"{name}: {err_label(e)}")
                note(name, label, t0, 0, err_label(e))
                return []

        async def run_native(edition: str, q: str):
            t0 = time.perf_counter()
            key = f"wikipedia-{edition}"
            try:
                out = await asyncio.wait_for(
                    self.sources["wikipedia"].search_edition(q, self.s.per_source_limit, edition),
                    timeout=self.s.http_timeout)
                note(key, f"Wikipedia ({edition})", t0, len(out))
                return out
            except Exception as e:
                warnings.append(f"{key}: {err_label(e)}")
                note(key, f"Wikipedia ({edition})", t0, 0, err_label(e))
                return []

        tasks = [run(n, q) for n in names for q in queries]
        if native and "wikipedia" in names and hasattr(self.sources["wikipedia"], "search_edition"):
            tasks.append(run_native(*native))
        results = await asyncio.gather(*tasks)
        if not any(results) and warnings and "wikipedia" not in names and "wikipedia" in self.sources:
            # every source in this focus failed (e.g. arXiv + OpenAlex rate-limited): answer from
            # Wikipedia rather than with nothing, and say so
            warnings.append("fallback: searched Wikipedia because the selected sources failed")
            results = await asyncio.gather(*[run("wikipedia", q) for q in queries])
        docs, seen = [], set()
        for batch in results:
            for d in batch:
                key = d.url.rstrip("/").lower()
                if key in seen:
                    continue
                seen.add(key)
                docs.append(d)
        return docs, sorted(set(warnings))

    # ------------------------------------------------------- 3-5. ranking
    async def rank(self, question: str, queries: list[str], docs: list[Document]) -> tuple[list[Passage], dict]:
        info: dict = {"dense": False, "rerank": False}
        rt: dict = {"passages": 0, "candidates": 0,
                    "dense": {"status": "skipped", "model": None, "ms": None, "note": ""},
                    "rerank": {"status": "skipped", "model": None, "ms": None, "note": ""}}
        passages: list[Passage] = []
        for d in docs:
            for ch in chunk_text(d.content, self.s.chunk_words, self.s.chunk_overlap)[:6]:
                passages.append(Passage(doc=d, text=ch))
        rt["passages"] = len(passages)
        if not passages:
            return [], info | {"trace": rt}

        texts = [f"{p.doc.title}. {p.text}" for p in passages]
        query_text = " ".join(dict.fromkeys([question, *queries]))
        rankings = [argsort_desc(BM25(texts).scores(query_text))]

        if self.s.use_dense and self.nv.enabled:
            t0 = time.perf_counter()
            try:
                import numpy as np
                vecs, qvs = await asyncio.gather(self.nv.embed(texts, input_type="passage"),
                                                 self.nv.embed([question], input_type="query"))
                qv = qvs[0]
                rankings.append(argsort_desc(cosine(qv, np.asarray(vecs, dtype=np.float32))))
                info["dense"] = True
                rt["dense"] = {"status": "ok", "model": self.s.embed_model, "ms": (time.perf_counter() - t0) * 1000,
                               "note": f"{len(texts)} passages + 1 query embedded"}
            except Exception as e:
                log.warning("dense ranking failed: %s", e)
                rt["dense"] = {"status": "fallback", "model": self.s.embed_model,
                               "ms": (time.perf_counter() - t0) * 1000,
                               "note": f"{retrieval_reason(e)}; ranked with BM25 keywords only"}
        elif not self.nv.enabled:
            rt["dense"]["note"] = "needs NVIDIA NIM; ranked with BM25 keywords only"

        fused = sorted(rrf(rankings).items(), key=lambda kv: -kv[1])
        candidates = [passages[i] for i, _ in fused[:40]]
        for (i, sc), p in zip(fused[:40], candidates):
            p.score = sc
        rt["candidates"] = len(candidates)

        if self.s.use_rerank and self.nv.enabled and len(candidates) > 1:
            t0 = time.perf_counter()
            try:
                logits = await self.nv.rerank(question, [f"{p.doc.title}. {p.text}" for p in candidates])
                for p, lg in zip(candidates, logits):
                    p.score = lg
                candidates.sort(key=lambda p: -p.score)
                info["rerank"] = True
                rt["rerank"] = {"status": "ok", "model": self.s.rerank_model, "ms": (time.perf_counter() - t0) * 1000,
                                "note": ""}
            except Exception as e:
                log.warning("rerank failed: %s", e)
                rt["rerank"] = {"status": "fallback", "model": self.s.rerank_model,
                                "ms": (time.perf_counter() - t0) * 1000,
                                "note": f"{retrieval_reason(e)}; kept the fused keyword + embedding order"}
        elif not self.nv.enabled:
            rt["rerank"]["note"] = "needs NVIDIA NIM"
        # the order (and scores) the reranker ended with, for the Glass-box view
        rt["ranked"] = [{"doc": p.doc.id, "title": p.doc.title, "source": p.doc.source,
                         "score": float(p.score), "text": p.text[:160]} for p in candidates[:10]]
        rt["score_kind"] = "rerank" if info["rerank"] else "rrf"
        return candidates, info | {"trace": rt}

    def select(self, passages: list[Passage]) -> tuple[list[Document], list[Passage]]:
        """Pick up to max_sources distinct documents, max 2 passages each, in score order."""
        docs: list[Document] = []
        per_doc: dict[str, int] = {}
        chosen: list[Passage] = []
        for p in passages:
            did = p.doc.id
            if did not in per_doc:
                if len(docs) >= self.s.max_sources:
                    continue
                docs.append(p.doc)
                per_doc[did] = 0
            if per_doc[did] < 2:
                per_doc[did] += 1
                chosen.append(p)
        return docs, chosen

    async def retrieve(self, question: str, focus: str, history: list[dict],
                       lang: str | None = None) -> SearchResult:
        trace: dict = {}
        t0 = time.perf_counter()
        queries = await self.plan_queries(question, history, trace)
        t1 = time.perf_counter()
        edition = L.wiki_edition(lang or L.detect_language(question))
        stats: dict = {}
        code = focus == "code" or (focus == "all" and is_code_question(question))
        docs, warnings = await self.gather(queries, focus, (edition, question) if edition else None, stats, code=code)
        t2 = time.perf_counter()
        ranked, info = await self.rank(question, queries, docs)
        trace["rank"] = info.pop("trace", {})
        t3 = time.perf_counter()
        sources, passages = self.select(ranked)
        res = SearchResult(question, queries, sources, passages, warnings,
                           {"plan": t1 - t0, "search": t2 - t1, "rank": t3 - t2})
        res.timings |= {k: float(v) for k, v in info.items()}
        trace["search"] = {"focus": focus, "sources": list(stats.values()), "unique_docs": len(docs), "code": code}
        trace["select"] = {"sources": len(sources), "passages": len(passages)}
        res.trace = trace
        return res

    # --------------------------------------------------------- 6. answering
    def build_context(self, res: SearchResult) -> tuple[str, list[tuple[int, str]]]:
        num = {d.id: i + 1 for i, d in enumerate(res.sources)}
        blocks: dict[int, list[str]] = {}
        for p in res.passages:
            blocks.setdefault(num[p.doc.id], []).append(p.text)
        ctx, flat = [], []
        for d in res.sources:
            n = num[d.id]
            body = " … ".join(blocks.get(n, []))
            meta = ", ".join(x for x in [d.source, d.published or ""] if x)
            ctx.append(f"[{n}] {d.title} ({meta})\nURL: {d.url}\n{body}")
            flat.extend((n, t) for t in blocks.get(n, []))
        return "\n\n".join(ctx), flat

    async def answer_stream(self, res: SearchResult, history: list[dict],
                            lang: str | None = None) -> AsyncIterator[str]:
        context, flat = self.build_context(res)
        at = res.trace.setdefault("answer", {})
        at.update({"status": "skipped", "model": None, "tried": [], "note": ""})
        if not res.sources:
            at["note"] = "no sources found, so no answer was written"
            yield ("I couldn't find anything relevant in the open sources for this question. "
                   "Try different keywords or another focus mode.")
            return
        if not self.nv.enabled:
            at.update(status="extractive", note="NVIDIA NIM is not configured; sentences quoted from the sources")
            text = extractive_answer(res.question, flat)
            for piece in re.findall(r"\S+\s*", text):
                yield piece
                await asyncio.sleep(0.004)
            return
        system = ANSWER_SYSTEM.format(today=dt.date.today().isoformat(), lang_rule=L.language_instruction(lang))
        if res.trace.get("search", {}).get("code"):
            system += "\n" + CODE_RULE
        messages = [{"role": "system", "content": system}]
        for h in history[-3:]:
            messages += [{"role": "user", "content": h["question"]},
                         {"role": "assistant", "content": h["answer"][:1500]}]
        messages.append({"role": "user", "content": ANSWER_USER.format(context=context, question=res.question)})
        self.last_llm_ok = False
        got_any = False
        # primary answer model, then (only if it failed before writing anything) the backup model
        models = [self.s.llm_model] + [m for m in [self.s.llm_backup_model] if m and m != self.s.llm_model]
        ok = False
        tried: set[str] = set()
        for i, model in enumerate(models):
            if i and served_by(self.nv, model) in tried:
                continue        # the backup is down and its stand-in already failed above
            t0 = time.perf_counter()
            step = {"model": model, "ok": False, "ms": None, "ttft_ms": None, "error": ""}
            at["tried"].append(step)
            try:
                async for tok in self.nv.chat_stream(messages, model=model):
                    if not got_any:
                        step["ttft_ms"] = (time.perf_counter() - t0) * 1000
                    got_any = True
                    yield tok
                ok = got_any
                step["ok"] = got_any
                if not got_any:
                    step["error"] = "empty reply"
            except Exception as e:
                log.error("LLM stream failed on %s: %r", model, e)
                self.last_llm_error = f"{model}: {type(e).__name__}: {e}"[:300]
                step["error"] = type(e).__name__
            step["ms"] = (time.perf_counter() - t0) * 1000
            used = served_by(self.nv, model)
            tried.add(used)
            if used != model:
                step.update(model=used, stood_in_for=model)
                model = used
            if ok or got_any:
                at.update(model=model, status=("ok" if i == 0 else "backup") if ok else "partial")
                break
        self.last_llm_ok = ok
        if not ok:
            at.update(status="extractive" if not got_any else "partial",
                      note="NVIDIA models failed; sentences quoted from the sources")
            yield ("\n\n" if got_any else "") + extractive_answer(res.question, flat)

    # ---------------------------------------------------- 6b. citation repair
    def repair_citations(self, answer: str, res: SearchResult, min_overlap: float = 0.5) -> str:
        """Attach a citation to uncited factual sentences when one source clearly supports them.

        Purely lexical and conservative: a sentence gets [n] only if >= min_overlap of its content words
        appear in source n's retrieved passages. Unsupported sentences stay uncited (and are measured as such).
        """
        if not res.sources:
            return answer
        from .retrieval.text import tokenize
        num = {d.id: i + 1 for i, d in enumerate(res.sources)}
        support: dict[int, set[str]] = {}
        for p in res.passages:
            support.setdefault(num[p.doc.id], set()).update(tokenize(f"{p.doc.title} {p.text}"))
        out_lines = []
        in_fence = False
        for line in answer.split("\n"):
            stripped = line.strip()
            if stripped.startswith(("```", "~~~")):
                in_fence = not in_fence
                out_lines.append(line)
                continue
            if in_fence or not stripped or stripped.startswith(("#", "|", ">")):
                out_lines.append(line)
                continue
            parts = re.split(r"(?<=[.!?।])(\s+)(?!\[\d)", line)
            fixed = []
            for part in parts:
                if (not part.strip() or re.search(r"\[\d{1,2}\]", part) or len(part.split()) < 6
                        or re.search(r"(?:^|\s)(?:[A-Z]|Dr|Mr|Mrs|Ms|St|vs|etc|e\.g|i\.e)\.\s*$", part)):
                    fixed.append(part)
                    continue
                words = set(tokenize(part))
                best, score = None, 0.0
                for n, vocab in support.items():
                    sc = len(words & vocab) / (len(words) or 1)
                    if sc > score:
                        best, score = n, sc
                if best and score >= min_overlap:
                    m = re.match(r"^(.*?)([.!?।]?)(\s*)$", part, re.S)
                    part = f"{m.group(1)} [{best}]{m.group(2)}{m.group(3)}"
                fixed.append(part)
            out_lines.append("".join(fixed))
        return "\n".join(out_lines)

    # -------------------------------------------------------- 7. follow-ups
    async def followups(self, question: str, answer: str, res: SearchResult,
                        lang: str | None = None) -> list[str]:
        titles = [d.title for d in res.sources]
        ft = res.trace.setdefault("followups", {})
        if not self.nv.enabled:
            ft.update(status="skipped", model=None, note="needs NVIDIA NIM; built from source titles")
            return heuristic_followups(question, titles)
        ft.update(model=self.s.llm_fast_model)
        try:
            raw = await asyncio.wait_for(self.nv.chat(
                [{"role": "system", "content": FOLLOWUP_SYSTEM.replace(
                    "LANG_RULE", L.language_instruction(lang).replace("whole answer", "questions"))},
                 {"role": "user", "content": f"Question: {question}\nAnswer summary: {answer[:800]}"}],
                model=self.s.llm_fast_model, temperature=0.5, max_tokens=150,
                **self._hedge()), timeout=8)
            qs = [q.strip() for q in _json_from(raw).get("questions", []) if isinstance(q, str)]
            used, why = answered_by(self.nv, self.s.llm_fast_model)
            ft.update(status="ok" if qs else "fallback", model=used,
                      note=stand_in_note(self.s.llm_fast_model, used, why) if qs else "model reply was unusable; built from source titles")
            return qs[:3] or heuristic_followups(question, titles)
        except Exception as e:
            ft.update(status="fallback", note=f"{type(e).__name__}; built from source titles")
            return heuristic_followups(question, titles)

    # ------------------------------------------------- 8. answer translation
    async def translate(self, text: str, lang: str, n_sources: int) -> tuple[str, bool, str]:
        """Re-render an answer in another language with the NIM LLM (no new search).

        Returns (text, ok, message). Citations are verified and restored, so [n] keeps pointing at
        the same source. If NVIDIA is unavailable the original text comes back with ok=False.
        """
        if lang not in L.LANGUAGES:
            return text, False, "Unsupported language"
        if not text.strip():
            return text, True, ""
        if not self.nv.enabled:
            return text, False, "Translation needs NVIDIA NIM, which isn't configured here."
        try:
            out = await asyncio.wait_for(self.nv.chat(
                [{"role": "system", "content": L.TRANSLATE_SYSTEM.format(name=L.LANGUAGES[lang]["name"])},
                 {"role": "user", "content": text}],
                temperature=0.1, max_tokens=2000), timeout=45)
        except Exception as e:
            log.warning("translation failed: %s", e)
            return text, False, "NVIDIA NIM translation failed. Showing the original answer."
        out = out.strip()
        if not out:
            return text, False, "NVIDIA NIM returned an empty translation. Showing the original answer."
        return L.restore_citations(text, out, n_sources), True, ""
