"""Check every configured NVIDIA endpoint and record which ones work (never prints the key).

Writes backend/eval/results/nim_status.json and exits 0 even on failure so the daily job continues.
If the configured answer model fails, it also probes a few fallback chat models and reports which work.
"""
from __future__ import annotations

import asyncio
import os
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import Settings, settings  # noqa: E402
from app.nvidia import NvidiaClient  # noqa: E402

FALLBACK_CHAT = [
    "meta/llama-3.3-70b-instruct",
    "meta/llama-3.1-8b-instruct",
    "nvidia/llama-3.3-nemotron-super-49b-v1.5",
    "nvidia/nvidia-nemotron-nano-9b-v2",
    "nvidia/llama-3.1-nemotron-nano-8b-v1",
    "mistralai/mistral-small-24b-instruct",
]


async def probe(name: str, coro, timeout: float = 45, limit: int = 220) -> dict:
    try:
        out = await asyncio.wait_for(coro, timeout=timeout)
        return {"check": name, "ok": True, "detail": str(out)[:max(80, limit // 2)]}
    except Exception as e:
        return {"check": name, "ok": False, "detail": f"{type(e).__name__}: {str(e)[:limit]}"}


async def main() -> None:
    nv = NvidiaClient(settings)
    msg = [{"role": "user", "content": "Reply with the single word: ready"}]
    results = [
        await probe(f"chat:{settings.llm_model}", nv.chat(msg, fallback=False, max_tokens=400)),
        await probe(f"chat:{settings.llm_fast_model}", nv.chat(msg, fallback=False, model=settings.llm_fast_model, max_tokens=400)),
        await probe(f"embed:{settings.embed_model}", nv.embed(["hello world"], input_type="query")),
        await probe(f"rerank:{settings.rerank_model}", nv.rerank("gpu", ["CUDA runs on GPUs", "bananas"])),
    ]
    # discover what the catalog currently serves (models get retired regularly)
    catalog: list[str] = []
    try:
        r = await nv._client.get(f"{settings.llm_base_url}/models", headers=nv._headers())
        catalog = sorted(m["id"] for m in r.json().get("data", []))
    except Exception as e:
        results.append({"check": "list-models", "ok": False, "detail": str(e)[:200]})
    if not results[0]["ok"] or not results[1]["ok"]:
        cands = [m for m in catalog if "nemotron" in m and not any(x in m for x in
                 ("embed", "rerank", "guard", "safety", "parse", "reward", "vl", "omni", "retriever", "ocr"))]
        for m in (cands[-6:] + [m for m in FALLBACK_CHAT if m in catalog])[:10]:
            results.append(await probe(f"chat:{m}", nv.chat(msg, fallback=False, model=m, max_tokens=400)))
    if not results[2]["ok"]:
        for m in [m for m in catalog if "embed" in m][:10]:
            async def emb(model=m):
                payload = {"model": model, "input": ["hello"], "input_type": "query", "encoding_format": "float"}
                r = await nv._client.post(f"{settings.embed_base_url}/embeddings", headers=nv._headers(), json=payload)
                if r.status_code >= 400:   # keep NVIDIA's reason (DEGRADED, bad input_type, ...) in the report
                    raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                return len(r.json()["data"][0]["embedding"])
            results.append(await probe(f"embed:{m}", emb()))
    if not results[3]["ok"]:
        rr_cands = ["nvidia/nemotron-3.5-rerank-8b", "nvidia/llama-nemotron-rerank-1b-v2",
                    "nvidia/llama-3.2-nemoretriever-500m-rerank-v2"]
        for m in dict.fromkeys(rr_cands + [m for m in catalog if "rerank" in m]):
            slug = m.split("/", 1)[1].replace(".", "_")
            for url in (f"https://ai.api.nvidia.com/v1/retrieval/nvidia/{slug}/reranking",
                        f"https://ai.api.nvidia.com/v1/retrieval/{m}/reranking"):
                async def rr(model=m, url=url):
                    r = await nv._client.post(url, headers=nv._headers(), json={
                        "model": model, "query": {"text": "gpu"}, "passages": [{"text": "CUDA runs on GPUs"}]})
                    if r.status_code >= 400:
                        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                    return r.json()["rankings"][0]
                results.append(await probe(f"rerank:{m} @ {url}", rr()))
    # image generation: one small render per day tells us which visual-GenAI model works.
    # Each model is probed separately with its own timer so slow or hanging endpoints are visible.
    import time as _t
    from app.imagegen import ImageGenerator, build_body, parse_image
    ig = ImageGenerator(settings)
    probe_image = ""                 # the FLUX picture below doubles as the test image for the take ranker
    for model in settings.image_models:
        t0 = _t.perf_counter()
        try:
            r = await asyncio.wait_for(ig._client.post(
                f"{settings.image_base_url}/{model}", headers=nv._headers(),
                json=build_body(model, "a small green circuit board, studio photo", "square", 7)), timeout=75)
            info = f"HTTP {r.status_code} in {_t.perf_counter() - t0:.1f}s"
            ok = False
            if r.status_code == 202:
                info += f", queued reqid={'yes' if r.headers.get('NVCF-REQID') else 'no'}"
                r = await asyncio.wait_for(ig._poll(r, nv._headers()), timeout=85)
                info += f" -> HTTP {r.status_code} after {_t.perf_counter() - t0:.1f}s"
            if r.status_code == 200:
                data = r.json()
                b64, finish = parse_image(data)
                ok = bool(b64) and "FILTER" not in finish.upper()   # a filtered answer is an all-black picture
                if ok:
                    from app.imagegen import mime_of
                    probe_image = f"data:{mime_of(b64)};base64,{b64}"
                info += f", keys={sorted(data)[:5]}, finish={finish}, {len(b64) // 1365} KB"
            else:
                info += f": {r.text[:160]}"
        except Exception as e:
            ok, info = False, f"{type(e).__name__} after {_t.perf_counter() - t0:.1f}s"
        results.append({"check": f"image:{model}", "ok": ok, "detail": info})
        if ok:
            break
    # The free backup painter Studio uses while NVIDIA blocks or fails (Pollinations.ai, no key needed)
    if settings.image_backup:
        t0 = _t.perf_counter()
        try:
            out = await asyncio.wait_for(ig._backup("a small green circuit board, studio photo", "square", 7), timeout=95)
            results.append({"check": "image:backup", "ok": True,
                            "detail": f"{out['model']} in {_t.perf_counter() - t0:.1f}s, {len(out['image']) // 1365} KB"})
        except Exception as e:
            results.append({"check": "image:backup", "ok": False, "detail": f"{type(e).__name__}: {str(e)[:160]}"})
    # Stronger NVIDIA image models that may be offered: probed for the record only (not counted as failures),
    # so a better one can be moved to the front of IMAGE_MODELS once it answers.
    image_candidates: dict[str, str] = {}
    for model in [m.strip() for m in os.getenv("IMAGE_PROBE_MODELS", "stabilityai/stable-diffusion-3.5-large,"
                  "black-forest-labs/flux.2-dev,black-forest-labs/flux.2-klein-9b,black-forest-labs/flux.1-krea-dev").split(",")
                  if m.strip() and m.strip() not in settings.image_models]:
        t0 = _t.perf_counter()
        try:
            r = await asyncio.wait_for(ig._client.post(
                f"{settings.image_base_url}/{model}", headers=nv._headers(),
                json=build_body(model, "a small green circuit board, studio photo", "square", 7)), timeout=75)
            if r.status_code == 202:
                r = await asyncio.wait_for(ig._poll(r, nv._headers()), timeout=85)
            b64 = parse_image(r.json())[0] if r.status_code == 200 else ""
            image_candidates[model] = (f"OK in {_t.perf_counter() - t0:.1f}s, {len(b64) // 1365} KB" if b64
                                       else f"HTTP {r.status_code}: {r.text[:100]}")
        except Exception as e:
            image_candidates[model] = f"{type(e).__name__} after {_t.perf_counter() - t0:.1f}s"
    # Best-of-3: NVIDIA NV-CLIP must score images against the idea (it picks which take Studio shows first)
    async def clip_rank():
        import base64 as _b64
        blue = "data:image/png;base64," + _b64.b64encode(bytes.fromhex(
            "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
            "1f15c4890000000d49444154789c636060f8ff1f0003030200ef9a8a5b0000000049454e44ae426082")).decode()
        # NVIDIA's media screening rejects a 1-pixel picture ("media could not be screened"), so a real FLUX image is used
        pic, idea = (probe_image, "a small green circuit board, studio photo") if probe_image else (blue, "a small blue square")
        scores = await ig.clip_scores(idea, [pic, pic])
        if scores and scores[0] is not None:
            return f"{settings.clip_model} score={scores[0]}"
        judged = await ig.judge_scores(idea, [pic, pic])
        if not judged:
            per = "; ".join(f"{m.split('/')[-1]}: {e[:90]}" for m, e in ig.judge_errors.items())
            raise RuntimeError(f"no ranker answered. NV-CLIP: {ig.clip_error.split(';')[0][:80]} | judges: {per}")
        return f"{judged[2].split('/')[-1]} scores={judged[0]} (NV-CLIP: {ig.clip_error[:60] or 'unused'})"
    results.append(await probe("image:rank", clip_rank(), timeout=200, limit=700))
    # Google Gemini image models (Studio's first choice when GEMINI_API_KEY is set)
    if settings.gemini_api_key:
        from app.imagegen import ImageGenerator as _IG
        for gm in settings.gemini_image_models:
            gs = Settings()
            gs.gemini_image_models, gs.image_models, gs.nvidia_api_key = [gm], [], ""
            g = _IG(gs)
            t0 = _t.perf_counter()
            try:
                out = await asyncio.wait_for(g.generate("A red apple on a wooden table, a sign that says PRAJNA", "square"), 100)
                results.append({"check": f"image:google/{gm}", "ok": True,
                                "detail": f"{out['provider']} in {_t.perf_counter() - t0:.1f}s, {len(out['image']) // 1365} KB"})
            except Exception as e:
                results.append({"check": f"image:google/{gm}", "ok": False, "detail": f"{type(e).__name__}: {str(e)[:200]}"})
            await g.aclose()
    else:
        results.append({"check": "image:google", "ok": False, "detail": "GEMINI_API_KEY not set (Studio uses NVIDIA FLUX)"})
    await ig.aclose()
    # Research mode data source (not NVIDIA, but checked here so the daily status shows it)
    import httpx
    from app.research import ResearchService
    async with httpx.AsyncClient(follow_redirects=True) as http:
        rs = ResearchService(http, settings.user_agent, settings.contact_email,
                             api_key=settings.openalex_api_key)
        async def research():
            r = await rs.explore("retrieval augmented generation")
            if not r["key_papers"]:
                raise RuntimeError(f"OpenAlex returned no papers, warnings={r['warnings']}"
                                   + ("" if settings.openalex_api_key else " (no OPENALEX_API_KEY set)"))
            return (f"{len(r['key_papers'])} key, {len(r['read_next'])} read-next, "
                    f"{len(r['timeline'])} years, warnings={r['warnings']}")
        results.append(await probe("research:openalex", research()))
        from app.sources.arxiv import ArxivSource
        ax = ArxivSource(http, settings.user_agent)
        async def arxiv():
            docs = await ax.search("retrieval augmented generation", 3)
            if not docs:
                raise RuntimeError("arXiv returned no papers")
            return f"{len(docs)} papers"
        results.append(await probe("source:arxiv", arxiv()))
        # Code focus sources: Stack Overflow accepted answers + MDN docs
        from app.sources.mdn import MDNSource
        from app.sources.stackoverflow import StackOverflowSource
        so, mdn = StackOverflowSource(http, settings.user_agent), MDNSource(http, settings.user_agent)
        async def stackoverflow():
            docs = await so.search("reverse a list python", 3)
            if not docs:
                raise RuntimeError("Stack Overflow returned no questions with accepted answers")
            return f"{len(docs)} accepted answers, first: {docs[0].title[:40]} ({len(docs[0].content)} chars)"
        results.append(await probe("source:stackoverflow", stackoverflow()))
        async def mdn_docs():
            docs = await mdn.search("fetch api", 3)
            if not docs:
                raise RuntimeError("MDN returned no pages")
            return f"{len(docs)} pages, first: {docs[0].title[:40]} ({len(docs[0].content)} chars)"
        results.append(await probe("source:mdn", mdn_docs()))
        # Fact card: Wikipedia pages carry their Wikidata item, Rerank 8B picks it, the card checks the answer
        from app.facts import FactsService
        from app.sources.wikipedia import WikipediaSource
        wp, fs = WikipediaSource(http, settings.user_agent), FactsService(http, settings.user_agent)
        async def fact_card():
            docs = await wp.search("Nvidia corporation", 3)
            if not any(d.extra.get("wikidata") for d in docs):
                raise RuntimeError("Wikipedia pages came back without a Wikidata item")
            out = await fs.card(nv, settings.rerank_model, "When was Nvidia founded?",
                                "Nvidia was founded in 1993 by Jensen Huang [1].", [{"extra": d.extra} for d in docs])
            if not out["entity"] or len(out["facts"]) < 4:
                raise RuntimeError(f"no usable card: {out.get('note')} warnings={out['warnings']}")
            return (f"{out['entity']['id']} {out['picked_by']['mode']} facts={len(out['facts'])} "
                    f"ref={out['referenced']} check={out['check']}")
        results.append(await probe("facts:wikidata", fact_card()))
        # Quote check: a famous misattribution must be found on Wikiquote's Misattributed section
        from types import SimpleNamespace as _NS
        from app.quotecheck import QuoteService
        qs = QuoteService(http, settings.user_agent)
        async def quote_check():
            out = await qs.check(_NS(nv=nv, s=settings),
                                 "Insanity is doing the same thing over and over again and expecting different results.",
                                 "Albert Einstein")
            best = out["matches"][0] if out["matches"] else {}
            line = (f"verdict={out['verdict']} pages={[p['title'] for p in out['pages_checked']]} "
                    f"entries={out['entries_compared']} best={best.get('page')}/{best.get('section')} "
                    f"hints={out['hints']} models={out['models']} {out['timings'].get('total')}s")
            if out["verdict"] != "misattributed":
                raise RuntimeError(line)
            return line
        results.append(await probe("quote:wikiquote", quote_check()))
        # Find sources: a sentence must come back with real references, judged by Nemotron, formatted in code
        from app.cite import find_sources
        from app.pipeline import AnswerEngine
        from app.sources.openalex import OpenAlexSource
        cite_engine = AnswerEngine(settings, nv, {
            "wikipedia": wp, "openalex": OpenAlexSource(http, settings.user_agent, mailto=settings.contact_email,
                                                        api_key=settings.openalex_api_key)})
        async def cite_check():
            out = await find_sources(cite_engine, "The Transformer architecture, introduced in 2017, relies entirely "
                                                  "on attention mechanisms instead of recurrence.")
            refs = out["references"]
            line = (f"status={out['status']} judge={(out['models']['judge'] or '-').split('/')[-1]} refs={len(refs)} "
                    f"kinds={[r['kind'] for r in refs]} counts={out['counts']} {out['timings'].get('total')}s "
                    f"| {(refs[0]['citations']['apa'] if refs else '')[:160]}")
            if out["status"] not in ("backed", "contested"):
                raise RuntimeError(line)
            return line
        results.append(await probe("cite:references", cite_check()))
    # Fact-check mode: the answer model must label passage stances as parseable JSON
    from types import SimpleNamespace
    from app.factcheck import judge
    async def factcheck():
        items = [{"n": 1, "title": "Nvidia", "source": "wikipedia", "published": None,
                  "passage": "Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem."},
                 {"n": 2, "title": "Banana", "source": "wikipedia", "published": None,
                  "passage": "A banana is an elongated, edible fruit."}]
        summary, model = await judge(SimpleNamespace(nv=nv, s=settings), "Nvidia was founded in 2001.", items, "en")
        if not model:
            raise RuntimeError("no usable stance JSON from the answer models")
        stances = [it["stance"] for it in items]
        if stances[0] != "contradicts":
            raise RuntimeError(f"wrong stance on the test claim: {stances}")
        return f"{model.split('/')[-1]} stances={stances}"
    results.append(await probe("factcheck:judge", factcheck()))
    # Compare mode: the answer model must return a parseable, cited comparison table
    from app.compare import coverage, write_table
    async def compare_table():
        items = [{"n": 1, "side": "a", "title": "CUDA", "source": "wikipedia", "published": None,
                  "passage": "CUDA is a proprietary parallel computing platform created by Nvidia in 2006 for its GPUs."},
                 {"n": 2, "side": "b", "title": "OpenCL", "source": "wikipedia", "published": None,
                  "passage": "OpenCL is an open, royalty-free standard maintained by the Khronos Group, first released in 2009."}]
        rows, _, model = await write_table(SimpleNamespace(nv=nv, s=settings), "CUDA", "OpenCL", items, [], "en")
        if not model:
            raise RuntimeError("no usable comparison table from the answer models")
        cov = coverage(rows)
        return f"{model.split('/')[-1]} rows={len(rows)} cited={cov['cited']}/{cov['total']}"
    results.append(await probe("compare:table", compare_table()))
    # Timeline mode: the answer model must return dated, cited events
    from app.timeline import stats as tl_stats, write_timeline
    async def timeline_events():
        items = [{"n": 1, "title": "Nvidia", "source": "wikipedia", "published": None,
                  "passage": "Nvidia was founded on April 5, 1993. It released the GeForce 256 in 1999."},
                 {"n": 2, "title": "CUDA", "source": "wikipedia", "published": None,
                  "passage": "CUDA, a parallel computing platform, was created by Nvidia in 2006."}]
        events, _, model = await write_timeline(SimpleNamespace(nv=nv, s=settings), "Nvidia", items, "en")
        if not model:
            raise RuntimeError("no usable timeline from the answer models")
        st = tl_stats(events)
        return f"{model.split('/')[-1]} events={st['events']} dated-in-source={st['verified']}"
    results.append(await probe("timeline:events", timeline_events()))
    # Agreement tab: the answer model must return a parseable claim x source matrix and spot the disagreement
    from app.agreement import classify, judge_matrix
    async def agreement_matrix():
        claims = [{"c": 1, "text": "Nvidia was founded in 1993 by Jensen Huang.", "cited": [1]}]
        sources = [{"n": 1, "title": "Nvidia", "domain": "en.wikipedia.org", "source": "wikipedia", "published": None,
                    "text": "Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem."},
                   {"n": 2, "title": "Old article", "domain": "example.com", "source": "web", "published": None,
                    "text": "Nvidia was founded in 1999 by a group of engineers in Texas."}]
        matrix, model = await judge_matrix(SimpleNamespace(nv=nv, s=settings), claims, sources, "en")
        if not model:
            raise RuntimeError("no usable agreement matrix from the answer models")
        m = matrix.get(1) or {"supports": set(), "contradicts": {}}
        status = classify(len(m["supports"]), len(m["contradicts"]))
        if status != "disputed":
            raise RuntimeError(f"expected 'disputed' on the test claim, got {status}: {m}")
        return f"{model.split('/')[-1]} status={status}"
    results.append(await probe("agreement:matrix", agreement_matrix()))
    # Quiz me: the answer model must write questions whose proof quotes are really in the cited passages
    from app.quiz import quiz as run_quiz
    quiz_turn: dict = {}
    async def quiz_questions():
        turn = {"question": "When was Nvidia founded and what is CUDA?",
                "answer": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                          "It created CUDA, a parallel computing platform, in 2006 [2].",
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org"},
                            {"n": 2, "title": "CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org"}],
                "meta": {"passages": {"1": ["Nvidia Corporation is an American technology company headquartered in Santa Clara, "
                                            "California. It was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky "
                                            "and Curtis Priem. It designs graphics processing units (GPUs)."],
                                      "2": ["CUDA is a parallel computing platform and application programming interface "
                                            "created by Nvidia in 2006. It lets software use GPUs for general-purpose processing."]}}}
        quiz_turn.update(turn)
        r = await run_quiz(SimpleNamespace(nv=nv, s=settings), turn)
        if r["mode"] != "nvidia":
            raise RuntimeError(f"no usable quiz from the answer models ({len(r['questions'])} fallback questions)")
        return f"{r['model'].split('/')[-1]} questions={len(r['questions'])} dropped={r['dropped']}"
    results.append(await probe("quiz:questions", quiz_questions()))
    # Mind map: the answer model must group the facts into branches whose proof quotes are really in the passages,
    # and Rerank 8B must order the branches
    from app.mindmap import mindmap as run_mindmap
    async def mind_map():
        if not quiz_turn:
            raise RuntimeError("no test answer (quiz probe did not run)")
        r = await run_mindmap(SimpleNamespace(nv=nv, s=settings), quiz_turn)
        if r["mode"] != "nvidia":
            raise RuntimeError(f"no usable mind map from the answer models ({r['facts']} fallback facts)")
        return (f"{r['model'].split('/')[-1]} branches={len(r['branches'])} facts={r['facts']} dropped={r['dropped']}"
                f" rerank={'yes' if r['rerank'] else 'no'}")
    results.append(await probe("mindmap:branches", mind_map()))
    # Places map: Nemotron must find the places an answer names, and Wikipedia must return their coordinates
    from app.places import PlacesService
    async def places_map():
        import httpx as _httpx
        turn = {"question": "Where is the Taj Mahal?",
                "answer": "The Taj Mahal is a white marble mausoleum in Agra, India [1]. Its design draws on "
                          "Humayun's Tomb in Delhi [2].",
                "sources": [{"n": 1, "title": "Taj Mahal", "url": "https://en.wikipedia.org/wiki/Taj_Mahal", "domain": "en.wikipedia.org"},
                            {"n": 2, "title": "Humayun's Tomb", "url": "https://en.wikipedia.org/wiki/Humayun%27s_Tomb", "domain": "en.wikipedia.org"}]}
        async with _httpx.AsyncClient(follow_redirects=True) as http:
            r = await PlacesService(http, settings.user_agent, settings.http_timeout).places(SimpleNamespace(nv=nv, s=settings), turn)
        if r["mode"] != "nvidia":
            raise RuntimeError("no usable place list from the answer models")
        titles = [p["title"] for p in r["places"]]
        if not any("Taj" in t for t in titles) or r["warnings"]:
            raise RuntimeError(f"expected the Taj Mahal on the map, got {titles} from {r.get('candidates')} "
                               f"(not placed: {r.get('unmatched_names')}) warnings={r['warnings']}")
        return f"{r['model'].split('/')[-1]} places={len(titles)} ({', '.join(titles)}) span={r['span_km']}km"
    results.append(await probe("places:map", places_map()))
    # Key terms: Nemotron must pick the jargon, Wikipedia must define it, and Rerank must choose the right page
    from app.glossary import GlossaryService
    async def key_terms():
        import httpx as _httpx
        turn = {"question": "What is a large language model?",
                "answer": "A large language model is a neural network built on the Transformer architecture, which uses "
                          "self-attention [1]. Models are trained on GPU clusters with CUDA [2].",
                "sources": []}
        async with _httpx.AsyncClient(follow_redirects=True) as http:
            r = await GlossaryService(http, settings.user_agent, settings.http_timeout).glossary(SimpleNamespace(nv=nv, s=settings), turn)
        if r["mode"] != "nvidia":
            raise RuntimeError("no usable term list from the answer models")
        titles = [t["title"] for t in r["terms"]]
        wrong = [t for t in titles if t == "Transformer"]          # the electrical device would be the wrong page
        if len(titles) < 2 or wrong or r["warnings"]:
            raise RuntimeError(f"terms={titles} from {r.get('candidates')} (undefined: {r.get('unmatched_terms')}) "
                               f"warnings={r['warnings']}")
        return (f"{r['model'].split('/')[-1]} terms={len(titles)} ({', '.join(titles[:5])}) "
                f"rerank={'yes' if r['rerank'] else 'no'}")
    results.append(await probe("glossary:terms", key_terms()))
    # Connections: Nemotron must name the entities, Wikidata must link them (founded by / CEO)
    from app.connections import ConnectionsService
    async def connections_graph():
        import httpx as _httpx
        turn = {"question": "Who founded Nvidia?",
                "answer": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                          "The company is headquartered in Santa Clara, California [2].",
                "sources": []}
        async with _httpx.AsyncClient(follow_redirects=True) as http:
            r = await ConnectionsService(http, settings.user_agent, settings.http_timeout).connections(SimpleNamespace(nv=nv, s=settings), turn)
        if r["mode"] != "nvidia":
            raise RuntimeError("no usable entity list from the answer models")
        title = {n["qid"]: n["title"] for n in r["nodes"]}
        links = [f"{title[x['from']]} {x['label']} {title[x['to']]}" for x in r["links"]]
        if not any("Jensen" in x for x in links) or r["warnings"]:
            raise RuntimeError(f"expected Nvidia-Jensen Huang link, got nodes={list(title.values())} links={links[:5]} "
                               f"(not found: {r.get('unmatched_names')}) via={r['via']} warnings={r['warnings']}")
        return f"{r['model'].split('/')[-1]} nodes={len(title)} links={len(links)} stated={r['stated']} via={r['via']} first={links[0]}"
    results.append(await probe("connections:graph", connections_graph()))
    # Trends: Rerank 8B must pick India and China, Wikidata must give population over time for both
    from app.trends import TrendsService
    async def trends_chart():
        import httpx as _httpx
        turn = {"question": "India vs China population",
                "answer": "India has about 1.43 billion people and China about 1.41 billion [1].", "sources": []}
        async with _httpx.AsyncClient(follow_redirects=True) as http:
            r = await TrendsService(http, settings.user_agent, settings.http_timeout).trends(SimpleNamespace(nv=nv, s=settings), turn)
        pop = next((m for m in r["measures"] if m["pid"] == "P1082"), None)
        if r["mode"] != "nvidia" or not pop or len(pop["lines"]) < 2 or r["warnings"]:
            raise RuntimeError(f"mode={r['mode']} entities={[e['label'] for e in r['entities']]} "
                               f"measures={[m['label'] for m in r['measures']]} note={r['note']} warnings={r['warnings']}")
        return (f"entities={'+'.join(e['label'] for e in r['entities'])} measures={len(r['measures'])} "
                + "; ".join(f"{ln['label']} {len(ln['points'])} pts {ln['summary']['first_date']}-{ln['summary']['last_date']}" for ln in pop["lines"])
                + f" check={r['check']}")
    results.append(await probe("trends:chart", trends_chart()))
    # Citation check: Rerank 8B must score a backed sentence above a wrongly cited one (logits logged for calibration)
    from app.citecheck import citecheck as _citecheck
    async def cite_check():
        turn = {"question": "When was Nvidia founded?",
                "answer": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                          "Nvidia is headquartered in Santa Clara, California [1].",
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia"},
                            {"n": 2, "title": "Santa Clara", "url": "https://en.wikipedia.org/wiki/Santa_Clara,_California"}],
                "meta": {"passages": {"1": ["Nvidia Corporation is an American technology company. It was founded on April 5, 1993, "
                                            "by Jensen Huang, Chris Malachowsky, and Curtis Priem, who wanted to build graphics chips."],
                                      "2": ["Santa Clara is a city in Santa Clara County, California. It is home to the "
                                            "headquarters of Nvidia, Intel and other technology companies."]}}}
        r = await _citecheck(SimpleNamespace(nv=nv, s=settings), turn)
        if r["mode"] != "nvidia":
            raise RuntimeError(f"reranker not used: {r['warnings']}")
        a, b = r["items"][0], r["items"][1]
        rr = [round(c["rerank"], 2) for x in r["items"] for c in x["cites"]]
        if a["verdict"] != "backed" or b["verdict"] == "backed":
            raise RuntimeError(f"verdicts {a['verdict']}/{b['verdict']} scores {a['score']}/{b['score']} rerank={rr} better={b['better']}")
        return f"{a['verdict']}/{b['verdict']} scores={a['score']}/{b['score']} rerank={rr} better=[{(b['better'] or {}).get('n')}]"
    results.append(await probe("citecheck:verdicts", cite_check()))
    # Original sources: the real Nvidia article must be split at its footnotes and the founding sentence traced
    from app.origins import OriginsService
    async def origins_check():
        import httpx as _httpx
        turn = {"question": "Who founded Nvidia?",
                "answer": "Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                          "Nvidia is headquartered in Santa Clara, California [1].",
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia",
                             "domain": "en.wikipedia.org", "source": "wikipedia"}]}
        async with _httpx.AsyncClient(follow_redirects=True) as http:
            r = await OriginsService(http, settings.user_agent, settings.http_timeout).origins(SimpleNamespace(nv=nv, s=settings), turn)
        pg = (r["pages"] or [{}])[0]
        a = r["items"][0] if r["items"] else {}
        kinds = [r["originals"][j]["kind"] for j in a.get("refs", [])]
        detail = (f"mode={r['mode']} passages={pg.get('passages')} footnotes={pg.get('footnotes')} "
                  f"statuses={[x['status'] for x in r['items']]} section={a.get('section')} refs={kinds} "
                  f"score={a.get('score')} rerank={a.get('rerank')} {r['seconds']}s")
        if not pg.get("ok") or pg.get("footnotes", 0) < 20 or a.get("status") != "traced" or not kinds:
            raise RuntimeError(detail + f" warnings={r['warnings']}")
        return detail
    results.append(await probe("origins:trace", origins_check()))
    # Coverage: Nemotron must list the parts of a question, Rerank 8B must find the covered one and not the missing one
    from app.coverage import coverage as _coverage
    async def coverage_check():
        turn = {"question": "Tell me about Nvidia",
                "answer": "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1].",
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia"}],
                "meta": {"passages": {"1": ["Nvidia Corporation is an American technology company. It was founded on April 5, 1993, "
                                            "by Jensen Huang, Chris Malachowsky, and Curtis Priem, who wanted to build graphics chips."]}}}
        r = await _coverage(SimpleNamespace(nv=nv, s=settings), turn)
        if r["mode"] != "nvidia":
            raise RuntimeError(f"mode={r['mode']} warnings={r['warnings']}")
        rows = "; ".join(f"{x['q']} {x['status']} a={x['answer_score']} s={x['source_score']} r={x['rerank']}" for x in r["items"])
        if not r["summary"]["answered"] or not (r["summary"]["gap"] + r["summary"]["skipped"]):
            raise RuntimeError(f"expected answered and missing parts: {rows}")
        return f"model={r['model']} {r['summary']} | {rows}"
    results.append(await probe("coverage:aspects", coverage_check()))
    # Easy read: Nemotron rewrites in plain words, code checks every sentence, Rerank 8B traces it back to the answer
    from app.easyread import easyread as _easyread
    async def easyread_check():
        turn = {"question": "What is Nvidia?",
                "answer": ("Nvidia Corporation, an American multinational technology company headquartered in Santa Clara, "
                           "California, was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                           "It designs graphics processing units, specialised processors that accelerate the rendering of "
                           "images, and later became dominant in artificial intelligence hardware [1]."),
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia"}], "meta": {}}
        r = await _easyread(SimpleNamespace(nv=nv, s=settings), turn, "simple")
        b, a = r["before"]["grade"], r["after"]["grade"]
        info = (f"model={r['model']} grade {b}->{a} sentences={r['summary']['sentences']} kept={r['summary']['kept']}/"
                f"{r['summary']['points']} removed={[x['reason'] for x in r['removed']]} rerank={[x['rerank'] for x in r['sentences']]}")
        if r["mode"] != "nvidia":
            raise RuntimeError(f"mode={r['mode']} warnings={r['warnings']} {info}")
        if a is None or b is None or a > b - 3 or not all(x["cites"] for x in r["sentences"]):
            raise RuntimeError(f"not easier or lost citations: {info}")
        return info
    results.append(await probe("easyread:rewrite", easyread_check()))
    # Second opinion: an independent model (Nemotron 3 Ultra first) answers from the same passages, Rerank 8B matches
    from app.secondopinion import second_opinion as _second
    async def second_check():
        turn = {"question": "When was Nvidia founded and how many people does it employ?",
                "answer": ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1]. "
                           "It is headquartered in Santa Clara, California [1]. Nvidia employs about 29,600 people [2]."),
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia"},
                            {"n": 2, "title": "Nvidia annual report", "url": "https://investor.nvidia.com"}],
                "meta": {"lang": "en", "passages": {
                    "1": ["Nvidia Corporation was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and "
                          "Curtis Priem. The company is headquartered in Santa Clara, California."],
                    "2": ["As of the end of fiscal year 2025, Nvidia had approximately 36,000 employees in 38 countries."]},
                    "trace": {"stages": [{"id": "answer", "model": "Nemotron 3.5 Lightning"}]}}}
        r = await _second(SimpleNamespace(nv=nv, s=settings), turn)
        sm = r["summary"]
        info = (f"model={r['model']} in {r['seconds']}s agree={sm['agree']} differs={sm['differs']} "
                f"only_first={sm['only_first']} only_second={sm['only_second']} "
                f"scores={[(p['status'], p['score'], p['rerank']) for p in r['points']]} warnings={r['warnings']}")
        if r["mode"] != "nvidia" and not (r["model"] and r["rerank"]):
            raise RuntimeError(f"mode={r['mode']} {info}")
        if sm["agree"] < 1 or sm["differs"] < 1:      # founding agrees; 29,600 vs the source's 36,000 must differ
            raise RuntimeError(f"agreement and the planted conflict not both found: {info}")
        return info
    results.append(await probe("secondopinion:compare", second_check(), timeout=120, limit=600))
    # Source mix: Embed 1B finds sources that echo each other, Rerank 8B counts the independent voices behind each point
    from app.sourcemix import source_mix as _mix
    async def sourcemix_check():
        p1 = ("Nvidia was founded on April 5, 1993, by Jensen Huang, Chris Malachowsky and Curtis Priem. "
              "The company is headquartered in Santa Clara, California.")
        turn = {"question": "When was Nvidia founded?",
                "answer": ("Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem [1][3]. "
                           "Nvidia introduced the CUDA platform in 2006 [2]."),
                "sources": [{"n": 1, "title": "Nvidia", "url": "https://en.wikipedia.org/wiki/Nvidia", "domain": "en.wikipedia.org", "source": "wikipedia"},
                            {"n": 2, "title": "CUDA", "url": "https://en.wikipedia.org/wiki/CUDA", "domain": "en.wikipedia.org", "source": "wikipedia"},
                            {"n": 3, "title": "Nvidia history", "url": "https://example.com/nvidia", "domain": "example.com", "source": "web"},
                            {"n": 4, "title": "GPU computing", "url": "https://arxiv.org/abs/0", "domain": "arxiv.org", "source": "arxiv",
                             "authors": ["J. Smith"]}],
                "meta": {"passages": {
                    "1": [p1],
                    "2": ["CUDA is a parallel computing platform that Nvidia introduced in 2006 for general-purpose GPU computing."],
                    "3": ["Founded in 1993 by three engineers, Jensen Huang, Chris Malachowsky and Curtis Priem, Nvidia "
                          "started out making graphics chips for PC gaming."],
                    "4": ["Since Nvidia released CUDA in 2006, GPUs have been used for scientific computing and deep learning."]}}}
        r = await _mix(SimpleNamespace(nv=nv, s=settings), turn)
        sm = r["summary"]
        info = (f"voices={sm['voices']} echoes={sm['echoes']} corroborated={sm['corroborated']} single={sm['single']} "
                f"unbacked={sm['unbacked']} score={sm['score']} closest={[(c['a'], c['b'], c['cosine']) for c in r['closest']]} "
                f"points={[(p['status'], p['voices']) for p in r['points']]} warnings={r['warnings']}")
        if r["mode"] != "nvidia":
            raise RuntimeError(f"mode={r['mode']} {info}")
        if sm["voices"] != 3 or sm["corroborated"] != 2:   # [1]+[2] one publisher; [3] and [4] independent
            raise RuntimeError(f"expected 3 voices and both points corroborated: {info}")
        return info
    results.append(await probe("sourcemix:voices", sourcemix_check(), timeout=90, limit=600))
    # Prajna Build: the code model must stream a complete, self-contained HTML page that passes the code checks
    from app.builder import build_stream
    async def build_html():
        engine = SimpleNamespace(nv=nv, s=settings)
        done = None
        async for ev in build_stream(engine, "A tiny tip calculator page with one input and a result line", ground=False, kind="app"):
            if ev["type"] == "done":
                done = ev
        if not done or not done["nvidia"]:
            raise RuntimeError("no HTML page from the code models")
        failed = [c["id"] for c in done["checks"] if not c["ok"] and c["level"] == "error"]
        if failed:
            raise RuntimeError(f"page failed checks {failed} (score {done['score']})")
        return (f"{done['models']['code'].split('/')[-1]} score={done['score']} "
                f"{done['bytes'] // 1024}KB in {done['timings'].get('code')}s")
    results.append(await probe("build:html", build_html(), timeout=150))
    # Code review: the code model must return a usable review whose findings quote real lines, and a fix that parses
    from app.codecheck import review
    async def code_review():
        buggy = ("def add_item(item, items=[]):\n    items.append(item)\n    return items\n\n\n"
                 "def is_admin(role):\n    if role is \"admin\":\n        return True\n    return False\n")
        r = await review(SimpleNamespace(nv=nv, s=settings), buggy, "python")
        if not r["nvidia"]:
            raise RuntimeError("no usable review from the code models")
        v = r["verified"]
        if not v["pinned"]:
            raise RuntimeError(f"no finding pinned to a real line: {r['headline']} dropped={v['dropped']}")
        fix = r["fix"]
        fixed = "fix parses" if fix and fix["parser"] and fix["parser"]["ok"] else "fix missing or broken"
        return (f"{r['model'].split('/')[-1]} pinned={v['pinned']} dropped={v['dropped']} confirmed={v['confirmed']} "
                f"{fixed} in {r['timings']['model']}s")
    results.append(await probe("code:review", code_review(), timeout=120))
    # Code answers in Search: retrieve from the Code focus and check the answer has a code block and citations
    import httpx as _httpx
    from app.main import build_engine
    from app.codeblocks import segments
    async def code_answer():
        async with _httpx.AsyncClient(follow_redirects=True) as http2:
            engine, _ = build_engine(http2)
            res = await engine.retrieve("How do I reverse a list in Python?", "code", [])
            text = "".join([t async for t in engine.answer_stream(res, [])])
            await engine.nv.aclose()
        srcs = sorted({d.source for d in res.sources})
        fenced = [p for c, p in segments(text) if c and p.startswith("```")]
        if not fenced:
            raise RuntimeError(f"no fenced code block in the answer (sources={srcs}, warnings={res.warnings})")
        from app.lang import citations
        return f"{len(fenced)} code block(s), {sum(citations(text).values())} citations, sources={srcs}"
    results.append(await probe("code:answer", code_answer(), timeout=150))
    # Perspective map: real Wikipedias + the answer model comparing them
    from app.perspectives import PerspectiveService
    async def perspective_map():
        async with _httpx.AsyncClient(follow_redirects=True) as http3:
            out = await PerspectiveService(http3, settings.user_agent).build(SimpleNamespace(nv=nv, s=settings), "Taj Mahal")
        st = out.get("stats") or {}
        if st.get("editions", 0) < 3 or not out["nvidia"]:
            raise RuntimeError(f"editions={st.get('editions')} nvidia={out['nvidia']} note={out['note']} warnings={out['warnings']}")
        return (f"{(out['model'] or '').split('/')[-1]} editions={st['editions']} common={len(out['common'])} "
                f"diffs={st['differences']} quotes={st['quotes_found']}/{st['quotes']}")
    results.append(await probe("perspectives:map", perspective_map(), timeout=120))
    # Debate mode: full debate from real retrieval
    from app.debate import debate_stream
    async def debate_run():
        async with _httpx.AsyncClient(follow_redirects=True) as http4:
            engine, _ = build_engine(http4)
            evs = [e async for e in debate_stream(engine, "Nuclear power is a low-carbon source of electricity", "wiki")]
            await engine.nv.aclose()
        v = next((e for e in evs if e["type"] == "verdict"), None)
        if not v:
            err = next((e["message"] for e in evs if e["type"] == "error"), "no verdict")
            raise RuntimeError(err)
        t = v["tally"]
        return f"{v['label']} for={t['for']['score']}({t['for']['backed']} backed) against={t['against']['score']}({t['against']['backed']} backed) {v['total']}s"
    results.append(await probe("debate:run", debate_run(), timeout=180))
    # Neural voice: NVIDIA Magpie TTS Multilingual (English + Hindi), as used by Voice mode and Listen
    from app.tts import NeuralVoice
    async def neural_voice():
        async with _httpx.AsyncClient(follow_redirects=True) as http5:
            v = NeuralVoice(http5, settings.nvidia_api_key)
            en = await v.synthesize("Hi! Jensen Huang co-founded Nvidia in 1993.", "en")
            hi = await v.synthesize("नमस्ते, मैं प्रज्ञा हूँ।", "hi")
        return f"magpie en={len(en) // 1024}KB hi={len(hi) // 1024}KB"
    results.append(await probe("tts:magpie", neural_voice(), timeout=60))
    # Small talk: "How are you?" must get a friendly reply from Nemotron, not a search
    from app.chat import chat_reply, route as chat_route
    async def small_talk():
        eng = SimpleNamespace(nv=nv, s=settings)
        if await chat_route(eng, "How are you?") != "chat":
            raise RuntimeError("not routed to chat")
        reply, model = await chat_reply(eng, "How are you?")
        if not model:
            raise RuntimeError("built-in reply used (Nemotron failed)")
        return f"{model.split('/')[-1]}: {reply[:80]}"
    results.append(await probe("chat:smalltalk", small_talk(), timeout=40))
    await nv.aclose()
    status = {"date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
              "key_present": bool(settings.nvidia_api_key), "results": results, "catalog": catalog,
              "image_candidates": image_candidates}
    out = ROOT / "eval" / "results" / "nim_status.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(status, indent=2), encoding="utf-8")
    for r in results:
        print(("OK  " if r["ok"] else "FAIL"), r["check"], "-", r["detail"])


if __name__ == "__main__":
    asyncio.run(main())
