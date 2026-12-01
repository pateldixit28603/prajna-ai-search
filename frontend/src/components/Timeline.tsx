import { AlertTriangle, Check, CheckCircle2, Copy, ExternalLink, History, Loader2, Zap } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { buildTimeline, type TimelineEvent, type TimelineEvidence, type TimelineResult } from "../lib/api";

export type TimelineItem = { id: string; topic: string; status: "pending" | "done" | "error"; result?: TimelineResult; error?: string };

const EXAMPLES = ["History of the Internet", "Chandrayaan programme", "NVIDIA", "Large language models"];

const FOCUS = [
  { id: "all", label: "All sources" },
  { id: "wiki", label: "Encyclopedia" },
  { id: "academic", label: "Academic" },
  { id: "tech", label: "Tech news" },
];

const short = (m: string | null) => (m ? m.split("/").pop()!.replace("nemotron-3.5-", "Nemotron ").replace(/-/g, " ") : "");

function jump(id: string, n: string) {
  document.getElementById(`tl-${id}-${n}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
}

function Cite({ id, n }: { id: string; n: number | string }) {
  return (
    <a href={`#tl-${id}-${n}`} onClick={(e) => { e.preventDefault(); jump(id, String(n)); }}
      className="mx-0.5 inline-grid h-[18px] min-w-[18px] place-items-center rounded bg-panel-2 px-1 align-[2px] font-mono text-[10px] text-nv hover:bg-nv hover:text-ink">
      {n}
    </a>
  );
}

function withCites(text: string, id: string): ReactNode[] {
  return text.split(/(\[\d{1,2}\])/g).map((part, i) => {
    const m = part.match(/^\[(\d{1,2})\]$/);
    return m ? <Cite key={i} id={id} n={m[1]} /> : part;
  });
}

/** Years between two events, for the "N years later" gap marker. */
function gapLabel(prev: TimelineEvent, next: TimelineEvent): string | null {
  const years = next.date.year - prev.date.year - (prev.date.year < 0 && next.date.year > 0 ? 1 : 0);
  if (years < 10) return null;
  return years >= 1000 ? `${(years / 1000).toFixed(years % 1000 ? 1 : 0)}k years later` : `${years} years later`;
}

function StatusBadge({ s }: { s: TimelineEvent["status"] }) {
  if (s === "verified") {
    return (
      <span title="The year of this event appears in the passage it cites."
        className="inline-flex items-center gap-1 text-[10px] font-medium tracking-wide text-nv uppercase">
        <CheckCircle2 size={11} /> date in source
      </span>
    );
  }
  return (
    <span title={s === "uncited" ? "The model gave no citation for this event. Treat it with care."
      : "This year was not found in the cited passage. Check the source before relying on it."}
      className="inline-flex items-center gap-1 rounded border border-amber-500/40 px-1 text-[10px] font-medium tracking-wide text-amber-300 uppercase">
      <AlertTriangle size={10} /> {s === "uncited" ? "no citation" : "date not in source"}
    </span>
  );
}

const COLS = "grid grid-cols-[5.5rem_1fr] gap-3 sm:grid-cols-[7.5rem_1fr] sm:gap-5";

function EventRow({ ev, id, last, gap }: { ev: TimelineEvent; id: string; last: boolean; gap: string | null }) {
  return (
    <li>
      {gap && (
        <div className={COLS} aria-hidden>
          <span />
          <span className="-mt-3 mb-3 border-l border-dashed border-line pl-5 text-[10px] tracking-wider text-muted uppercase">{gap}</span>
        </div>
      )}
    <div className={`relative ${COLS}`}>
      <div className="pt-0.5 text-right">
        <span className={`font-mono font-semibold text-text ${ev.date.precision === "year" ? "text-[15px]" : "text-[11.5px] sm:text-[13px]"}`}>
          {ev.date.label}
        </span>
      </div>
      <div className={`relative border-l border-line pl-5 ${last ? "pb-1" : "pb-6"}`}>
        <span className={`absolute top-1.5 -left-[6px] h-[11px] w-[11px] rounded-full border-2 border-ink ${
          ev.status === "verified" ? "bg-nv shadow-[0_0_8px_#76b90080]" : "bg-amber-500"}`} aria-hidden />
        <h3 dir="auto" className="text-[15px] leading-snug font-medium text-text">
          {ev.title}
          {ev.cites.map((n) => <Cite key={n} id={id} n={n} />)}
        </h3>
        {ev.detail && <p dir="auto" className="mt-1 text-[13.5px] leading-relaxed text-text/70">{ev.detail}</p>}
        <div className="mt-1.5"><StatusBadge s={ev.status} /></div>
      </div>
    </div>
    </li>
  );
}

/** Highlight the years this timeline uses, so you can see where each date came from. */
function markYears(text: string, years: Set<string>): ReactNode[] {
  if (!years.size) return [text];
  const re = new RegExp(`(?<![\\d.,])(${[...years].join("|")})(?!\\d)`, "g");
  return text.split(re).map((part, i) => (years.has(part) && i % 2 === 1
    ? <mark key={i} className="rounded bg-nv/20 px-0.5 text-text">{part}</mark> : part));
}

function EvidenceCard({ e, id, years }: { e: TimelineEvidence; id: string; years: Set<string> }) {
  return (
    <article id={`tl-${id}-${e.n}`} className={`min-w-0 scroll-mt-24 rounded-xl border bg-panel p-3 ${e.used ? "border-line" : "border-line/60 opacity-75"}`}>
      <header className="mb-1.5 flex items-start gap-2">
        <span className="mt-0.5 grid h-5 min-w-5 place-items-center rounded bg-panel-2 px-1 font-mono text-[10px] text-nv">{e.n}</span>
        <a href={e.url} target="_blank" rel="noreferrer" className="group min-w-0 flex-1">
          <span className="flex items-center gap-1 text-sm font-medium group-hover:text-nv">
            <span className="truncate">{e.title}</span> <ExternalLink size={12} className="shrink-0 opacity-60" />
          </span>
          <span className="block truncate text-[11px] text-muted">{e.domain}{e.published ? ` · ${e.published}` : ""}{e.used ? "" : " · not used"}</span>
        </a>
        {e.score !== null && <span className="shrink-0 font-mono text-[10px] text-muted" title="Relevance score from NVIDIA Rerank 8B">{e.score.toFixed(2)}</span>}
      </header>
      <p dir="auto" className="line-clamp-4 text-[12.5px] leading-relaxed text-text/70">{markYears(e.passage, years)}</p>
    </article>
  );
}

function toMarkdown(r: TimelineResult): string {
  const mark = (e: TimelineEvent) => (e.status === "verified" ? "" : e.status === "uncited" ? " _(no citation)_" : " _(date not in source)_");
  const lines = [`# Timeline: ${r.topic}`, "", r.summary, "",
    ...r.events.map((e) => `- **${e.date.label}**: ${e.title}${e.cites.map((n) => ` [${n}]`).join("")}${e.detail ? `. ${e.detail}` : ""}${mark(e)}`),
    "", "Sources:", ...r.evidence.filter((e) => e.used).map((e) => `[${e.n}] ${e.title}: ${e.url}`), "",
    "Made with Prajna Timeline (NVIDIA Nemotron + Rerank 8B)."];
  return lines.join("\n");
}

function ResultView({ item }: { item: TimelineItem }) {
  const [copied, setCopied] = useState(false);
  const [showAll, setShowAll] = useState(false);
  if (item.status === "pending") {
    return (
      <div className="rounded-2xl border border-line bg-panel p-5">
        <p className="font-display text-lg">Timeline: {item.topic}</p>
        <p className="mt-3 flex items-center gap-2 text-sm text-muted">
          <Loader2 size={15} className="animate-spin text-nv" /> Searching, reranking passages and pulling out dated events…
        </p>
        <div className="shimmer mt-4 h-2.5 rounded-full" />
      </div>
    );
  }
  if (item.status === "error" || !item.result) {
    return (
      <div className="rounded-2xl border border-red-500/40 bg-red-950/20 p-5 text-sm text-red-300">
        <p className="mb-1 text-text/90">Timeline: {item.topic}</p>
        <span className="flex items-center gap-2"><AlertTriangle size={15} /> {item.error}</span>
      </div>
    );
  }
  const r = item.result;
  const st = r.stats;
  const years = new Set(r.events.map((e) => String(Math.abs(e.date.year))));
  const evidence = showAll ? r.evidence : r.evidence.filter((e) => e.used);
  const copy = async () => {
    try { await navigator.clipboard.writeText(toMarkdown(r)); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch { /* clipboard blocked */ }
  };
  return (
    <div className="space-y-5 rounded-2xl border border-line bg-panel/60 p-4 md:p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 dir="auto" className="font-display text-xl leading-snug font-semibold md:text-2xl"><span className="text-muted font-normal">Timeline of</span> {r.topic}</h2>
          {st.from && (
            <p className="mt-0.5 text-xs text-muted">
              <span className="font-mono text-text/80">{st.from}{st.to && st.to !== st.from ? ` – ${st.to}` : ""}</span> · {st.events} events
            </p>
          )}
        </div>
        {r.events.length > 0 && (
          <button onClick={copy} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1.5 text-xs text-muted transition hover:border-nv/60 hover:text-text">
            {copied ? <Check size={13} className="text-nv" /> : <Copy size={13} />} {copied ? "Copied" : "Copy as Markdown"}
          </button>
        )}
      </div>

      {st.events > 0 && (
        <div>
          <div className="flex h-2 overflow-hidden rounded-full bg-panel-2" role="img"
            aria-label={`${st.verified} of ${st.events} dates found in their cited source`}>
            <span className="bg-nv" style={{ width: `${(st.verified / st.events) * 100}%` }} />
            <span className="bg-amber-500" style={{ width: `${((st.unverified + st.uncited) / st.events) * 100}%` }} />
          </div>
          <p className="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
            <span><b className="text-nv">{st.verified}</b> of {st.events} dates found in the cited passage</span>
            {st.unverified > 0 && <span><b className="text-amber-300">{st.unverified}</b> date not in source</span>}
            {st.uncited > 0 && <span><b className="text-amber-300">{st.uncited}</b> without citation</span>}
          </p>
        </div>
      )}

      {r.summary && <p dir="auto" className="text-[15px] leading-relaxed text-text/90">{withCites(r.summary, item.id)}</p>}

      {r.events.length > 0 && (
        <ol className="pt-1" aria-label={`Timeline of ${r.topic}`}>
          {r.events.map((ev, i) => (
            <EventRow key={`${ev.date.sort}-${i}`} ev={ev} id={item.id} last={i === r.events.length - 1}
              gap={i > 0 ? gapLabel(r.events[i - 1], ev) : null} />
          ))}
        </ol>
      )}

      {r.evidence.length > 0 && (
        <section>
          <div className="mb-2 flex items-center justify-between gap-2">
            <h3 className="text-xs font-medium tracking-wider text-muted uppercase">Sources <span className="font-mono">({evidence.length})</span></h3>
            {r.evidence.some((e) => !e.used) && (
              <button onClick={() => setShowAll((x) => !x)} className="text-[11px] text-muted underline-offset-2 hover:text-text hover:underline">
                {showAll ? "Show cited only" : `Show all ${r.evidence.length} passages read`}
              </button>
            )}
          </div>
          <div className="grid gap-2 md:grid-cols-2">
            {evidence.map((e) => <EvidenceCard key={e.n} e={e} id={item.id} years={years} />)}
          </div>
        </section>
      )}

      <footer className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line pt-3 text-[11px] text-muted">
        <span className="flex items-center gap-1"><Zap size={11} className="text-nv" /> {r.timings.total?.toFixed(1)}s</span>
        {r.models.plan && <span><b className="font-medium text-text/80">{short(r.models.plan)}</b> planned {r.queries.length} queries</span>}
        <span>{r.sources} sources read</span>
        {r.models.rerank && <span><b className="font-medium text-text/80">Rerank 8B</b> picked {r.evidence.length} passages</span>}
        {r.models.write ? <span><b className="font-medium text-text/80">{short(r.models.write)}</b> found the events</span>
          : <span className="text-amber-400">NVIDIA unavailable: dated sentences quoted instead</span>}
        <span className="w-full text-[10px] md:ms-auto md:w-auto">Every date is checked against its cited passage in code.</span>
      </footer>
    </div>
  );
}

export default function Timeline({ nvidia, items, setItems, seed, onSeedUsed }: {
  nvidia: boolean | null; items: TimelineItem[]; setItems: (fn: (xs: TimelineItem[]) => TimelineItem[]) => void;
  seed: string | null; onSeedUsed: () => void;
}) {
  const [topic, setTopic] = useState("");
  const [focus, setFocus] = useState("all");
  const busy = items.some((x) => x.status === "pending");
  const ready = topic.trim().length >= 2;

  const run = async (x = topic) => {
    const T = x.trim();
    if (T.length < 2 || busy) return;
    const id = `${Date.now()}`;
    setItems((xs) => [{ id, topic: T, status: "pending" }, ...xs]);
    setTopic("");
    const patch = (p: Partial<TimelineItem>) => setItems((xs) => xs.map((it) => (it.id === id ? { ...it, ...p } : it)));
    try {
      patch({ status: "done", result: await buildTimeline({ topic: T, focus }) });
    } catch (err) {
      patch({ status: "error", error: (err as Error).message || "Timeline failed." });
    }
  };

  useEffect(() => {
    if (seed && !busy) { onSeedUsed(); run(seed); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seed]);

  return (
    <div className="scroll-thin flex-1 overflow-y-auto">
      <div className="mx-auto max-w-4xl px-4 pt-10 pb-24 md:px-8 md:pt-14">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv">
            <History size={12} /> Timeline · NVIDIA Rerank + Nemotron
          </span>
          <h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">
            Any history, <span className="text-nv">in order.</span>
          </h1>
          <p className="mx-auto mt-3 max-w-xl text-sm text-muted md:text-base">
            Name a topic, a company, a mission or an idea. Prajna pulls the dated events out of open sources and puts them
            in order, and checks every date against the passage it came from.
          </p>
        </div>

        <form onSubmit={(e) => { e.preventDefault(); if (ready) run(); }}
          className="mx-auto mt-8 max-w-3xl rounded-2xl border border-line bg-panel p-3 glow focus-within:border-nv/70">
          <input value={topic} onChange={(e) => setTopic(e.target.value)} maxLength={200}
            placeholder="A topic, e.g. History of the Internet" aria-label="Topic for the timeline"
            className="w-full min-w-0 rounded-xl border border-line bg-ink/40 px-3.5 py-3 text-[1.02rem] outline-none transition placeholder:text-muted focus:border-nv/70" />
          <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 border-t border-line px-1 pt-2.5">
            <div className="scroll-thin -mx-1 flex gap-1.5 overflow-x-auto px-1" role="group" aria-label="Sources to use">
              {FOCUS.map((f) => (
                <button type="button" key={f.id} onClick={() => setFocus(f.id)} aria-pressed={focus === f.id}
                  className={`shrink-0 rounded-full border px-3 py-1 text-xs transition ${
                    focus === f.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:border-nv/40 hover:text-text"
                  }`}>
                  {f.label}
                </button>
              ))}
            </div>
            <button type="submit" disabled={busy || !ready}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:bg-panel-2 disabled:text-muted sm:w-auto">
              {busy ? <Loader2 size={15} className="animate-spin" /> : <History size={15} />}
              {busy ? "Building…" : "Build timeline"}
            </button>
          </div>
        </form>
        {nvidia === false && (
          <p className="mx-auto mt-3 max-w-3xl text-center text-xs text-amber-400">
            NVIDIA NIM is not configured here, so Prajna will list dated sentences quoted from the sources instead.
          </p>
        )}

        {items.length === 0 ? (
          <div className="mx-auto mt-6 grid max-w-3xl gap-2 sm:grid-cols-2">
            {EXAMPLES.map((x) => (
              <button key={x} onClick={() => run(x)}
                className="group flex items-center gap-3 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left transition hover:border-nv/60 hover:bg-panel">
                <History size={16} className="shrink-0 text-muted group-hover:text-nv" />
                <span className="text-[13px] text-text/85 group-hover:text-text">{x}</span>
              </button>
            ))}
          </div>
        ) : (
          <div className="mx-auto mt-8 max-w-3xl space-y-6">
            {items.map((it) => <ResultView key={it.id} item={it} />)}
          </div>
        )}
      </div>
    </div>
  );
}
