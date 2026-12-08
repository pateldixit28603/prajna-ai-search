import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.nvidia import NvidiaClient
from app.pipeline import AnswerEngine
from app.quiz import check_quiz, distractors, extractive_quiz, option_backed, quote_span, shuffle
from app.store import ThreadStore
from conftest import DOCS, FakeSource, make_settings, nim_transport

TEXTS = {
    1: "Nvidia Corporation is an American technology company. It was founded in 1993 by Jensen Huang, "
       "Chris Malachowsky and Curtis Priem. It employs 29,600 people.",
    2: "CUDA is a parallel computing platform and programming model created by Nvidia in 2006.",
}

GOOD = {"q": "When was Nvidia founded?", "options": ["1993", "1999", "2006", "1985"], "answer": 0, "cite": 1,
        "quote": "It was founded in 1993 by Jensen Huang", "why": "Source 1 gives 1993."}


def test_quote_span_exact_fuzzy_and_miss():
    a, b = quote_span("founded in 1993 by Jensen Huang", TEXTS[1])
    assert TEXTS[1][a:b] == "founded in 1993 by Jensen Huang"
    # case, punctuation and a missing word in the quote are tolerated
    a, b = quote_span("Founded in 1993 by Jensen Huang Chris Malachowsky", TEXTS[1])
    assert TEXTS[1][a:b].startswith("founded in 1993") and TEXTS[1][a:b].endswith("Malachowsky")
    assert quote_span("employs 29600 people", TEXTS[1])
    assert quote_span("founded in 1994 by Jensen Huang", TEXTS[1]) is None     # wrong fact
    assert quote_span("Nvidia makes GPUs for gaming", TEXTS[1]) is None        # paraphrase, not in source
    assert quote_span("in 1993", TEXTS[1]) is None                              # too short to prove anything


def test_option_backed_needs_numbers_and_words():
    assert option_backed("1993", TEXTS[1]) and option_backed("Jensen Huang", TEXTS[1])
    assert not option_backed("1994", TEXTS[1]) and not option_backed("Lisa Su", TEXTS[1])
    assert option_backed("A parallel computing platform", TEXTS[2])


def test_shuffle_is_deterministic_and_tracks_answer():
    opts, ans = shuffle(["right", "w1", "w2", "w3"], 0, "Q?")
    assert opts[ans] == "right" and sorted(opts) == ["right", "w1", "w2", "w3"]
    assert shuffle(["right", "w1", "w2", "w3"], 0, "Q?") == (opts, ans)


def test_check_quiz_drops_unproven_questions():
    bad_quote = GOOD | {"q": "Who founded it?", "options": ["Jensen Huang", "Lisa Su", "Bill Gates", "Elon Musk"],
                        "quote": "It was founded by Lisa Su in a garage"}
    wrong_answer = GOOD | {"q": "Founded when, really?", "answer": 1}          # option 1999 not in the passage
    dup_opts = GOOD | {"q": "Dup?", "options": ["1993", "1993", "2006", "1985"]}
    bad_cite = GOOD | {"q": "Cite 9?", "cite": 9}
    cuda = {"q": "What did Nvidia create in 2006?", "options": ["CUDA", "DirectX", "OpenGL", "Vulkan"], "answer": 0,
            "cite": "2", "quote": "CUDA is a parallel computing platform and programming model created by Nvidia in 2006",
            "why": "CUDA [2]."}
    out = check_quiz({"questions": [GOOD, bad_quote, wrong_answer, dup_opts, bad_cite, GOOD, cuda, "x"]}, TEXTS)
    assert out and [q["cite"] for q in out["questions"]] == [1, 2]
    assert out["dropped"] == 5            # 4 bad ones + the repeated question
    for q in out["questions"]:
        assert q["options"][q["answer"]] in ("1993", "CUDA") and q["quote"] in TEXTS[q["cite"]]
    assert out["questions"][1]["why"] == "CUDA."
    assert check_quiz({"questions": [GOOD]}, TEXTS) is None            # one question isn't a quiz
    assert check_quiz({}, TEXTS) is None and check_quiz({"questions": "no"}, TEXTS) is None


def test_distractors_are_plausible_and_distinct():
    d = distractors("1993", ["1993", "2006", "1999", "29,600"])
    assert len(d) == 3 and "1993" not in d and {"2006", "1999"} <= set(d)
    d = distractors("29,600", [])
    assert len(d) == 3 and all("," in x for x in d) and "29,600" not in d
    assert len(set(distractors("8.5", []))) == 3


def test_extractive_quiz_fill_in_the_blank():
    ans = "Nvidia was founded in 1993 by Jensen Huang [1]. It employs 29,600 people [1]. CUDA came in 2006 [2]. No cite 1234."
    out = extractive_quiz(ans, TEXTS)
    qs = out["questions"]
    assert len(qs) == 3 and all("____" in q["q"] for q in qs)
    assert [q["options"][q["answer"]] for q in qs] == ["1993", "29,600", "2006"]
    assert all(len(set(q["options"])) == 4 for q in qs)
    assert "1993" in qs[0]["quote"] and "29,600" in qs[1]["quote"]


def quiz_transport(reply):
    base = nim_transport().handler

    def handler(req: httpx.Request):
        if req.url.path.endswith("/chat/completions"):
            body = json.loads(req.content)
            if "multiple-choice quiz" in body["messages"][0]["content"]:
                return httpx.Response(200, json={"choices": [{"message": {"content": reply}}]})
        return base(req)
    return httpx.MockTransport(handler)


@pytest.mark.parametrize("reply,mode", [
    (json.dumps({"questions": [
        {"q": "When was Nvidia founded?", "options": ["1993", "1999", "2006", "1985"], "answer": 0, "cite": 1,
         "quote": "It was founded in 1993 by Jensen Huang", "why": "1993."},
        {"q": "Who co-founded Nvidia?", "options": ["Jensen Huang", "Lisa Su", "Bill Gates", "Elon Musk"], "answer": 0,
         "cite": 1, "quote": "founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem", "why": "x"},
        {"q": "Invented?", "options": ["a", "b", "c", "d"], "answer": 0, "cite": 1, "quote": "not in the source at all", "why": ""},
    ]}), "nvidia"),
    ("sorry, no JSON today", "extractive"),
])
def test_quiz_api(tmp_path, reply, mode):
    s = make_settings(tmp_path, key="nvapi-test")
    nv = NvidiaClient(s, client=httpx.AsyncClient(transport=quiz_transport(reply)))
    app.state.engine = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    app.state.store = ThreadStore(tmp_path / "t.db")
    with TestClient(app) as c:
        assert "quiz" in c.get("/api/health").json()["features"]
        assert '"type": "done"' in c.post("/api/search", json={"query": "When was Nvidia founded?", "focus": "wiki"}).text
        tid = c.get("/api/threads").json()[0]["id"]
        turn_id = c.get(f"/api/threads/{tid}").json()["turns"][0]["id"]
        r = c.post("/api/quiz", json={"turn_id": turn_id, "thread_id": tid})
        assert r.status_code == 200, r.text
        j = r.json()
        assert j["mode"] == mode and not j["cached"]
        for q in j["questions"]:
            assert 0 <= q["answer"] < len(q["options"]) and q["cite"] in {x["n"] for x in j["sources"]}
        if mode == "nvidia":
            assert len(j["questions"]) == 2 and j["dropped"] == 1 and j["model"]
            assert c.post("/api/quiz", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        else:
            assert j["note"] and j["model"] is None
            assert not c.post("/api/quiz", json={"turn_id": turn_id, "thread_id": tid}).json()["cached"]
        assert c.post("/api/quiz", json={"turn_id": 999, "thread_id": tid}).status_code == 404
        assert c.post("/api/quiz", json={"turn_id": turn_id, "thread_id": "other"}).status_code == 404
