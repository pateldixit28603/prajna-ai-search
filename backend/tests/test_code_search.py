import asyncio

from app.codeblocks import prose, segments, sub_prose
from app.evidence import build_evidence
from app.glassbox import cited_numbers
from app.lang import citations, restore_citations
from app.pipeline import FOCUS_MODES, AnswerEngine, is_code_question
from app.sources.base import Document
from app.sources.mdn import page_text, parse_search
from app.sources.stackoverflow import parse_so, so_text
from conftest import DOCS, FakeSource

ANSWER = """Use `list[::-1]` or `reversed()` to reverse a list [1].

```python
nums = [1, 2, 3]
print(nums[1])  # array index, not a citation [2]
```

The slice makes a copy, while `nums.reverse()` changes it in place [2]."""


def test_code_question_detection():
    yes = ["How do I reverse a list in Python?", "fix TypeError: undefined is not a function", "what does arr.map() do",
           "difference between let and var in JavaScript", "CSS flexbox center a div", "git undo last commit how"]
    no = ["What is the Taj Mahal?", "Who founded Nvidia?", "How did Chandrayaan-3 land?", "When was Java island formed"]
    assert all(is_code_question(q) for q in yes)
    assert not any(is_code_question(q) for q in no)
    assert FOCUS_MODES["code"]["sources"][:2] == ["mdn", "stackoverflow"]


def test_codeblocks_mask_code_but_keep_lines():
    code = [p for c, p in segments(ANSWER) if c]
    assert code[0] == "`list[::-1]`" and any(p.startswith("```python") and p.rstrip().endswith("```") for p in code)
    assert "".join(p for _, p in segments(ANSWER)) == ANSWER
    p = prose(ANSWER)
    assert p.count("\n") == ANSWER.count("\n") and "nums[1]" not in p and "[2]" in p
    assert citations(ANSWER) == {1: 1, 2: 1}
    assert cited_numbers(ANSWER) == {1, 2}
    assert sub_prose(r"\[2\]", "[9]", ANSWER).count("[9]") == 1          # only the prose one
    streaming = "Intro [1].\n```js\nconst a = b[3];"                        # unclosed fence while streaming
    assert citations(streaming) == {1: 1}


def test_translation_and_evidence_skip_code():
    tr = ANSWER.replace("The slice makes a copy", "El slice hace una copia").replace(" [2].", ".")
    fixed = restore_citations(ANSWER, tr, n_sources=2)
    assert "print(nums[1])" in fixed and fixed.rstrip().endswith("[2].")
    with_bad = restore_citations(ANSWER, ANSWER.replace("[1].", "[7]."), n_sources=2)
    assert "[7]" not in with_bad and "nums[1]" in with_bad                 # code index survives cleanup
    ev = build_evidence(ANSWER, {1: ["Use reversed() or a slice to reverse a list."], 2: ["The slice makes a copy."]})
    assert [(e["n"], e["k"]) for e in ev] == [(1, 0), (2, 0)]


def test_repair_citations_never_touches_code(online_nv):
    s, nv = online_nv
    eng = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS)})
    res = asyncio.run(eng.retrieve("Who founded Nvidia?", "wiki", []))
    text = "```python\nprint('Nvidia was founded in 1993 by Jensen Huang and others')\n```\nNvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem."
    out = eng.repair_citations(text, res)
    assert out.split("```")[1] == text.split("```")[1] and out.rstrip().endswith("].")


SO_Q = {"items": [
    {"question_id": 1, "title": "How to reverse a list in Python?", "link": "https://stackoverflow.com/q/1",
     "body": "<p>I have <code>a=[1,2]</code></p>", "accepted_answer_id": 11, "score": 50, "tags": ["python", "list"],
     "creation_date": 1300000000},
    {"question_id": 2, "title": "No accepted answer", "link": "https://stackoverflow.com/q/2", "body": "x"}]}
SO_A = {"items": [{"answer_id": 11, "score": 99, "creation_date": 1310000000,
                   "body": "<p>Use slicing:</p><pre><code>a[::-1]\nlist(reversed(a))\n</code></pre>"}]}


def test_stackoverflow_parse():
    docs = parse_so(SO_Q, SO_A)
    assert len(docs) == 1 and docs[0].source == "stackoverflow" and docs[0].url == "https://stackoverflow.com/q/1"
    assert "Accepted answer (score 99)" in docs[0].content and "a[::-1] ⏎ list(reversed(a))" in docs[0].content
    assert docs[0].published == "2011-07-07" and docs[0].extra["tags"] == ["python", "list"]
    assert so_text(None) == "" and "&" in so_text("<p>a &amp; b</p>")


def test_mdn_parse():
    hits = parse_search({"documents": [{"mdn_url": "/en-US/docs/Web/API/Fetch_API", "title": "Fetch API", "summary": "The Fetch API…"},
                                       {"title": "no url"}]})
    assert hits == [{"title": "Fetch API", "path": "/en-US/docs/Web/API/Fetch_API", "summary": "The Fetch API…"}]
    body = page_text({"doc": {"body": [
        {"type": "prose", "value": {"title": "Concepts", "content": "<p>Use <code>fetch()</code>.</p><pre>fetch(url)\n  .then(r =&gt; r.json())</pre>"}},
        {"type": "browser_compatibility", "value": {}}]}})
    assert body.startswith("Concepts: Use fetch()") and "r => r.json()" in body


def test_all_focus_adds_code_sources_for_code_questions(offline_nv):
    s, nv = offline_nv
    so = FakeSource("stackoverflow", [Document(title="Reverse a list", url="https://stackoverflow.com/q/1",
                                               content="Use a[::-1] to reverse a list in Python.", source="stackoverflow")])
    eng = AnswerEngine(s, nv, {"wikipedia": FakeSource("wikipedia", DOCS), "stackoverflow": so, "mdn": FakeSource("mdn", [])})
    res = asyncio.run(eng.retrieve("How do I reverse a list in Python?", "all", []))
    assert res.trace["search"]["code"] and any(d.source == "stackoverflow" for d in res.sources)
    res = asyncio.run(eng.retrieve("Who founded Nvidia?", "all", []))
    assert not res.trace["search"]["code"] and all(d.source != "stackoverflow" for d in res.sources)
