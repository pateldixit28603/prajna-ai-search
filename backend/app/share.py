"""Share & export: a permalink that carries the whole answer, signed so readers can tell if it was edited.

Render's free plan has no persistent disk, so a link that points at a stored row would break after the
next deploy or restart. Instead the server turns a stored answer into a compact *snapshot* (question,
answer, numbered sources with their passages, which NVIDIA model did which step, what was checked and
when), and the browser compresses it into the link itself (`/#s=...`). Nothing is stored for sharing.

Each snapshot is signed with HMAC-SHA256 using a server secret (`SHARE_SECRET`, or one derived from the
NVIDIA key). Anyone who opens the link can ask the server to check the signature: *verified* means the
question, answer and sources are exactly what Prajna produced; any edit to the link breaks it.

`to_markdown` exports the same snapshot as Markdown with every citation linked to its source.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import re
import time
from datetime import datetime, timezone

from .codeblocks import prose, sub_prose

VERSION = 1
SNIPPET_CHARS = 240
MAX_ANSWER_CHARS = 12000
_CITE = re.compile(r"\[(\d{1,2})\](?!\()")
_SENT = re.compile(r"(?<=[.!?。！？])\s+|\n+")
_DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?")


def signing_key(share_secret: str = "", nvidia_key: str = "") -> bytes | None:
    """The HMAC key: SHARE_SECRET if set, else derived from the NVIDIA key (never the key itself)."""
    if share_secret:
        return hashlib.sha256(("prajna-share|" + share_secret).encode()).digest()
    if nvidia_key:
        return hashlib.sha256(("prajna-share-from-nvidia|" + nvidia_key).encode()).digest()
    return None


def _canonical(snap: dict) -> bytes:
    body = {k: v for k, v in snap.items() if k != "sig"}
    return json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def sign(snap: dict, key: bytes | None) -> dict:
    if not key:
        return {k: v for k, v in snap.items() if k != "sig"}
    mac = hmac.new(key, _canonical(snap), hashlib.sha256).digest()[:18]
    return snap | {"sig": base64.urlsafe_b64encode(mac).decode().rstrip("=")}


def verify(snap: dict, key: bytes | None) -> str:
    """'verified' | 'modified' (signature doesn't match) | 'unsigned' (no signature) | 'unknown' (no key here)."""
    sig = snap.get("sig") if isinstance(snap, dict) else None
    if not sig or not isinstance(sig, str):
        return "unsigned"
    if not key:
        return "unknown"
    want = sign(snap, key)["sig"]
    return "verified" if hmac.compare_digest(want, sig) else "modified"


def _date(value) -> str | None:
    m = _DATE.match(str(value or "").strip())
    return m.group(0) if m else None


def citation_stats(answer: str, n_sources: int) -> dict:
    """How much of the answer is cited: sentences with a valid [n], out-of-range citations, sources used."""
    text = prose(answer or "")
    sentences = []
    for line in text.split("\n"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("|"):
            continue
        for s in _SENT.split(line):
            s = s.strip(" -*>")
            if len(re.findall(r"\w+", s)) >= 5:
                sentences.append(s)
    cited = [s for s in sentences if any(1 <= int(n) <= n_sources for n in _CITE.findall(s))]
    nums = [int(n) for n in _CITE.findall(text)]
    return {"sentences": len(sentences), "cited": len(cited),
            "sources_used": len({n for n in nums if 1 <= n <= n_sources}),
            "invalid": sum(1 for n in nums if not 1 <= n <= n_sources)}


def _models(trace: dict | None) -> list[dict]:
    out = []
    for st in (trace or {}).get("stages", []):
        if st.get("kind") == "nvidia" and st.get("model") and st.get("status") not in ("skipped", "fallback", "extractive"):
            out.append({"step": st.get("title", ""), "model": st["model"],
                        **({"backup": True} if st.get("status") == "backup" else {})})
    return out


def build_snapshot(turn: dict, lang: str | None = None, *, now: float | None = None) -> dict:
    """A compact, JSON-safe snapshot of a stored answer turn, in `lang` when a translation is cached."""
    meta = turn.get("meta") or {}
    orig = meta.get("lang") or "en"
    translations = meta.get("translations") or {}
    shown = lang if lang and (lang == orig or lang in translations) else orig
    answer = (translations.get(shown) if shown != orig else turn.get("answer")) or turn.get("answer") or ""
    sources = turn.get("sources") or []
    src = []
    for s in sources:
        item = {"n": int(s.get("n", len(src) + 1)), "t": str(s.get("title", ""))[:200],
                "u": str(s.get("url", ""))[:500], "site": str(s.get("domain", ""))[:80],
                "kind": str(s.get("source", ""))[:30]}
        d = _date(s.get("published"))
        if d:
            item["d"] = d
        snip = re.sub(r"\s+", " ", str(s.get("snippet") or "")).strip()
        if snip:
            item["x"] = snip[:SNIPPET_CHARS] + ("…" if len(snip) > SNIPPET_CHARS else "")
        src.append(item)
    stats = citation_stats(answer, len(src))
    checks: dict = {"cited": stats["cited"], "sentences": stats["sentences"], "sources_used": stats["sources_used"],
                    "evidence": len(meta.get("evidence") or [])}
    ag = meta.get("agreement")
    if isinstance(ag, dict) and ag.get("counts"):
        c = ag["counts"]
        checks["agreement"] = {"claims": sum(c.values()), "disputed": c.get("disputed", 0) + c.get("contradicted", 0),
                               "score": ag.get("agreement")}
    facts = meta.get("facts")
    if isinstance(facts, dict) and facts.get("entity") and facts.get("check"):
        checks["facts"] = {"entity": facts["entity"].get("label"), "match": facts["check"].get("match", 0),
                           "differs": facts["check"].get("differs", 0)}
    created = turn.get("created_at") or now or time.time()
    snap = {
        "v": VERSION,
        "q": str(turn.get("question", ""))[:500],
        "a": answer[:MAX_ANSWER_CHARS],
        "lang": shown,
        "at": datetime.fromtimestamp(float(created), tz=timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "focus": meta.get("focus", "all"),
        "src": src,
        "models": _models(meta.get("trace")),
        "checks": checks,
        "nvidia": bool(meta.get("nvidia")),
    }
    if shown != orig:
        snap["orig"] = orig
    if meta.get("total") is not None:
        snap["secs"] = round(float(meta["total"]), 1)
    return snap


def valid_snapshot(snap) -> bool:
    return (isinstance(snap, dict) and snap.get("v") == VERSION and isinstance(snap.get("q"), str)
            and isinstance(snap.get("a"), str) and isinstance(snap.get("src"), list))


def _safe_url(u: str) -> str:
    return u if re.match(r"^https?://", u or "") else ""


def to_markdown(snap: dict, link: str = "") -> str:
    """The answer as Markdown: citations become links to their sources, then a numbered source list."""
    by_n = {s.get("n"): s for s in snap.get("src", []) if isinstance(s, dict)}

    def cite(m: re.Match) -> str:
        s = by_n.get(int(m.group(1)))
        url = _safe_url((s or {}).get("u", ""))
        return f"[[{m.group(1)}]]({url})" if url else m.group(0)

    models = snap.get("models") or []
    writer = next((m["model"] for m in models if m.get("step") == "Write answer"), None)
    date = (snap.get("at") or "")[:10]
    head = [f"Answered by Prajna on {date}" if date else "Answered by Prajna"]
    if writer:
        head.append(f"written by NVIDIA {writer}")
    head.append(f"from {len(by_n)} open source{'s' if len(by_n) != 1 else ''}")
    lines = [f"# {snap.get('q', '').strip()}", "", "> " + " · ".join(head), "",
             sub_prose(_CITE, cite, snap.get("a", "").strip()), "", "## Sources", ""]
    for n in sorted(by_n):
        s = by_n[n]
        title = (s.get("t") or s.get("site") or "Source").replace("[", "(").replace("]", ")")
        bits = [b for b in (s.get("site"), s.get("d")) if b]
        url = _safe_url(s.get("u", ""))
        lines.append(f"{n}. [{title}]({url})" + (f" — {' · '.join(bits)}" if bits else "") if url
                     else f"{n}. {title}" + (f" — {' · '.join(bits)}" if bits else ""))
        if s.get("x"):
            lines.append(f"   > {s['x']}")
    ch = snap.get("checks") or {}
    how = [f"- {m['step']}: NVIDIA {m['model']}" + (" (backup model)" if m.get("backup") else "") for m in models]
    if ch.get("sentences"):
        how.append(f"- Citations: {ch.get('cited', 0)} of {ch['sentences']} sentences cite a source; "
                   f"{ch.get('sources_used', 0)} of {len(by_n)} sources used")
    if ch.get("agreement"):
        a = ch["agreement"]
        how.append(f"- Source agreement: {a['claims']} claims checked, {a['disputed']} disputed")
    if ch.get("facts"):
        f = ch["facts"]
        how.append(f"- Wikidata fact card ({f['entity']}): {f['match']} match, {f['differs']} differ")
    if how:
        lines += ["", "## How this answer was made", "", *how]
    lines += ["", "---", f"Shared from [Prajna]({link})" if link else "Shared from Prajna, an open-source answer engine on NVIDIA NIM."]
    return "\n".join(lines).strip() + "\n"
