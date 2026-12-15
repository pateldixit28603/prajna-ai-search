import { AlertTriangle, CheckCircle2, Copy, ExternalLink, Info, Loader2, RefreshCw, Table2, TrendingDown, TrendingUp, XCircle, Check, MoveRight } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { getTrends, type TrendLine, type TrendMeasure, type TrendPoint, type TrendsResult, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, TrendsResult>();

/** "nvidia/nemotron-3.5-rerank-8b" -> "Nemotron 3.5 Rerank 8B" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b-a\d+b$|-e\d+b$/i, "").replace(/-(\d+)b$/i, "-$1B").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const SERIES = ["var(--color-series-1)", "var(--color-series-2)", "var(--color-series-3)"];
const colorOf = (i: number, n: number) => (n === 1 ? "var(--color-nv)" : SERIES[i % SERIES.length]);
const base = (t: string) => t.replace(/\s*\(.*?\)\s*$/, "");

function compact(v: number) {
  const a = Math.abs(v);
  const f = (x: number, s: string) => `${(+x.toFixed(x >= 100 ? 0 : x >= 10 ? 1 : 2)).toString()}${s}`;
  if (a >= 1e12) return (v < 0 ? "-" : "") + f(a / 1e12, "T");
  if (a >= 1e9) return (v < 0 ? "-" : "") + f(a / 1e9, "B");
  if (a >= 1e6) return (v < 0 ? "-" : "") + f(a / 1e6, "M");
  if (a >= 1e4) return (v < 0 ? "-" : "") + f(a / 1e3, "K");
  return (+v.toFixed(a < 10 ? 2 : a < 100 ? 1 : 0)).toLocaleString("en-US");
}

function axisLabel(v: number, m: TrendMeasure) {
  if (m.unit_kind === "percent") return `${compact(v)}%`;
  if (m.unit_kind === "years") return compact(v);
  if (m.unit_kind === "money" && m.unit) return `${m.unit}${compact(v)}`;
  return compact(v);
}

function niceTicks(lo: number, hi: number, count = 5) {
  if (lo === hi) { lo -= Math.abs(lo) * 0.1 || 1; hi += Math.abs(hi) * 0.1 || 1; }
  const raw = (hi - lo) / count;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].map((s) => s * mag).find((s) => s >= raw) ?? 10 * mag;
  const start = Math.floor(lo / step) * step, end = Math.ceil(hi / step) * step;
  const ticks: number[] = [];
  for (let v = start; v <= end + step / 2; v += step) ticks.push(+v.toPrecision(12));
  return ticks;
}

function useNarrow() {
  const [narrow, setNarrow] = useState(() => typeof window !== "undefined" && window.innerWidth < 640);
  useEffect(() => {
    const on = () => setNarrow(window.innerWidth < 640);
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);
  return narrow;
}

function Chart({ m, narrow, pinned, setPinned }: {
  m: TrendMeasure; narrow: boolean; pinned: number | null; setPinned: (t: number | null) => void;
}) {
  const multi = m.lines.length > 1;
  const W = narrow ? 420 : 760, H = narrow ? 290 : 320;
  const L = narrow ? 52 : 66, R = multi ? (narrow ? 74 : 112) : 22, T = 16, B = 30;
  const wrap = useRef<HTMLDivElement>(null);
  const [hover, setHover] = useState<number | null>(null);

  const { ts, x, y, yTicks, xTicks, marks } = useMemo(() => {
    const all = m.lines.flatMap((l) => l.points);
    const t0 = Math.min(...all.map((p) => p.t)), t1 = Math.max(...all.map((p) => p.t));
    let lo = Math.min(...all.map((p) => p.value)), hi = Math.max(...all.map((p) => p.value));
    // the answer's own figures are drawn too, when they sit on the same scale
    const marks = m.lines.flatMap((l, i) => l.checks.filter((c) => c.says_value >= Math.min(lo, 0) * 1.5 - 1 && c.says_value <= hi * 1.5 && c.says_value >= lo * 0.5)
      .map((c) => ({ ...c, line: i })));
    for (const c of marks) { lo = Math.min(lo, c.says_value); hi = Math.max(hi, c.says_value); }
    const pad = (hi - lo) * 0.08 || Math.abs(hi) * 0.1 || 1;
    // never below zero for figures that can't be negative; start at zero when the data already spans most of the range
    const floor = lo >= 0 ? (lo < hi * 0.3 ? 0 : Math.max(0, lo - pad)) : lo - pad;
    const yTicks = niceTicks(floor, hi + pad).filter((v, k, a) => lo < 0 || v >= 0 || k === a.length - 1);
    const ylo = yTicks[0], yhi = yTicks[yTicks.length - 1];
    const span = t1 - t0 || 1;
    const x = (t: number) => L + ((t - (t1 === t0 ? t0 - 0.5 : t0)) / span) * (W - L - R);
    const y = (v: number) => T + (1 - (v - ylo) / (yhi - ylo || 1)) * (H - T - B);
    const step = [1, 2, 5, 10, 20, 25, 50, 100].find((s) => span / s <= (narrow ? 4 : 7)) ?? 100;
    const xTicks: number[] = [];
    for (let v = Math.ceil(t0 / step) * step; v <= t1 + 1e-9; v += step) xTicks.push(v);
    const ts = [...new Set(all.map((p) => p.t))].sort((a, b) => a - b);
    return { ts, x, y, yTicks, xTicks, marks };
  }, [m, W, H, L, R, narrow]);

  const at = (line: TrendLine, t: number) => {
    let best: TrendPoint | null = null;
    for (const p of line.points) if (!best || Math.abs(p.t - t) < Math.abs(best.t - t)) best = p;
    return best && Math.abs(best.t - t) <= 0.75 ? best : null;
  };
  const near = (px: number) => {
    let bt = ts[0];
    for (const t of ts) if (Math.abs(x(t) - px) < Math.abs(x(bt) - px)) bt = t;
    return bt;
  };
  const onMove = (e: React.PointerEvent<SVGRectElement>) => {
    const box = (e.currentTarget.ownerSVGElement as SVGSVGElement).getBoundingClientRect();
    setHover(near(((e.clientX - box.left) / box.width) * W));
  };
  const focus = hover ?? pinned;
  const tipLeft = focus != null ? (x(focus) / W) * 100 : 0;
  // keep the tooltip off the lines: below them when the focused points sit in the upper half
  const focusYs = focus != null ? m.lines.map((l) => at(l, focus)).filter(Boolean).map((p) => y(p!.value)) : [];
  const tipLow = focusYs.length > 0 && Math.min(...focusYs) < (H - B + T) / 2;

  // direct labels at the line ends, nudged apart so they never overlap
  const ends = useMemo(() => {
    if (!multi) return [];
    const e = m.lines.map((l, i) => ({ i, label: base(l.label), y: y(l.points[l.points.length - 1].value) }))
      .sort((a, b) => a.y - b.y);
    for (let k = 1; k < e.length; k++) if (e[k].y - e[k - 1].y < 15) e[k].y = e[k - 1].y + 15;
    return e;
  }, [m, multi, y]);

  return (
    <div ref={wrap} className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full select-none" role="img"
        aria-label={`${m.label} over time for ${m.lines.map((l) => l.label).join(" and ")}`}>
        {yTicks.map((v) => (
          <g key={v}>
            <line x1={L} x2={W - R} y1={y(v)} y2={y(v)} stroke="var(--color-line)" strokeWidth={1} />
            <text x={L - 8} y={y(v)} dy="4" textAnchor="end" fontSize={11} fill="var(--color-muted)" className="font-mono">{axisLabel(v, m)}</text>
          </g>
        ))}
        {xTicks.map((t) => (
          <text key={t} x={x(t)} y={H - 10} textAnchor="middle" fontSize={11} fill="var(--color-muted)" className="font-mono">{t}</text>
        ))}
        {focus != null && <line x1={x(focus)} x2={x(focus)} y1={T} y2={H - B} stroke="var(--color-muted)" strokeDasharray="3 3" strokeWidth={1} />}
        {m.lines.map((l, i) => {
          const d = l.points.map((p, k) => `${k ? "L" : "M"}${x(p.t).toFixed(1)},${y(p.value).toFixed(1)}`).join(" ");
          const few = l.points.length <= 40;
          return (
            <g key={l.entity}>
              <path d={d} fill="none" stroke={colorOf(i, m.lines.length)} strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />
              {l.points.map((p) => {
                const on = focus != null && Math.abs(p.t - focus) < 1e-6;
                if (!few && !on) return null;
                return <circle key={p.t} cx={x(p.t)} cy={y(p.value)} r={on ? 5.5 : 4} fill={colorOf(i, m.lines.length)}
                  stroke="var(--color-panel)" strokeWidth={2} />;
              })}
            </g>
          );
        })}
        {marks.map((c, k) => {
          const cx = x(c.t), cy = y(c.says_value), s = 6;
          return (
            <g key={k}>
              <title>{`The answer says ${c.says} (${c.wikidata_date}); Wikidata: ${c.wikidata}`}</title>
              <path d={`M${cx},${cy - s} L${cx + s},${cy} L${cx},${cy + s} L${cx - s},${cy} Z`} fill="var(--color-panel)"
                stroke="var(--color-text)" strokeWidth={1.6} />
            </g>
          );
        })}
        {ends.map((e) => (
          <g key={e.i}>
            <text x={W - R + 12} y={e.y} dy="4" fontSize={11.5} fontWeight={600} fill="var(--color-text)">{e.label.length > 14 ? e.label.slice(0, 13) + "…" : e.label}</text>
          </g>
        ))}
        <rect x={L} y={T} width={W - L - R} height={H - T - B} fill="transparent" className="cursor-crosshair"
          onPointerMove={onMove} onPointerLeave={() => setHover(null)}
          onClick={(e) => { const box = (e.currentTarget.ownerSVGElement as SVGSVGElement).getBoundingClientRect(); const t = near(((e.clientX - box.left) / box.width) * W); setPinned(pinned === t ? null : t); }} />
      </svg>
      {focus != null && hover != null && (
        <div className="pointer-events-none absolute z-10 min-w-40 rounded-xl border border-line bg-panel px-3 py-2 text-xs shadow-lg"
          style={{ ...(narrow ? { left: "12%", right: "4%" } : tipLeft > 55 ? { right: `${100 - tipLeft + 2}%` } : { left: `${tipLeft + 2}%` }),
            ...(tipLow ? { bottom: "14%" } : { top: 8 }) }}>
          {m.lines.map((l, i) => {
            const p = at(l, focus);
            return p ? (
              <div key={l.entity} className="flex items-center gap-2 py-0.5">
                <span className="h-2 w-2 shrink-0 rounded-full" style={{ background: colorOf(i, m.lines.length) }} />
                {multi && <span className="whitespace-nowrap text-muted">{base(l.label)}</span>}
                <span className="ms-auto whitespace-nowrap font-mono font-semibold text-text">{p.text}</span>
                <span className="whitespace-nowrap text-muted">{p.date}</span>
              </div>
            ) : null;
          })}
          <p className="mt-1 text-[10px] text-muted">Click to see the source</p>
        </div>
      )}
    </div>
  );
}

function PointDetail({ m, t, onClose }: { m: TrendMeasure; t: number; onClose: () => void }) {
  const rows = m.lines.map((l, i) => {
    let best: TrendPoint | null = null;
    for (const p of l.points) if (!best || Math.abs(p.t - t) < Math.abs(best.t - t)) best = p;
    return { l, i, p: best && Math.abs(best.t - t) <= 0.75 ? best : null };
  }).filter((r) => r.p);
  return (
    <div className="mt-3 rounded-xl border border-nv/40 bg-nv-soft p-3 text-sm">
      {rows.map(({ l, i, p }) => (
        <div key={l.entity} className="flex flex-wrap items-center gap-x-2 gap-y-0.5 py-0.5">
          <span className="h-2 w-2 rounded-full" style={{ background: colorOf(i, m.lines.length) }} />
          <span className="font-medium">{base(l.label)}</span>
          <span className="font-mono font-semibold">{p!.text}</span>
          <span className="text-xs text-muted">{p!.date}</span>
          {p!.ref ? (
            <a href={p!.ref.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 text-xs text-nv hover:underline">
              Source: {p!.ref.label} <ExternalLink size={10} />
            </a>
          ) : <span className="text-xs text-muted">Wikidata gives no reference for this figure</span>}
        </div>
      ))}
      <button onClick={onClose} className="mt-1 text-xs text-muted hover:text-text">Close</button>
    </div>
  );
}

function TableView({ m }: { m: TrendMeasure }) {
  const ts = [...new Set(m.lines.flatMap((l) => l.points.map((p) => p.t)))].sort((a, b) => b - a);
  return (
    <div className="scroll-thin mt-3 max-h-80 overflow-auto rounded-xl border border-line">
      <table className="w-full text-left text-[13px]">
        <thead className="sticky top-0 bg-panel-2 text-xs text-muted">
          <tr>
            <th className="px-3 py-2 font-medium">Date</th>
            {m.lines.map((l) => <th key={l.entity} className="px-3 py-2 font-medium">{base(l.label)}</th>)}
          </tr>
        </thead>
        <tbody>
          {ts.map((t) => (
            <tr key={t} className="border-t border-line">
              <td className="px-3 py-1.5 font-mono text-xs text-muted">{m.lines.map((l) => l.points.find((p) => p.t === t)?.date).find(Boolean)}</td>
              {m.lines.map((l) => {
                const p = l.points.find((q) => q.t === t);
                return (
                  <td key={l.entity} className="px-3 py-1.5">
                    {p ? <span className="font-mono">{p.text}</span> : <span className="text-muted">·</span>}
                    {p?.ref && <a href={p.ref.url} target="_blank" rel="noreferrer" title={p.ref.label} className="ms-1.5 inline-flex text-muted hover:text-nv"><ExternalLink size={11} /></a>}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Trends: population, revenue, GDP … over time from Wikidata, every point with its reference, and the answer's figures checked. */
export default function Trends({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<TrendsResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [pick, setPick] = useState(0);
  const [pinned, setPinned] = useState<number | null>(null);
  const [table, setTable] = useState(false);
  const [copied, setCopied] = useState(false);
  const narrow = useNarrow();

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getTrends({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
      setPick(0);
      setPinned(null);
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to chart." : "Trends are ready when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> NVIDIA Rerank 8B is picking what this answer is about, and Prajna is reading its figures over time from Wikidata…</p>
        <div className="shimmer h-72 rounded-2xl" />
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

  const m = res.measures[Math.min(pick, res.measures.length - 1)];
  const names = res.entities.filter((e) => e.has_data).map((e) => base(e.label));
  const checks = m ? m.lines.flatMap((l) => l.checks.map((c) => ({ ...c, label: l.label }))) : [];
  const copyCsv = async () => {
    if (!m) return;
    const rows = ["entity,measure,date,value,source"];
    for (const l of m.lines) for (const p of l.points)
      rows.push([l.label, m.label, p.date, p.value, p.ref?.url ?? ""].map((v) => `"${String(v).replace(/"/g, '""')}"`).join(","));
    await navigator.clipboard.writeText(rows.join("\n"));
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <TrendingUp size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {m ? `${m.label} of ${names.join(" and ") || base(m.lines[0].label)} over time` : "No figures to chart"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              {res.mode === "nvidia" ? <>picked and ordered by <span className="text-nv">{short(res.rerank)}</span></> : "picked by word overlap"}
              {" "}· every point is a Wikidata statement, not written by the AI
              {m && <> · {m.lines.reduce((a, l) => a + l.summary.referenced, 0)} of {m.lines.reduce((a, l) => a + l.points.length, 0)} points cite a source</>}
            </p>
          </div>
          <button onClick={() => load(true)} disabled={loading}
            className="flex shrink-0 items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
            <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> {res.mode === "nvidia" ? "Check again" : "Retry with NVIDIA"}
          </button>
        </div>
        {res.note && <p className="mt-3 text-xs text-amber-300/90">{res.note}</p>}
        {res.warnings.length > 0 && <p className="mt-2 text-xs text-muted">Some lookups failed: {res.warnings.join(", ")}. Try again in a moment.</p>}
        {error && <p className="mt-2 text-xs text-red-400">{error}</p>}
      </section>

      {m && (
        <>
          {res.measures.length > 1 && (
            <div className="scroll-thin mt-4 flex gap-2 overflow-x-auto pb-1" role="tablist" aria-label="Measures">
              {res.measures.map((x, i) => (
                <button key={x.pid} role="tab" aria-selected={i === pick} onClick={() => { setPick(i); setPinned(null); }}
                  title={x.score != null ? `Relevance to your question (Rerank 8B): ${x.score.toFixed(2)}` : undefined}
                  className={`shrink-0 rounded-full border px-3 py-1 text-xs font-medium transition ${
                    i === pick ? "border-nv bg-nv-soft text-text" : "border-line text-muted hover:border-nv/50 hover:text-text"}`}>
                  {x.label}{x.asked && <span className="ms-1 text-nv">•</span>}
                </button>
              ))}
            </div>
          )}

          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            {m.lines.map((l, i) => {
              const Icon = l.summary.direction === "down" ? TrendingDown : l.summary.direction === "flat" ? MoveRight : TrendingUp;
              return (
                <div key={l.entity} className="rounded-2xl border border-line bg-panel/60 p-3.5">
                  <p className="flex items-center gap-2 text-xs text-muted">
                    <span className="h-2 w-2 rounded-full" style={{ background: colorOf(i, m.lines.length) }} />
                    {base(l.label)} · latest ({l.summary.last_date})
                  </p>
                  <p className="mt-1 flex items-baseline gap-2">
                    <span className="font-display text-2xl font-semibold">{l.summary.last}</span>
                    {l.summary.change_pct != null && m.unit_kind !== "percent" && (
                      <span className="flex items-center gap-0.5 font-mono text-xs text-muted">
                        <Icon size={13} /> {l.summary.change_pct > 0 ? "+" : ""}{Math.round(l.summary.change_pct).toLocaleString("en-US")}% since {l.summary.first_date}
                      </span>
                    )}
                  </p>
                  <p className="mt-1.5 text-[13px] leading-snug text-text/80">{l.summary.text}</p>
                </div>
              );
            })}
          </div>

          <div className="mt-4 rounded-2xl border border-line bg-ink/40 p-2 sm:p-3">
            <div className="mb-1 flex flex-wrap items-center gap-2 px-1">
              {m.lines.length > 1 && m.lines.map((l, i) => (
                <span key={l.entity} className="flex items-center gap-1.5 text-xs text-text">
                  <span className="h-0.5 w-4 rounded" style={{ background: colorOf(i, m.lines.length) }} /> {base(l.label)}
                </span>
              ))}
              {checks.length > 0 && (
                <span className="flex items-center gap-1.5 text-xs text-muted">
                  <svg width="12" height="12" viewBox="-7 -7 14 14" aria-hidden><path d="M0,-6 L6,0 L0,6 L-6,0 Z" fill="none" stroke="currentColor" strokeWidth="1.6" /></svg>
                  the answer's figure
                </span>
              )}
              <span className="ms-auto flex gap-1.5">
                <button onClick={() => setTable(!table)} aria-pressed={table}
                  className={`flex items-center gap-1 rounded-lg border px-2 py-0.5 text-xs transition ${table ? "border-nv text-text" : "border-line text-muted hover:text-text"}`}>
                  <Table2 size={12} /> Table
                </button>
                <button onClick={copyCsv} className="flex items-center gap-1 rounded-lg border border-line px-2 py-0.5 text-xs text-muted hover:text-text">
                  {copied ? <Check size={12} className="text-nv" /> : <Copy size={12} />} {copied ? "Copied" : "Copy CSV"}
                </button>
              </span>
            </div>
            {table ? <TableView m={m} /> : <Chart m={m} narrow={narrow} pinned={pinned} setPinned={setPinned} />}
            {!table && <p className="px-1 pt-1 text-[11px] text-muted">Hover or tap the chart to read a year; click to see where the figure comes from.</p>}
          </div>
          {pinned != null && !table && <PointDetail m={m} t={pinned} onClose={() => setPinned(null)} />}

          {checks.length > 0 && (
            <section className="mt-4">
              <h4 className="text-sm font-semibold">The answer's figures, checked against Wikidata</h4>
              <ul className="mt-2 grid gap-2.5 md:grid-cols-2">
                {checks.map((c, k) => (
                  <li key={k} className="rounded-2xl border border-line bg-panel/60 p-3">
                    <p className={`flex items-center gap-1 text-[12px] font-medium ${c.status === "match" ? "text-nv" : "text-amber-300"}`}>
                      {c.status === "match" ? <CheckCircle2 size={13} /> : <XCircle size={13} />}
                      {c.status === "match" ? "Matches Wikidata" : "Differs from Wikidata"}
                    </p>
                    <p className="mt-1 text-[12px] text-muted">
                      Answer: <span className="font-mono text-text">{c.says}</span> · Wikidata ({c.wikidata_date}): <span className="font-mono text-text">{c.wikidata}</span>
                    </p>
                    <p dir="auto" className="mt-1.5 border-s-2 border-line ps-2.5 text-[13px] leading-snug text-text/80">
                      {c.text}
                      {c.cites.map((n) => {
                        const s = turn.sources.find((x) => x.n === n);
                        return s ? <a key={n} href={s.url} target="_blank" rel="noreferrer" title={s.title} className="cite">{n}</a>
                          : <span key={n} className="cite">{n}</span>;
                      })}
                    </p>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {m.skipped.length > 0 && (
            <p className="mt-3 flex items-center gap-1 text-xs text-muted"><Info size={12} /> {m.skipped.join(", ")} report{m.skipped.length === 1 ? "s" : ""} this in another unit, so it is not drawn on the same axis.</p>
          )}
          <div className="mt-4 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-muted">
            {res.entities.map((e) => (
              <a key={e.id} href={e.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">{base(e.label)} on Wikidata <ExternalLink size={10} /></a>
            ))}
            <a href={m.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">{m.label} statements ({m.pid}) <ExternalLink size={10} /></a>
          </div>
        </>
      )}
      <p className="mt-4 text-[11px] text-muted">
        The figures come from Wikidata, the open database behind Wikipedia, with the reference it gives for each one
        (a statistics office, the World Bank, an annual report). The AI only picks which item and which measures fit your question;
        the trend and the check are computed in code. {res.attribution}
      </p>
    </div>
  );
}
