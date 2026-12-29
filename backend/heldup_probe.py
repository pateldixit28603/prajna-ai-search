"""Temporary: run Held up? against the real OpenAlex + NVIDIA APIs."""
import asyncio, json, sys
from types import SimpleNamespace
import httpx
from app.config import Settings
from app.nvidia import NvidiaClient
from app.heldup import HeldUpService

TURNS = [
  {"question": "How does the Transformer work?",
   "answer": "The Transformer relies entirely on self-attention instead of recurrence [1]. Retrieval-augmented generation combines a retriever with a generator [2]. Dense passage retrieval beats BM25 on open-domain QA [3].",
   "sources": [{"n": 1, "title": "Attention Is All You Need", "url": "https://arxiv.org/abs/1706.03762v7", "source": "arxiv"},
               {"n": 2, "title": "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", "url": "https://arxiv.org/abs/2005.11401v4", "source": "arxiv"},
               {"n": 3, "title": "Dense Passage Retrieval for Open-Domain Question Answering", "url": "https://doi.org/10.18653/v1/2020.emnlp-main.550", "source": "openalex"}]},
  {"question": "Does the MMR vaccine cause autism?",
   "answer": "A 1998 paper claimed a link between the MMR vaccine and autism [1].",
   "sources": [{"n": 1, "title": "RETRACTED: Ileal-lymphoid-nodular hyperplasia, non-specific colitis, and pervasive developmental disorder in children", "url": "https://doi.org/10.1016/s0140-6736(97)11096-0", "source": "openalex"}]},
]

async def main():
    s = Settings()
    async with httpx.AsyncClient(follow_redirects=True) as http:
        nv = NvidiaClient(s)
        eng = SimpleNamespace(nv=nv, s=s)
        svc = HeldUpService(http, s.user_agent, s.contact_email, s.http_timeout, api_key=s.openalex_api_key)
        for t in TURNS:
            out = await svc.check(eng, t)
            print("=== ", t["question"], out["mode"], out["model"], out["seconds"], "s", out["summary"], out["warnings"])
            for p in out["papers"]:
                if not p.get("ok"):
                    print("  FAIL", p); continue
                print(f"  [{p['n']}] {p['title'][:60]} | {p['status']} | cited {p['cited_by']} trend {p['citations']['trend']} last {p['citations']['last_full']} | verdict {p['verdict']} {p['stances']} | {p['openalex_url']}")
                for w in p["later"]:
                    print(f"     - {w['stance']:9s} {w['score']} rr={w['rerank']} {w['found_by']} {w['notice_kind']} {w['year']} {w['title'][:70]} | Q: {w['quote'][:90]} drop={w['dropped']}")
                print(f"::notice title=heldup [{p['n']}]::{p['title'][:50]} {p['status']['kind']} cited={p['cited_by']} verdict={p['verdict']} {p['stances']} later={len(p['later'])}")
            print(f"::notice title=heldup run::{t['question']} mode={out['mode']} {out['seconds']}s verdict={out['summary']['verdict']} warnings={out['warnings']}")
        await nv.aclose()

asyncio.run(main())
