import { AlertTriangle, Check, CircleSlash, Cpu, Loader2, Server, Timer, Zap } from "lucide-react";
import type { Trace, TraceStage, TraceStatus, Turn } from "../lib/api";

const STATUS: Record<TraceStatus, { label: string; cls: string }> = {
  ok: { label: "OK", cls: "border-nv/40 bg-nv-soft text-nv" },
  backup: { label: "Backup model", cls: "border-amber-500/40 bg-amber-500/10 text-amber-300" },
  fallback: { label: "Fallback", cls: "border-amber-500/40 bg-amber-500/10 text-amber-300" },
  partial: { label: "Partial", cls: "border-amber-500/40 bg-amber-500/10 text-amber-300" },
  extractive: { label: "Quoted from sources", cls: "border-amber-500/40 bg-amber-500/10 text-amber-300" },
  skipped: { label: "Skipped", cls: "border-line text-muted" },
};

const fmt = (ms: number | null | undefined) =>
  ms == null ? "–" : ms >= 1000 ? `${(ms / 1000).toFixed(1)}s` : `${Math.round(ms)}ms`;

function Stat({ label, value, icon: Icon, tone = "" }: { label: string; value: string; icon: typeof Zap; tone?: string }) {
  return (
    <div className="rounded-xl border border-line bg-panel/60 px-3 py-2.5">
      <div className="flex items-center gap-1.5 text-[11px] text-muted"><Icon size={12} className={tone} /> {label}</div>
      <div className="mt-0.5 font-mono text-lg leading-tight">{value}</div>
    </div>
  );
}

/** Where the time went: one bar, NVIDIA stages in green, server-side work in grey. */
function TimeBar({ t }: { t: Trace }) {
  const segs = t.stages.filter((s) => (s.ms ?? 0) > 0).map((s) => ({ id: s.id, title: s.title, ms: s.ms as number, nv: s.kind === "nvidia" }));
  const total = Math.max(t.total_ms ?? 0, segs.reduce((a, s) => a + s.ms, 0));
  if (!total || !segs.length) return null;
  const other = total - segs.reduce((a, s) => a + s.ms, 0);
  const all = other > total * 0.02 ? [...segs, { id: "other", title: "Other", ms: other, nv: false }] : segs;
  const shade: Record<string, string> = { plan: "bg-nv/60", embed: "bg-nv/80", rerank: "bg-nv", answer: "bg-nv/90", followups: "bg-nv/50" };
  return (
    <div>
      <div className="flex h-2.5 w-full overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={all.map((s) => `${s.title} ${fmt(s.ms)}`).join(", ")}>
        {all.map((s) => (
          <div key={s.id} title={`${s.title}: ${fmt(s.ms)}`} style={{ width: `${(s.ms / total) * 100}%` }}
            className={`h-full border-e border-ink/60 last:border-0 ${s.nv ? shade[s.id] ?? "bg-nv" : s.id === "other" ? "bg-line" : "bg-muted/50"}`} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        {all.map((s) => (
          <span key={s.id} className="flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-sm ${s.nv ? "bg-nv" : s.id === "other" ? "bg-line" : "bg-muted/50"}`} />
            {s.title} <span className="font-mono text-text/80">{fmt(s.ms)}</span>
          </span>
        ))}
      </div>
    </div>
  );
}

function Ranked({ t }: { t: Trace }) {
  if (!t.ranked.length) return null;
  const scores = t.ranked.map((r) => r.score);
  const lo = Math.min(...scores), hi = Math.max(...scores);
  const pct = (s: number) => (hi === lo ? 100 : 8 + ((s - lo) / (hi - lo)) * 92);
  return (
    <div className="mt-3 overflow-hidden rounded-xl border border-line">
      <div className="flex items-center justify-between bg-panel-2/60 px-3 py-1.5 text-[11px] text-muted">
        <span>Top passages after ranking</span>
        <span>{t.score_kind === "rerank" ? "reranker score (higher = more relevant)" : "fused rank score"}</span>
      </div>
      <ol className="divide-y divide-line">
        {t.ranked.map((r) => (
          <li key={r.rank} className="grid grid-cols-[1.5rem_minmax(0,1fr)] gap-x-2 px-3 py-2 sm:grid-cols-[1.5rem_8rem_minmax(0,1fr)]">
            <span className="pt-0.5 font-mono text-[11px] text-muted">{r.rank}</span>
            <div className="col-start-2 flex items-center gap-2 sm:col-start-auto">
              <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-panel-2">
                <div className="h-full rounded-full bg-nv" style={{ width: `${pct(r.score)}%` }} />
              </div>
              <span className="w-12 text-end font-mono text-[11px] text-text/80">{t.score_kind === "rerank" ? r.score.toFixed(2) : r.score.toFixed(3)}</span>
            </div>
            <div className="col-start-2 min-w-0 sm:col-start-auto">
              <div className="flex flex-wrap items-center gap-1.5 text-[13px]">
                {r.n ? <span className="cite !m-0">{r.n}</span> : <span className="rounded-full border border-line px-1.5 text-[10px] text-muted">not used</span>}
                <span className="truncate font-medium">{r.title}</span>
                <span className="text-[11px] text-muted">{r.source}</span>
                {r.cited && <span className="flex items-center gap-0.5 text-[11px] text-nv"><Check size={11} /> cited</span>}
              </div>
              <p dir="auto" className="mt-0.5 line-clamp-2 text-[12px] text-muted">{r.text}…</p>
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}

function StageExtra({ s, t }: { s: TraceStage; t: Trace }) {
  if (s.id === "plan" && t.queries.length)
    return (
      <div className="mt-2 flex flex-wrap gap-1.5">
        {t.queries.map((q) => <span key={q} dir="auto" className="rounded-md bg-panel-2 px-2 py-0.5 font-mono text-[11px]">{q}</span>)}
      </div>
    );
  if (s.id === "search" && t.sources.length)
    return (
      <div className="mt-2 grid gap-1.5 sm:grid-cols-2">
        {t.sources.map((x) => (
          <div key={x.name} className="flex items-center justify-between gap-2 rounded-lg border border-line px-2.5 py-1.5 text-[12px]">
            <span className="flex min-w-0 items-center gap-1.5">
              {x.error && !x.docs ? <CircleSlash size={12} className="shrink-0 text-amber-400" /> : <Check size={12} className="shrink-0 text-nv" />}
              <span className="truncate">{x.label}</span>
            </span>
            <span className="shrink-0 font-mono text-[11px] text-muted">
              {x.error && !x.docs ? x.error : `${x.docs} results`} · {fmt(x.ms)}
            </span>
          </div>
        ))}
      </div>
    );
  if (s.id === "rerank") return <Ranked t={t} />;
  return null;
}

function Stage({ s, t, i }: { s: TraceStage; t: Trace; i: number }) {
  const st = STATUS[s.status] ?? STATUS.skipped;
  const nv = s.kind === "nvidia";
  return (
    <li className="relative ps-9">
      <span className={`absolute start-0 top-0 flex h-6 w-6 items-center justify-center rounded-full border font-mono text-[11px] ${
        nv && s.status !== "skipped" ? "border-nv/60 bg-nv-soft text-nv" : "border-line bg-panel text-muted"}`}>{i + 1}</span>
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
        <h4 className="text-[15px] font-medium">{s.title}</h4>
        {s.model && (
          <span className={`flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] ${nv ? "border-nv/40 text-nv" : "border-line text-muted"}`}>
            {nv ? <Cpu size={11} /> : <Server size={11} />} {nv ? `NVIDIA ${s.model}` : s.model}
          </span>
        )}
        {!s.model && <span className="flex items-center gap-1 rounded-full border border-line px-2 py-0.5 text-[11px] text-muted"><Server size={11} /> On the server</span>}
        <span className={`rounded-full border px-2 py-0.5 text-[11px] ${st.cls}`}>{st.label}</span>
        <span className="ms-auto font-mono text-xs text-muted">{fmt(s.ms)}</span>
      </div>
      <p className="mt-0.5 text-[13px] text-muted">{s.what}</p>
      {s.note && (
        <p className={`mt-1 flex items-start gap-1.5 text-[12px] ${s.status === "skipped" || s.status === "ok" ? "text-muted" : "text-amber-300/90"}`}>
          {s.status !== "skipped" && s.status !== "ok" && <AlertTriangle size={12} className="mt-0.5 shrink-0" />} {s.note}
        </p>
      )}
      {s.metrics.length > 0 && (
        <div className="mt-1.5 flex flex-wrap gap-x-3 gap-y-0.5 text-[11px] text-muted">
          {s.metrics.map((m) => <span key={m.label}><b className="font-mono font-medium text-text/85">{m.value}</b> {m.label}</span>)}
        </div>
      )}
      <StageExtra s={s} t={t} />
    </li>
  );
}

/** Glass-box mode: every step behind one answer, which NVIDIA model did it, how long it took, what fell back. */
export default function GlassBox({ turn }: { turn: Turn }) {
  const t = turn.trace;
  if (!t) {
    const running = turn.stage !== "done" && turn.stage !== "error";
    return (
      <div className="mt-6 flex items-center gap-2.5 rounded-xl border border-line bg-panel/50 p-4 text-sm text-muted">
        {running ? <Loader2 size={15} className="animate-spin text-nv" /> : <CircleSlash size={15} />}
        {running ? "Recording each step… the full trace appears when the answer is done."
          : "No trace for this answer. Answers made before Glass-box mode was added don't have one; ask again to see it."}
      </div>
    );
  }
  const fallbacks = t.stages.filter((s) => ["backup", "fallback", "partial", "extractive"].includes(s.status)).length;
  return (
    <div className="mt-5 space-y-5">
      <p className="text-sm text-muted">
        How this answer was made. Each step shows the NVIDIA model that ran it (or that it ran on Prajna's server),
        how long it took and whether anything fell back.
      </p>
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        <Stat label="Total time" value={fmt(t.total_ms)} icon={Timer} />
        <Stat label="First word" value={fmt(t.ttft_ms)} icon={Zap} tone="text-nv" />
        <Stat label="NVIDIA calls" value={String(t.nvidia_calls)} icon={Cpu} tone="text-nv" />
        <Stat label="Fallbacks" value={fallbacks ? String(fallbacks) : "None"} icon={fallbacks ? AlertTriangle : Check}
          tone={fallbacks ? "text-amber-400" : "text-nv"} />
      </div>
      <TimeBar t={t} />
      <ol className="relative space-y-5 before:absolute before:start-3 before:top-3 before:bottom-3 before:w-px before:bg-line">
        {t.stages.map((s, i) => <Stage key={s.id} s={s} t={t} i={i} />)}
      </ol>
      <p className="border-t border-line pt-3 text-[11px] text-muted">
        Timings are measured on the server for this answer. NVIDIA stages run on hosted NVIDIA NIM endpoints;
        keyword ranking, source selection and citation checks run locally with no model call.
      </p>
    </div>
  );
}
