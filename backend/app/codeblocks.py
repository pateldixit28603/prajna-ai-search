"""Code-aware text helpers: `[1]` inside a code block is array indexing, not a citation.

Answers to programming questions contain fenced code blocks and `inline code`. Everything that reads or
writes [n] citations (citation repair, evidence, translation checks, Glass box) works on the prose only,
and the UI skips code the same way, so citation numbering stays identical on both sides.
"""
from __future__ import annotations

import re

# a fenced block (``` or ~~~, closed or still streaming to the end) or an inline code span
CODE = re.compile(r"(^|\n)[ \t]*(```|~~~)[^\n]*\n.*?(?:\n[ \t]*\2[ \t]*(?=\n|$)|$)|`[^`\n]+`", re.S)


def segments(text: str) -> list[tuple[bool, str]]:
    """[(is_code, piece), ...] covering the whole text in order."""
    out, pos = [], 0
    for m in CODE.finditer(text or ""):
        start = m.start() + len(m.group(1) or "")
        if start > pos:
            out.append((False, text[pos:start]))
        out.append((True, text[start:m.end()]))
        pos = m.end()
    if pos < len(text or ""):
        out.append((False, text[pos:]))
    return out


def prose(text: str) -> str:
    """The text with every code block / span blanked out (newlines kept, so line structure survives)."""
    return "".join(p if not c else re.sub(r"[^\n]", " ", p) for c, p in segments(text))


def sub_prose(pattern, repl, text: str) -> str:
    """re.sub applied to prose segments only; code is left untouched."""
    rx = re.compile(pattern) if isinstance(pattern, str) else pattern
    return "".join(p if c else rx.sub(repl, p) for c, p in segments(text))
