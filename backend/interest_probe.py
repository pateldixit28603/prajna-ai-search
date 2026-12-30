"""Temporary probe: run Interest on real Wikimedia data (with and without NVIDIA)."""
import asyncio, json, sys
import httpx
from app.config import settings
from app.interest import InterestService
from app.nvidia import NvidiaClient
from types import SimpleNamespace

TURNS = [
    ("Tell me about Nvidia", ["Nvidia", "Jensen Huang"]),
    ("What is the Taj Mahal?", ["Taj Mahal"]),
]

async def main():
    async with httpx.AsyncClient(follow_redirects=True) as http:
        svc = InterestService(http, settings.user_agent, settings.http_timeout)
        nv = NvidiaClient(settings)
        eng = SimpleNamespace(nv=nv, s=settings)
        for q, titles in TURNS:
            srcs = [{"n": i + 1, "title": t, "url": "https://en.wikipedia.org/wiki/" + t.replace(" ", "_"), "domain": "en.wikipedia.org", "source": "wikipedia"} for i, t in enumerate(titles)]
            ans = " ".join(f"{t} is notable [{i+1}]." for i, t in enumerate(titles))
            out = await svc.interest(eng, {"question": q, "answer": ans, "sources": srcs})
            print("== ", q, out["mode"], out["model"], out["seconds"], out["summary"], out["warnings"])
            for p in out["pages"]:
                if not p["ok"]: print("  FAIL", p); continue
                print("  PAGE", p["title"], "usual", p["usual"], "level", p["level"], "trend", p["trend"], "peak_month", p["peak_month"], "yoy", p["yoy"], "months", len(p["months"]))
                for sp in p["spikes"]:
                    print("    SPIKE", sp["date"], sp["start"], sp["views"], sp["ratio"], "days", sp["days"], "edits", (sp.get("edits") or {}).get("count"), (sp.get("edits") or {}).get("notes"))
                    print("      WHY:", sp["why"], sp["why_items"], "news_total", sp["news_total"])
                    for it in sp["news"]: print("      NEWS", it["date"], it["match"], it.get("score"), it["text"][:200], [s["name"] for s in it["sources"]])
asyncio.run(main())
