import {
  AlertTriangle, BookOpen, Bug, Check, CheckCircle2, ChevronDown, Copy, FileCode2, Gauge, Loader2, Paintbrush, RotateCcw,
  ScanSearch, ShieldAlert, Sparkles, XCircle, Zap,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { reviewCode, type CodeFinding, type CodeReview as Review, type CodeSeverity } from "../lib/api";

const LANGS = [
  ["auto", "Auto-detect"], ["python", "Python"], ["javascript", "JavaScript"], ["typescript", "TypeScript"], ["java", "Java"],
  ["c", "C"], ["cpp", "C++"], ["go", "Go"], ["rust", "Rust"], ["html", "HTML"], ["css", "CSS"], ["sql", "SQL"], ["other", "Other"],
] as const;

const EXAMPLES = [
  {
    title: "Python: order helper", lang: "python", code: `import os
import json

def add_item(item, cart=[]):
    cart.append(item)
    return cart

def apply_discount(order, code):
    if code is "SAVE10":
        order["total"] = order["total"] * 0.9
    try:
        return eval(order["total"])
    except:
        pass

def is_empty(cart):
    return cart == None or len(cart) == 0

print(json.dumps(add_item("book")))
`,
  },
  {
    title: "JavaScript: cart total", lang: "javascript", code: `function renderCart(items, user) {
  var total = 0;
  for (var i = 0; i <= items.length; i++) {
    if (items[i].qty == "0") continue;
    total += items[i].price * items[i].qty;
  }
  document.getElementById("hello").innerHTML = "Hi " + user.name;
  document.getElementById("total").textContent = total.toFixed(2);
  return total;
}
`,
  },
  {
    title: "Go: average", lang: "go", code: `package main

import "fmt"

func average(nums []int) int {
	sum := 0
	for i := 0; i < len(nums); i++ {
		sum += nums[i]
	}
	return sum / len(nums)
}

func main() {
	fmt.Println(average([]int{}))
}
`,
  },
];

const SEV: Record<CodeSeverity, { label: string; icon: typeof Bug; tone: string; dot: string; row: string }> = {
  bug: { label: "Bug", icon: Bug, tone: "border-red-500/50 text-red-300", dot: "bg-red-400", row: "bg-red-500/10" },
  security: { label: "Security", icon: ShieldAlert, tone: "border-orange-500/50 text-orange-300", dot: "bg-orange-400", row: "bg-orange-500/10" },
  performance: { label: "Performance", icon: Gauge, tone: "border-sky-500/50 text-sky-300", dot: "bg-sky-400", row: "bg-sky-500/10" },
  style: { label: "Style", icon: Paintbrush, tone: "border-line text-muted", dot: "bg-muted", row: "bg-white/[0.03]" },
};

const PLURAL: Record<CodeSeverity, [string, string]> = {
  bug: ["bug", "bugs"], security: ["security risk", "security risks"], performance: ["performance issue", "performance issues"], style: ["style issue", "style issues"],
};

const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

type State = { code: string; lang: string; review: Review | null; reviewed: string };
let memory: State | null = null;     // survives switching tabs

function CopyButton({ text, label }: { text: string; label: string }) {
  const [done, setDone] = useState(false);
  return (
    <button onClick={async () => { try { await navigator.clipboard.writeText(text); setDone(true); setTimeout(() => setDone(false), 1500); } catch { /* blocked */ } }}
      className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1.5 text-xs text-muted transition hover:border-nv/60 hover:text-text">
      {done ? <Check size={13} className="text-nv" /> : <Copy size={13} />} {done ? "Copied" : label}
    </button>
  );
}

function FindingCard({ f, active, onJump }: { f: CodeFinding; active: boolean; onJump: (line: number) => void }) {
  const s = SEV[f.severity];
  const Icon = s.icon;
  return (
    <article className={`rounded-xl border bg-panel p-3.5 transition ${active ? "border-nv/70" : "border-line"}`}>
      <header className="flex flex-wrap items-center gap-2">
        <span className={`inline-flex items-center gap-1 rounded-md border px-1.5 py-0.5 text-[10px] font-semibold tracking-wide uppercase ${s.tone}`}>
          <Icon size={11} /> {s.label}
        </span>
        {f.line && (
          <button onClick={() => onJump(f.line!)} className="rounded-md bg-panel-2 px-1.5 py-0.5 font-mono text-[11px] text-nv hover:bg-nv hover:text-ink"
            title="Show this line in the code">
            line {f.line}{f.col ? `:${f.col}` : ""}
          </button>
        )}
        <span className="ms-auto flex flex-wrap items-center gap-1">
          {f.by.includes("nemotron") && <span className="rounded bg-nv-soft px-1.5 py-0.5 text-[10px] text-nv">Nemotron</span>}
          {f.by.includes("static") && <span className="rounded bg-panel-2 px-1.5 py-0.5 text-[10px] text-text/80" title="Found by Prajna's parser / rule checks, not by the AI">Static check</span>}
        </span>
      </header>
      <h3 className="mt-2 text-[14px] font-medium">{f.title}</h3>
      {f.why && <p className="mt-1 text-[13px] leading-relaxed text-text/75">{f.why}</p>}
      {f.fix && <p className="mt-1.5 text-[13px] leading-relaxed"><span className="text-nv">Fix: </span><span className="text-text/85">{f.fix}</span></p>}
      <footer className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-muted">
        {f.status === "verified" && f.by.includes("nemotron") && <span className="flex items-center gap-1"><CheckCircle2 size={11} className="text-nv" /> Quoted code found on this line</span>}
        {f.status === "moved" && <span className="flex items-center gap-1 text-amber-300/90"><AlertTriangle size={11} /> The AI said line {f.stated_line}; the code is on line {f.line}, so Prajna moved it</span>}
        {f.status === "line-only" && <span>No exact quote given; line exists</span>}
        {f.by.length === 1 && f.by[0] === "static" && <span className="flex items-center gap-1"><CheckCircle2 size={11} className="text-nv" /> Deterministic rule, no AI</span>}
        {f.doc && <a href={f.doc} target="_blank" rel="noreferrer" className="flex items-center gap-1 text-nv hover:underline"><BookOpen size={11} /> Official docs</a>}
      </footer>
    </article>
  );
}

function CodeView({ code, findings, focus, range }: { code: string; findings: CodeFinding[]; focus: number | null; range: [number, number] | null }) {
  const lines = code.split("\n");
  const byLine = new Map<number, CodeFinding[]>();
  findings.forEach((f) => f.line && byLine.set(f.line, [...(byLine.get(f.line) ?? []), f]));
  const w = String(lines.length).length;
  return (
    <pre className="scroll-thin overflow-auto rounded-xl border border-line bg-[#070a08] py-2 font-mono [tab-size:4] text-[12.5px] leading-[1.6]">
      {lines.map((l, i) => {
        const n = i + 1;
        const fs = byLine.get(n);
        const inRange = range && n >= range[0] && n <= range[1];
        const top = fs?.[0];
        return (
          <div key={n} id={`code-line-${n}`}
            className={`flex min-w-max scroll-mt-24 pe-4 ${focus === n ? "bg-nv/20" : top ? SEV[top.severity].row : inRange ? "bg-nv/[0.07]" : ""}`}>
            <span className="sticky left-0 flex shrink-0 items-center gap-1.5 bg-[#070a08] ps-2 pe-3 text-right text-muted/60 select-none">
              <span className={`h-1.5 w-1.5 rounded-full ${top ? SEV[top.severity].dot : "bg-transparent"}`} title={fs?.map((f) => f.title).join(" · ")} />
              <span style={{ minWidth: `${w}ch` }}>{n}</span>
            </span>
            <span className="whitespace-pre text-text/90">{l || " "}</span>
          </div>
        );
      })}
    </pre>
  );
}

export default function CodeReview({ nvidia }: { nvidia: boolean | null }) {
  const saved = memory ?? { code: "", lang: "auto", review: null, reviewed: "" };
  const [code, setCode] = useState(saved.code);
  const [lang, setLang] = useState(saved.lang);
  const [review, setReview] = useState<Review | null>(saved.review);
  const [reviewed, setReviewed] = useState(saved.reviewed);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [focus, setFocus] = useState<number | null>(null);
  const [range, setRange] = useState<[number, number] | null>(null);
  const [fixView, setFixView] = useState<"diff" | "full">("diff");
  const [showDropped, setShowDropped] = useState(false);
  const topRef = useRef<HTMLDivElement>(null);

  useEffect(() => { memory = { code, lang, review, reviewed }; }, [code, lang, review, reviewed]);

  const run = async (src = code, language = lang) => {
    if (!src.trim() || busy) return;
    setBusy(true); setError(""); setFocus(null); setRange(null);
    try {
      const r = await reviewCode({ code: src, language });
      setReview(r); setReviewed(src.replace(/\r\n/g, "\n").replace(/^\n+/, "").replace(/\s+$/, ""));
      setTimeout(() => topRef.current?.scrollIntoView({ behavior: "smooth" }), 30);
    } catch (e) {
      setError((e as Error).message || "Code review failed.");
    } finally {
      setBusy(false);
    }
  };

  const jump = (line: number, to?: number) => {
    setFocus(to ? null : line);
    setRange(to ? [line, to] : null);
    document.getElementById(`code-line-${line}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
  };

  const lines = code ? code.split("\n").length : 0;

  // -------------------------------------------------------------- editor (start screen)
  if (!review || busy) {
    return (
      <section className="scroll-thin flex flex-1 flex-col items-center overflow-y-auto px-4 pt-[6vh] pb-16">
        <span className="inline-flex items-center gap-1.5 rounded-full border border-line px-3 py-1 text-xs text-muted">
          <ScanSearch size={12} className="text-nv" /> Code review · NVIDIA Nemotron + real parser
        </span>
        <h1 className="mt-5 text-center font-display text-4xl font-semibold tracking-tight md:text-5xl">
          Paste code. <span className="text-nv">Get bugs you can trust.</span>
        </h1>
        <p className="mt-4 max-w-2xl text-center text-sm text-muted md:text-base">
          An explanation, a bug list and a fix. Every finding is pinned to a line that really holds the code it quotes,
          a real parser and rule checks run alongside the AI, and the fix is re-checked before you see it.
        </p>
        <form onSubmit={(e) => { e.preventDefault(); run(); }}
          className="mt-8 w-full max-w-3xl rounded-2xl border border-line bg-panel/70 p-3 shadow-[0_0_60px_-30px_#76b900]">
          <label htmlFor="code-input" className="sr-only">Code to review</label>
          <textarea id="code-input" value={code} onChange={(e) => setCode(e.target.value)} rows={12} spellCheck={false}
            onKeyDown={(e) => { if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) run(); }}
            placeholder="Paste a function or a file (up to 400 lines)…"
            className="scroll-thin w-full resize-y rounded-lg bg-[#070a08] px-3 py-2.5 font-mono text-[13px] leading-relaxed placeholder:font-sans placeholder:text-muted/70 focus:outline-none focus-visible:ring-1 focus-visible:ring-nv/60" />
          <div className="mt-3 flex flex-wrap items-center gap-3">
            <label className="flex items-center gap-2 text-xs text-muted">
              Language
              <select value={lang} onChange={(e) => setLang(e.target.value)}
                className="rounded-lg border border-line bg-panel-2 px-2 py-1.5 text-xs text-text focus:border-nv/60 focus:outline-none">
                {LANGS.map(([id, label]) => <option key={id} value={id}>{label}</option>)}
              </select>
            </label>
            <span className={`text-[11px] ${lines > 400 ? "text-red-300" : "text-muted"}`}>{lines} line{lines === 1 ? "" : "s"}</span>
            <button type="submit" disabled={!code.trim() || busy}
              className="ms-auto flex items-center gap-1.5 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:opacity-40">
              {busy ? <Loader2 size={15} className="animate-spin" /> : <Sparkles size={15} />} {busy ? "Reviewing…" : "Review code"}
            </button>
          </div>
        </form>
        {busy && (
          <div className="mt-4 w-full max-w-3xl rounded-xl border border-line bg-panel p-4 text-sm text-muted">
            <p className="flex items-center gap-2"><Loader2 size={15} className="animate-spin text-nv" /> Parsing, running rule checks, then NVIDIA Nemotron reviews the code and Prajna verifies every finding…</p>
            <div className="shimmer mt-3 h-2 rounded-full" />
          </div>
        )}
        {error && <p className="mt-3 flex max-w-3xl items-center gap-2 text-sm text-red-300"><AlertTriangle size={15} /> {error}</p>}
        {nvidia === false && !busy && (
          <p className="mt-3 max-w-2xl text-center text-xs text-amber-300/90">NVIDIA is offline right now: you'll get the parser and rule checks, without the AI explanation and fix.</p>
        )}
        {!busy && (
          <>
            <p className="mt-6 text-[11px] font-medium tracking-wider text-muted uppercase">Try an example</p>
            <div className="mt-2 grid w-full max-w-3xl gap-2 sm:grid-cols-3">
              {EXAMPLES.map((ex) => (
                <button key={ex.title} onClick={() => { setCode(ex.code); setLang(ex.lang); run(ex.code, ex.lang); }}
                  className="group flex items-center gap-2.5 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left text-[13px] text-text/85 transition hover:border-nv/60 hover:bg-panel">
                  <FileCode2 size={15} className="shrink-0 text-muted group-hover:text-nv" /> {ex.title}
                </button>
              ))}
            </div>
            <div className="mt-10 grid w-full max-w-3xl gap-3 text-[12px] text-muted sm:grid-cols-3">
              <div className="rounded-xl border border-line p-3"><b className="block text-[13px] font-medium text-text/90">No phantom bugs</b>The AI must quote the code for each finding. Prajna finds that quote in your file; findings about code that isn't there are dropped and counted.</div>
              <div className="rounded-xl border border-line p-3"><b className="block text-[13px] font-medium text-text/90">Real checks, not just AI</b>Python's own parser gives exact syntax errors; rules catch classic bugs and leaked keys, each linked to the official docs.</div>
              <div className="rounded-xl border border-line p-3"><b className="block text-[13px] font-medium text-text/90">A fix that's checked</b>The suggested fix is parsed again and re-scanned ("6 issues → 0"), and shown as a line-by-line diff.</div>
            </div>
          </>
        )}
      </section>
    );
  }

  // -------------------------------------------------------------- report
  const r = review;
  const v = r.verified;
  const fix = r.fix;
  return (
    <section className="scroll-thin flex-1 overflow-y-auto">
      <div ref={topRef} className="mx-auto grid max-w-7xl gap-5 px-4 py-6 md:px-6 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
        {/* report: first on phones */}
        <div className="min-w-0 space-y-5 lg:order-2">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p className="text-[11px] font-medium tracking-wider text-muted uppercase">{r.language_label} · {r.lines} lines</p>
              <h2 className="mt-1 font-display text-xl font-semibold md:text-2xl">{r.headline}</h2>
            </div>
            <button onClick={() => { setReview(null); setError(""); }}
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1.5 text-xs text-muted transition hover:border-nv/60 hover:text-text">
              <RotateCcw size={13} /> Edit code
            </button>
          </div>

          <div className="flex flex-wrap gap-2 text-[11px]">
            {(Object.keys(SEV) as CodeSeverity[]).filter((k) => r.counts[k]).map((k) => (
              <span key={k} className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 ${SEV[k].tone}`}>
                <span className={`h-1.5 w-1.5 rounded-full ${SEV[k].dot}`} /> {r.counts[k]} {PLURAL[k][r.counts[k] === 1 ? 0 : 1]}
              </span>
            ))}
            {r.parser && (
              <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 ${r.parser.ok ? "border-nv/40 text-nv" : "border-red-500/50 text-red-300"}`}>
                {r.parser.ok ? <CheckCircle2 size={11} /> : <XCircle size={11} />} {r.parser.name}: {r.parser.detail}
              </span>
            )}
          </div>

          {r.note && <p className="flex items-start gap-2 rounded-xl border border-amber-500/40 bg-amber-950/20 p-3 text-[13px] text-amber-200"><AlertTriangle size={15} className="mt-0.5 shrink-0" /> {r.note}</p>}

          {r.nvidia && (
            <div className="rounded-xl border border-line bg-panel/60 p-3.5">
              <p className="text-[11px] font-medium tracking-wider text-muted uppercase">How much to trust this review</p>
              <ul className="mt-2 grid gap-1.5 text-[12.5px] sm:grid-cols-2">
                <li className="flex items-center gap-2"><CheckCircle2 size={14} className="shrink-0 text-nv" /> {v.pinned} of {v.model_total} AI findings pinned to real code</li>
                <li className="flex items-center gap-2"><Zap size={14} className="shrink-0 text-nv" /> {v.confirmed} confirmed by a static check</li>
                <li className="flex items-center gap-2">{v.moved ? <AlertTriangle size={14} className="shrink-0 text-amber-300" /> : <CheckCircle2 size={14} className="shrink-0 text-nv" />} {v.moved} wrong line number{v.moved === 1 ? "" : "s"} corrected</li>
                <li className="flex items-center gap-2">{v.dropped ? <XCircle size={14} className="shrink-0 text-red-300" /> : <CheckCircle2 size={14} className="shrink-0 text-nv" />} {v.dropped} dropped (quoted code not in your file)</li>
              </ul>
              {r.dropped.length > 0 && (
                <div className="mt-2">
                  <button onClick={() => setShowDropped(!showDropped)} className="flex items-center gap-1 text-[11px] text-muted hover:text-text">
                    <ChevronDown size={12} className={showDropped ? "rotate-180" : ""} /> {showDropped ? "Hide" : "Show"} dropped findings
                  </button>
                  {showDropped && (
                    <ul className="mt-1.5 space-y-1 text-[12px] text-muted">
                      {r.dropped.map((d, i) => <li key={i}>• {d.title} <span className="font-mono text-[11px]">(claimed line {d.stated_line}: {d.quote || "no quote"})</span></li>)}
                    </ul>
                  )}
                </div>
              )}
            </div>
          )}

          {r.summary && (
            <div>
              <h3 className="text-[11px] font-medium tracking-wider text-muted uppercase">What this code does</h3>
              <p className="mt-1.5 text-[14px] leading-relaxed text-text/90">{r.summary}</p>
              {r.walkthrough.length > 0 && (
                <ol className="mt-3 space-y-1.5">
                  {r.walkthrough.map((w, i) => (
                    <li key={i} className="flex gap-2.5 text-[13px] leading-relaxed">
                      <button onClick={() => jump(w.from, w.to)} title="Highlight these lines"
                        className="h-fit shrink-0 rounded-md bg-panel-2 px-1.5 py-0.5 font-mono text-[11px] text-nv hover:bg-nv hover:text-ink">
                        {w.from === w.to ? `L${w.from}` : `L${w.from}–${w.to}`}
                      </button>
                      <span className="text-text/80">{w.text}</span>
                    </li>
                  ))}
                </ol>
              )}
            </div>
          )}

          <div>
            <h3 className="text-[11px] font-medium tracking-wider text-muted uppercase">Findings</h3>
            {r.findings.length ? (
              <div className="mt-2 space-y-2.5">
                {r.findings.map((f, i) => <FindingCard key={i} f={f} active={focus === f.line} onJump={(l) => jump(l)} />)}
              </div>
            ) : (
              <p className="mt-2 flex items-center gap-2 rounded-xl border border-nv/40 bg-nv-soft p-3 text-[13px] text-nv"><CheckCircle2 size={15} /> No problems found{r.nvidia ? " by the parser, the rules or Nemotron." : " by the parser and rules."}</p>
            )}
          </div>

          <p className="text-[11px] text-muted">
            {r.nvidia ? <>Review by <b className="font-medium text-text/80">{short(r.model)}</b> in {r.timings.model}s · </> : null}
            static checks in {Math.round((r.timings.static ?? 0) * 1000)} ms on Prajna's server
          </p>
        </div>

        {/* code + fix */}
        <div className="min-w-0 space-y-5 lg:order-1">
          <div>
            <div className="mb-2 flex items-center justify-between gap-2">
              <h3 className="text-[11px] font-medium tracking-wider text-muted uppercase">Your code</h3>
              <CopyButton text={reviewed} label="Copy" />
            </div>
            <div className="max-h-[60vh] overflow-hidden rounded-xl lg:max-h-[70vh] [&>pre]:max-h-[60vh] lg:[&>pre]:max-h-[70vh]">
              <CodeView code={reviewed} findings={r.findings} focus={focus} range={range} />
            </div>
          </div>

          {fix && (
            <div className="rounded-xl border border-line bg-panel/60 p-3.5">
              <div className="flex flex-wrap items-center gap-2">
                <h3 className="me-auto text-[14px] font-medium">Suggested fix</h3>
                <div className="flex rounded-lg border border-line p-0.5 text-xs">
                  {(["diff", "full"] as const).map((m) => (
                    <button key={m} onClick={() => setFixView(m)} aria-pressed={fixView === m}
                      className={`rounded-md px-2 py-1 ${fixView === m ? "bg-panel-2 text-text" : "text-muted hover:text-text"}`}>
                      {m === "diff" ? "Changes" : "Full file"}
                    </button>
                  ))}
                </div>
                <CopyButton text={fix.code} label="Copy fixed code" />
              </div>
              <div className="mt-2.5 flex flex-wrap gap-2 text-[11px]">
                {fix.parser && (
                  <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 ${fix.parser.ok ? "border-nv/40 text-nv" : "border-red-500/50 text-red-300"}`}>
                    {fix.parser.ok ? <CheckCircle2 size={11} /> : <XCircle size={11} />} {fix.parser.ok ? `${fix.parser.name}: fix parses` : `${fix.parser.name}: ${fix.parser.detail}`}
                  </span>
                )}
                <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 ${fix.static_after < fix.static_before ? "border-nv/40 text-nv" : "border-line text-muted"}`}>
                  Static issues {fix.static_before} → {fix.static_after}
                </span>
                <span className="inline-flex items-center gap-1 rounded-full border border-line px-2 py-0.5 font-mono text-muted">
                  <span className="text-nv">+{fix.added}</span> <span className="text-red-300">−{fix.removed}</span>
                </span>
                {fix.partial && <span className="inline-flex items-center gap-1 rounded-full border border-amber-500/50 px-2 py-0.5 text-amber-300"><AlertTriangle size={11} /> Looks incomplete: check before using</span>}
              </div>
              {fix.remaining.length > 0 && <p className="mt-2 text-[11.5px] text-muted">Still flagged in the fix: {fix.remaining.join(" · ")}</p>}
              {fixView === "diff" ? (
                <pre className="scroll-thin mt-3 max-h-[50vh] overflow-auto rounded-lg border border-line bg-[#070a08] py-2 font-mono [tab-size:4] text-[12px] leading-[1.6]">
                  {fix.diff.map((d, i) => (
                    <div key={i} className={`min-w-max px-3 whitespace-pre ${d.type === "add" ? "bg-nv/10 text-[#b5e36b]" : d.type === "del" ? "bg-red-500/10 text-red-300" : d.type === "hunk" ? "text-sky-300/70" : "text-text/60"}`}>
                      {d.type === "add" ? "+ " : d.type === "del" ? "- " : d.type === "hunk" ? "" : "  "}{d.text || " "}
                    </div>
                  ))}
                </pre>
              ) : (
                <div className="mt-3 [&>pre]:max-h-[50vh]"><CodeView code={fix.code} findings={[]} focus={null} range={null} /></div>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
