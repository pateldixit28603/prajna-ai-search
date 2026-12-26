import {
  AlertTriangle, CheckCircle2, ChevronDown, CircleHelp, ExternalLink, FileSearch, Loader2, Scale, ShieldCheck, XCircle, Zap,
} from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { factCheck, findSources, quoteCheck, textCheck, type FactCheckResult, type FactEvidence, type TextCheckResult, type TextClaim } from "../lib/api";
import { QUOTE_EXAMPLES, QuoteIcon, QuoteResultView, type QuoteItem } from "./QuoteCheck";
import { CITE_EXAMPLES, CiteIcon, CiteResultView, type CiteItem } from "./Cite";

export type CheckItem = {
  id: string; claim: string; status: "pending" | "done" | "error"; result?: FactCheckResult; error?: string;
  kind?: "claim" | "text" | "quote" | "cite"; text?: string; textResult?: TextCheckResult; quote?: QuoteItem; cite?: CiteItem;
};

const TEXT_EXAMPLES = [
  {
    label: "A chatbot answer about Nvidia",
    text: "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem. The company is headquartered in Austin, Texas. "
      + "Jensen Huang has been its chief executive since it was founded. Its GeForce 256, launched in 1999, was marketed as the world's first GPU.",
  },
  {
    label: "A travel blog paragraph",
    text: "The Eiffel Tower was built for the 1889 World's Fair and was the tallest structure in the world until 1930. "
      + "The Great Wall of China is easily visible from the Moon with the naked eye. The Taj Mahal in Agra was commissioned by Shah Jahan in memory of his wife Mumtaz Mahal.",
  },
];
const MAX_TEXT = 4000;

const EXAMPLES = [
  "The Great Wall of China is visible from space with the naked eye.",
  "Nvidia was founded in 1993 by Jensen Huang, Chris Malachowsky and Curtis Priem.",
  "Humans only use 10 percent of their brains.",
  "The Transformer architecture was introduced in the paper \"Attention Is All You Need\".",
];

const FOCUS = [
  { id: "all", label: "All sources" },
  { id: "wiki", label: "Encyclopedia" },
  { id: "academic", label: "Academic" },
  { id: "tech", label: "Tech news" },
];

const CITE_FOCUS = [
  { id: "all", label: "Papers + encyclopedia" },
  { id: "academic", label: "Research papers only" },
  { id: "wiki", label: "Encyclopedia only" },
];

const VERDICT_STYLE: Record<FactCheckResult["verdict"], { cls: string; icon: typeof CheckCircle2; blurb: string }> = {
  supported: { cls: "border-nv/60 bg-nv/10 text-nv", icon: CheckCircle2, blurb: "The sources back this claim." },
  contradicted: { cls: "border-red-500/60 bg-red-500/10 text-red-300", icon: XCircle, blurb: "The sources say otherwise." },
  disputed: { cls: "border-amber-500/60 bg-amber-500/10 text-amber-300", icon: Scale, blurb: "Sources disagree. Read both sides." },
  not_enough_evidence: { cls: "border-line bg-panel-2 text-text/80", icon: CircleHelp, blurb: "The open sources don't settle this claim." },
  unverified: { cls: "border-line bg-panel-2 text-text/80", icon: AlertTriangle, blurb: "The claim could not be judged right now." },
};

const STANCE_LABEL: Record<string, string> = {
  supports: "Supports", contradicts: "Contradicts", neutral: "Not decisive", unknown: "Not judged",
};
const STANCE_CLS: Record<string, string> = {
  supports: "border-nv/40 text-nv", contradicts: "border-red-500/50 text-red-300",
  neutral: "border-line text-muted", unknown: "border-line text-muted",
};

const short = (m: string | null) => (m ? m.split("/").pop()!.replace("nemotron-3.5-", "Nemotron ").replace(/-/g, " ") : "");

/** Render "[n]" citations in the summary as small chips that jump to the evidence card. */
function withCites(text: string, id: string): ReactNode[] {
  return text.split(/(\[\d{1,2}\])/g).map((part, i) => {
    const m = part.match(/^\[(\d{1,2})\]$/);
    if (!m) return part;
    return (
      <a key={i} href={`#ev-${id}-${m[1]}`} onClick={(e) => { e.preventDefault(); document.getElementById(`ev-${id}-${m[1]}`)?.scrollIntoView({ behavior: "smooth", block: "center" }); }}
        className="mx-0.5 inline-grid h-[18px] min-w-[18px] place-items-center rounded bg-panel-2 px-1 align-[2px] font-mono text-[10px] text-nv hover:bg-nv hover:text-ink">
        {m[1]}
      </a>
    );
  });
}

function Passage({ e }: { e: FactEvidence }) {
  const [a, b] = e.highlight ?? [0, 0];
  return (
    <p dir="auto" className="text-[13px] leading-relaxed text-text/75">
      {e.cut_before && "… "}
      {e.highlight ? (
        <>
          {e.passage.slice(0, a)}
          <mark className="rounded bg-nv/20 px-0.5 text-text">{e.passage.slice(a, b)}</mark>
          {e.passage.slice(b)}
        </>
      ) : e.passage}
      {e.cut_after && " …"}
    </p>
  );
}

function EvidenceCard({ e, id }: { e: FactEvidence; id: string }) {
  return (
    <article id={`ev-${id}-${e.n}`} className="min-w-0 scroll-mt-24 rounded-xl border border-line bg-panel p-3.5">
      <header className="mb-2 flex items-start gap-2">
        <span className="mt-0.5 grid h-5 min-w-5 place-items-center rounded bg-panel-2 px-1 font-mono text-[10px] text-nv">{e.n}</span>
        <a href={e.url} target="_blank" rel="noreferrer" className="group min-w-0 flex-1">
          <span className="flex items-center gap-1 text-sm font-medium group-hover:text-nv">
            <span className="truncate">{e.title}</span> <ExternalLink size={12} className="shrink-0 opacity-60" />
          </span>
          <span className="block truncate text-[11px] text-muted">
            {e.domain}{e.published ? ` · ${e.published}` : ""}
          </span>
        </a>
        <span className={`shrink-0 rounded-full border px-2 py-0.5 text-[10px] font-medium ${STANCE_CLS[e.stance]}`}>{STANCE_LABEL[e.stance]}</span>
      </header>
      {e.reason && <p dir="auto" className="mb-2 text-[13px] text-text/90">{e.reason}</p>}
      <Passage e={e} />
      {e.score !== null && (
        <p className="mt-2 font-mono text-[10px] text-muted" title="Relevance score from NVIDIA Rerank 8B (or hybrid search when the reranker is unavailable)">
          relevance {e.score.toFixed(2)}
        </p>
      )}
    </article>
  );
}

function Meter({ r }: { r: FactCheckResult }) {
  const { supports: s, contradicts: c, neutral: n } = r.counts;
  const total = Math.max(1, s + c + n);
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={`${s} passages support, ${c} contradict, ${n} are not decisive`}>
        <span className="bg-nv" style={{ width: `${(s / total) * 100}%` }} />
        <span className="bg-red-500" style={{ width: `${(c / total) * 100}%` }} />
        <span className="bg-line" style={{ width: `${(n / total) * 100}%` }} />
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        <span><b className="text-nv">{s}</b> support</span>
        <span><b className="text-red-300">{c}</b> contradict</span>
        <span><b className="text-text/80">{n}</b> not decisive</span>
        {r.agreement !== null && <span className="ms-auto">source agreement {Math.round(r.agreement * 100)}%</span>}
      </div>
    </div>
  );
}

function Group({ title, items, id, open: initial }: { title: string; items: FactEvidence[]; id: string; open: boolean }) {
  const [open, setOpen] = useState(initial);
  if (!items.length) return null;
  return (
    <section>
      <button onClick={() => setOpen(!open)} aria-expanded={open}
        className="mb-2 flex w-full items-center gap-2 text-left text-xs font-medium tracking-wider text-muted uppercase hover:text-text">
        <ChevronDown size={14} className={`transition ${open ? "" : "-rotate-90"}`} /> {title} <span className="font-mono">({items.length})</span>
      </button>
      {open && <div className="grid grid-cols-1 gap-2.5 md:grid-cols-2">{items.map((e) => <EvidenceCard key={e.n} e={e} id={id} />)}</div>}
    </section>
  );
}

function ResultView({ item, bare = false }: { item: CheckItem; bare?: boolean }) {
  if (item.status === "pending") {
    return (
      <div className="rounded-2xl border border-line bg-panel p-5">
        <p dir="auto" className="font-display text-lg">“{item.claim}”</p>
        <p className="mt-3 flex items-center gap-2 text-sm text-muted">
          <Loader2 size={15} className="animate-spin text-nv" /> Searching open sources, reranking passages and weighing the evidence…
        </p>
        <div className="shimmer mt-4 h-2.5 rounded-full" />
      </div>
    );
  }
  if (item.status === "error" || !item.result) {
    return (
      <div className="rounded-2xl border border-red-500/40 bg-red-950/20 p-5 text-sm text-red-300">
        <p dir="auto" className="mb-1 text-text/90">“{item.claim}”</p>
        <span className="flex items-center gap-2"><AlertTriangle size={15} /> {item.error}</span>
      </div>
    );
  }
  const r = item.result;
  const v = VERDICT_STYLE[r.verdict];
  const Icon = v.icon;
  const by = (st: string) => r.evidence.filter((e) => e.stance === st);
  const judged = r.evidence.some((e) => e.stance !== "unknown");
  return (
    <div className={bare ? "space-y-5" : "space-y-5 rounded-2xl border border-line bg-panel/60 p-4 md:p-5"}>
      {!bare && <div className="flex flex-col gap-3 md:flex-row md:items-start">
        <div className={`flex shrink-0 items-center gap-2.5 rounded-xl border px-3.5 py-2.5 ${v.cls}`}>
          <Icon size={22} />
          <span>
            <span className="block text-base leading-tight font-semibold">{r.label}</span>
            {r.confidence !== "none" && <span className="block text-[11px] opacity-80">{r.confidence} confidence</span>}
          </span>
        </div>
        <div className="min-w-0 flex-1">
          <p dir="auto" className="font-display text-lg leading-snug">“{r.claim}”</p>
          <p className="mt-1 text-xs text-muted">{v.blurb}</p>
        </div>
      </div>}

      {judged && <Meter r={r} />}

      {r.summary && <p dir="auto" className="text-[15px] leading-relaxed text-text/90">{withCites(r.summary, item.id)}</p>}

      <div className="space-y-4">
        <Group title="Evidence for" items={by("supports")} id={item.id} open />
        <Group title="Evidence against" items={by("contradicts")} id={item.id} open />
        <Group title="Related, not decisive" items={by("neutral")} id={item.id} open={!by("supports").length && !by("contradicts").length} />
        <Group title="Most relevant passages" items={by("unknown")} id={item.id} open />
      </div>

      <footer className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line pt-3 text-[11px] text-muted">
        <span className="flex items-center gap-1"><Zap size={11} className="text-nv" /> {r.timings.total?.toFixed(1)}s</span>
        {r.models.plan && <span><b className="font-medium text-text/80">{short(r.models.plan)}</b> planned {r.queries.length} {r.queries.length === 1 ? "query" : "queries"}</span>}
        <span>{r.sources} sources read</span>
        {r.models.rerank && <span><b className="font-medium text-text/80">Rerank 8B</b> picked {r.evidence.length} passages</span>}
        {r.models.judge && <span><b className="font-medium text-text/80">{short(r.models.judge)}</b> judged each passage</span>}
        <span className="w-full text-[10px] md:ms-auto md:w-auto">The verdict is counted from the passage labels, not written by the model.</span>
      </footer>
    </div>
  );
}


type V = FactCheckResult["verdict"] | "error";
const MARK_CLS: Record<V, string> = {
  supported: "bg-nv/15 decoration-nv", contradicted: "bg-red-500/15 decoration-red-500",
  disputed: "bg-amber-500/15 decoration-amber-500", not_enough_evidence: "bg-panel-2 decoration-muted",
  unverified: "bg-panel-2 decoration-muted", error: "bg-panel-2 decoration-muted",
};
const BAR_CLS: Record<V, string> = {
  supported: "bg-nv", contradicted: "bg-red-500", disputed: "bg-amber-500",
  not_enough_evidence: "bg-line", unverified: "bg-line", error: "bg-line",
};
const OVERALL: Record<TextCheckResult["summary"]["verdict"], { label: string; cls: string; icon: typeof CheckCircle2 }> = {
  holds_up: { label: "Holds up", cls: "border-nv/60 bg-nv/10 text-nv", icon: CheckCircle2 },
  issues: { label: "Has errors", cls: "border-red-500/60 bg-red-500/10 text-red-300", icon: XCircle },
  mixed: { label: "Partly checked", cls: "border-amber-500/60 bg-amber-500/10 text-amber-300", icon: Scale },
  unclear: { label: "Can't tell yet", cls: "border-line bg-panel-2 text-text/80", icon: CircleHelp },
};
const verdictOf = (c: TextClaim): V => c.result?.verdict ?? "error";
const labelOf = (c: TextClaim) => c.result?.label ?? "Not checked";

/** The pasted text with every checked claim marked in its verdict colour; a click jumps to its card. */
function MarkedText({ r, id }: { r: TextCheckResult; id: string }) {
  const parts: ReactNode[] = [];
  let pos = 0;
  for (const c of [...r.claims].sort((a, b) => a.start - b.start)) {
    if (c.start < pos) continue;            // overlapping quote: its card is still listed below
    parts.push(r.text.slice(pos, c.start));
    parts.push(
      <a key={c.i} href={`#tc-${id}-${c.i}`} title={`Claim ${c.i}: ${labelOf(c)}`}
        onClick={(e) => { e.preventDefault(); document.getElementById(`tc-${id}-${c.i}`)?.scrollIntoView({ behavior: "smooth", block: "center" }); }}
        className={`rounded px-0.5 text-text underline decoration-2 underline-offset-4 transition hover:brightness-110 ${MARK_CLS[verdictOf(c)]}`}>
        {r.text.slice(c.start, c.end)}
        <sup className="ms-0.5 font-mono text-[9px] text-muted">{c.i}</sup>
      </a>,
    );
    pos = c.end;
  }
  parts.push(r.text.slice(pos));
  return <p dir="auto" className="text-[15px] leading-[1.9] whitespace-pre-wrap text-text/70">{parts}</p>;
}

function ClaimCard({ c, id }: { c: TextClaim; id: string }) {
  const [open, setOpen] = useState(false);
  const v = verdictOf(c);
  const style = c.result ? VERDICT_STYLE[c.result.verdict] : VERDICT_STYLE.unverified;
  const Icon = style.icon;
  const sameAsQuote = c.claim.replace(/\W/g, "").toLowerCase() === c.quote.replace(/\W/g, "").toLowerCase();
  return (
    <article id={`tc-${id}-${c.i}`} className="scroll-mt-24 rounded-xl border border-line bg-panel p-3.5 md:p-4">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 grid h-6 min-w-6 place-items-center rounded-md bg-panel-2 font-mono text-[11px] text-muted">{c.i}</span>
        <div className="min-w-0 flex-1">
          <p dir="auto" className="text-[15px] leading-snug font-medium">{c.claim}</p>
          {!sameAsQuote && <p dir="auto" className="mt-1 text-xs text-muted">From the text: “{c.quote}”</p>}
          <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1.5">
            <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${style.cls}`}>
              <Icon size={13} /> {labelOf(c)}
            </span>
            {c.result ? (
              <span className="text-[11px] text-muted">
                <b className="text-nv">{c.result.counts.supports}</b> for · <b className="text-red-300">{c.result.counts.contradicts}</b> against · {c.result.sources} sources read
              </span>
            ) : <span className="text-[11px] text-muted">{c.error}</span>}
            {c.result && (
              <button onClick={() => setOpen(!open)} aria-expanded={open}
                className="ms-auto inline-flex items-center gap-1 rounded-lg border border-line px-2.5 py-1 text-xs text-muted transition hover:border-nv/50 hover:text-text">
                <ChevronDown size={13} className={`transition ${open ? "" : "-rotate-90"}`} /> {open ? "Hide evidence" : "Show evidence"}
              </button>
            )}
          </div>
          {c.result && !open && v !== "supported" && c.result.summary && (
            <p dir="auto" className="mt-2 line-clamp-2 text-[13px] text-text/75">{c.result.summary.replace(/\s*\[\d{1,2}\]/g, "")}</p>
          )}
        </div>
      </div>
      {open && c.result && (
        <div className="mt-4 border-t border-line pt-4">
          <ResultView item={{ id: `${id}-${c.i}`, claim: c.claim, status: "done", result: c.result }} bare />
        </div>
      )}
    </article>
  );
}

function TextResultView({ item }: { item: CheckItem }) {
  if (item.status === "pending") {
    return (
      <div className="rounded-2xl border border-line bg-panel p-5">
        <p dir="auto" className="line-clamp-3 text-sm text-text/70">{item.text}</p>
        <p className="mt-3 flex items-center gap-2 text-sm text-muted">
          <Loader2 size={15} className="animate-spin text-nv" /> Finding the checkable claims, then checking each one against open sources…
        </p>
        <p className="mt-1 text-[11px] text-muted">This usually takes 20-60 seconds: every claim gets its own search and verdict.</p>
        <div className="shimmer mt-4 h-2.5 rounded-full" />
      </div>
    );
  }
  if (item.status === "error" || !item.textResult) {
    return (
      <div className="rounded-2xl border border-red-500/40 bg-red-950/20 p-5 text-sm text-red-300">
        <p dir="auto" className="mb-1 line-clamp-2 text-text/90">{item.text}</p>
        <span className="flex items-center gap-2"><AlertTriangle size={15} /> {item.error}</span>
      </div>
    );
  }
  const r = item.textResult;
  const o = OVERALL[r.summary.verdict];
  const OIcon = o.icon;
  const order: V[] = ["supported", "contradicted", "disputed", "not_enough_evidence", "unverified", "error"];
  const total = Math.max(1, r.summary.total);
  const legend: [V, string][] = [["supported", "supported"], ["contradicted", "contradicted"], ["disputed", "disputed"], ["not_enough_evidence", "not settled"]];
  const notSettled = r.summary.counts.not_enough_evidence + r.summary.counts.unverified + r.summary.counts.error;
  return (
    <div className="space-y-5 rounded-2xl border border-line bg-panel/60 p-4 md:p-5">
      <div className="flex flex-col gap-3 md:flex-row md:items-center">
        <div className={`flex shrink-0 items-center gap-2.5 rounded-xl border px-3.5 py-2.5 ${o.cls}`}>
          <OIcon size={22} />
          <span>
            <span className="block text-base leading-tight font-semibold">{o.label}</span>
            {r.summary.score !== null && <span className="block text-[11px] opacity-80">{r.summary.score}% of judged claims supported</span>}
          </span>
        </div>
        <div className="min-w-0 flex-1">
          <p className="font-display text-lg leading-snug">{r.summary.headline}</p>
          <p className="mt-1 text-xs text-muted">Tap a marked part of your text to jump to its verdict and evidence.</p>
        </div>
      </div>

      {r.summary.total > 0 && (
        <div>
          <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img" aria-label={r.summary.headline}>
            {order.map((k) => r.summary.counts[k] ? <span key={k} className={BAR_CLS[k]} style={{ width: `${(r.summary.counts[k] / total) * 100}%` }} /> : null)}
          </div>
          <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
            {legend.map(([k, l]) => {
              const n = k === "not_enough_evidence" ? notSettled : r.summary.counts[k];
              return <span key={k} className="flex items-center gap-1.5"><span className={`h-2 w-2 rounded-full ${BAR_CLS[k]}`} /><b className="text-text/80">{n}</b> {l}</span>;
            })}
          </div>
        </div>
      )}

      <section className="rounded-xl border border-line bg-panel p-3.5 md:p-4">
        <h3 className="mb-2 text-xs font-medium tracking-wider text-muted uppercase">Your text</h3>
        <MarkedText r={r} id={item.id} />
      </section>

      {r.claims.length > 0 && (
        <section className="space-y-2.5">
          <h3 className="text-xs font-medium tracking-wider text-muted uppercase">Claims checked <span className="font-mono">({r.claims.length})</span></h3>
          {r.claims.map((c) => <ClaimCard key={c.i} c={c} id={item.id} />)}
        </section>
      )}

      {r.warnings.map((w) => <p key={w} className="flex items-start gap-2 text-xs text-amber-400"><AlertTriangle size={13} className="mt-0.5 shrink-0" /> {w}</p>)}

      <footer className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line pt-3 text-[11px] text-muted">
        <span className="flex items-center gap-1"><Zap size={11} className="text-nv" /> {r.timings.total?.toFixed(1)}s</span>
        {r.models.extract
          ? <span><b className="font-medium text-text/80">{short(r.models.extract)}</b> found {r.claims.length} {r.claims.length === 1 ? "claim" : "claims"}{r.dropped ? ` (${r.dropped} not in your text, left out)` : ""}</span>
          : <span>Claims picked in code (sentences with numbers, dates or names)</span>}
        {r.models.judge && <span><b className="font-medium text-text/80">{short(r.models.judge)}</b> judged the evidence</span>}
        <span className="w-full text-[10px] md:ms-auto md:w-auto">Each verdict is counted from the passage labels, not written by the model.</span>
      </footer>
    </div>
  );
}

export default function FactCheck({ nvidia, items, setItems }: {
  nvidia: boolean | null; items: CheckItem[]; setItems: (fn: (xs: CheckItem[]) => CheckItem[]) => void;
}) {
  const [mode, setMode] = useState<"claim" | "text" | "quote" | "cite">(() => (window.location.hash === "#cite" ? "cite" : "claim"));
  const [citeText, setCiteText] = useState("");
  const [citeFocus, setCiteFocus] = useState("all");
  const [claim, setClaim] = useState("");
  const [quote, setQuote] = useState("");
  const [author, setAuthor] = useState("");
  const [text, setText] = useState("");
  const [focus, setFocus] = useState("all");
  const busy = items.some((x) => x.status === "pending");
  const ref = useRef<HTMLTextAreaElement>(null);
  const value = mode === "claim" ? claim : mode === "text" ? text : mode === "cite" ? citeText : quote;
  const minLen = mode === "text" ? 20 : mode === "quote" ? 8 : mode === "cite" ? 12 : 3;

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "auto";
    const [lo, hi] = mode === "text" ? [150, 360] : [76, 200];
    el.style.height = Math.min(Math.max(el.scrollHeight, lo), hi) + "px";
  }, [claim, text, quote, citeText, mode]);

  const run = async (input = claim) => {
    const v = input.trim();
    if (v.length < 3 || busy) return;
    const id = `${Date.now()}`;
    setItems((xs) => [{ id, claim: v, status: "pending", kind: "claim" }, ...xs]);
    setClaim("");
    const patch = (p: Partial<CheckItem>) => setItems((xs) => xs.map((x) => (x.id === id ? { ...x, ...p } : x)));
    try {
      patch({ status: "done", result: await factCheck({ claim: v, focus }) });
    } catch (err) {
      patch({ status: "error", error: (err as Error).message || "Fact-check failed." });
    }
  };

  const runText = async (input = text) => {
    const v = input.trim();
    if (v.length < 20 || busy) return;
    const id = `${Date.now()}`;
    setItems((xs) => [{ id, claim: v.slice(0, 80), text: v, status: "pending", kind: "text" }, ...xs]);
    setText("");
    const patch = (p: Partial<CheckItem>) => setItems((xs) => xs.map((x) => (x.id === id ? { ...x, ...p } : x)));
    try {
      patch({ status: "done", textResult: await textCheck({ text: v, focus }) });
    } catch (err) {
      patch({ status: "error", error: (err as Error).message || "Text check failed." });
    }
  };

  const runQuote = async (q = quote, a = author) => {
    const v = q.trim();
    if (v.length < 8 || busy) return;
    const id = `${Date.now()}`;
    const qi: QuoteItem = { quote: v, author: a.trim() || undefined };
    setItems((xs) => [{ id, claim: v.slice(0, 80), status: "pending", kind: "quote", quote: qi }, ...xs]);
    setQuote(""); setAuthor("");
    const patch = (p: Partial<CheckItem>) => setItems((xs) => xs.map((x) => (x.id === id ? { ...x, ...p } : x)));
    try {
      patch({ status: "done", quote: { ...qi, result: await quoteCheck({ quote: v, author: qi.author }) } });
    } catch (err) {
      patch({ status: "error", error: (err as Error).message || "Quote check failed." });
    }
  };

  const runCite = async (input = citeText, f = citeFocus) => {
    const v = input.trim();
    if (v.length < 12 || busy) return;
    const id = `${Date.now()}`;
    const ci: CiteItem = { text: v, focus: f };
    setItems((xs) => [{ id, claim: v.slice(0, 80), status: "pending", kind: "cite", cite: ci }, ...xs]);
    setCiteText("");
    const patch = (p: Partial<CheckItem>) => setItems((xs) => xs.map((x) => (x.id === id ? { ...x, ...p } : x)));
    try {
      patch({ status: "done", cite: { ...ci, result: await findSources({ text: v, focus: f }) } });
    } catch (err) {
      patch({ status: "error", error: (err as Error).message || "Finding sources failed." });
    }
  };

  const submit = () => (mode === "claim" ? run() : mode === "text" ? runText() : mode === "cite" ? runCite() : runQuote());

  return (
    <div className="scroll-thin flex-1 overflow-y-auto">
      <div className="mx-auto max-w-4xl px-4 pt-10 pb-24 md:px-8 md:pt-14">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv">
            {mode === "cite" ? <CiteIcon size={12} /> : <ShieldCheck size={12} />} {mode === "quote" ? "Quote check · Wikiquote + NVIDIA Nemotron" : mode === "cite" ? "Find sources · OpenAlex + Wikipedia + NVIDIA Nemotron" : "Fact-check · NVIDIA Rerank + Nemotron"}
          </span>
          <h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">
            {mode === "claim" ? <>Heard it somewhere? <span className="text-nv">Check it.</span></>
              : mode === "text" ? <>Got a whole answer? <span className="text-nv">Check every fact.</span></>
              : mode === "cite" ? <>Need a source? <span className="text-nv">Cite real ones.</span></>
              : <>Did they really <span className="text-nv">say that?</span></>}
          </h1>
          <p className="mx-auto mt-3 max-w-xl text-sm text-muted md:text-base">
            {mode === "claim"
              ? "Paste a claim. Prajna finds the most relevant passages in open sources, labels each one as for or against, and shows you the verdict with the evidence on both sides."
              : mode === "cite"
              ? "Paste a sentence from your essay, report or article. Prajna finds real papers and encyclopedia articles that back it, shows the exact passage, and gives you the citation in APA, MLA, Chicago, Harvard or BibTeX. No made-up references."
              : mode === "quote"
              ? "Paste a quote and who it's credited to. Prajna looks it up on Wikiquote and shows what the record says: a sourced quote, a disputed one, a known misattribution, or no record at all, with the original wording and its source."
              : "Paste a paragraph, an article or an answer from any chatbot. Prajna picks out every checkable fact, checks each one against open sources and marks your text: what holds up, what doesn't."}
          </p>
        </div>

        <div className="mx-auto mt-7 flex max-w-3xl justify-center">
          <div className="scroll-thin inline-flex max-w-full overflow-x-auto rounded-xl border border-line bg-panel p-1" role="tablist" aria-label="What to check">
            {([["claim", "One claim", "Claim", ShieldCheck], ["text", "Whole text", "Text", FileSearch], ["quote", "Quote", "Quote", QuoteIcon], ["cite", "Find sources", "Sources", CiteIcon]] as const).map(([m, label, brief, Icon]) => (
              <button key={m} role="tab" aria-selected={mode === m} onClick={() => setMode(m)}
                className={`flex shrink-0 items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-sm whitespace-nowrap transition sm:px-3.5 ${
                  mode === m ? "bg-nv text-ink font-semibold" : "text-muted hover:text-text"
                }`}>
                <Icon size={14} className="hidden sm:block" /> <span className="sm:hidden">{brief}</span><span className="hidden sm:inline">{label}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="mx-auto mt-4 max-w-3xl rounded-2xl border border-line bg-panel p-2 glow focus-within:border-nv/70">
          <textarea ref={ref} value={value} maxLength={mode === "claim" ? 500 : mode === "quote" || mode === "cite" ? 600 : MAX_TEXT}
            onChange={(e) => (mode === "claim" ? setClaim(e.target.value) : mode === "text" ? setText(e.target.value) : mode === "cite" ? setCiteText(e.target.value) : setQuote(e.target.value))}
            onKeyDown={(e) => {
              if (e.key === "Enter" && (mode === "text" ? e.metaKey || e.ctrlKey : !e.shiftKey)) { e.preventDefault(); submit(); }
            }}
            placeholder={mode === "claim"
              ? "e.g. The Great Wall of China is visible from space with the naked eye."
              : mode === "cite"
              ? "e.g. The printing press, developed by Johannes Gutenberg around 1440, made books far cheaper to produce."
              : mode === "quote"
              ? "e.g. Insanity is doing the same thing over and over again and expecting different results."
              : "Paste a paragraph, an article or a chatbot answer (up to 4,000 characters)…"}
            aria-label={mode === "claim" ? "Claim to fact-check" : mode === "quote" ? "Quote to check" : mode === "cite" ? "Sentence to find sources for" : "Text to fact-check"}
            className="w-full resize-none bg-transparent px-3.5 pt-3 pb-2 text-[1.05rem] outline-none placeholder:text-muted" />
          {mode === "quote" && (
            <label className="mx-2 mb-1 flex items-center gap-2 rounded-lg border border-line bg-panel-2/60 px-3 py-2 focus-within:border-nv/60">
              <span className="shrink-0 text-xs text-muted">Said by</span>
              <input value={author} maxLength={80} onChange={(e) => setAuthor(e.target.value)}
                onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); submit(); } }}
                placeholder="Who is it credited to? (optional)" aria-label="Who the quote is credited to"
                className="min-w-0 flex-1 bg-transparent text-sm outline-none placeholder:text-muted" />
            </label>
          )}
          <div className="flex flex-wrap items-center justify-between gap-2 border-t border-line px-2 pt-2.5 pb-1.5">
            {mode === "quote" ? (
              <span className="px-1 text-[11px] text-muted">Checked against Wikiquote, the open, sourced collection of quotations.</span>
            ) : mode === "cite" ? (
              <div className="scroll-thin -mx-1 flex gap-1.5 overflow-x-auto px-1" role="group" aria-label="Kind of sources">
                {CITE_FOCUS.map((f) => (
                  <button key={f.id} onClick={() => setCiteFocus(f.id)} aria-pressed={citeFocus === f.id}
                    className={`shrink-0 rounded-full border px-3 py-1 text-xs transition ${
                      citeFocus === f.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:border-nv/40 hover:text-text"
                    }`}>
                    {f.label}
                  </button>
                ))}
              </div>
            ) : <div className="scroll-thin -mx-1 flex gap-1.5 overflow-x-auto px-1" role="group" aria-label="Sources to check">
              {FOCUS.map((f) => (
                <button key={f.id} onClick={() => setFocus(f.id)} aria-pressed={focus === f.id}
                  className={`shrink-0 rounded-full border px-3 py-1 text-xs transition ${
                    focus === f.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:border-nv/40 hover:text-text"
                  }`}>
                  {f.label}
                </button>
              ))}
            </div>}
            <div className="flex w-full items-center gap-3 sm:w-auto">
              {mode === "text" && <span className="hidden font-mono text-[10px] text-muted sm:inline">{text.length}/{MAX_TEXT}</span>}
              <button onClick={submit} disabled={busy || value.trim().length < minLen}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:bg-panel-2 disabled:text-muted sm:w-auto">
                {busy ? <Loader2 size={15} className="animate-spin" /> : mode === "claim" ? <ShieldCheck size={15} /> : mode === "quote" ? <QuoteIcon size={15} /> : mode === "cite" ? <CiteIcon size={15} /> : <FileSearch size={15} />}
                {busy ? (mode === "cite" ? "Searching…" : "Checking…") : mode === "claim" ? "Check claim" : mode === "quote" ? "Check quote" : mode === "cite" ? "Find sources" : "Check every fact"}
              </button>
            </div>
          </div>
        </div>
        {nvidia === false && (
          <p className="mx-auto mt-3 max-w-3xl text-center text-xs text-amber-400">
            NVIDIA NIM is not configured here, so Prajna can show the evidence but not judge it.
          </p>
        )}

        {items.length === 0 && mode === "claim" && (
          <div className="mx-auto mt-6 grid max-w-3xl gap-2 sm:grid-cols-2">
            {EXAMPLES.map((q) => (
              <button key={q} onClick={() => run(q)}
                className="group flex items-start gap-3 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left transition hover:border-nv/60 hover:bg-panel">
                <ShieldCheck size={16} className="mt-0.5 shrink-0 text-muted group-hover:text-nv" />
                <span className="text-[13px] text-text/85 group-hover:text-text">{q}</span>
              </button>
            ))}
          </div>
        )}
        {mode === "text" && !items.some((x) => x.kind === "text") && (
          <div className="mx-auto mt-6 grid max-w-3xl gap-2 sm:grid-cols-2">
            {TEXT_EXAMPLES.map((q) => (
              <button key={q.label} onClick={() => runText(q.text)} disabled={busy}
                className="group flex items-start gap-3 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left transition hover:border-nv/60 hover:bg-panel">
                <FileSearch size={16} className="mt-0.5 shrink-0 text-muted group-hover:text-nv" />
                <span>
                  <span className="block text-[13px] font-medium text-text/90 group-hover:text-text">{q.label}</span>
                  <span className="mt-0.5 line-clamp-2 block text-[12px] text-muted">{q.text}</span>
                </span>
              </button>
            ))}
          </div>
        )}
        {mode === "quote" && !items.some((x) => x.kind === "quote") && (
          <div className="mx-auto mt-6 grid max-w-3xl gap-2 sm:grid-cols-2">
            {QUOTE_EXAMPLES.map((q) => (
              <button key={q.quote} onClick={() => runQuote(q.quote, q.author)} disabled={busy}
                className="group flex items-start gap-3 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left transition hover:border-nv/60 hover:bg-panel">
                <QuoteIcon size={16} className="mt-0.5 shrink-0 text-muted group-hover:text-nv" />
                <span>
                  <span className="block text-[13px] text-text/90 group-hover:text-text">“{q.quote}”</span>
                  <span className="mt-0.5 block text-[12px] text-muted">— {q.author}</span>
                </span>
              </button>
            ))}
          </div>
        )}
        {mode === "cite" && !items.some((x) => x.kind === "cite") && (
          <div className="mx-auto mt-6 grid max-w-3xl gap-2 sm:grid-cols-2">
            {CITE_EXAMPLES.map((q) => (
              <button key={q.label} onClick={() => runCite(q.text, "all")} disabled={busy}
                className="group flex items-start gap-3 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left transition hover:border-nv/60 hover:bg-panel">
                <CiteIcon size={16} className="mt-0.5 shrink-0 text-muted group-hover:text-nv" />
                <span>
                  <span className="block text-[13px] font-medium text-text/90 group-hover:text-text">{q.label}</span>
                  <span className="mt-0.5 line-clamp-2 block text-[12px] text-muted">{q.text}</span>
                </span>
              </button>
            ))}
          </div>
        )}
        {items.length > 0 && (
          <div className="mx-auto mt-8 max-w-3xl space-y-6">
            {items.map((it) => (it.kind === "text" ? <TextResultView key={it.id} item={it} />
              : it.kind === "cite" && it.cite ? <CiteResultView key={it.id} item={it.cite} status={it.status} error={it.error} />
              : it.kind === "quote" && it.quote ? <QuoteResultView key={it.id} id={it.id} item={it.quote} status={it.status} error={it.error} />
              : <ResultView key={it.id} item={it} />))}
          </div>
        )}
      </div>
    </div>
  );
}
