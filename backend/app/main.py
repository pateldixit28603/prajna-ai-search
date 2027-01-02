"""Prajna — open-source AI answer engine. FastAPI entrypoint.

Run:  uvicorn app.main:app --reload --port 8000
"""
from __future__ import annotations

import datetime as dt
import json
import re
import os
import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import lang as L
from .config import settings
from .nvidia import NvidiaClient
from .imagegen import ASPECTS, STYLES, ImageError, ImageGenerator, apply_style
from .evidence import build_evidence, passages_by_source
from .compare import compare as run_compare, split_pair
from .factcheck import fact_check
from .textcheck import MAX_TEXT, check_text
from .quotecheck import MAX_AUTHOR as QUOTE_MAX_AUTHOR, MAX_QUOTE, QuoteService
from .cite import MAX_TEXT as CITE_MAX_TEXT, find_sources
from .facts import FactsService
from .places import PlacesService
from .glossary import GlossaryService
from .trends import TrendsService
from .connections import ConnectionsService
from .perspectives import PerspectiveService
from .debate import debate_stream
from .infographic import infographic as run_infographic
from .agreement import agreement as run_agreement
from .quiz import quiz as run_quiz
from .citecheck import citecheck as run_citecheck
from .origins import OriginsService
from .editwatch import EditWatchService
from .interest import InterestService
from .pictures import PicturesService
from .books import BooksService
from .datasets import DatasetsService
from .heldup import HeldUpService
from .coverage import coverage as run_coverage
from .easyread import LEVELS as EASY_LEVELS, easyread as run_easyread
from .secondopinion import second_opinion as run_second_opinion
from .asksources import FULLTEXT_CHARS, MAX_QUESTION as ASK_MAX, ask_sources as run_ask_sources
from .sourcemix import source_mix as run_source_mix
from . import updatecheck as U
from .mindmap import mindmap as run_mindmap
from .freshness import freshness as run_freshness
from .speak import clean_spoken, spoken as run_spoken
from .chat import chat_reply, route as chat_route
from .tts import MAX_CHARS as TTS_MAX_CHARS, MODEL as TTS_MODEL, VOICES as TTS_VOICES, NeuralVoice, TTSUnavailable
from .benchmark import BenchmarkService
from .builder import KINDS as BUILD_KINDS, build_stream
from .codecheck import LANGS as CODE_LANGS, MAX_CHARS as CODE_MAX_CHARS, MAX_LINES as CODE_MAX_LINES, review as run_code_review
from .timeline import timeline as run_timeline
from .glassbox import build_trace, count_repairs
from .pipeline import FOCUS_MODES, AnswerEngine
from .ratelimit import RateLimiter
from .research import ResearchService
from .retrieval.local_index import LocalIndex
from .sources.arxiv import ArxivSource
from .sources.hackernews import HackerNewsSource
from .sources.mdn import MDNSource
from .sources.stackoverflow import StackOverflowSource
from .sources.openalex import OpenAlexSource
from .sources.wikipedia import WikipediaSource
from .store import ThreadStore
from . import share as S

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("prajna")


def build_engine(http: httpx.AsyncClient) -> tuple[AnswerEngine, LocalIndex]:
    nv = NvidiaClient(settings)
    ua, to = settings.user_agent, settings.http_timeout
    local = LocalIndex(settings.data_dir / "index", embedder=nv)
    sources = {
        "wikipedia": WikipediaSource(http, ua, to),
        "openalex": OpenAlexSource(http, ua, to, mailto=settings.contact_email, api_key=settings.openalex_api_key),
        "arxiv": ArxivSource(http, ua, to),
        "hackernews": HackerNewsSource(http, ua, to),
        "mdn": MDNSource(http, ua, to),
        "stackoverflow": StackOverflowSource(http, ua, to),
        "local": local,
    }
    return AnswerEngine(settings, nv, sources), local


@asynccontextmanager
async def lifespan(app: FastAPI):
    http = httpx.AsyncClient(follow_redirects=True, limits=httpx.Limits(max_connections=40))
    app.state.http = http
    if not getattr(app.state, "tts", None):
        app.state.tts = NeuralVoice(http, settings.nvidia_api_key)
    if not getattr(app.state, "engine", None):          # tests may inject their own engine
        app.state.engine, app.state.local = build_engine(http)
    if not getattr(app.state, "research", None):
        app.state.research = ResearchService(http, settings.user_agent, settings.contact_email, settings.http_timeout,
                                             api_key=settings.openalex_api_key)
    if not getattr(app.state, "facts", None):
        app.state.facts = FactsService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "quotes", None):
        app.state.quotes = QuoteService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "places", None):
        app.state.places = PlacesService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "glossary", None):
        app.state.glossary = GlossaryService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "trends", None):
        app.state.trends = TrendsService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "connections", None):
        app.state.connections = ConnectionsService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "perspectives", None):
        app.state.perspectives = PerspectiveService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "origins", None):
        app.state.origins = OriginsService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "editwatch", None):
        app.state.editwatch = EditWatchService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "interest", None):
        app.state.interest = InterestService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "pictures", None):
        app.state.pictures = PicturesService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "books", None):
        app.state.books = BooksService(http, settings.user_agent, settings.http_timeout, origins=app.state.origins)
    if not getattr(app.state, "datasets", None):
        app.state.datasets = DatasetsService(http, settings.user_agent, settings.http_timeout)
    if not getattr(app.state, "heldup", None):
        app.state.heldup = HeldUpService(http, settings.user_agent, settings.contact_email, settings.http_timeout,
                                         api_key=settings.openalex_api_key)
    if not getattr(app.state, "benchmark", None):
        app.state.benchmark = BenchmarkService(http)
    if not getattr(app.state, "images", None):
        app.state.images = ImageGenerator(settings)
    if not getattr(app.state, "store", None):
        app.state.store = ThreadStore(settings.data_dir / "prajna.db")
    log.info("NVIDIA NIM %s | LLM=%s", "ENABLED" if settings.nvidia_enabled else "DISABLED (extractive mode)",
             settings.llm_model)
    yield
    await http.aclose()


app = FastAPI(title="Prajna AI Search", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=False,
                   allow_methods=["*"], allow_headers=["*"])
limiter = RateLimiter(per_minute=30)
image_limiter = RateLimiter(per_minute=6)
tts_limiter = RateLimiter(per_minute=90)          # one request per spoken sentence


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    focus: str = "all"
    thread_id: str | None = None
    lang: str | None = None          # answer language; None/"auto" = thread's choice, else detected


class ImageRequest(BaseModel):
    prompt: str = Field(..., min_length=2, max_length=1000)
    aspect: str = "square"
    enhance: bool = True               # let Nemotron Bolt expand the idea into a detailed prompt
    style: str = "none"                # Prajna Studio style preset (imagegen.STYLES)
    seed: int | None = Field(None, ge=0, le=2**31 - 1)
    thread_id: str | None = None


class FactCheckRequest(BaseModel):
    claim: str = Field(..., min_length=3, max_length=500)
    focus: str = "all"
    lang: str | None = None          # language of the reasons/summary; None = detected from the claim


class TextCheckRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=MAX_TEXT + 1000)
    focus: str = "all"
    lang: str | None = None


class QuoteCheckRequest(BaseModel):
    quote: str = Field(..., min_length=8, max_length=MAX_QUOTE + 100)
    author: str | None = Field(None, max_length=QUOTE_MAX_AUTHOR + 20)


class CiteRequest(BaseModel):
    text: str = Field(..., min_length=12, max_length=CITE_MAX_TEXT + 200)
    focus: str = "all"                 # all | academic | wiki
    lang: str | None = None


class CompareRequest(BaseModel):
    a: str | None = Field(None, max_length=80)
    b: str | None = Field(None, max_length=80)
    query: str | None = Field(None, max_length=200)   # alternative: "Rust vs Go"
    focus: str = "all"
    lang: str | None = None
    aspects: list[str] = Field(default_factory=list, max_length=6)


class TimelineRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=200)
    focus: str = "all"
    lang: str | None = None


class BuildRequest(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=2000)
    current_html: str = Field("", max_length=80000)    # when given: edit this file instead of starting over
    ground: bool = True                                  # research the topic first and cite the facts
    kind: str = "auto"


class CodeCheckRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=40000)
    language: str = "auto"
    filename: str = Field("", max_length=120)


class AgreementRequest(BaseModel):
    turn_id: int
    thread_id: str = Field(..., min_length=1, max_length=64)
    refresh: bool = False


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=TTS_MAX_CHARS)
    lang: str | None = "en"
    voice: str = "female"              # "female" (Aria) or "male" (Leo)


class SpeakRequest(BaseModel):
    turn_id: int
    thread_id: str = Field(..., min_length=1, max_length=64)
    lang: str | None = None            # read the answer as shown in this language (a cached translation)


class FactsRequest(BaseModel):
    turn_id: int
    thread_id: str = Field(..., min_length=1, max_length=64)
    refresh: bool = False


class AskSourcesRequest(BaseModel):
    turn_id: int
    thread_id: str = Field(..., min_length=1, max_length=64)
    question: str = Field(..., min_length=2, max_length=ASK_MAX)
    refresh: bool = False


class ShareRequest(BaseModel):
    turn_id: int
    thread_id: str = Field(..., min_length=1, max_length=64)
    lang: str | None = None
    link_base: str = Field("", max_length=200)


class VerifyRequest(BaseModel):
    snapshot: dict


class UpdateCheckRequest(BaseModel):
    """Either a stored answer (turn_id + thread_id) or a shared link's snapshot."""
    turn_id: int | None = None
    thread_id: str | None = Field(None, max_length=64)
    snapshot: dict | None = None
    refresh: bool = False


class PerspectivesRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=120)


class DebateRequest(BaseModel):
    motion: str = Field(..., min_length=5, max_length=200)
    focus: str = "all"
    lang: str | None = None


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=12000)
    lang: str
    n_sources: int = Field(0, ge=0, le=50)
    turn_id: int | None = None       # when given, the translation is cached on the stored turn
    thread_id: str | None = None     # when given, the language becomes the thread's choice


def sse(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


# ------------------------------------------------------------------- routes
def _model_status(request: Request) -> dict:
    engine = getattr(request.app.state, "engine", None)
    nv = getattr(engine, "nv", None)
    try:
        return nv.status() if nv is not None and hasattr(nv, "status") else {"down": {}, "stand_ins": {}}
    except Exception:
        return {"down": {}, "stand_ins": {}}


@app.get("/api/health")
async def health(request: Request):
    local: LocalIndex | None = getattr(request.app.state, "local", None)
    return {
        "status": "ok",
        # Render sets RENDER_GIT_COMMIT at runtime; lets anyone check which commit is live
        "version": (os.getenv("RENDER_GIT_COMMIT") or os.getenv("GIT_COMMIT") or "dev")[:7],
        "nvidia": settings.nvidia_enabled,
        "models": {"llm": settings.llm_model, "fast": settings.llm_fast_model,
                   "embed": settings.embed_model, "rerank": settings.rerank_model},
        # chat models NVIDIA currently reports unavailable, and which model is standing in for each
        "model_status": _model_status(request),
        "local_index": local.stats() if local else None,
        "focus_modes": {k: v["label"] for k, v in FOCUS_MODES.items()},
        "features": ["answers", "evidence", "research", "images", "translate", "factcheck", "textcheck", "quotecheck", "cite", "glassbox", "compare", "timeline", "agreement", "build", "codecheck", "facts", "perspectives", "debate", "infographic", "quiz", "mindmap", "places", "glossary", "connections", "citecheck", "origins", "editwatch", "interest", "pictures", "books", "datasets", "heldup", "coverage", "easyread", "secondopinion", "sourcemix", "asksources", "updatecheck", "trends", "share", "scorecard", "freshness", "voice"] + (["neural_voice"] if settings.nvidia_api_key else []),
        "voice": {"neural": bool(settings.nvidia_api_key), "model": TTS_MODEL if settings.nvidia_api_key else None,
                  "languages": sorted(TTS_VOICES)},
        "image_models": (["google/" + m for m in settings.gemini_image_models] if settings.gemini_api_key else []) + settings.image_models,
        "image_provider": "gemini" if settings.gemini_api_key else "nvidia",
        "image_takes": 1 if settings.gemini_api_key else settings.image_takes, "image_ranker": settings.clip_model,
        "image_status": request.app.state.images.status() if getattr(request.app.state, "images", None) else None,
        "image_styles": {k: v[0] for k, v in STYLES.items()},
        "languages": {k: {"label": v["label"], "native": v["native"], "dir": v["dir"]} for k, v in L.LANGUAGES.items()},
    }


@app.post("/api/search")
async def search(req: SearchRequest, request: Request):
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many searches — slow down a little.")
    if req.focus not in FOCUS_MODES:
        raise HTTPException(400, f"Unknown focus mode. Use one of {list(FOCUS_MODES)}")

    engine: AnswerEngine = request.app.state.engine
    store: ThreadStore = request.app.state.store
    query = req.query.strip()
    thread_id = req.thread_id if req.thread_id and store.exists(req.thread_id) else None
    history = store.history(thread_id) if thread_id else []
    lang = L.normalize(req.lang) or (store.get_lang(thread_id) if thread_id else None) or L.detect_language(query)
    lang_source = "chosen" if L.normalize(req.lang) else "thread" if thread_id and store.get_lang(thread_id) else "detected"

    async def events():
        nonlocal thread_id
        t0 = time.perf_counter()
        try:
            yield sse({"type": "status", "stage": "planning", "message": "Understanding your question…"})
            yield sse({"type": "lang", "lang": lang, "source": lang_source})
            # small talk ("How are you?", "Hi", "Thanks", "Kaise ho?") gets a friendly reply, not a search
            if req.focus != "image" and await chat_route(engine, query) == "chat":
                yield sse({"type": "queries", "queries": []})
                yield sse({"type": "sources", "sources": [], "warnings": []})
                yield sse({"type": "status", "stage": "writing", "message": "Replying…"})
                reply, model = await chat_reply(engine, query, history, L.normalize(req.lang))
                for piece in re.findall(r"\S+\s*", reply):
                    yield sse({"type": "token", "text": piece})
                yield sse({"type": "followups", "questions": []})
                if not thread_id:
                    thread_id = store.create_thread(query, req.focus, lang)
                meta = {"kind": "chat", "queries": [], "focus": req.focus, "lang": lang, "model": model,
                        "nvidia": bool(model), "total": time.perf_counter() - t0}
                turn_id = store.add_turn(thread_id, query, reply, [], [], meta)
                yield sse({"type": "done", "thread_id": thread_id, "turn_id": turn_id, "meta": meta})
                return
            res = await engine.retrieve(query, req.focus, history, lang)
            yield sse({"type": "queries", "queries": res.queries})
            yield sse({"type": "status", "stage": "reading",
                       "message": f"Reading {len(res.sources)} sources…"})
            public_sources = [d.to_public() | {"n": i + 1} for i, d in enumerate(res.sources)]
            yield sse({"type": "sources", "sources": public_sources, "warnings": res.warnings})
            yield sse({"type": "status", "stage": "writing", "message": "Writing answer…"})

            parts: list[str] = []
            t_first = None
            async for tok in engine.answer_stream(res, history, lang):
                if t_first is None:
                    t_first = time.perf_counter() - t0
                parts.append(tok)
                yield sse({"type": "token", "text": tok})
            answer = "".join(parts)
            repaired = engine.repair_citations(answer, res)
            n_repaired = count_repairs(answer, repaired)
            if repaired != answer:
                answer = repaired
                yield sse({"type": "replace", "text": answer})

            try:
                evidence = build_evidence(answer, passages_by_source(res))
            except Exception as e:  # evidence is a bonus; never fail the answer over it
                log.warning("evidence failed: %s", e)
                evidence = []
            yield sse({"type": "evidence", "items": evidence})

            follow = await engine.followups(query, answer, res, lang)
            yield sse({"type": "followups", "questions": follow})

            try:   # Glass-box mode: how this answer was made (no extra model call)
                trace = build_trace(res, answer, ttft=t_first, total=time.perf_counter() - t0,
                                    repaired=n_repaired, evidence=len(evidence))
            except Exception as e:
                log.warning("glass-box trace failed: %s", e)
                trace = None
            if trace:
                yield sse({"type": "trace", "trace": trace})

            if not thread_id:
                thread_id = store.create_thread(query, req.focus, lang)
            elif L.normalize(req.lang):
                store.set_lang(thread_id, lang)
            meta = {"queries": res.queries, "timings": res.timings, "focus": req.focus, "lang": lang,
                    "nvidia": bool(settings.nvidia_enabled and engine.last_llm_ok), "ttft": t_first, "total": time.perf_counter() - t0, "evidence": evidence, "trace": trace}
            # top reranked passages per source, kept server-side for the Agreement tab (not sent to the browser)
            stored = {n: [t[:900] for t in ts[:2]] for n, ts in passages_by_source(res).items()}
            # each source's text as Prajna read it, for "Ask these sources" (server-side only, like the passages)
            fulltext = {i + 1: (d.content or d.snippet or "")[:FULLTEXT_CHARS] for i, d in enumerate(res.sources)}
            turn_id = store.add_turn(thread_id, query, answer, public_sources, follow,
                                     meta | {"passages": stored, "fulltext": fulltext})
            yield sse({"type": "done", "thread_id": thread_id, "turn_id": turn_id, "meta": meta})
        except Exception as e:  # never leave the client hanging
            log.exception("search failed")
            yield sse({"type": "error", "message": f"Search failed: {type(e).__name__}"})

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.post("/api/factcheck")
async def factcheck(req: FactCheckRequest, request: Request):
    """Verdict on a claim (supported / contradicted / disputed / not enough evidence) with evidence for and against."""
    if req.focus not in FOCUS_MODES:
        raise HTTPException(400, f"Unknown focus mode. Use one of {list(FOCUS_MODES)}")
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await fact_check(request.app.state.engine, req.claim.strip(), req.focus, L.normalize(req.lang))
    except Exception as e:
        log.exception("fact-check failed")
        raise HTTPException(502, f"Fact-check failed: {type(e).__name__}. Try again in a moment.")


@app.post("/api/textcheck")
async def textcheck_route(req: TextCheckRequest, request: Request):
    """Every checkable claim in a pasted text, each fact-checked against open sources."""
    if req.focus not in FOCUS_MODES:
        raise HTTPException(400, f"Unknown focus mode. Use one of {list(FOCUS_MODES)}")
    client_ip = request.client.host if request.client else "anon"
    if not (limiter.allow(client_ip) and limiter.allow(client_ip) and limiter.allow(client_ip)):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await check_text(request.app.state.engine, req.text, req.focus, L.normalize(req.lang))
    except Exception as e:
        log.exception("text check failed")
        raise HTTPException(502, f"Text check failed: {type(e).__name__}. Try again in a moment.")


@app.post("/api/quotecheck")
async def quotecheck_route(req: QuoteCheckRequest, request: Request):
    """Did they really say it? A quote (and who supposedly said it) checked against Wikiquote's record."""
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await request.app.state.quotes.check(request.app.state.engine, req.quote, req.author)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        log.exception("quote check failed")
        raise HTTPException(502, f"Quote check failed: {str(e)[:120] or type(e).__name__}. Try again in a moment.")


@app.post("/api/cite")
async def cite_route(req: CiteRequest, request: Request):
    """Find sources: real, citable references for a sentence, formatted in APA, MLA, Chicago, Harvard and BibTeX."""
    if req.focus not in ("all", "academic", "wiki"):
        raise HTTPException(400, "Unknown source filter. Use all, academic or wiki.")
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await find_sources(request.app.state.engine, req.text, req.focus, L.normalize(req.lang))
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        log.exception("find sources failed")
        raise HTTPException(502, f"Finding sources failed: {type(e).__name__}. Try again in a moment.")


@app.post("/api/compare")
async def compare_route(req: CompareRequest, request: Request):
    """Side-by-side cited comparison table of two subjects (A vs B)."""
    if req.focus not in FOCUS_MODES:
        raise HTTPException(400, f"Unknown focus mode. Use one of {list(FOCUS_MODES)}")
    a, b = (req.a or "").strip(), (req.b or "").strip()
    if not (a and b) and req.query:
        a, b = split_pair(req.query) or ("", "")
    if not (a and b):
        raise HTTPException(400, "Give two things to compare, for example \"Rust vs Go\".")
    if a.lower() == b.lower():
        raise HTTPException(400, "Pick two different things to compare.")
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await run_compare(request.app.state.engine, a, b, req.focus, L.normalize(req.lang), req.aspects)
    except Exception as e:
        log.exception("compare failed")
        raise HTTPException(502, f"Compare failed: {type(e).__name__}. Try again in a moment.")


@app.post("/api/timeline")
async def timeline_route(req: TimelineRequest, request: Request):
    """Dated, cited timeline of a history or news topic, checked against the passages it cites."""
    if req.focus not in FOCUS_MODES:
        raise HTTPException(400, f"Unknown focus mode. Use one of {list(FOCUS_MODES)}")
    topic = req.topic.strip()
    if len(topic) < 2:
        raise HTTPException(400, "Type a topic, for example \"the Internet\" or \"Chandrayaan programme\".")
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await run_timeline(request.app.state.engine, topic, req.focus, L.normalize(req.lang))
    except Exception as e:
        log.exception("timeline failed")
        raise HTTPException(502, f"Timeline failed: {type(e).__name__}. Try again in a moment.")


build_limiter = RateLimiter(per_minute=6)


@app.post("/api/build")
async def build_route(req: BuildRequest, request: Request):
    """Prajna Build: a self-contained website from a description (streamed), grounded in open sources and checked."""
    if req.kind not in BUILD_KINDS:
        raise HTTPException(400, f"Unknown page type. Use one of {list(BUILD_KINDS)}")
    client_ip = request.client.host if request.client else "anon"
    if not build_limiter.allow(client_ip):
        raise HTTPException(429, "Build limit reached (6 per minute). Wait a moment.")
    engine: AnswerEngine = request.app.state.engine

    async def events():
        try:
            async for ev in build_stream(engine, req.prompt.strip(), current_html=req.current_html,
                                         ground=req.ground, kind=req.kind):
                yield sse(ev)
        except Exception as e:
            log.exception("build failed")
            yield sse({"type": "error", "message": f"Build failed: {type(e).__name__}. Try again in a moment."})

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


code_limiter = RateLimiter(per_minute=8)


@app.post("/api/codecheck")
async def codecheck_route(req: CodeCheckRequest, request: Request):
    """Explain + review pasted code: real parser and rules first, then Nemotron, every finding pinned to real code."""
    if req.language not in CODE_LANGS:
        raise HTTPException(400, f"Unknown language. Use one of {list(CODE_LANGS)}")
    code = req.code.replace("\r\n", "\n").strip("\n")
    if not code.strip():
        raise HTTPException(400, "Paste some code to review.")
    n_lines = code.count("\n") + 1
    if len(code) > CODE_MAX_CHARS or n_lines > CODE_MAX_LINES:
        raise HTTPException(413, f"That's too long to review in one go ({n_lines} lines). Paste up to "
                                 f"{CODE_MAX_LINES} lines / {CODE_MAX_CHARS // 1000}k characters, for example one function or file.")
    client_ip = request.client.host if request.client else "anon"
    if not code_limiter.allow(client_ip):
        raise HTTPException(429, "Review limit reached (8 per minute). Wait a moment.")
    try:
        return await run_code_review(request.app.state.engine, code, req.language, req.filename)
    except Exception as e:
        log.exception("code review failed")
        raise HTTPException(502, f"Code review failed: {type(e).__name__}. Try again in a moment.")


@app.post("/api/agreement")
async def agreement_route(req: AgreementRequest, request: Request):
    """Where the sources of a stored answer agree and disagree, claim by claim (cached on the turn)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") == "image":
        raise HTTPException(404, "Answer not found. Ask the question again to check its sources.")
    cached = turn["meta"].get("agreement")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_agreement(request.app.state.engine, turn)
    except Exception as e:
        log.exception("agreement failed")
        raise HTTPException(502, f"Agreement check failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia":          # don't cache the word-overlap fallback; retry the model next time
        store.save_meta(turn["id"], "agreement", out)
    return out | {"cached": False}


@app.post("/api/facts")
async def facts_route(req: FactsRequest, request: Request):
    """Wikidata fact card for the entity a stored answer is about, checked against the answer (cached on the turn)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") == "image":
        raise HTTPException(404, "Answer not found. Ask the question again to see its fact card.")
    cached = turn["meta"].get("facts")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    engine = request.app.state.engine
    try:
        out = await request.app.state.facts.card(engine.nv, settings.rerank_model, turn["question"],
                                                 turn["answer"], turn["sources"])
    except Exception as e:
        log.warning("facts failed: %s", e)
        raise HTTPException(502, "Wikidata is unreachable right now. Try again in a moment.")
    if not out["warnings"]:            # don't pin a partial card
        store.save_meta(turn["id"], "facts", out)
    return out | {"cached": False}


@app.post("/api/tts")
async def tts_route(req: TTSRequest, request: Request):
    """Human-sounding speech for one sentence: NVIDIA Magpie TTS Multilingual -> WAV.
    503/422 tell the browser to use its own voice instead."""
    client_ip = request.client.host if request.client else "anon"
    if not tts_limiter.allow(client_ip):
        raise HTTPException(429, "Too many voice requests — slow down a little.")
    lang = L.normalize(req.lang) or "en"
    voice: NeuralVoice = request.app.state.tts
    if not voice.supports(lang):
        raise HTTPException(422, "No neural voice for this language yet.")
    try:
        audio = await voice.synthesize(req.text, lang, req.voice)
    except TTSUnavailable as e:
        raise HTTPException(503, f"Neural voice unavailable: {e}")
    return Response(audio, media_type="audio/wav",
                    headers={"Cache-Control": "private, max-age=86400", "X-Voice-Model": TTS_MODEL})


@app.post("/api/speak")
async def speak_route(req: SpeakRequest, request: Request):
    """Voice mode: a short, natural spoken version of a stored answer (Nemotron Bolt), cached per language."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") == "image":
        raise HTTPException(404, "Answer not found. Ask the question again to hear it.")
    meta = turn["meta"] or {}
    lang = L.normalize(req.lang) or meta.get("lang") or "en"
    cached = (meta.get("spoken_v2") or {}).get(lang)
    if cached:
        return cached | {"cached": True}
    if meta.get("kind") == "chat":            # small talk is already written to be said out loud
        return {"text": clean_spoken(turn["answer"]), "mode": "chat", "model": meta.get("model"), "lang": lang, "cached": False}
    answer = (meta.get("translations") or {}).get(lang) if lang != meta.get("lang") else None
    answer = answer or turn["answer"]
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    out = await run_spoken(request.app.state.engine, answer, lang, turn["question"]) | {"lang": lang}
    if out["mode"] == "nvidia":
        store.save_meta(turn["id"], "spoken_v2", (meta.get("spoken_v2") or {}) | {lang: out})
    return out | {"cached": False}


@app.post("/api/freshness")
async def freshness_route(req: FactsRequest, request: Request):
    """How current the sources behind a stored answer are, and how fast this kind of answer goes stale (cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") == "image":
        raise HTTPException(404, "Answer not found. Ask the question again to check how current it is.")
    cached = turn["meta"].get("freshness")
    if cached and not req.refresh and cached.get("today") == dt.datetime.now(dt.timezone.utc).date().isoformat():
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_freshness(request.app.state.engine, turn, getattr(request.app.state, "http", None),
                                  settings.user_agent)
    except Exception as e:
        log.exception("freshness failed")
        raise HTTPException(502, f"Freshness check failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:
        store.save_meta(turn["id"], "freshness", out)
    return out | {"cached": False}


@app.post("/api/infographic")
async def infographic_route(req: FactsRequest, request: Request):
    """A shareable, cited one-page infographic of a stored answer (numbers checked against the sources)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") == "image":
        raise HTTPException(404, "Answer not found. Ask the question again to make an infographic.")
    cached = turn["meta"].get("infographic")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_infographic(request.app.state.engine, turn)
    except Exception as e:
        log.exception("infographic failed")
        raise HTTPException(502, f"Infographic failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia":
        store.save_meta(turn["id"], "infographic", out)
    return out | {"cached": False}


@app.post("/api/quiz")
async def quiz_route(req: FactsRequest, request: Request):
    """Quiz me: multiple-choice questions on a stored answer, each proven by a quote from its source (cached on the turn)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to make a quiz.")
    cached = turn["meta"].get("quiz")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_quiz(request.app.state.engine, turn)
    except Exception as e:
        log.exception("quiz failed")
        raise HTTPException(502, f"Quiz failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia":          # don't cache the fill-in-the-blank fallback; retry the model next time
        store.save_meta(turn["id"], "quiz", out)
    return out | {"cached": False}


@app.post("/api/mindmap")
async def mindmap_route(req: FactsRequest, request: Request):
    """Mind map: a stored answer's key facts grouped into branches, each fact proven by a quote from its source (cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to see its mind map.")
    cached = turn["meta"].get("mindmap")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_mindmap(request.app.state.engine, turn)
    except Exception as e:
        log.exception("mind map failed")
        raise HTTPException(502, f"Mind map failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia":          # don't cache the code-built fallback; retry the model next time
        store.save_meta(turn["id"], "mindmap", out)
    return out | {"cached": False}


@app.post("/api/places")
async def places_route(req: FactsRequest, request: Request):
    """Places map: the real places a stored answer names, with coordinates and the sentence that names each (cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to see its map.")
    cached = turn["meta"].get("places")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.places.places(request.app.state.engine, turn)
    except Exception as e:
        log.exception("places failed")
        raise HTTPException(502, f"The map failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a partial or fallback map
        store.save_meta(turn["id"], "places", out)
    return out | {"cached": False}


@app.post("/api/glossary")
async def glossary_route(req: FactsRequest, request: Request):
    """Key terms: the specialist words a stored answer uses, each defined by Wikipedia's own opening sentences (cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to see its key terms.")
    cached = turn["meta"].get("glossary")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.glossary.glossary(request.app.state.engine, turn)
    except Exception as e:
        log.exception("glossary failed")
        raise HTTPException(502, f"Key terms failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a partial or fallback list
        store.save_meta(turn["id"], "glossary", out)
    return out | {"cached": False}


@app.post("/api/trends")
async def trends_route(req: FactsRequest, request: Request):
    """Trends: the measures behind a stored answer (population, revenue, GDP, ...) over time from Wikidata,
    each point with its reference, and the answer's own figures checked against them (cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to see its trends.")
    cached = turn["meta"].get("trends")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.trends.trends(request.app.state.engine, turn)
    except Exception as e:
        log.exception("trends failed")
        raise HTTPException(502, f"Trends failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a partial or fallback result
        store.save_meta(turn["id"], "trends", out)
    return out | {"cached": False}


@app.post("/api/connections")
async def connections_route(req: FactsRequest, request: Request):
    """Connections: how the things a stored answer names are linked, each link a Wikidata statement (cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to see its connections.")
    cached = turn["meta"].get("connections")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.connections.connections(request.app.state.engine, turn)
    except Exception as e:
        log.exception("connections failed")
        raise HTTPException(502, f"Connections failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a partial or fallback graph
        store.save_meta(turn["id"], "connections", out)
    return out | {"cached": False}


@app.post("/api/citecheck")
async def citecheck_route(req: FactsRequest, request: Request):
    """Citation check: does each [n] in a stored answer really back its sentence? (NVIDIA Rerank 8B + code, cached)"""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to check its citations.")
    cached = turn["meta"].get("citecheck")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_citecheck(request.app.state.engine, turn)
    except Exception as e:
        log.exception("citation check failed")
        raise HTTPException(502, f"Citation check failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a word-overlap-only result
        store.save_meta(turn["id"], "citecheck", out)
    return out | {"cached": False}


@app.post("/api/origins")
async def origins_route(req: FactsRequest, request: Request):
    """Original sources: for each sentence citing Wikipedia, the reference Wikipedia itself gives there
    (MediaWiki parse API + NVIDIA Rerank 8B to find the passage, cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to trace its sources.")
    cached = turn["meta"].get("origins")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.origins.origins(request.app.state.engine, turn)
    except Exception as e:
        log.exception("original sources failed")
        raise HTTPException(502, f"Original sources failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a word-overlap-only or partial result
        store.save_meta(turn["id"], "origins", out)
    return out | {"cached": False}


@app.post("/api/editwatch")
async def editwatch_route(req: FactsRequest, request: Request):
    """Edit watch: were the Wikipedia passages behind this answer edited in the last 30 days, and is the article
    being fought over? (MediaWiki history + NVIDIA Rerank 8B + Nemotron, cached for an hour.)"""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to watch its sources.")
    cached = turn["meta"].get("editwatch")
    if cached and not req.refresh and time.time() - cached.get("_at", 0) < 3600:
        return {k: v for k, v in cached.items() if k != "_at"} | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.editwatch.watch(request.app.state.engine, turn)
    except Exception as e:
        log.exception("edit watch failed")
        raise HTTPException(502, f"Edit watch failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] != "lexical" and not out["warnings"]:     # an hour, then the history is read again
        store.save_meta(turn["id"], "editwatch", out | {"_at": time.time()})
    return out | {"cached": False}


@app.post("/api/interest")
async def interest_route(req: FactsRequest, request: Request):
    """Interest: how many people read the Wikipedia articles behind this answer, day by day and month by month, the
    spikes, and what happened on those days (Wikimedia Pageviews + Wikipedia's Current events + NVIDIA Rerank 8B +
    Nemotron, cached for 6 hours)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to see its readership.")
    cached = turn["meta"].get("interest")
    if cached and not req.refresh and time.time() - cached.get("_at", 0) < 6 * 3600:
        return {k: v for k, v in cached.items() if k != "_at"} | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.interest.interest(request.app.state.engine, turn)
    except Exception as e:
        log.exception("interest failed")
        raise HTTPException(502, f"Interest failed: {type(e).__name__}. Try again in a moment.")
    if out["summary"]["pages"] and not any(w.startswith("Could not") or "could not" in w for w in out["warnings"]):
        # pageviews update once a day; a result missing an article or the news is read again next time
        store.save_meta(turn["id"], "interest", out | {"_at": time.time()})
    return out | {"cached": False}


@app.post("/api/pictures")
async def pictures_route(req: FactsRequest, request: Request):
    """Free pictures: freely licensed images for this answer from Wikimedia Commons, each with the credit line its
    licence asks for, ranked and tied to the answer's sentences (MediaWiki + Commons + NVIDIA Rerank 8B + Nemotron,
    cached for 6 hours)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to find its pictures.")
    cached = turn["meta"].get("pictures")
    if cached and not req.refresh and time.time() - cached.get("_at", 0) < 6 * 3600:
        return {k: v for k, v in cached.items() if k != "_at"} | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.pictures.pictures(request.app.state.engine, turn)
    except Exception as e:
        log.exception("pictures failed")
        raise HTTPException(502, f"Free pictures failed: {type(e).__name__}. Try again in a moment.")
    if out["pictures"] and not any("could not" in w.lower() for w in out["warnings"]):
        store.save_meta(turn["id"], "pictures", out | {"_at": time.time()})
    return out | {"cached": False}


@app.post("/api/books")
async def books_route(req: FactsRequest, request: Request):
    """Books: real books to read next on this answer's topic, from the books its Wikipedia articles cite and an Open
    Library search, with where to read or borrow them free (Open Library + NVIDIA Rerank 8B + Nemotron, cached for
    6 hours)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to find books about it.")
    cached = turn["meta"].get("books")
    if cached and not req.refresh and time.time() - cached.get("_at", 0) < 6 * 3600:
        return {k: v for k, v in cached.items() if k != "_at"} | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.books.books(request.app.state.engine, turn)
    except Exception as e:
        log.exception("books failed")
        raise HTTPException(502, f"Books failed: {type(e).__name__}. Try again in a moment.")
    if out["books"] and not any("could not" in w.lower() for w in out["warnings"]):
        store.save_meta(turn["id"], "books", out | {"_at": time.time()})
    return out | {"cached": False}


@app.post("/api/datasets")
async def datasets_route(req: FactsRequest, request: Request):
    """Datasets: real open datasets on this answer's topic from Hugging Face, Zenodo and Harvard Dataverse, with their
    licence, size, formats and a download link or code (NVIDIA Nemotron plans and rates, Rerank 8B orders; cached for
    6 hours)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to find datasets about it.")
    cached = turn["meta"].get("datasets")
    if cached and not req.refresh and time.time() - cached.get("_at", 0) < 6 * 3600:
        return {k: v for k, v in cached.items() if k != "_at"} | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.datasets.datasets(request.app.state.engine, turn)
    except Exception as e:
        log.exception("datasets failed")
        raise HTTPException(502, f"Datasets failed: {type(e).__name__}. Try again in a moment.")
    if out["datasets"] and not any("could not" in w.lower() for w in out["warnings"]):
        store.save_meta(turn["id"], "datasets", out | {"_at": time.time()})
    return out | {"cached": False}


@app.post("/api/heldup")
async def heldup_route(req: FactsRequest, request: Request):
    """Held up? What later research says about the papers behind this answer: retractions, publication status,
    citations per year, and the citing works that confirm, build on or question them (OpenAlex + NVIDIA Rerank 8B +
    Nemotron, cached for 6 hours)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to check its papers.")
    cached = turn["meta"].get("heldup")
    if cached and not req.refresh and time.time() - cached.get("_at", 0) < 6 * 3600:
        return {k: v for k, v in cached.items() if k != "_at"} | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await request.app.state.heldup.check(request.app.state.engine, turn)
    except Exception as e:
        log.exception("held up failed")
        raise HTTPException(502, f"Later research check failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] in ("nvidia", "none") and not out["warnings"]:
        store.save_meta(turn["id"], "heldup", out | {"_at": time.time()})
    return out | {"cached": False}


@app.post("/api/coverage")
async def coverage_route(req: FactsRequest, request: Request):
    """Coverage: the parts a complete answer needs (NVIDIA Nemotron), and which ones the answer and its sources cover
    (NVIDIA Rerank 8B + code, cached)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to check its coverage.")
    cached = turn["meta"].get("coverage")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_coverage(request.app.state.engine, turn)
    except Exception as e:
        log.exception("coverage failed")
        raise HTTPException(502, f"Coverage check failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a fallback result
        store.save_meta(turn["id"], "coverage", out)
    return out | {"cached": False}


class EasyReadRequest(FactsRequest):
    level: str = Field("simple", max_length=16)


@app.post("/api/easyread")
async def easyread_route(req: EasyReadRequest, request: Request):
    """Easy read: the answer rewritten in plain words by NVIDIA Nemotron, every sentence checked in code and traced
    back to the answer (and its [n] sources) with NVIDIA Rerank 8B; reading level before/after (cached per level)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat"):
        raise HTTPException(404, "Answer not found. Ask the question again to read it in plain words.")
    if req.level not in EASY_LEVELS:
        raise HTTPException(400, f"Unknown level. Use one of: {', '.join(EASY_LEVELS)}.")
    key = f"easyread_{req.level}"
    cached = turn["meta"].get(key)
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_easyread(request.app.state.engine, turn, req.level)
    except Exception as e:
        log.exception("easy read failed")
        raise HTTPException(502, f"Easy read failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a fallback result
        store.save_meta(turn["id"], key, out)
    return out | {"cached": False}


@app.post("/api/secondopinion")
async def second_opinion_route(req: FactsRequest, request: Request):
    """Second opinion: an independent NVIDIA model (Nemotron 3 Ultra first) answers the same question from the same
    passages without seeing the answer; Rerank 8B matches the two point by point (agree / differ / only one says it)."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat") or not turn["answer"]:
        raise HTTPException(404, "Answer not found. Ask the question again to get a second opinion.")
    cached = turn["meta"].get("second_opinion")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_second_opinion(request.app.state.engine, turn)
    except Exception as e:
        log.exception("second opinion failed")
        raise HTTPException(502, f"Second opinion failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a fallback result
        store.save_meta(turn["id"], "second_opinion", out)
    return out | {"cached": False}


@app.post("/api/asksources")
async def ask_sources_route(req: AskSourcesRequest, request: Request):
    """Ask these sources: a follow-up answered only from the sources the answer already found (Rerank 8B picks the
    passages, Nemotron answers from them or says the sources don't say; every sentence is checked against its source in
    code). No new web search. Cached per question with the answer."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat") \
            or not turn["answer"] or not turn["sources"]:
        raise HTTPException(404, "Answer not found. Ask the question again to ask its sources.")
    key = " ".join(req.question.lower().split())
    asked = dict((turn["meta"] or {}).get("ask_sources") or {})
    if key in asked and not req.refresh:
        return asked[key] | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_ask_sources(request.app.state.engine, turn, req.question)
    except Exception as e:
        log.exception("ask sources failed")
        raise HTTPException(502, f"Asking the sources failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a fallback result
        asked[key] = out
        store.save_meta(turn["id"], "ask_sources", dict(list(asked.items())[-8:]))
    return out | {"cached": False}


@app.post("/api/updatecheck")
async def update_check_route(req: UpdateCheckRequest, request: Request):
    """Update check: the same question asked again today through the full pipeline, compared point by point with the
    old answer (still / changed / dropped / new, NVIDIA Rerank 8B + code), plus which source pages changed."""
    signature = None
    if req.snapshot is not None:
        if not S.valid_snapshot(req.snapshot) or not req.snapshot.get("q", "").strip() or not req.snapshot.get("a", "").strip():
            raise HTTPException(400, "This shared link is damaged or from an unsupported version.")
        signature = S.verify(req.snapshot, _share_key())
        old = U.old_from_snapshot(req.snapshot)
    else:
        store: ThreadStore = request.app.state.store
        turn = store.get_turn(req.turn_id) if req.turn_id is not None else None
        if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat") or not turn["answer"]:
            raise HTTPException(404, "Answer not found. Ask the question again to check it for updates.")
        old = U.old_from_turn(turn)
    if old["focus"] not in FOCUS_MODES or old["focus"] == "image":
        old["focus"] = "all"
    hit = None if req.refresh else U.cached(old)
    if hit:
        return hit | {"cached": True, "signature": signature}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await U.update_check(request.app.state.engine, old)
    except Exception as e:
        log.exception("update check failed")
        raise HTTPException(502, f"Update check failed: {type(e).__name__}. Try again in a moment.")
    if out["answer"]:
        U.remember(old, out)
    return out | {"cached": False, "signature": signature}


@app.post("/api/sourcemix")
async def source_mix_route(req: FactsRequest, request: Request):
    """Source mix: how many independent voices are behind an answer (publishers and authors in code, echoes found with
    NVIDIA Embed 1B), and which points two or more of them back (NVIDIA Rerank 8B + code). Cached with the answer."""
    store: ThreadStore = request.app.state.store
    turn = store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") in ("image", "chat") or not turn["answer"]:
        raise HTTPException(404, "Answer not found. Ask the question again to weigh its sources.")
    cached = turn["meta"].get("sourcemix")
    if cached and not req.refresh:
        return cached | {"cached": True}
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        out = await run_source_mix(request.app.state.engine, turn)
    except Exception as e:
        log.exception("source mix failed")
        raise HTTPException(502, f"Source mix failed: {type(e).__name__}. Try again in a moment.")
    if out["mode"] == "nvidia" and not out["warnings"]:      # don't pin a fallback result
        store.save_meta(turn["id"], "sourcemix", out)
    return out | {"cached": False}


def _share_key() -> bytes | None:
    return S.signing_key(settings.share_secret, settings.nvidia_api_key)


@app.post("/api/share")
async def share_route(req: ShareRequest, request: Request):
    """A signed snapshot of a stored answer for a self-contained permalink, plus a Markdown export."""
    turn = request.app.state.store.get_turn(req.turn_id)
    if not turn or turn["thread_id"] != req.thread_id or (turn["meta"] or {}).get("kind") == "image" or not turn["answer"]:
        raise HTTPException(404, "Answer not found. Ask the question again to share it.")
    snap = S.sign(S.build_snapshot(turn, L.normalize(req.lang)), _share_key())
    return {"snapshot": snap, "signed": "sig" in snap,
            "markdown": S.to_markdown(snap, req.link_base)}


@app.post("/api/share/verify")
async def share_verify(req: VerifyRequest):
    """Check a shared snapshot's signature: verified, modified, unsigned or unknown."""
    snap = req.snapshot
    if len(json.dumps(snap, ensure_ascii=False)) > 60000 or not S.valid_snapshot(snap):
        raise HTTPException(400, "This shared link is damaged or from an unsupported version.")
    status = S.verify(snap, _share_key())
    return {"status": status, "markdown": S.to_markdown(snap)}


@app.post("/api/perspectives")
async def perspectives_route(req: PerspectivesRequest, request: Request):
    """How the English, Chinese, Hindi, Spanish, Arabic and Russian Wikipedias describe one topic."""
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await request.app.state.perspectives.build(request.app.state.engine, req.topic)
    except Exception as e:
        log.warning("perspectives failed: %s", e)
        raise HTTPException(502, "Wikipedia is unreachable right now. Try again in a moment.")


debate_limiter = RateLimiter(per_minute=4)


@app.post("/api/debate")
async def debate_route(req: DebateRequest, request: Request):
    """Two Nemotron agents argue a motion from the same evidence; code scores every point (streamed)."""
    if req.focus not in FOCUS_MODES:
        raise HTTPException(400, f"Unknown focus. Use one of {list(FOCUS_MODES)}")
    client_ip = request.client.host if request.client else "anon"
    if not debate_limiter.allow(client_ip):
        raise HTTPException(429, "Debate limit reached (4 per minute). Wait a moment.")
    lang = L.normalize(req.lang) if req.lang and req.lang != "auto" else None
    engine: AnswerEngine = request.app.state.engine

    async def events():
        try:
            async for ev in debate_stream(engine, req.motion, req.focus, lang):
                yield sse(ev)
        except Exception as e:
            log.exception("debate failed")
            yield sse({"type": "error", "message": f"Debate failed: {type(e).__name__}. Try again in a moment."})

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/benchmark")
async def benchmark(request: Request, refresh: bool = False):
    """Public scorecard: the daily benchmark, its history and today's NVIDIA health check."""
    svc = getattr(request.app.state, "benchmark", None) or BenchmarkService(None)
    if refresh and not limiter.allow(request.client.host if request.client else "anon"):
        refresh = False
    return await svc.scorecard(refresh=refresh)


@app.get("/api/research")
async def research(q: str, request: Request):
    """Literature map for a topic: key, foundational and rising papers, read-next list, timeline (OpenAlex)."""
    q = q.strip()[:300]
    if len(q) < 2:
        raise HTTPException(400, "Query too short")
    client_ip = request.client.host if request.client else "anon"
    if not limiter.allow(client_ip):
        raise HTTPException(429, "Too many requests — slow down a little.")
    try:
        return await request.app.state.research.explore(q)
    except Exception as e:
        log.warning("research failed: %s", e)
        raise HTTPException(502, "OpenAlex is unreachable right now. Try again in a moment.")


@app.post("/api/image")
async def create_image(req: ImageRequest, request: Request):
    """Generate an image (Google Gemini first when configured, NVIDIA FLUX as backup), saved into a thread."""
    if req.aspect not in ASPECTS:
        raise HTTPException(400, f"Unknown aspect. Use one of {list(ASPECTS)}")
    if req.style not in STYLES:
        raise HTTPException(400, f"Unknown style. Use one of {list(STYLES)}")
    client_ip = request.client.host if request.client else "anon"
    if not image_limiter.allow(client_ip):
        raise HTTPException(429, "Image limit reached (6 per minute). Wait a moment.")
    gen: ImageGenerator = request.app.state.images
    engine: AnswerEngine = request.app.state.engine
    store: ThreadStore = request.app.state.store
    idea = req.prompt.strip()
    t0 = time.perf_counter()
    if req.enhance:
        subject, prompts, writer = await gen.takes(engine.nv, idea, req.style, 1 if gen.gemini else None)
    else:
        subject, prompts, writer = idea, [idea], None
    prompts = [apply_style(p, req.style) for p in prompts]
    try:
        out = await gen.best_of(prompts, req.aspect, subject, req.seed)
    except ImageError as e:
        raise HTTPException(e.status, str(e))
    prompt = out["prompt"]
    meta = {"kind": "image", "image": out["image"], "model": out["model"], "seed": out["seed"],
            "aspect": out["aspect"], "prompt": prompt, "enhanced": req.enhance and prompt != apply_style(idea, req.style),
            "style": req.style, "provider": out.get("provider", "nvidia"), "fallback_from": out.get("fallback_from"),
            "takes": out.get("takes") or [], "picked_by": out.get("picked_by"), "score": out.get("score"), "rank_error": out.get("rank_error", ""),
            "writer": writer, "subject": subject, "backup_reason": out.get("backup_reason"),
            "total": time.perf_counter() - t0, "nvidia": out.get("provider", "nvidia") == "nvidia"}
    thread_id = req.thread_id if req.thread_id and store.exists(req.thread_id) else None
    if not thread_id:
        thread_id = store.create_thread(f"🎨 {idea}", "image")
    turn_id = store.add_turn(thread_id, idea, "", [], [], meta)
    return meta | {"idea": idea, "thread_id": thread_id, "turn_id": turn_id}


@app.post("/api/translate")
async def translate(req: TranslateRequest, request: Request):
    """Re-render an answer in one of the 6 answer languages. No new search; citations are preserved."""
    lang = L.normalize(req.lang)
    if not lang:
        raise HTTPException(400, f"Unknown language. Use one of {list(L.LANGUAGES)}")
    client_ip = request.client.host if request.client else "anon"
    store: ThreadStore = request.app.state.store
    engine: AnswerEngine = request.app.state.engine
    turn = store.get_turn(req.turn_id) if req.turn_id else None
    if turn and req.thread_id and turn["thread_id"] != req.thread_id:
        turn = None
    cached = (turn or {}).get("meta", {}).get("translations", {}).get(lang)
    if cached:
        text, ok, msg = cached, True, ""
    else:
        if not limiter.allow(client_ip):
            raise HTTPException(429, "Too many requests — slow down a little.")
        source_text = turn["answer"] if turn else req.text
        n_sources = len(turn["sources"]) if turn else req.n_sources
        if turn and lang == turn["meta"].get("lang"):
            text, ok, msg = source_text, True, ""
        else:
            text, ok, msg = await engine.translate(source_text, lang, n_sources)
        if ok and turn:
            store.save_translation(turn["id"], lang, text)
    if ok and req.thread_id and store.exists(req.thread_id):
        store.set_lang(req.thread_id, lang)
    return {"lang": lang, "dir": L.LANGUAGES[lang]["dir"], "text": text, "ok": ok, "message": msg,
            "citations_ok": L.citations_preserved(turn["answer"] if turn else req.text, text)}


@app.get("/api/threads")
async def list_threads(request: Request):
    return request.app.state.store.list_threads()


@app.get("/api/threads/{tid}")
async def get_thread(tid: str, request: Request):
    t = request.app.state.store.get_thread(tid)
    if not t:
        raise HTTPException(404, "Thread not found")
    for turn in t["turns"]:          # raw passages stay on the server
        turn["meta"].pop("passages", None)
        turn["meta"].pop("fulltext", None)
    return t


@app.delete("/api/threads/{tid}")
async def delete_thread(tid: str, request: Request):
    if not request.app.state.store.delete_thread(tid):
        raise HTTPException(404, "Thread not found")
    return {"deleted": tid}


# ------------------------------------------------- serve built frontend (prod)
DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str):
        f = DIST / path
        if path and f.is_file():
            return FileResponse(f)
        # index.html must never be served from a stale browser cache: it names the current JS/CSS bundles,
        # so a cached copy keeps showing the old UI after a deploy. The hashed /assets files can be cached.
        return FileResponse(DIST / "index.html", headers={"Cache-Control": "no-cache, must-revalidate"})
