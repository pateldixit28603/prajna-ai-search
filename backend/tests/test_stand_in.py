"""A hosted NVIDIA model reported DEGRADED/retired is replaced by another model in the chain."""
import asyncio
import json

import httpx

from app.nvidia import ModelUnavailable, NvidiaClient, NvidiaError, unavailable
from app.pipeline import served_by, stand_in_note
from conftest import make_settings

MAIN = "nvidia/nemotron-3.5-lightning-30b-a3b"
FAST = "nvidia/nemotron-3.5-bolt-e4b"
SPARE = "nvidia/nemotron-3-ultra-550b-a55b"
DEGRADED = ('{"status":400,"title":"Bad Request","detail":"Function id \'9fd8\': '
            'DEGRADED function cannot be invoked"}')


def client(tmp_path, broken: dict[str, tuple[int, str]], calls: list):
    s = make_settings(tmp_path, key="nvapi-test")
    s.llm_model, s.llm_fast_model, s.llm_backup_model = MAIN, FAST, FAST
    s.llm_spare_models = [SPARE]

    def handler(req: httpx.Request):
        body = json.loads(req.content)
        model = body["model"]
        calls.append(model)
        if model in broken:
            code, text = broken[model]
            return httpx.Response(code, text=text)
        if body.get("stream"):
            sse = (f'data: {json.dumps({"choices": [{"delta": {"content": "hi from " + model}}]})}\n\n'
                   "data: [DONE]\n\n")
            return httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})
        return httpx.Response(200, json={"choices": [{"message": {"content": "from " + model}}]})

    return NvidiaClient(s, httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def test_unavailable_classifier():
    assert unavailable(400, DEGRADED)
    assert unavailable(404, "page not found")
    assert unavailable(410, "")
    assert not unavailable(400, '{"detail":"max_tokens must be <= 4096"}')
    assert not unavailable(429, "Too Many Requests")
    assert not unavailable(500, "internal error")


def test_degraded_fast_model_gets_stand_in_and_is_remembered(tmp_path):
    calls = []
    nv = client(tmp_path, {FAST: (400, DEGRADED)}, calls)

    async def go():
        a = await nv.chat([{"role": "user", "content": "q"}], model=FAST)
        b = await nv.chat([{"role": "user", "content": "q"}], model=FAST)
        return a, b

    a, b = asyncio.run(go())
    assert a == b == f"from {MAIN}"
    # Bolt was asked once; afterwards it is skipped until its cool-down ends
    assert calls == [FAST, MAIN, MAIN]
    assert nv.is_down(FAST) and nv.serving(FAST) == MAIN
    st = nv.status()
    assert st["down"][FAST]["stand_in"] == MAIN and "DEGRADED" in st["down"][FAST]["reason"]
    assert st["stand_ins"][f"{FAST} -> {MAIN}"] == 2


def test_health_check_sees_the_real_failure(tmp_path):
    nv = client(tmp_path, {FAST: (400, DEGRADED)}, [])
    try:
        asyncio.run(nv.chat([{"role": "user", "content": "q"}], model=FAST, fallback=False))
        raise AssertionError("expected ModelUnavailable")
    except ModelUnavailable:
        pass


def test_ordinary_errors_are_not_hidden(tmp_path):
    calls = []
    nv = client(tmp_path, {MAIN: (400, '{"detail":"bad parameter"}')}, calls)
    try:
        asyncio.run(nv.chat([{"role": "user", "content": "q"}]))
        raise AssertionError("expected NvidiaError")
    except ModelUnavailable:
        raise AssertionError("a bad request is not 'model down'")
    except NvidiaError:
        pass
    assert calls == [MAIN] and not nv.is_down(MAIN)


def test_both_main_models_down_uses_spare_then_gives_up(tmp_path):
    calls = []
    nv = client(tmp_path, {FAST: (400, DEGRADED), MAIN: (404, "not found")}, calls)
    out = asyncio.run(nv.chat([{"role": "user", "content": "q"}], model=FAST))
    assert out == f"from {SPARE}" and calls == [FAST, MAIN, SPARE]

    calls2 = []
    nv2 = client(tmp_path, {FAST: (400, DEGRADED), MAIN: (404, "x"), SPARE: (410, "gone")}, calls2)
    try:
        asyncio.run(nv2.chat([{"role": "user", "content": "q"}], model=FAST))
        raise AssertionError("expected ModelUnavailable")
    except ModelUnavailable:
        pass
    assert calls2 == [FAST, MAIN, SPARE]


def test_models_outside_the_chain_are_not_replaced(tmp_path):
    calls = []
    nv = client(tmp_path, {"nvidia/some-vision-judge": (400, DEGRADED)}, calls)
    try:
        asyncio.run(nv.chat([{"role": "user", "content": "q"}], model="nvidia/some-vision-judge"))
        raise AssertionError("expected ModelUnavailable")
    except ModelUnavailable:
        pass
    assert calls == ["nvidia/some-vision-judge"]


def test_stream_stand_in_before_first_token(tmp_path):
    calls = []
    nv = client(tmp_path, {MAIN: (400, DEGRADED)}, calls)

    async def go():
        return "".join([t async for t in nv.chat_stream([{"role": "user", "content": "q"}])])

    assert asyncio.run(go()) == f"hi from {FAST}"
    assert calls == [MAIN, FAST]


def test_cool_down_expires(tmp_path):
    nv = client(tmp_path, {}, [])
    nv.s.llm_down_seconds = 0.0001
    nv.mark_down(FAST, "DEGRADED")
    import time
    time.sleep(0.01)
    assert not nv.is_down(FAST) and nv.serving(FAST) == FAST


def test_pipeline_helpers(tmp_path):
    nv = client(tmp_path, {}, [])
    nv.mark_down(FAST, "DEGRADED")
    assert served_by(nv, FAST) == MAIN
    assert served_by(object(), FAST) == FAST           # fakes without .serving
    assert stand_in_note(FAST, MAIN) == ("Nemotron 3.5 Bolt is unavailable at NVIDIA right now, "
                                         "so Nemotron 3.5 Lightning stood in")
    assert stand_in_note(MAIN, MAIN) == ""


def test_query_planning_survives_degraded_bolt(tmp_path):
    """The 2026-12-13 regression: with Bolt DEGRADED, non-English questions were searched as typed."""
    from app.pipeline import AnswerEngine

    s = make_settings(tmp_path, key="nvapi-test")
    s.llm_model, s.llm_fast_model, s.llm_backup_model, s.llm_spare_models = MAIN, FAST, FAST, []
    s.use_query_rewrite = True

    def handler(req: httpx.Request):
        model = json.loads(req.content)["model"]
        if model == FAST:
            return httpx.Response(400, text=DEGRADED)
        return httpx.Response(200, json={"choices": [{"message": {
            "content": '{"queries": ["difference between GPU and CPU"]}'}}]})

    nv = NvidiaClient(s, httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    eng = AnswerEngine(s, nv, {})
    trace: dict = {}
    qs = asyncio.run(eng.plan_queries("GPU aur CPU mein kya fark hai?", [], trace))
    assert qs == ["difference between GPU and CPU"]
    assert trace["plan"]["status"] == "ok" and trace["plan"]["model"] == MAIN
    assert "stood in" in trace["plan"]["note"]
