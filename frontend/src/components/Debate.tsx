import { AlertTriangle, ArrowRight, CheckCircle2, CircleDashed, ExternalLink, Gavel, Loader2, MessagesSquare, Reply, ThumbsDown, ThumbsUp } from "lucide-react";
import { useRef, useState } from "react";
import { streamDebate, type DebateEvidence, type DebatePoint, type DebateVerdict } from "../lib/api";

const EXAMPLES = [
  "Nuclear power is the best way to cut carbon emissions",
  "Remote work makes teams more productive",
  "Social media does more harm than good to teenagers",
  "Electric cars are better for the environment than petrol cars",
];

type Side = { points: DebatePoint[]; concede: string; rebuttals: DebatePoint[]; model: string | null; opened: boolean; rebutted: boolean };
type State = {
  motion: string; status: string; evidence: DebateEvidence[]; queries: string[];
  for: Side; against: Side; verdict: DebateVerdict | null; error: string; running: boolean;
};
const emptySide = (): Side => ({ points: [], concede: "", rebuttals: [], model: null, opened: false, rebutted: false });
let last: State | null = null;

const modelName = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const STATUS = {
  backed: { label: "Backed by its source", cls: "text-nv", icon: CheckCircle2 },
  cited: { label: "Cited, but the source doesn't clearly say it", cls: "text-amber-300", icon: AlertTriangle },
  none: { label: "No evidence given", cls: "text-red-300", icon: CircleDashed },
};

function jump(n: number) {
  document.getElementById(`db-ev-${n}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
}

function PointView({ p, label }: { p: DebatePoint; label?: string }) {
  const S = STATUS[p.status];
  return (
    <li className="rounded-lg border border-line bg-ink/30 p-3">
      {label && <p className="mb-1 text-[10.5px] font-medium uppercase tracking-wide text-muted">{label}</p>}
      <p dir="auto" className="text-[13.5px] leading-relaxed">
        {p.text.split(/(\[\d{1,2}\])/g).map((part, i) => {
          const m = part.match(/^\[(\d{1,2})\]$/);
          return m ? (
            <button key={i} onClick={() => jump(+m[1])}
              className="mx-0.5 inline-grid h-[18px] min-w-[18px] place-items-center rounded bg-panel-2 px-1 align-[2px] font-mono text-[10px] text-nv hover:bg-nv hover:text-ink">{m[1]}</button>
          ) : part;
        })}
      </p>
      <p className={`mt-1.5 flex items-center gap-1 text-[10.5px] ${S.cls}`}><S.icon size={10} /> {S.label}</p>
    </li>
  );
}

function SideColumn({ side, s, other }: { side: "for" | "against"; s: Side; other: Side }) {
  const isFor = side === "for";
  const Icon = isFor ? ThumbsUp : ThumbsDown;
  return (
    <section className={`min-w-0 rounded-2xl border p-4 ${isFor ? "border-nv/40 bg-nv/[0.04]" : "border-sky-500/40 bg-sky-500/[0.04]"}`}>
      <h3 className={`flex items-center gap-2 text-sm font-semibold ${isFor ? "text-nv" : "text-sky-300"}`}>
        <Icon size={15} /> {isFor ? "For the motion" : "Against the motion"}
        {s.model && <span className="ms-auto text-[10.5px] font-normal text-muted">NVIDIA {modelName(s.model)}</span>}
      </h3>
      {!s.opened ? (
        <div className="mt-4 space-y-2"><div className="shimmer h-14 rounded-lg" /><div className="shimmer h-14 rounded-lg" /></div>
      ) : (
        <>
          <p className="mt-3 text-[11px] font-medium uppercase tracking-wide text-muted">Opening</p>
          {s.points.length ? (
            <ol className="mt-2 space-y-2">{s.points.map((p, i) => <PointView key={i} p={p} label={`Point ${i + 1}`} />)}</ol>
          ) : <p className="mt-2 text-xs text-muted">This side found no usable evidence.</p>}
          {s.concede && <p className="mt-2 text-xs italic text-muted">Concedes: {s.concede}</p>}
          {s.rebutted && s.rebuttals.length > 0 && (
            <>
              <p className="mt-4 flex items-center gap-1 text-[11px] font-medium uppercase tracking-wide text-muted"><Reply size={11} /> Rebuttal</p>
              <ol className="mt-2 space-y-2">
                {s.rebuttals.map((p, i) => (
                  <PointView key={i} p={p} label={p.target ? `Answers the other side's point ${p.target}` : "Rebuttal"} />
                ))}
              </ol>
            </>
          )}
          {!s.rebutted && other.opened && <div className="shimmer mt-4 h-12 rounded-lg" />}
        </>
      )}
    </section>
  );
}

export default function Debate({ nvidia }: { nvidia: boolean | null }) {
  const [motion, setMotion] = useState(last?.motion ?? "");
  const [st, setSt] = useState<State | null>(last);
  const abort = useRef<AbortController | null>(null);

  const go = async (m = motion) => {
    m = m.trim();
    if (m.length < 5 || st?.running) return;
    setMotion(m);
    let cur: State = { motion: m, status: "Starting…", evidence: [], queries: [], for: emptySide(), against: emptySide(),
      verdict: null, error: "", running: true };
    const put = (fn: (s: State) => State) => { cur = fn(cur); last = cur; setSt(cur); };
    put((s) => s);
    abort.current = new AbortController();
    try {
      await streamDebate({ motion: m }, (e) => {
        switch (e.type) {
          case "status": put((s) => ({ ...s, status: e.message })); break;
          case "evidence": put((s) => ({ ...s, evidence: e.items, queries: e.queries ?? [] })); break;
          case "opening": put((s) => ({ ...s, [e.side]: { ...s[e.side as "for"], points: e.points, concede: e.concede, model: e.model, opened: true } })); break;
          case "rebuttal": put((s) => ({ ...s, [e.side]: { ...s[e.side as "for"], rebuttals: e.rebuttals, rebutted: true } })); break;
          case "verdict": put((s) => ({ ...s, verdict: e as DebateVerdict })); break;
          case "error": put((s) => ({ ...s, error: e.message, running: false })); break;
          case "done": put((s) => ({ ...s, running: false })); break;
        }
      }, abort.current.signal);
    } catch (e) {
      put((s) => ({ ...s, error: (e as Error).message }));
    } finally {
      put((s) => ({ ...s, running: false }));
    }
  };

  const v = st?.verdict;

  return (
    <div className="scroll-thin flex-1 overflow-y-auto">
      <div className="mx-auto max-w-5xl px-4 pt-10 pb-24 md:px-8 md:pt-14">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv">
            <MessagesSquare size={12} /> Debate mode · two NVIDIA Nemotron agents, one set of evidence
          </span>
          <h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">
            Hear both sides. <span className="text-nv">Count the evidence.</span>
          </h1>
          <p className="mx-auto mt-3 max-w-xl text-sm text-muted md:text-base">
            State a motion. One agent argues for it, one against, both from the same sources, then each rebuts the other.
            Prajna checks every point against the passage it cites and scores the evidence, not the rhetoric.
          </p>
        </div>

        <form onSubmit={(e) => { e.preventDefault(); go(); }}
          className="mx-auto mt-8 flex max-w-2xl items-center gap-2 rounded-2xl border border-line bg-panel p-2 glow focus-within:border-nv/70">
          <Gavel size={18} className="ms-2 shrink-0 text-muted" />
          <input value={motion} onChange={(e) => setMotion(e.target.value)} maxLength={200} dir="auto"
            placeholder="A motion, e.g. Nuclear power is the best way to cut emissions" aria-label="Motion"
            className="min-w-0 flex-1 bg-transparent px-1 py-2 text-[15px] outline-none placeholder:text-muted" />
          <button type="submit" disabled={!!st?.running || motion.trim().length < 5}
            className="flex shrink-0 items-center gap-1.5 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:opacity-50">
            {st?.running ? <Loader2 size={15} className="animate-spin" /> : <ArrowRight size={15} />} <span className="hidden sm:inline">Start debate</span>
          </button>
        </form>
        <div className="scroll-thin -mx-4 mt-4 flex gap-2 overflow-x-auto px-4 pb-1 sm:mx-auto sm:max-w-3xl sm:flex-wrap sm:justify-center">
          {EXAMPLES.map((x) => (
            <button key={x} onClick={() => go(x)} disabled={!!st?.running}
              className="shrink-0 rounded-full border border-line px-3 py-1.5 text-xs whitespace-nowrap text-text/75 transition hover:border-nv/60 hover:text-text disabled:opacity-50">{x}</button>
          ))}
        </div>
        {nvidia === false && <p className="mt-3 text-center text-xs text-amber-300/90">Debate mode needs the NVIDIA models, which aren't connected right now.</p>}

        {st && (
          <div className="mt-12">
            <h2 dir="auto" className="font-display text-2xl font-semibold leading-tight">“{st.motion}”</h2>
            {st.running && <p className="mt-2 flex items-center gap-2 text-xs text-muted"><Loader2 size={12} className="animate-spin text-nv" /> {st.status}</p>}
            {st.error && <p className="mt-4 flex items-center gap-2 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300"><AlertTriangle size={15} /> {st.error}</p>}

            {v && (
              <section className={`mt-5 rounded-2xl border p-4 ${v.winner === "for" ? "border-nv/50 bg-nv/[0.06]" : v.winner === "against" ? "border-sky-500/50 bg-sky-500/[0.06]" : "border-line bg-panel/60"}`}>
                <div className="flex flex-wrap items-center gap-3">
                  <Gavel size={18} className={v.winner === "for" ? "text-nv" : v.winner === "against" ? "text-sky-300" : "text-muted"} />
                  <span className="text-lg font-semibold">{v.label}</span>
                  <span className="ms-auto font-mono text-sm">
                    <span className="text-nv">For {v.tally.for.score}</span> <span className="text-muted">·</span> <span className="text-sky-300">Against {v.tally.against.score}</span>
                  </span>
                </div>
                <div className="mt-3 grid gap-2 text-[12px] text-muted sm:grid-cols-2">
                  {(["for", "against"] as const).map((k) => (
                    <p key={k}><b className="text-text/85">{k === "for" ? "For" : "Against"}:</b> {v.tally[k].backed} backed · {v.tally[k].cited} weakly cited · {v.tally[k].none} without evidence</p>
                  ))}
                </div>
                {v.note && <p dir="auto" className="mt-3 border-t border-line pt-3 text-[13.5px] text-text/85"><span className="text-muted">Moderator: </span>{v.note}</p>}
                <p className="mt-3 text-[11px] text-muted">
                  Score: 2 per point its source backs, 0.5 per point whose source doesn't clearly say it, 0 without evidence. Counted in code; the moderator
                  {v.models.moderator ? ` (NVIDIA ${modelName(v.models.moderator)})` : ""} can't change it. {v.total}s.
                </p>
              </section>
            )}

            {(st.for.opened || st.against.opened || (st.running && st.evidence.length > 0)) && (
              <div className="mt-6 grid gap-4 md:grid-cols-2">
                <SideColumn side="for" s={st.for} other={st.against} />
                <SideColumn side="against" s={st.against} other={st.for} />
              </div>
            )}

            {st.evidence.length > 0 && (
              <section className="mt-9">
                <h3 className="text-sm font-semibold">The evidence both sides used</h3>
                <p className="mt-1 text-xs text-muted">Picked by NVIDIA Nemotron Rerank 8B from open sources{st.queries.length ? ` (searched: ${st.queries.join(" · ")})` : ""}.</p>
                <ol className="mt-3 grid gap-2 md:grid-cols-2">
                  {st.evidence.map((e) => (
                    <li key={e.n} id={`db-ev-${e.n}`} className="min-w-0 rounded-lg border border-line p-3 text-[12.5px]">
                      <a href={e.url} target="_blank" rel="noreferrer" className="group flex items-center gap-1.5 font-medium">
                        <span className="cite !m-0">{e.n}</span> <span className="truncate group-hover:text-nv">{e.title}</span> <ExternalLink size={10} className="shrink-0 opacity-60" />
                        <span className="ms-auto shrink-0 text-[10.5px] font-normal text-muted">{e.domain}</span>
                      </a>
                      <p dir="auto" className="mt-1.5 line-clamp-4 leading-relaxed text-text/70">{e.passage}</p>
                    </li>
                  ))}
                </ol>
              </section>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
