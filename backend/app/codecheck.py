"""Code review: paste code, get an explanation and a bug list where every claim is checked against the code.

What makes it different from pasting code into a chatbot:

  1. Real checks run first, in code. Python is parsed with the real Python parser (`ast`), so a syntax
     error comes with its exact line and column, and AST rules catch classic bugs (mutable default
     arguments, `is` with a literal, an `assert` on a tuple, bare `except:`, `eval`, `shell=True`, unused
     imports…). JavaScript / TypeScript get rule checks (`==`, `var`, `innerHTML`, `eval`, …), every
     brace-language gets a bracket-balance check, and every language is scanned for hard-coded secrets.
     Each rule links to the official documentation (docs.python.org, PEP 8, MDN).
  2. NVIDIA Nemotron explains the code and reviews it, but every finding has to quote the exact code it is
     about. Prajna looks that quote up: a finding whose quote is on the stated line is *verified*, one whose
     line number was wrong is moved to the line the quote is really on, and one quoting code that isn't
     there is dropped (and counted), so you never chase a bug on a line that doesn't exist.
  3. The suggested fix is checked before you see it: re-parsed (Python) or bracket-checked, the static
     rules run again on it ("3 issues before → 0 after"), and it is shown as a line diff.

If NVIDIA is unavailable, the static checks still run and the page says the AI review is missing.
"""
from __future__ import annotations

import ast
import asyncio
import difflib
import json
import logging
import re
import time

log = logging.getLogger("prajna.codecheck")

MAX_CHARS = 16000
MAX_LINES = 400
MAX_FINDINGS = 12
SEVERITIES = ("bug", "security", "performance", "style")
LANGS = {
    "auto": "Auto-detect", "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript",
    "java": "Java", "c": "C", "cpp": "C++", "go": "Go", "rust": "Rust", "html": "HTML", "css": "CSS",
    "sql": "SQL", "other": "Other",
}
BRACE_LANGS = {"javascript", "typescript", "java", "c", "cpp", "go", "rust", "css"}

DOCS = {
    "syntax": "https://docs.python.org/3/reference/lexical_analysis.html",
    "mutable-default": "https://docs.python.org/3/tutorial/controlflow.html#default-argument-values",
    "bare-except": "https://docs.python.org/3/tutorial/errors.html#handling-exceptions",
    "swallowed-exception": "https://docs.python.org/3/tutorial/errors.html#handling-exceptions",
    "none-compare": "https://peps.python.org/pep-0008/#programming-recommendations",
    "is-literal": "https://docs.python.org/3/reference/expressions.html#is-not",
    "assert-tuple": "https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement",
    "eval": "https://docs.python.org/3/library/functions.html#eval",
    "shell-true": "https://docs.python.org/3/library/subprocess.html#security-considerations",
    "unused-import": "https://peps.python.org/pep-0008/#imports",
    "fstring-no-field": "https://docs.python.org/3/reference/lexical_analysis.html#f-strings",
    "shadow-builtin": "https://docs.python.org/3/library/functions.html",
    "loose-equality": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Equality_comparisons_and_sameness",
    "var": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/let",
    "js-eval": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/eval#never_use_direct_eval!",
    "inner-html": "https://developer.mozilla.org/en-US/docs/Web/API/Element/innerHTML#security_considerations",
    "document-write": "https://developer.mozilla.org/en-US/docs/Web/API/Document/write",
    "string-timer": "https://developer.mozilla.org/en-US/docs/Web/API/Window/setTimeout#passing_string_literals",
    "brackets": "",
    "secret": "https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/",
}

REVIEW_SYSTEM = """You are a senior code reviewer. You get a code file with line numbers ("12| code").
Do three things:
1. "summary": 2-3 plain sentences on what the code does.
2. "walkthrough": 2-6 steps that explain the code in order, each for a line range like "1-8".
3. "findings": real problems only (bugs, security holes, performance traps, important style issues), at most 8,
   most serious first. For each: "line" (number), "quote" (the EXACT code text from that line, copied
   character for character, without the line-number prefix), "severity" (bug | security | performance | style),
   "title" (max 10 words), "why" (1-2 sentences), "fix" (1 sentence). If the code is fine, return no findings.
   Never report a problem you cannot point to with an exact quote.
Reply with ONE ```json block: {"language": "...", "summary": "...", "walkthrough": [{"lines": "1-8", "text": "..."}],
"findings": [{"line": 3, "quote": "...", "severity": "bug", "title": "...", "why": "...", "fix": "..."}]}
Then, ONLY if there are findings, ONE more fenced code block with the COMPLETE corrected file (all lines, no
line numbers, no "..." placeholders), changing only what the findings need. All text in English."""


# --------------------------------------------------------------- language
def detect_language(code: str, filename: str = "") -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    by_ext = {"py": "python", "js": "javascript", "mjs": "javascript", "jsx": "javascript", "ts": "typescript",
              "tsx": "typescript", "java": "java", "c": "c", "h": "c", "cpp": "cpp", "cc": "cpp", "hpp": "cpp",
              "go": "go", "rs": "rust", "html": "html", "htm": "html", "css": "css", "sql": "sql"}
    if ext in by_ext:
        return by_ext[ext]
    t = code
    if re.search(r"^\s*<(!doctype|html|div|body|head)\b", t, re.I | re.M):
        return "html"
    if re.search(r"^\s*(def |class \w+(\(.*\))?:|import \w+$|from [\w.]+ import |if __name__ ==)", t, re.M):
        return "python"
    if re.search(r"^\s*package main\b|\bfunc \w+\(.*\)\s*.*\{|:= ", t, re.M):
        return "go"
    if re.search(r"\bfn \w+\(|\blet mut\b|\bimpl\b.*\{|println!\(", t):
        return "rust"
    if re.search(r"#include\s*<", t):
        return "cpp" if re.search(r"\bstd::|#include\s*<(iostream|vector|string)>|\bcout\b", t) else "c"
    if re.search(r"\bpublic (static )?(class|void)\b|System\.out\.print", t):
        return "java"
    if re.search(r"^\s*(select|insert|update|delete|create table)\b", t, re.I | re.M):
        return "sql"
    if re.search(r":\s*(string|number|boolean|any)\b|\binterface \w+\s*\{|\btype \w+\s*=", t):
        return "typescript"
    if re.search(r"\b(const|let|var) \w+\s*=|\bfunction\b|=>|console\.log|document\.", t):
        return "javascript"
    if re.search(r"^[.#]?[\w-]+\s*\{[^}]*:[^}]*\}", t, re.M):
        return "css"
    if re.search(r"^\s*(def|print|for .+ in .+:|while .+:|if .+:)", t, re.M):
        return "python"
    return "other"


# ------------------------------------------------------------ static rules
def _f(line: int, rule: str, severity: str, title: str, why: str, col: int | None = None) -> dict:
    return {"line": line, "col": col, "rule": rule, "severity": severity, "title": title, "why": why,
            "doc": DOCS.get(rule, "")}


_BUILTINS = {"list", "dict", "str", "id", "input", "type", "max", "min", "sum", "len", "filter", "map", "set",
             "object", "range", "file", "format", "hash", "next", "iter", "all", "any", "open", "vars", "dir"}


def python_checks(code: str) -> tuple[list[dict], dict]:
    """Real parser + AST rules. Returns (findings, parser result)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        line = e.lineno or 1
        msg = (e.msg or "invalid syntax").rstrip(".")
        return ([_f(line, "syntax", "bug", f"Syntax error: {msg}",
                    "Python cannot run this file until this is fixed. The line and column come from Python's own parser.",
                    e.offset)],
                {"name": "Python parser (ast)", "ok": False, "detail": f"line {line}: {msg}"})
    out: list[dict] = []
    imported: dict[str, int] = {}
    used: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                if isinstance(d, (ast.List, ast.Dict, ast.Set)) or (
                        isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id in ("list", "dict", "set")):
                    out.append(_f(d.lineno, "mutable-default", "bug", "Mutable default argument",
                                  "The default list/dict/set is created once and shared by every call, so values leak "
                                  "between calls. Use None and create it inside the function."))
        elif isinstance(node, ast.ExceptHandler):
            if node.type is None:
                out.append(_f(node.lineno, "bare-except", "bug", "Bare except catches everything",
                              "`except:` also catches KeyboardInterrupt and SystemExit and hides real errors. "
                              "Catch the specific exception you expect."))
            elif len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                out.append(_f(node.lineno, "swallowed-exception", "style", "Exception silently ignored",
                              "The error is caught and thrown away, so failures become invisible. Log it or handle it."))
        elif isinstance(node, ast.Compare):
            for op, right in zip(node.ops, node.comparators):
                left_none = isinstance(node.left, ast.Constant) and node.left.value is None
                if isinstance(op, (ast.Eq, ast.NotEq)) and (
                        (isinstance(right, ast.Constant) and right.value is None) or left_none):
                    out.append(_f(node.lineno, "none-compare", "style", "Compare with None using `is`",
                                  "`== None` can be fooled by objects that override `==`. PEP 8 says use `is None` / `is not None`."))
                if isinstance(op, (ast.Is, ast.IsNot)) and isinstance(right, ast.Constant) and \
                        isinstance(right.value, (str, bytes, int, float)) and not isinstance(right.value, bool):
                    out.append(_f(node.lineno, "is-literal", "bug", "`is` used to compare with a literal",
                                  "`is` checks identity, not equality, so the result depends on interpreter caching. Use `==`."))
        elif isinstance(node, ast.Assert) and isinstance(node.test, ast.Tuple) and node.test.elts:
            out.append(_f(node.lineno, "assert-tuple", "bug", "assert on a tuple is always true",
                          "`assert (x, \"msg\")` asserts a non-empty tuple, which never fails. Write `assert x, \"msg\"`."))
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name) and fn.id in ("eval", "exec"):
                out.append(_f(node.lineno, "eval", "security", f"`{fn.id}()` runs arbitrary code",
                              "If any part of the input comes from a user, they can run any code. Use ast.literal_eval, "
                              "json.loads or explicit parsing."))
            for kw in node.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    out.append(_f(node.lineno, "shell-true", "security", "Command run with shell=True",
                                  "With shell=True, user input in the command can inject extra shell commands. "
                                  "Pass a list of arguments instead."))
        elif isinstance(node, ast.JoinedStr) and not any(isinstance(v, ast.FormattedValue) for v in node.values):
            out.append(_f(node.lineno, "fstring-no-field", "style", "f-string without any {field}",
                          "The `f` prefix does nothing here; maybe a variable was meant to be inserted."))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                if a.name == "*":
                    continue
                name = (a.asname or a.name).split(".")[0]
                imported.setdefault(name, node.lineno)
        elif isinstance(node, ast.Name):
            used.add(node.id)
            if isinstance(node.ctx, ast.Store) and node.id in _BUILTINS:
                out.append(_f(node.lineno, "shadow-builtin", "style", f"Variable shadows built-in `{node.id}`",
                              f"After this line `{node.id}(...)` no longer works in this scope. Pick another name."))
        elif isinstance(node, ast.arg) and node.arg in _BUILTINS:
            out.append(_f(node.lineno, "shadow-builtin", "style", f"Parameter shadows built-in `{node.arg}`",
                          f"Inside the function `{node.arg}(...)` no longer works. Pick another name."))
    exported = set(re.findall(r"[\"'](\w+)[\"']", code.split("__all__", 1)[1][:2000])) if "__all__" in code else set()
    if "__future__" not in imported:
        for name, line in imported.items():
            if name not in used and name not in exported and not name.startswith("_"):
                out.append(_f(line, "unused-import", "style", f"`{name}` is imported but never used",
                              "Unused imports slow start-up and hide which dependencies the file really needs."))
    return out, {"name": "Python parser (ast)", "ok": True, "detail": "parses without errors"}


_JS_RULES = [
    (re.compile(r"[^=!<>]==(?!=)|!=(?!=)"), "loose-equality", "bug", "Loose equality (== / !=)",
     "`==` converts types first, so `'0' == 0` and `null == undefined` are true. Use `===` / `!==`."),
    (re.compile(r"(^|[;{(\s])var\s+\w"), "var", "style", "`var` is function-scoped",
     "`var` ignores block scope and is hoisted, a common source of bugs in loops. Use `let` or `const`."),
    (re.compile(r"(?<![\w.])eval\s*\(|new\s+Function\s*\("), "js-eval", "security", "eval() / new Function() runs arbitrary code",
     "Any user input reaching it can run code in your page. Parse data with JSON.parse instead."),
    (re.compile(r"\.(?:innerHTML|outerHTML)\s*\+?=(?!=)\s*(?=\S)(?!(?:\"\"|''|``)\s*;?\s*$)"), "inner-html", "security", "innerHTML set from a value",
     "Text that contains HTML will be parsed and can run scripts (XSS). Use textContent, or sanitize first."),
    (re.compile(r"document\.write(?:ln)?\s*\("), "document-write", "performance", "document.write()",
     "It blocks page parsing and wipes the page if called after load. Build elements with the DOM instead."),
    (re.compile(r"set(?:Timeout|Interval)\s*\(\s*[\"'`]"), "string-timer", "security", "Timer with a code string",
     "A string argument is evaluated like eval(). Pass a function instead."),
]


def _strip_js_line(line: str) -> str:
    """Blank out string contents and // comments so rules don't match inside them (one-line heuristic)."""
    line = re.sub(r"(\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)", lambda m: m.group(0)[0] * 2, line)
    return re.sub(r"//.*$", "", line)


def js_checks(code: str) -> list[dict]:
    out: list[dict] = []
    in_block = False
    for i, raw in enumerate(code.splitlines(), 1):
        line = raw
        if in_block:
            if "*/" not in line:
                continue
            line, in_block = line.split("*/", 1)[1], False
        line = re.sub(r"/\*.*?\*/", "", line)
        if "/*" in line:
            line, in_block = line.split("/*", 1)[0], True
        code_part = _strip_js_line(line)
        for rx, rule, sev, title, why in _JS_RULES:
            target = line if rule == "string-timer" else code_part
            if rx.search(target):
                out.append(_f(i, rule, sev, title, why))
    return out


_PAIRS = {")": "(", "]": "[", "}": "{"}


def bracket_check(code: str, lang: str) -> tuple[list[dict], dict]:
    """Bracket balance outside strings and comments (C-like languages). Exact line of the first problem."""
    stack: list[tuple[str, int]] = []
    i, line, n = 0, 1, len(code)
    while i < n:
        ch = code[i]
        if ch == "\n":
            line += 1
        elif ch in "\"'`" and not (lang == "rust" and ch == "'"):      # Rust lifetimes use a lone '
            q, i = ch, i + 1
            while i < n and code[i] != q:
                if code[i] == "\\":
                    i += 1
                elif code[i] == "\n":
                    line += 1
                    if q != "`":
                        break
                i += 1
        elif code.startswith("//", i) and lang != "css":
            while i < n and code[i] != "\n":
                i += 1
            continue
        elif code.startswith("/*", i):
            end = code.find("*/", i + 2)
            end = n if end == -1 else end + 2
            line += code.count("\n", i, end)
            i = end
            continue
        elif ch in "([{":
            stack.append((ch, line))
        elif ch in ")]}":
            if not stack or stack[-1][0] != _PAIRS[ch]:
                f = _f(line, "brackets", "bug", f"Unexpected `{ch}`",
                       "This closing bracket has no matching opening bracket, so the file won't compile."
                       + (f" The last open bracket is `{stack[-1][0]}` from line {stack[-1][1]}." if stack else ""))
                return [f], {"name": "Bracket balance", "ok": False, "detail": f"line {line}: unexpected {ch}"}
            stack.pop()
        i += 1
    if stack:
        ch, at = stack[-1]
        f = _f(at, "brackets", "bug", f"`{ch}` is never closed",
               f"The bracket opened on line {at} has no matching close before the end of the file.")
        return [f], {"name": "Bracket balance", "ok": False, "detail": f"line {at}: {ch} never closed"}
    return [], {"name": "Bracket balance", "ok": True, "detail": "all brackets match"}


_SECRET = re.compile(
    r"(nvapi-[\w-]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|xox[bp]-[\w-]{10,}"
    r"|(?:api[_-]?key|secret|passwd|password|token)[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}[\"'])", re.I)


def secret_checks(code: str) -> list[dict]:
    out = []
    for i, line in enumerate(code.splitlines(), 1):
        m = _SECRET.search(line)
        if m and not re.search(r"(example|placeholder|your[_-]?|xxx|\*\*\*|<.*>|getenv|environ)", m.group(0), re.I):
            out.append(_f(i, "secret", "security", "Hard-coded secret",
                          "A key or password in source code ends up in git history and logs. Load it from an "
                          "environment variable and rotate this one."))
    return out


def static_checks(code: str, lang: str) -> tuple[list[dict], dict | None]:
    """All deterministic checks for a language. Returns (findings, parser/bracket result or None)."""
    parser = None
    found: list[dict] = []
    if lang == "python":
        found, parser = python_checks(code)
    elif lang in BRACE_LANGS:
        found, parser = bracket_check(code, lang)
        if lang in ("javascript", "typescript"):
            found += js_checks(code)
    found += secret_checks(code)
    seen, out = set(), []
    for f in sorted(found, key=lambda f: (f["line"], f["rule"])):
        key = (f["line"], f["rule"])
        if key not in seen:
            seen.add(key)
            out.append(f | {"by": ["static"], "status": "verified"})
    return out, parser


# ----------------------------------------------------------- model output
def numbered(code: str) -> str:
    lines = code.splitlines()
    w = len(str(len(lines)))
    return "\n".join(f"{i:>{w}}| {l}" for i, l in enumerate(lines, 1))


_FENCE = re.compile(r"```([\w+#-]*)[ \t]*\n(.*?)(?:```|\Z)", re.S)


def parse_review(raw: str) -> tuple[dict, str]:
    """Model reply -> (json dict, fixed code or ""). Tolerates a missing fence or extra prose."""
    data: dict = {}
    fixed = ""
    blocks = _FENCE.findall(raw or "")
    for tag, body in blocks:
        if not data and (tag.lower() == "json" or body.lstrip().startswith("{")):
            try:
                data = json.loads(body.strip())
                continue
            except json.JSONDecodeError:
                m = re.search(r"\{.*\}", body, re.S)
                try:
                    data = json.loads(m.group(0)) if m else {}
                    continue
                except json.JSONDecodeError:
                    pass
        elif data and not fixed:
            fixed = body.rstrip("\n")
    if not data:
        m = re.search(r"\{.*\}", raw or "", re.S)
        if m:
            try:
                data = json.loads(m.group(0))
            except json.JSONDecodeError:
                data = {}
    return (data if isinstance(data, dict) else {}), fixed


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def locate(quote: str, stated: int, lines: list[str]) -> tuple[int | None, str]:
    """Where is the quoted code really? -> (line, status): verified | moved | line-only | not-found."""
    qlines = [re.sub(r"^\s*\d+\|\s?", "", l) for l in (quote or "").split("\n")]   # tolerate copied "12| " prefixes
    qlines = [l for l in qlines if l.strip()]
    q = _norm(" ".join(qlines))
    n = len(lines)
    if not q:
        return (stated, "line-only") if 1 <= stated <= n else (None, "not-found")
    if len(qlines) > 1:      # a quote spanning lines: match the joined text, starting line = the finding's line
        span = len(qlines)
        hits = [i for i in range(1, n + 1) if q in _norm(" ".join(lines[i - 1:i - 1 + span]))]
    else:
        hits = [i for i, l in enumerate(lines, 1) if q in _norm(l)]
    if not hits:
        return None, "not-found"
    if stated in hits:
        return stated, "verified"
    best = min(hits, key=lambda i: abs(i - stated))
    return best, "moved"


def clean_findings(items, lines: list[str]) -> tuple[list[dict], list[dict]]:
    """Model findings -> (kept, dropped). Every kept finding is pinned to a line that really holds its code."""
    kept, dropped = [], []
    for f in items if isinstance(items, list) else []:
        if not isinstance(f, dict):
            continue
        title = _norm(str(f.get("title") or ""))[:120]
        if not title:
            continue
        try:
            stated = int(str(f.get("line") or 0).split("-")[0])
        except ValueError:
            stated = 0
        line, status = locate(str(f.get("quote") or ""), stated, lines)
        sev = str(f.get("severity") or "").lower().strip()
        sev = sev if sev in SEVERITIES else "bug"
        item = {"line": line, "stated_line": stated, "quote": str(f.get("quote") or "").strip()[:300],
                "severity": sev, "title": title, "why": _norm(str(f.get("why") or ""))[:500],
                "fix": _norm(str(f.get("fix") or ""))[:400], "status": status, "by": ["nemotron"], "rule": None, "doc": ""}
        (dropped if status == "not-found" else kept).append(item)
        if len(kept) >= MAX_FINDINGS:
            break
    return kept, dropped


def merge(model: list[dict], static: list[dict]) -> list[dict]:
    """One list, most serious first, then by line. A model finding on the same line as a static one is marked confirmed by both."""
    out = [dict(f) for f in model]
    for s in static:
        twin = next((m for m in out if m["line"] == s["line"] and "static" not in m["by"]), None)
        if twin:
            twin["by"] = ["nemotron", "static"]
            twin["rule"], twin["doc"] = s["rule"], s["doc"]
            if s["severity"] in ("bug", "security") and twin["severity"] == "style":
                twin["severity"] = s["severity"]
        else:
            out.append(dict(s))
    order = {s: i for i, s in enumerate(SEVERITIES)}
    return sorted(out, key=lambda f: (order.get(f["severity"], 9), f["line"] or 0))


def walkthrough(items, n_lines: int) -> list[dict]:
    out = []
    for w in items if isinstance(items, list) else []:
        if not isinstance(w, dict) or not str(w.get("text") or "").strip():
            continue
        nums = [int(x) for x in re.findall(r"\d+", str(w.get("lines") or ""))[:2]]
        if not nums:
            continue
        a, b = nums[0], nums[-1]
        a, b = max(1, min(a, b)), min(n_lines, max(a, b))
        if a > n_lines:
            continue
        out.append({"from": a, "to": b, "text": _norm(str(w["text"]))[:500]})
    return out[:8]


def diff_rows(before: str, after: str, limit: int = 400) -> list[dict]:
    rows = []
    for d in difflib.unified_diff(before.splitlines(), after.splitlines(), lineterm="", n=2):
        if d.startswith(("---", "+++")):
            continue
        kind = "hunk" if d.startswith("@@") else "add" if d.startswith("+") else "del" if d.startswith("-") else "ctx"
        rows.append({"type": kind, "text": d if kind == "hunk" else d[1:]})
        if len(rows) >= limit:
            break
    return rows


def check_fix(code: str, fixed: str, lang: str, static_before: list[dict]) -> dict | None:
    """Is the suggested fix complete, does it parse, and does it clear the static issues?"""
    fixed = fixed.strip("\n")
    if not fixed.strip() or _norm(fixed) == _norm(code):
        return None
    after, parser = static_checks(fixed, lang)
    n_before, n_after = len(code.splitlines()), len(fixed.splitlines())
    partial = n_after < max(3, int(n_before * 0.6)) or bool(re.search(r"^\s*(#|//)?\s*\.\.\.\s*(rest|same|unchanged)", fixed, re.I | re.M))
    rows = diff_rows(code, fixed)
    return {"code": fixed, "parser": parser, "static_before": len(static_before), "static_after": len(after),
            "remaining": [f["title"] for f in after][:6], "partial": partial,
            "added": sum(r["type"] == "add" for r in rows), "removed": sum(r["type"] == "del" for r in rows),
            "diff": rows}


_SEV_WORDS = {"bug": ("bug", "bugs"), "security": ("security risk", "security risks"),
              "performance": ("performance issue", "performance issues"), "style": ("style issue", "style issues")}


def headline(findings: list[dict], parser: dict | None) -> str:
    if not findings:
        return "No problems found" + (" · parses cleanly" if parser and parser["ok"] else "")
    parts = []
    for sev in SEVERITIES:
        n = sum(f["severity"] == sev for f in findings)
        if n:
            parts.append(f"{n} {_SEV_WORDS[sev][n != 1]}")
    total = len(findings)
    return f"{total} issue{'s' if total != 1 else ''} found: " + ", ".join(parts)


# ----------------------------------------------------------------- review
async def review(engine, code: str, language: str = "auto", filename: str = "") -> dict:
    t0 = time.perf_counter()
    code = code.replace("\r\n", "\n").rstrip()
    lines = code.splitlines()
    lang = language if language in LANGS and language != "auto" else detect_language(code, filename)
    static, parser = static_checks(code, lang)
    t_static = time.perf_counter() - t0

    data, fixed, model = {}, "", ""
    s = engine.s
    t1 = time.perf_counter()
    if engine.nv.enabled:
        chain: list[str] = []
        for m in (s.code_model, s.llm_model, s.llm_backup_model):
            if m and m not in chain:
                chain.append(m)
        user = f"LANGUAGE: {LANGS.get(lang, lang)}\n\nCODE:\n{numbered(code)}"
        for m in chain:
            try:
                raw = await asyncio.wait_for(engine.nv.chat(
                    [{"role": "system", "content": REVIEW_SYSTEM}, {"role": "user", "content": user}],
                    model=m, temperature=0.1, max_tokens=5000), timeout=75)
            except Exception as e:
                log.warning("code review failed on %s: %r", m, e)
                continue
            data, fixed = parse_review(raw)
            if data.get("summary") or isinstance(data.get("findings"), list):
                model = m
                break
            log.warning("code review reply unusable on %s: %.200s", m, raw)
            data, fixed = {}, ""
    t_model = time.perf_counter() - t1

    kept, dropped = clean_findings(data.get("findings"), lines) if model else ([], [])
    findings = merge(kept, static)
    fix = check_fix(code, fixed, lang, static) if model and fixed else None
    if model:
        note = ""
    elif engine.nv.enabled:
        note = "NVIDIA Nemotron did not return a usable review just now, so only the static checks ran. Try again in a moment."
    else:
        note = "NVIDIA is unavailable right now, so this shows only the static checks (parser and rules). Try again later for the full AI review."
    counts = {sv: sum(f["severity"] == sv for f in findings) for sv in SEVERITIES}
    return {
        "language": lang, "language_label": LANGS.get(lang, lang), "lines": len(lines), "chars": len(code),
        "summary": _norm(str(data.get("summary") or ""))[:800], "walkthrough": walkthrough(data.get("walkthrough"), len(lines)),
        "findings": findings, "dropped": [{"title": d["title"], "quote": d["quote"], "stated_line": d["stated_line"]} for d in dropped],
        "counts": counts, "headline": headline(findings, parser), "parser": parser,
        "verified": {"pinned": sum(f["status"] in ("verified", "moved") for f in kept), "moved": sum(f["status"] == "moved" for f in kept),
                     "dropped": len(dropped), "model_total": len(kept) + len(dropped),
                     "confirmed": sum(len(f["by"]) == 2 for f in findings), "static": len(static)},
        "fix": fix, "nvidia": bool(model), "model": model or None, "note": note,
        "timings": {"static": round(t_static, 3), "model": round(t_model, 2), "total": round(time.perf_counter() - t0, 2)},
    }
