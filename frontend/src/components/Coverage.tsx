import { AlertTriangle, ArrowUpRight, CircleCheck, CircleDashed, ExternalLink, Loader2, RefreshCw, Search, SearchX } from "lucide-react";
import { useEffect, useState } from "react";
import { getCoverage, type CoverageItem, type CoverageResult, type CoverageStatus, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, CoverageResult>();

/** "nvidia/nemotron-3.5-lightning-30b-a3b" -> "Nemotron 3.5 Lightning" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const STYLE: Record<CoverageStatus, { label: string; legend: string; chip: string; bar: string; stripe: string }> = {
  answered: { label: "Answered", legend: "answered with a source", chip: "border-nv/50 bg-nv/10 text-nv", bar: "bg-nv", stripe: "border-s-nv" },
  unsourced: { label: "No source", legend: "answered, no source backs it", chip: "border-sky-500/50 bg-sky-500/10 text-sky-300", bar: "bg-sky-500", stripe: "border-s-sky-500" },
  skipped: { label: "Left out", legend: "in the sources, left out of the answer", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", bar: "bg-amber-400", stripe: "border-s-amber-400" },
  gap: { label: "Not covered", legend: "not covered anywhere yet", chip: "border-red-500/50 bg-red-500/10 text-red-300", bar: "bg-red-500", stripe: "border-s-red-500" },
};
const ORDER: CoverageStatus[] = ["answered", "unsourced", "skipped", "gap"];

function headline(r: CoverageResult) {
  const s = r.summary;
  if (!s.aspects) return { icon: CircleDashed, tone: "text-muted", text: "No parts to check for this question" };
  if (s.answered === s.aspects) return { icon: CircleCheck, tone: "text-nv", text: `All ${s.aspects} parts of this question are answered with a source` };
  const open = s.skipped + s.gap;
  return {
    icon: open ? SearchX : CircleCheck, tone: open ? "text-amber-300" : "text-nv",
    text: `${s.answered} of ${s.aspects} parts answered with a source` + (open ? ` · ${open} still open` : ""),
  };
}

function Meter({ r }: { r: CoverageResult }) {
  const total = Math.max(1, r.summary.aspects);
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={ORDER.map((k) => `${r.summary[k]} ${STYLE[k].legend}`).join(", ")}>
        {ORDER.map((k) => r.summary[k] > 0 && (
          <span key={k} className={`${STYLE[k].bar} border-e border-ink/60 last:border-0`} style={{ width: `${(r.summary[k] / total) * 100}%` }} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        {ORDER.map((k) => (
          <span key={k} className="flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-sm ${STYLE[k].bar}`} /> <b className="font-mono text-text/85">{r.summary[k]}</b> {STYLE[k].legend}
          </span>
        ))}
      </div>
    </div>
  );
}

function Strength({ label, v, t }: { label: string; v: number; t: number }) {
  const pct = Math.round(v * 100);
  return (
    <span className="flex items-center gap-1.5" title={`${label} match ${pct} / 100 (covered from ${Math.round(t * 100)})`}>
      <span className="text-[10.5px] uppercase tracking-wide text-muted">{label}</span>
      <span className="h-1.5 w-12 overflow-hidden rounded-full bg-panel-2">
        <span className={`block h-full ${v >= t ? "bg-nv" : v >= t * 0.7 ? "bg-amber-400" : "bg-line"}`} style={{ width: `${Math.max(4, pct)}%` }} />
      </span>
      <span className="font-mono text-[11px] text-text/80">{pct}</span>
    </span>
  );
}

const NOTE: Record<CoverageStatus, string> = {
  answered: "",
  unsourced: "The answer addresses this, but none of the passages Prajna read backs it. Treat it with care.",
  skipped: "The answer leaves this out, although a source Prajna read covers it:",
  gap: "Neither the answer nor any source Prajna found covers this yet.",
};

function Aspect({ x, r, onAsk }: { x: CoverageItem; r: CoverageResult; onAsk?: (q: string) => void }) {
  const src = x.source ? r.sources.find((s) => s.n === x.source!.n) : undefined;
  const open = x.status !== "answered";
  return (
    <article className={`rounded-xl border border-line border-s-4 ${STYLE[x.status].stripe} bg-panel/40 p-3.5`}>
      <div className="flex flex-wrap items-start gap-2">
        <p dir="auto" className="min-w-0 flex-1 text-[15px] font-medium leading-snug">
          <span className="me-1.5 font-mono text-xs font-normal text-muted">Q{x.i + 1}</span>{x.q}
        </p>
        <span className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${STYLE[x.status].chip}`}>{STYLE[x.status].label}</span>
      </div>
      {NOTE[x.status] && <p className="mt-2 text-[12.5px] text-muted">{NOTE[x.status]}</p>}
      {x.answer && x.status !== "skipped" && x.status !== "gap" && (
        <div className="mt-2.5 rounded-lg border border-line bg-ink/30 p-3">
          <p className="text-[10.5px] uppercase tracking-wide text-muted">The answer says</p>
          <p dir="auto" className="mt-1 text-[13px] leading-relaxed text-text/85">
            {x.answer.text}{x.answer.cites.map((n) => <span key={n} className="cite">{n}</span>)}
          </p>
        </div>
      )}
      {x.source && x.status !== "unsourced" && x.status !== "gap" && (
        <div className="mt-2 rounded-lg border border-line bg-ink/30 p-3">
          <a href={src?.url} target="_blank" rel="noreferrer" className="group flex min-w-0 items-center gap-1.5 text-[12.5px] font-medium">
            <span className="cite !m-0">{x.source.n}</span>
            <span className="truncate group-hover:text-nv">{src?.title || `Source ${x.source.n}`}</span>
            <ExternalLink size={11} className="shrink-0 opacity-60" />
          </a>
          {x.source.quote && <p dir="auto" className="mt-1.5 text-[12.5px] leading-relaxed text-text/75">“{x.source.quote}”</p>}
        </div>
      )}
      <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2">
        <Strength label="Answer" v={x.answer_score} t={r.threshold} />
        <Strength label="Sources" v={x.source_score} t={r.threshold} />
        {open && onAsk && (
          <button onClick={() => onAsk(x.q)}
            className="ms-auto inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv transition hover:border-nv">
            {x.status === "unsourced" ? <><Search size={12} /> Find sources</> : <><ArrowUpRight size={12} /> Search this</>}
          </button>
        )}
      </div>
    </article>
  );
}

export default function Coverage({ turn, threadId, onAsk }: { turn: Turn; threadId: string | null; onAsk?: (q: string) => void }) {
  const id = turn.turnId;
  const [res, setRes] = useState<CoverageResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [only, setOnly] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getCoverage({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!res && turn.stage === "done") load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, threadId, turn.stage]);

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to check." : "The coverage check starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Nemotron is listing what a complete answer needs, and NVIDIA Rerank is checking each part…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="shimmer h-32 rounded-xl" />
        <div className="shimmer h-32 rounded-xl" />
      </div>
    );
  }
  if (error && !res) {
    return (
      <div className="mt-6 flex flex-wrap items-center gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
        <AlertTriangle size={16} /> {error}
        <button onClick={() => load()} className="ms-auto rounded-lg border border-red-800 px-2.5 py-1 text-xs hover:bg-red-900/40">Try again</button>
      </div>
    );
  }
  if (!res) return null;
  const h = headline(res);
  const Icon = h.icon;
  const flagged = res.items.filter((x) => x.status !== "answered");
  const shown = only ? flagged : res.items;
  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              {res.model
                ? <>Parts a complete answer needs, listed from the question alone by <span className="text-nv">NVIDIA {short(res.model)}</span></>
                : <>Parts taken from the searches Prajna planned for this question</>}
              {res.rerank
                ? <> · each checked against the answer and every passage by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span> + shared words</>
                : <> · matched by shared words only</>}
            </p>
          </div>
          {res.summary.score !== null && (
            <div className="flex w-full items-baseline gap-2 ps-[34px] sm:block sm:w-auto sm:shrink-0 sm:ps-0 sm:text-end" title="Share of the question's parts answered with a source (a part answered without a source counts half), 0-100">
              <div className="font-display text-2xl font-semibold leading-none">{res.summary.score}</div>
              <div className="text-[10.5px] uppercase tracking-wide text-muted sm:mt-1">Coverage</div>
            </div>
          )}
        </div>
        <div className="mt-4"><Meter r={res} /></div>
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            {res.mode !== "nvidia" && (
              <button onClick={() => load(true)} disabled={loading}
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Retry with NVIDIA
              </button>
            )}
          </div>
        )}
      </section>

      {res.items.length > 0 && (
        <div className="mt-5 flex flex-wrap items-center gap-2 text-xs" role="group" aria-label="Show parts">
          <button onClick={() => setOnly(false)} aria-pressed={!only}
            className={`rounded-full border px-2.5 py-1 transition ${!only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
            All parts <span className="font-mono">{res.items.length}</span>
          </button>
          <button onClick={() => setOnly(true)} aria-pressed={only}
            className={`rounded-full border px-2.5 py-1 transition ${only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
            What's missing <span className="font-mono">{flagged.length}</span>
          </button>
        </div>
      )}
      <div className="mt-3 space-y-3">
        {shown.map((x) => <Aspect key={x.i} x={x} r={res} onAsk={onAsk} />)}
        {only && !flagged.length && <p className="text-sm text-muted">Nothing missing: every part of this question is answered with a source.</p>}
      </div>
      <p className="mt-4 text-[11px] text-muted">
        The parts come from the question only, never from the answer, so they show what a reader needs rather than what the answer
        happens to say. Each part's match = 60% NVIDIA Rerank 8B (how well the best passage or sentence matches it, measured against
        how well the question itself matches) + 40% shared words; {Math.round(res.threshold * 100)} or more counts as covered.
        Prajna checks only the passages it retrieved; a source may say more elsewhere.
      </p>
    </div>
  );
}
