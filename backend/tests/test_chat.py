import asyncio

from fastapi.testclient import TestClient

from app.chat import chat_reply, fallback_reply, intent, is_small_talk, maybe_chat, route
from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings

SMALL = ["how are you", "How are you?", "how are you doing today", "hi", "Hello Prajna!", "hey there", "good morning",
         "what's up", "kaise ho", "aap kaise ho?", "kya haal hai bhai", "कैसे हो", "namaste", "thank you so much", "thanks!",
         "shukriya", "bye", "who are you?", "what's your name", "tum kaun ho", "what can you do", "are you a robot?",
         "ok", "cool", "can you hear me", "tell me a joke", "como estas", "как дела", "你好吗"]
NOT_SMALL = ["how are you supposed to cook rice", "who is the CEO of Nvidia", "hi-c juice ingredients", "what is CUDA",
             "how are vaccines made", "hello world program in python", "Taj Mahal height", "thanks giving history",
             "who are the founders of Google"]


def test_rules():
    for t in SMALL:
        assert is_small_talk(t), t
    for t in NOT_SMALL:
        assert not is_small_talk(t), t


def test_maybe_chat_only_for_short_non_lookups():
    assert maybe_chat("feeling a bit bored today")
    assert not maybe_chat("what is the population of India")
    assert not maybe_chat("iphone 15")
    assert not maybe_chat("")
    assert not maybe_chat("Taj Mahal") and not maybe_chat("quantum dots")       # plain keyword searches skip the router
    assert maybe_chat("I'm so tired") and maybe_chat("main bore ho raha hoon")


def test_intent_and_fallbacks():
    assert intent("How are you?") == "how" and intent("kaise ho") == "how" and intent("thanks a lot") == "thanks"
    assert intent("bye") == "bye" and intent("who are you") == "who" and intent("hello") == "greet" and intent("hmm") == "other"
    assert "Prajna" in fallback_reply("tum kaun ho") and fallback_reply("kaise ho").startswith("Main bilkul badhiya")
    r = fallback_reply("how are you")
    assert "thanks" in r and "?" in r


def test_route_and_reply_with_nim(online_nv):
    s, nv = online_nv
    eng = AnswerEngine(s, nv, {})
    assert asyncio.run(route(eng, "how are you")) == "chat"
    assert asyncio.run(route(eng, "feeling a bit bored today")) == "chat"       # router: CHAT
    assert asyncio.run(route(eng, "quantum dots")) == "search"                  # no router call
    assert asyncio.run(route(eng, "do you like music")) == "search"             # router: SEARCH
    assert asyncio.run(route(eng, "who is the CEO of Nvidia")) == "search"      # obvious lookup, no router call
    reply, model = asyncio.run(chat_reply(eng, "how are you"))
    assert reply == "I'm doing great, thanks for asking! What can I find for you?" and model == s.llm_model


def test_route_and_reply_without_nvidia(tmp_path):
    s = make_settings(tmp_path)
    eng = AnswerEngine(s, NvidiaClient(s), {})
    assert asyncio.run(route(eng, "hello")) == "chat" and asyncio.run(route(eng, "feeling bored")) == "search"
    reply, model = asyncio.run(chat_reply(eng, "how are you?"))
    assert model is None and reply


def test_search_api_answers_small_talk_without_searching(tmp_path, online_nv):
    s, nv = online_nv
    s.data_dir = tmp_path
    src = FakeSource("wikipedia", DOCS)
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": src})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        body = c.post("/api/search", json={"query": "How are you?", "focus": "all"}).text
        assert '"kind": "chat"' in body and '"sources": []' in body and not src.calls
        tid = c.get("/api/threads").json()[0]["id"]
        turn = c.get(f"/api/threads/{tid}").json()["turns"][0]
        assert turn["answer"].startswith("I'm doing great") and turn["sources"] == []
        sp = c.post("/api/speak", json={"turn_id": turn["id"], "thread_id": tid}).json()
        assert sp["mode"] == "chat" and sp["text"].startswith("I'm doing great")
        # a real question in the same thread still searches
        body2 = c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki", "thread_id": tid}).text
        assert "founded in 1993" in body2 and '"kind": "chat"' not in body2
