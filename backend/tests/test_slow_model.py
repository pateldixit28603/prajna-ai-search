"""A hosted NVIDIA model that is 'up' but very slow no longer makes every answer wait for its timeout."""
import asyncio
import json

import httpx

from app.nvidia import NvidiaClient
from app.pipeline import answered_by, stand_in_note
from conftest import make_settings

MAIN = "nvidia/nemotron-3.5-lightning-30b-a3b"
FAST = "nvidia/nemotron-3.5-bolt-e4b"
SPARE = "nvidia/nemotron-3-ultra-550b-a55b"


def client(tmp_path, delays: dict[str, float], calls: list, **cfg):
    s = make_settings(tmp_path, key="nvapi-test")
    s.llm_model, s.llm_fast_model, s.llm_backup_model = MAIN, FAST, FAST
    s.llm_spare_models = [SPARE]
    for k, v in cfg.items():
        setattr(s, k, v)

    async def handler(req: httpx.Request):
        model = json.loads(req.content)["model"]
        calls.append(model)
        await asyncio.sleep(delays.get(model, 0.0))
        return httpx.Response(200, json={"choices": [{"message": {"content": "from " + model}}]})

    return NvidiaClient(s, httpx.AsyncClient(transport=httpx.MockTransport(handler)))


MSG = [{"role": "user", "content": "q"}]


def test_hedge_lets_the_stand_in_answer_for_a_slow_model(tmp_path):
    calls = []
    nv = client(tmp_path, {FAST: 5.0}, calls)

    async def go():
        t0 = asyncio.get_running_loop().time()
        out = await nv.chat(MSG, model=FAST, hedge=0.05)
        return out, asyncio.get_running_loop().time() - t0

    out, took = asyncio.run(go())
    assert out == f"from {MAIN}" and took < 1.0
    assert calls == [FAST, MAIN]
    assert nv.last_served[FAST] == MAIN
    assert nv.stand_ins[f"{FAST} -> {MAIN}"] == 1
    assert len(nv.strikes[FAST]) == 1 and not nv.is_down(FAST)


def test_fast_reply_needs_no_hedge(tmp_path):
    calls = []
    nv = client(tmp_path, {}, calls)
    out = asyncio.run(nv.chat(MSG, model=FAST, hedge=1.0))
    assert out == f"from {FAST}" and calls == [FAST]
    assert nv.last_served[FAST] == FAST and FAST not in nv.strikes


def test_two_timeouts_make_the_model_skipped(tmp_path):
    calls = []
    nv = client(tmp_path, {FAST: 5.0}, calls)

    async def one():
        try:
            await asyncio.wait_for(nv.chat(MSG, model=FAST), 0.05)
        except asyncio.TimeoutError:
            return "timeout"

    async def go():
        a = await one()
        b = await one()
        c = await nv.chat(MSG, model=FAST)     # now goes straight to the stand-in, no waiting
        return a, b, c

    a, b, c = asyncio.run(go())
    assert (a, b) == ("timeout", "timeout") and c == f"from {MAIN}"
    assert calls == [FAST, FAST, MAIN]
    assert nv.is_down(FAST) and nv.why_down(FAST) == "slow"
    st = nv.status()["down"][FAST]
    assert st["stand_in"] == MAIN and st["reason"].startswith("slow:")
    used, why = answered_by(nv, FAST)
    assert used == MAIN and why == "slow"
    assert "too slow" in stand_in_note(FAST, used, why)


def test_a_success_clears_strikes(tmp_path):
    delays = {FAST: 5.0}
    nv = client(tmp_path, delays, [])

    async def go():
        try:
            await asyncio.wait_for(nv.chat(MSG, model=FAST), 0.05)
        except asyncio.TimeoutError:
            pass
        delays[FAST] = 0.0
        await nv.chat(MSG, model=FAST)
        delays[FAST] = 5.0
        try:
            await asyncio.wait_for(nv.chat(MSG, model=FAST), 0.05)
        except asyncio.TimeoutError:
            pass

    asyncio.run(go())
    assert not nv.is_down(FAST)          # timeouts were not in a row


def test_slow_model_comes_back_after_cool_down(tmp_path):
    import time
    nv = client(tmp_path, {FAST: 5.0}, [], llm_slow_seconds=0.01)
    nv.note_timeout(FAST)
    nv.note_timeout(FAST)
    assert nv.is_down(FAST)
    time.sleep(0.03)
    assert not nv.is_down(FAST)          # cool-down over: Bolt is tried again


def test_hedge_outer_timeout_still_counts(tmp_path):
    calls = []
    nv = client(tmp_path, {FAST: 5.0, MAIN: 5.0}, calls)

    async def go():
        try:
            await asyncio.wait_for(nv.chat(MSG, model=FAST, hedge=0.02), 0.1)
        except asyncio.TimeoutError:
            return "timeout"

    assert asyncio.run(go()) == "timeout"
    assert calls == [FAST, MAIN] and len(nv.strikes[FAST]) == 1


def test_unavailable_note_unchanged():
    assert stand_in_note(FAST, MAIN).endswith("stood in") and "unavailable" in stand_in_note(FAST, MAIN)
    assert stand_in_note(FAST, FAST, "slow") == ""


def test_query_planning_does_not_wait_for_a_slow_fast_model(tmp_path):
    """Hinglish question + slow Bolt: Lightning plans English queries within the hedge, Glass-box says so."""
    from app.pipeline import AnswerEngine

    s = make_settings(tmp_path, key="nvapi-test")
    s.llm_model, s.llm_fast_model, s.llm_backup_model = MAIN, FAST, FAST
    s.llm_spare_models, s.use_query_rewrite, s.llm_hedge_seconds = [SPARE], True, 0.05

    async def handler(req: httpx.Request):
        model = json.loads(req.content)["model"]
        if model == FAST:
            await asyncio.sleep(5)
        return httpx.Response(200, json={"choices": [{"message": {
            "content": '{"queries": ["difference between GPU and CPU"]}'}}]})

    nv = NvidiaClient(s, httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    eng = AnswerEngine(s, nv, {})
    trace: dict = {}
    qs = asyncio.run(eng.plan_queries("GPU aur CPU mein kya fark hai?", [], trace))
    assert qs == ["difference between GPU and CPU"]
    assert trace["plan"]["status"] == "ok" and trace["plan"]["model"] == MAIN
    assert "too slow" in trace["plan"]["note"]
