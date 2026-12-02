import {
  AlertTriangle, Check, CheckCircle2, Code2, Copy, Download, ExternalLink, Globe2, Hammer, Info, Loader2, Monitor,
  RotateCcw, Smartphone, Sparkles, Square, Tablet, Undo2, Wand2, XCircle, Zap,
} from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { streamBuild, type BuildCheck, type BuildFact, type BuildResult } from "../lib/api";

const KINDS = [
  { id: "auto", label: "Auto" },
  { id: "landing", label: "Landing page" },
  { id: "portfolio", label: "Portfolio" },
  { id: "docs", label: "Guide / docs" },
  { id: "dashboard", label: "Dashboard" },
  { id: "app", label: "Mini app" },
];

const EXAMPLES = [
  { p: "A landing page about Chandrayaan-3, India's Moon landing mission", kind: "landing", ground: true },
  { p: "A beginner's guide to the CUDA programming model, with a sticky table of contents", kind: "docs", ground: true },
  { p: "A tip calculator app with a dark mode toggle and split-the-bill feature", kind: "app", ground: false },
  { p: "A portfolio site for a data scientist named Asha, with projects and a contact form", kind: "portfolio", ground: false },
];

const EDIT_IDEAS = ["Make the header sticky", "Add a dark / light mode toggle", "Use a warmer colour palette", "Add an FAQ section"];

type Version = { html: string; prompt: string; result: BuildResult };
type Stage = "idle" | "research" | "code" | "done" | "error";
type Pane = "preview" | "code" | "checks" | "sources";
type Device = "desktop" | "tablet" | "phone";

const WIDTH: Record<Device, string> = { desktop: "100%", tablet: "768px", phone: "390px" };
const STORE_KEY = "prajna.build.v1";

/** "nvidia/nemotron-3.5-lightning-30b-a3b" -> "Nemotron 3.5 Lightning" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

/** Best-effort HTML from a partial stream, so the preview fills in while the code is being written. */
function partialHtml(raw: string): string {
  const i = raw.search(/<!doctype html|<html/i);
  if (i < 0) return "";
  return raw.slice(i).replace(/```[\s\S]*$/, "");
}

// survives switching tabs (the component unmounts); the last project is also kept in this browser
let memory: { versions: Version[]; idx: number } | null = null;
function loadSaved(): { versions: Version[]; idx: number } {
  if (memory) return memory;
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (raw) {
      const j = JSON.parse(raw);
      if (Array.isArray(j.versions)) return { versions: j.versions, idx: Math.min(j.idx ?? 0, j.versions.length - 1) };
    }
  } catch { /* storage unavailable */ }
  return { versions: [], idx: -1 };
}
function save(v: { versions: Version[]; idx: number }) {
  memory = v;
  try {
    localStorage.setItem(STORE_KEY, JSON.stringify({ versions: v.versions.slice(-6), idx: Math.min(v.idx, 5) }));
  } catch { /* quota or storage unavailable: keep in memory only */ }
}

function CheckRow({ c }: { c: BuildCheck }) {
  const Icon = c.ok ? CheckCircle2 : c.level === "error" ? XCircle : c.level === "info" ? Info : AlertTriangle;
  const tone = c.ok ? "text-nv" : c.level === "error" ? "text-red-300" : c.level === "info" ? "text-muted" : "text-amber-300";
  return (
    <li className="flex items-start gap-2.5 py-2">
      <Icon size={15} className={`mt-0.5 shrink-0 ${tone}`} />
      <span className="min-w-0">
        <span className="text-[13px]">{c.label}</span>
        {c.detail && <span className="block text-[11.5px] text-muted">{c.detail}</span>}
      </span>
    </li>
  );
}

function Steps({ stage, ground, editing }: { stage: Stage; ground: boolean; editing: boolean }) {
  const steps = [
    ...(ground && !editing ? [{ id: "research", label: "Research facts" }] : []),
    { id: "code", label: editing ? "Apply change" : "Write code" },
    { id: "done", label: "Check code" },
  ];
  const idx = steps.findIndex((s) => s.id === stage);
  return (
    <ol className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted">
      {steps.map((s, i) => (
        <li key={s.id} className={`flex items-center gap-1.5 ${i <= idx ? "text-text" : ""}`}>
          {i < idx || stage === "done" ? <Check size={12} className="text-nv" /> : i === idx ? <Loader2 size={12} className="animate-spin text-nv" /> : <span className="h-1.5 w-1.5 rounded-full bg-line" />}
          {s.label}
        </li>
      ))}
    </ol>
  );
}

function Facts({ facts }: { facts: BuildFact[] }) {
  if (!facts.length) return <p className="p-4 text-sm text-muted">This build didn't use researched facts.</p>;
  return (
    <ol className="divide-y divide-line">
      {facts.map((f) => (
        <li key={f.n} className="flex gap-2.5 px-4 py-3">
          <span className="cite !m-0 mt-0.5 shrink-0">{f.n}</span>
          <div className="min-w-0">
            <a href={f.url} target="_blank" rel="noreferrer" className="group flex items-center gap-1 text-[13px] font-medium hover:text-nv">
              <span className="truncate">{f.title}</span> <ExternalLink size={11} className="shrink-0 opacity-60" />
            </a>
            <span className="text-[11px] text-muted">{f.domain}</span>
            <p className="mt-1 text-[12.5px] leading-relaxed text-text/70">{f.text}</p>
          </div>
        </li>
      ))}
    </ol>
  );
}

export default function Build({ nvidia }: { nvidia: boolean | null }) {
  const saved = useMemo(loadSaved, []);
  const [versions, setVersions] = useState<Version[]>(saved.versions);
  const [idx, setIdx] = useState(saved.idx);
  const [prompt, setPrompt] = useState("");
  const [kind, setKind] = useState("auto");
  const [ground, setGround] = useState(true);
  const [edit, setEdit] = useState("");
  const [stage, setStage] = useState<Stage>("idle");
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [live, setLive] = useState("");          // code streamed so far
  const [liveFacts, setLiveFacts] = useState<BuildFact[]>([]);
  const [editing, setEditing] = useState(false);
  const [pane, setPane] = useState<Pane>("preview");
  const [device, setDevice] = useState<Device>("desktop");
  const [copied, setCopied] = useState(false);
  const abortRef = useRef<AbortController | null>(null);
  const codeRef = useRef<HTMLPreElement>(null);

  const current = idx >= 0 ? versions[idx] : null;
  const busy = stage === "research" || stage === "code";

  useEffect(() => save({ versions, idx }), [versions, idx]);
  useEffect(() => {
    if (busy && codeRef.current) codeRef.current.scrollTop = codeRef.current.scrollHeight;
  }, [live, busy]);

  // throttle the live preview so the iframe doesn't reload on every token
  const [livePreview, setLivePreview] = useState("");
  useEffect(() => {
    if (!busy) return;
    const t = setTimeout(() => setLivePreview(partialHtml(live)), 700);
    return () => clearTimeout(t);
  }, [live, busy]);

  const run = async (text: string, isEdit: boolean, opts?: { kind?: string; ground?: boolean }) => {
    if (busy || text.trim().length < 3) return;
    const k = opts?.kind ?? kind, g = opts?.ground ?? ground;
    abortRef.current?.abort();
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    setEditing(isEdit);
    setError("");
    setLive("");
    setLivePreview("");
    setLiveFacts([]);
    setStage(g && !isEdit ? "research" : "code");
    setStatus(isEdit ? "Applying your change…" : "Starting…");
    setPane("preview");
    let finished = false;
    try {
      await streamBuild({ prompt: text, current_html: isEdit ? current?.html : "", ground: g, kind: k }, (e) => {
        if (e.type === "status") { setStage(e.stage); setStatus(e.message); }
        else if (e.type === "facts") setLiveFacts(e.facts ?? []);
        else if (e.type === "code") setLive((s) => s + e.text);
        else if (e.type === "reset") setLive("");
        else if (e.type === "error") { setError(e.message); setStage("error"); finished = true; }
        else if (e.type === "done") {
          finished = true;
          const r = e as BuildResult;
          const base = isEdit ? idx : -1;          // a new build starts a new version list
          setVersions((vs) => [...vs.slice(0, base + 1), { html: r.html, prompt: text, result: r }]);
          setIdx(base + 1);
          setStage("done");
          if (isEdit) setEdit("");
        }
      }, ctrl.signal);
      if (!finished) { setError("The connection closed before the page was finished. Try again."); setStage("error"); }
    } catch (err) {
      if ((err as Error).name === "AbortError") { setStage(current ? "done" : "idle"); return; }
      setError((err as Error).message || "Build failed.");
      setStage("error");
    }
  };

  const stop = () => { abortRef.current?.abort(); setStage(current ? "done" : "idle"); };

  const download = () => {
    if (!current) return;
    const blob = new Blob([current.html], { type: "text/html" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    const name = (current.result.html.match(/<title>([^<]*)<\/title>/i)?.[1] || "prajna-site").trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    a.download = `${name || "prajna-site"}.html`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  };
  const openTab = () => {
    if (!current) return;
    const url = URL.createObjectURL(new Blob([current.html], { type: "text/html" }));
    window.open(url, "_blank", "noopener");
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  };
  const copy = async () => {
    if (!current) return;
    await navigator.clipboard.writeText(current.html);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };
  const reset = () => { setVersions([]); setIdx(-1); setStage("idle"); setLive(""); setPrompt(""); };

  const showing = busy ? livePreview : current?.html ?? "";
  const r = current?.result;
  const problems = r ? r.checks.filter((c) => !c.ok && c.level !== "info").length : 0;

  // ------------------------------------------------------------------ start screen
  if (!current && !busy && stage !== "error") {
    return (
      <section className="scroll-thin flex flex-1 flex-col items-center overflow-y-auto px-4 pt-[8vh] pb-16">
        <span className="inline-flex items-center gap-1.5 rounded-full border border-line px-3 py-1 text-xs text-muted">
          <Hammer size={12} className="text-nv" /> Prajna Build · NVIDIA Nemotron
        </span>
        <h1 className="mt-5 text-center font-display text-4xl font-semibold tracking-tight md:text-5xl">
          Describe it. <span className="text-nv">Get a working website.</span>
        </h1>
        <p className="mt-4 max-w-2xl text-center text-sm text-muted md:text-base">
          One self-contained HTML file with a live preview. Prajna researches the topic first, so the facts on the page are real and cited,
          then checks the code for mobile, accessibility and broken links. Edit it by typing, download it, publish it anywhere.
        </p>
        <form onSubmit={(e) => { e.preventDefault(); run(prompt, false); }}
          className="mt-8 w-full max-w-2xl rounded-2xl border border-line bg-panel/70 p-3 shadow-[0_0_60px_-30px_#76b900]">
          <label htmlFor="build-prompt" className="sr-only">Describe the website you want</label>
          <textarea id="build-prompt" value={prompt} onChange={(e) => setPrompt(e.target.value)} rows={3} maxLength={2000}
            onKeyDown={(e) => { if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) run(prompt, false); }}
            placeholder="Describe the website you want, e.g. A landing page about the James Webb Space Telescope with a photo-style hero and key facts"
            className="w-full resize-none bg-transparent px-2 py-1.5 text-[15px] placeholder:text-muted/70 focus:outline-none" />
          <div className="mt-2 flex flex-wrap items-center gap-1.5">
            {KINDS.map((k) => (
              <button type="button" key={k.id} onClick={() => setKind(k.id)} aria-pressed={kind === k.id}
                className={`rounded-full border px-2.5 py-1 text-xs transition ${kind === k.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
                {k.label}
              </button>
            ))}
          </div>
          <div className="mt-3 flex flex-wrap items-center gap-3 border-t border-line pt-3">
            <label className="flex cursor-pointer items-center gap-2 text-xs text-muted">
              <input type="checkbox" checked={ground} onChange={(e) => setGround(e.target.checked)} className="accent-[#76b900]" />
              <Globe2 size={13} className={ground ? "text-nv" : ""} /> Use real facts from open sources (cited)
            </label>
            <button type="submit" disabled={prompt.trim().length < 3}
              className="ms-auto flex items-center gap-1.5 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:opacity-40">
              <Sparkles size={15} /> Build website
            </button>
          </div>
        </form>
        {nvidia === false && (
          <p className="mt-3 max-w-2xl text-center text-xs text-amber-300/90">NVIDIA is offline right now: you'll get a starter page built from the research instead of an AI-written site.</p>
        )}
        <div className="mt-5 grid w-full max-w-2xl gap-2 sm:grid-cols-2">
          {EXAMPLES.map((ex) => (
            <button key={ex.p} onClick={() => { setPrompt(ex.p); setKind(ex.kind); setGround(ex.ground); run(ex.p, false, ex); }}
              className="group rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left text-[13px] text-text/85 transition hover:border-nv/60 hover:bg-panel">
              {ex.p}
              <span className="mt-1 flex items-center gap-1 text-[11px] text-muted">
                {KINDS.find((k) => k.id === ex.kind)?.label}{ex.ground && <> · <Globe2 size={10} /> cited facts</>}
              </span>
            </button>
          ))}
        </div>
        <div className="mt-10 grid w-full max-w-2xl gap-3 text-[12px] text-muted sm:grid-cols-3">
          <div className="rounded-xl border border-line p-3"><b className="block text-[13px] font-medium text-text/90">Grounded, not made up</b>Facts come from Wikipedia, papers and tech news, picked by Rerank 8B, with a Sources section on the page.</div>
          <div className="rounded-xl border border-line p-3"><b className="block text-[13px] font-medium text-text/90">Checked code</b>Mobile viewport, one main heading, alt text, form labels, no external requests, no cut-off files.</div>
          <div className="rounded-xl border border-line p-3"><b className="block text-[13px] font-medium text-text/90">Yours to keep</b>One .html file, no framework, no account. Download it and host it anywhere for free.</div>
        </div>
      </section>
    );
  }

  // ------------------------------------------------------------------ workspace
  return (
    <section className="flex min-h-0 flex-1 flex-col lg:flex-row">
      {/* left: brief, progress, edits, versions */}
      <aside className="scroll-thin flex shrink-0 flex-col gap-4 overflow-y-auto border-line p-4 lg:w-[340px] lg:border-e">
        <div>
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-medium tracking-wider text-muted uppercase">Brief</span>
            <button onClick={reset} disabled={busy} className="flex items-center gap-1 text-[11px] text-muted hover:text-text disabled:opacity-40">
              <RotateCcw size={11} /> New site
            </button>
          </div>
          <p className="mt-1 text-[14px] leading-snug">{versions[0]?.prompt ?? prompt}</p>
        </div>

        {(busy || stage === "error") && (
          <div className="rounded-xl border border-line bg-panel/60 p-3">
            <Steps stage={stage} ground={ground} editing={editing} />
            <p className="mt-2 text-xs text-muted">{busy ? status : ""}</p>
            {liveFacts.length > 0 && busy && <p className="mt-1 text-xs text-nv">{liveFacts.length} facts found, writing the page around them</p>}
            {busy && (
              <button onClick={stop} className="mt-2 flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:text-text">
                <Square size={11} /> Stop
              </button>
            )}
            {error && <p className="mt-2 flex items-start gap-1.5 text-xs text-red-300"><AlertTriangle size={13} className="mt-0.5 shrink-0" /> {error}</p>}
          </div>
        )}

        {r && !busy && (
          <div className="rounded-xl border border-line bg-panel/60 p-3">
            <div className="flex items-baseline gap-2">
              <span className={`font-mono text-2xl ${r.score >= 90 ? "text-nv" : r.score >= 70 ? "text-amber-300" : "text-red-300"}`}>{r.score}</span>
              <span className="text-xs text-muted">code check score</span>
              <button onClick={() => setPane("checks")} className="ms-auto text-[11px] text-muted underline-offset-2 hover:text-text hover:underline">
                {problems ? `${problems} to fix` : "all passed"}
              </button>
            </div>
            <p className="mt-1.5 flex flex-wrap items-center gap-x-1.5 text-[11px] text-muted">
              <Zap size={11} className={r.nvidia ? "text-nv" : ""} />
              {r.nvidia ? <>Code by <span className="text-nv">{short(r.models.code)}</span></> : "Starter page (no AI model)"}
              {r.facts.length > 0 && <> · {r.facts.length} cited facts</>} · {r.lines} lines · {(r.bytes / 1024).toFixed(1)} KB
              {r.timings.total != null && <> · {r.timings.total.toFixed(1)}s</>}
            </p>
            {r.note && <p className="mt-2 text-xs text-amber-300/90">{r.note}</p>}
          </div>
        )}

        {current && (
          <form onSubmit={(e) => { e.preventDefault(); run(edit, true); }}>
            <label htmlFor="build-edit" className="text-[11px] font-medium tracking-wider text-muted uppercase">Change something</label>
            <textarea id="build-edit" value={edit} onChange={(e) => setEdit(e.target.value)} rows={2} disabled={busy}
              onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); run(edit, true); } }}
              placeholder="e.g. Add a pricing section with three plans"
              className="mt-1.5 w-full resize-none rounded-xl border border-line bg-panel/60 px-3 py-2 text-[13.5px] placeholder:text-muted/70 focus:border-nv/60 focus:outline-none disabled:opacity-50" />
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {EDIT_IDEAS.map((x) => (
                <button type="button" key={x} disabled={busy} onClick={() => run(x, true)}
                  className="rounded-full border border-line px-2 py-0.5 text-[11px] text-muted hover:border-nv/50 hover:text-text disabled:opacity-40">{x}</button>
              ))}
            </div>
            <button type="submit" disabled={busy || edit.trim().length < 3}
              className="mt-2 flex w-full items-center justify-center gap-1.5 rounded-xl bg-nv px-3 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:opacity-40">
              <Wand2 size={14} /> Apply change
            </button>
          </form>
        )}

        {versions.length > 1 && (
          <div>
            <span className="text-[11px] font-medium tracking-wider text-muted uppercase">Versions</span>
            <ol className="mt-1.5 space-y-1">
              {versions.map((v, i) => (
                <li key={i}>
                  <button onClick={() => !busy && setIdx(i)} aria-current={i === idx}
                    className={`flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-left text-[12px] transition ${i === idx ? "bg-nv-soft text-nv" : "text-muted hover:bg-panel hover:text-text"}`}>
                    <span className="font-mono">v{i + 1}</span><span className="truncate">{i === 0 ? "First build" : v.prompt}</span>
                    {i !== idx && <Undo2 size={11} className="ms-auto shrink-0 opacity-60" />}
                  </button>
                </li>
              ))}
            </ol>
          </div>
        )}
      </aside>

      {/* right: preview / code / checks / sources */}
      <div className="flex min-h-[70vh] min-w-0 flex-1 flex-col lg:min-h-0">
        <div className="scroll-thin flex items-center gap-1 overflow-x-auto border-b border-line px-3 py-2">
          {([["preview", "Preview", Monitor], ["code", "Code", Code2], ["checks", "Checks", CheckCircle2], ["sources", "Sources", Globe2]] as const).map(([p, label, Icon]) => (
            <button key={p} onClick={() => setPane(p)} aria-pressed={pane === p}
              className={`flex shrink-0 items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-[13px] transition ${pane === p ? "bg-panel-2 text-text" : "text-muted hover:text-text"}`}>
              <Icon size={13} /> {label}
              {p === "checks" && r && !busy && problems > 0 && <span className="rounded-full bg-amber-500/20 px-1.5 font-mono text-[10px] text-amber-300">{problems}</span>}
              {p === "sources" && (r?.facts.length || liveFacts.length) ? <span className="font-mono text-[10px] text-muted">{(r && !busy ? r.facts : liveFacts).length}</span> : null}
            </button>
          ))}
          {pane === "preview" && (
            <div className="ms-auto hidden items-center gap-0.5 rounded-lg border border-line p-0.5 sm:flex" role="group" aria-label="Preview width">
              {([["desktop", Monitor], ["tablet", Tablet], ["phone", Smartphone]] as const).map(([d, Icon]) => (
                <button key={d} onClick={() => setDevice(d)} aria-pressed={device === d} title={`${d[0].toUpperCase() + d.slice(1)} width`}
                  className={`rounded-md p-1.5 ${device === d ? "bg-panel-2 text-nv" : "text-muted hover:text-text"}`}><Icon size={14} /></button>
              ))}
            </div>
          )}
          {current && !busy && (
            <div className={`flex items-center gap-1 ${pane === "preview" ? "ms-1 sm:ms-2" : "ms-auto"}`}>
              <button onClick={copy} title="Copy code" className="rounded-lg p-1.5 text-muted hover:bg-panel hover:text-text">{copied ? <Check size={15} className="text-nv" /> : <Copy size={15} />}</button>
              <button onClick={download} title="Download .html" className="rounded-lg p-1.5 text-muted hover:bg-panel hover:text-text"><Download size={15} /></button>
              <button onClick={openTab} title="Open in a new tab" className="rounded-lg p-1.5 text-muted hover:bg-panel hover:text-text"><ExternalLink size={15} /></button>
            </div>
          )}
        </div>

        <div className="relative min-h-0 flex-1 bg-panel-2/30">
          {pane === "preview" ? (
            showing ? (
              <div className="flex h-full justify-center overflow-auto p-0 sm:p-3">
                <iframe title="Website preview" srcDoc={showing} sandbox="allow-scripts allow-forms allow-modals"
                  style={{ width: WIDTH[device], maxWidth: "100%" }}
                  className="h-full min-h-[60vh] rounded-none border-line bg-white sm:rounded-xl sm:border" />
              </div>
            ) : (
              <div className="grid h-full min-h-[60vh] place-items-center p-6 text-center text-sm text-muted">
                {busy ? (
                  <span className="flex flex-col items-center gap-3">
                    <Loader2 size={22} className="animate-spin text-nv" />
                    {stage === "research" ? "Reading open sources for real facts…" : "The preview appears as soon as the first lines of code arrive…"}
                  </span>
                ) : error ? <span className="text-red-300">{error}</span> : "Nothing to preview yet."}
              </div>
            )
          ) : pane === "code" ? (
            <pre ref={codeRef} className="scroll-thin absolute inset-0 overflow-auto p-4 font-mono text-[12px] leading-relaxed whitespace-pre text-text/85">
              {busy ? live || "Waiting for the model…" : current?.html}
            </pre>
          ) : pane === "checks" ? (
            <div className="scroll-thin absolute inset-0 overflow-auto p-4">
              {r && !busy ? (
                <>
                  <p className="text-xs text-muted">Checked by Prajna in code after the model wrote the file. Warnings don't stop the page from working.</p>
                  <ul className="mt-2 divide-y divide-line">{r.checks.map((c) => <CheckRow key={c.id} c={c} />)}</ul>
                  {problems > 0 && r.nvidia && (
                    <button onClick={() => run(`Fix these code issues: ${r.checks.filter((c) => !c.ok && c.level !== "info").map((c) => `${c.label}${c.detail ? ` (${c.detail})` : ""}`).join("; ")}`, true)}
                      className="mt-3 flex items-center gap-1.5 rounded-xl border border-nv/50 bg-nv-soft px-3 py-1.5 text-xs font-medium text-nv hover:border-nv">
                      <Wand2 size={13} /> Fix {problems} issue{problems > 1 ? "s" : ""} with Nemotron
                    </button>
                  )}
                </>
              ) : <p className="text-sm text-muted">Checks run when the code is finished.</p>}
            </div>
          ) : (
            <div className="scroll-thin absolute inset-0 overflow-auto">
              <Facts facts={r && !busy ? r.facts : liveFacts} />
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
