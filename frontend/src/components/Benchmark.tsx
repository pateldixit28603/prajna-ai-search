import { AlertTriangle, ArrowDownRight, ArrowUpRight, CheckCircle2, CircleSlash, ExternalLink, Gauge, Loader2, Minus, RefreshCw, Search, XCircle } from "lucide-react";
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { getScorecard, type ScoreCheck, type ScoreMetric, type ScoreQuestion, type Scorecard } from "../lib/api";

const REPO = "https://github.com/pateldixit28603/prajna-ai-search";
const FOCUS_LABEL: Record<string, string> = { wiki: "Encyclopedia", academic: "Academic", tech: "Tech news", all: "All sources", code: "Code" };

const pct = (v: number | null | undefined, digits = 0) => (v == null ? "–" : `${(v * 100).toFixed(digits)}%`);
const secs = (v: number | null | undefined) => (v == null ? "–" : `${v.toFixed(1)}s`);
const fmt = (m: { unit: "pct" | "s" }, v: number | null | undefined) => (m.unit === "pct" ? pct(v) : secs(v));
const when = (d: string) => {
  const t = Date.parse(d.replace(" UTC", "Z").replace(" ", "T"));
  return Number.isNaN(t) ? null : t;
};
const shortDate = (t: number) => new Date(t).toLocaleDateString("en-US", { month: "short", day: "numeric", timeZone: "UTC" });
const longDate = (d: string) => {
  const t = when(d);
  return t == null ? d : `${new Date(t).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" })}, ${d.slice(11)}`;
};

function Delta({ m }: { m: ScoreMetric }) {
  if (m.delta == null) return <span className="text-[11px] text-muted">first run</span>;
  const size = m.unit === "pct" ? `${Math.abs(m.delta * 100).toFixed(1)} pts` : `${Math.abs(m.delta).toFixed(1)}s`;
  if (m.trend === "flat") return <span className="inline-flex items-center gap-0.5 text-[11px] text-muted"><Minus size={11} /> same as last run</span>;
  const Up = m.delta > 0 ? ArrowUpRight : ArrowDownRight;
  return (
    <span className={`inline-flex items-center gap-0.5 text-[11px] font-medium ${m.trend === "better" ? "text-nv" : "text-amber-300"}`}
      title={`Previous run: ${fmt(m, m.previous)}`}>
      <Up size={12} /> {size} {m.trend === "better" ? "better" : "worse"}
    </span>
  );
}

function Spark({ values, unit }: { values: number[]; unit: "pct" | "s" }) {
  if (values.length < 2) return <div className="h-7" />;
  // a minimum span (10 points / 4 s) so tiny wobbles don't look like big swings
  const span = unit === "pct" ? 0.1 : 4;
  const hi = Math.max(...values), lo = Math.min(Math.min(...values), hi - span);
  const pad = unit === "pct" ? 0.01 : 0.2;
  const y0 = lo - pad, y1 = hi + pad;
  const pts = values.map((v, i) => `${(i / (values.length - 1)) * 100},${28 - ((v - y0) / (y1 - y0)) * 26}`);
  const last = pts[pts.length - 1].split(",");
  return (
    <svg viewBox="-2 0 104 30" className="h-7 w-full" aria-hidden preserveAspectRatio="none">
      <polyline points={pts.join(" ")} fill="none" stroke="#76b900" strokeWidth="2" vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
      <circle cx={last[0]} cy={last[1]} r="2.2" fill="#76b900" />
    </svg>
  );
}

function MetricTile({ m, active, onClick }: { m: ScoreMetric; active: boolean; onClick: () => void }) {
  return (
    <button onClick={onClick} aria-pressed={active}
      className={`flex flex-col rounded-xl border p-3 text-left transition ${active ? "border-nv bg-nv-soft/60" : "border-line bg-panel hover:border-nv/50"}`}>
      <span className="text-[11px] font-medium text-muted">{m.label}</span>
      <span className="mt-1 font-display text-2xl font-semibold tracking-tight">{fmt(m, m.value)}</span>
      <Delta m={m} />
      <span className="mt-2"><Spark values={m.spark} unit={m.unit} /></span>
      <span className="mt-1 text-[11px] leading-snug text-muted">{m.what}</span>
    </button>
  );
}

/** One metric over time. One series, so no legend: the title names it. Hover shows each run. */
function TrendChart({ card, metric }: { card: Scorecard; metric: ScoreMetric }) {
  const wrap = useRef<HTMLDivElement>(null);
  const [w, setW] = useState(640);
  const [hover, setHover] = useState<number | null>(null);
  useLayoutEffect(() => {
    const el = wrap.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setW(el.clientWidth || 640));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const pts = useMemo(() => card.history
    .map((h) => ({ t: when(h.date), v: h[metric.key] as number | null, nvidia: h.nvidia, date: h.date }))
    .filter((p): p is { t: number; v: number; nvidia: boolean; date: string } => p.t != null && p.v != null), [card, metric]);

  const H = 220, L = 44, R = 14, T = 14, B = 28;
  if (pts.length < 2) return <p className="py-10 text-center text-sm text-muted">Not enough runs yet to draw a trend.</p>;
  const t0 = pts[0].t, t1 = pts[pts.length - 1].t;
  const vals = pts.map((p) => p.v);
  let y0: number, y1: number;
  if (metric.unit === "pct") {
    y0 = Math.max(0, Math.floor((Math.min(...vals) - 0.05) * 10) / 10);
    y1 = 1;
  } else {
    y0 = 0;
    y1 = Math.ceil(Math.max(...vals) * 1.15);
  }
  const x = (t: number) => L + ((t - t0) / Math.max(1, t1 - t0)) * (w - L - R);
  const y = (v: number) => T + (1 - (v - y0) / (y1 - y0 || 1)) * (H - T - B);
  const steps = 4;
  const ticks = Array.from({ length: steps + 1 }, (_, i) => y0 + ((y1 - y0) * i) / steps);
  const days = Array.from(new Set(pts.map((p) => shortDate(p.t))));
  const every = Math.max(1, Math.ceil(days.length / Math.max(2, Math.floor((w - L) / 70))));
  const dayTicks: typeof pts = [];
  days.filter((_, i) => i % every === 0).map((d) => pts.find((p) => shortDate(p.t) === d)!).forEach((p) => {
    if (!dayTicks.length || x(p.t) - x(dayTicks[dayTicks.length - 1].t) >= 56) dayTicks.push(p);   // no overlapping labels
  });
  const line = pts.map((p) => `${x(p.t)},${y(p.v)}`).join(" ");
  const hp = hover != null ? pts[hover] : null;
  const r = (w - L - R) / pts.length < 14 ? 2.5 : 4;     // smaller dots when runs are dense (phones)

  const onMove = (e: React.PointerEvent<SVGRectElement>) => {
    const r = (e.currentTarget as SVGRectElement).getBoundingClientRect();
    const px = e.clientX - r.left + L;
    let best = 0;
    pts.forEach((p, i) => { if (Math.abs(x(p.t) - px) < Math.abs(x(pts[best].t) - px)) best = i; });
    setHover(best);
  };

  return (
    <div ref={wrap} className="relative">
      <svg width={w} height={H} role="img" aria-label={`${metric.label} for each benchmark run`} className="block">
        {ticks.map((v) => (
          <g key={v}>
            <line x1={L} x2={w - R} y1={y(v)} y2={y(v)} stroke="#263026" strokeWidth="1" />
            <text x={L - 8} y={y(v) + 4} textAnchor="end" fontSize="11" fill="#8a978a">{fmt(metric, v)}</text>
          </g>
        ))}
        {dayTicks.map((p) => (
          <text key={p.t} x={Math.min(Math.max(x(p.t), L + 16), w - R - 16)} y={H - 8} textAnchor="middle" fontSize="11" fill="#8a978a">{shortDate(p.t)}</text>
        ))}
        <polyline points={line} fill="none" stroke="#76b900" strokeWidth="2" strokeLinejoin="round" />
        {pts.map((p, i) => p.nvidia ? (
          <circle key={i} cx={x(p.t)} cy={y(p.v)} r={hover === i ? 5 : r} fill="#76b900" stroke="#121812" strokeWidth="2" />
        ) : (
          <circle key={i} cx={x(p.t)} cy={y(p.v)} r={hover === i ? 5 : r} fill="#121812" stroke="#f59e0b" strokeWidth="2" />
        ))}
        {hp && <line x1={x(hp.t)} x2={x(hp.t)} y1={T} y2={H - B} stroke="#8a978a" strokeDasharray="3 3" />}
        <rect x={L} y={0} width={Math.max(0, w - L - R)} height={H} fill="transparent"
          onPointerMove={onMove} onPointerLeave={() => setHover(null)} />
      </svg>
      {hp && (
        <div className="pointer-events-none absolute top-2 z-10 rounded-lg border border-line bg-ink/95 px-2.5 py-1.5 text-xs shadow-lg"
          style={{ left: Math.min(Math.max(x(hp.t) - 80, 0), w - 170) }}>
          <div className="text-muted">{longDate(hp.date)}</div>
          <div className="font-medium">{metric.label}: {fmt(metric, hp.v)}</div>
          <div className="text-[11px] text-muted">{hp.nvidia ? "NVIDIA NIM" : "Without NVIDIA (extractive)"}</div>
        </div>
      )}
    </div>
  );
}

function StatusIcon({ s }: { s: ScoreQuestion["status"] }) {
  if (s === "pass") return <CheckCircle2 size={16} className="text-nv" aria-label="Passed" />;
  if (s === "weak") return <AlertTriangle size={16} className="text-amber-300" aria-label="Passed with warnings" />;
  return <XCircle size={16} className="text-red-400" aria-label={s === "error" ? "Error" : "Failed"} />;
}

function QuestionRow({ q, onAsk }: { q: ScoreQuestion; onAsk: (q: string, focus: string) => void }) {
  return (
    <li className="grid grid-cols-[20px_1fr_auto] items-start gap-x-3 gap-y-1 border-b border-line px-3 py-3 last:border-0 sm:px-4">
      <span className="mt-0.5"><StatusIcon s={q.status} /></span>
      <div className="min-w-0">
        <p className="text-sm" dir="auto">{q.question}</p>
        {q.english && <p className="text-xs text-muted">{q.lang ? `${q.lang} question` : "In English"}: “{q.english}”</p>}
        <p className="mt-1 flex flex-wrap gap-x-3 gap-y-0.5 text-[11px] text-muted">
          <span>{FOCUS_LABEL[q.focus] ?? q.focus}</span>
          {q.expect.length > 0 && <span>Must mention: {q.expect.map((e) => `"${e}"`).join(", ")}</span>}
          {q.status !== "error" && <>
            <span>Cited {pct(q.citation_coverage)}</span>
            <span>Faithful {pct(q.faithfulness)}</span>
            <span>{q.n_sources} sources</span>
            <span>{secs(q.latency)}</span>
          </>}
        </p>
        {q.issues.length > 0 && <p className={`mt-1 text-[11px] ${q.status === "weak" ? "text-amber-300" : "text-red-300"}`}>{q.issues.join(" · ")}</p>}
      </div>
      <button onClick={() => onAsk(q.question, q.focus)} title="Ask this question now and judge the answer yourself"
        className="inline-flex shrink-0 items-center gap-1 rounded-lg border border-line px-2 py-1 text-xs text-muted transition hover:border-nv hover:text-nv">
        <Search size={12} /> Ask now
      </button>
    </li>
  );
}

function CheckDot({ c }: { c: ScoreCheck }) {
  const Icon = c.status === "ok" ? CheckCircle2 : c.status === "off" ? CircleSlash : XCircle;
  const cls = c.status === "ok" ? "text-nv" : c.status === "off" ? "text-muted" : "text-red-400";
  return (
    <li className="flex items-start gap-2 py-1.5" title={c.detail}>
      <Icon size={14} className={`mt-0.5 shrink-0 ${cls}`} />
      <span className="min-w-0">
        <span className="block text-[13px]">{c.label}</span>
        <span className="block truncate text-[11px] text-muted">{c.status === "off" ? "Not configured" : c.status === "ok" ? (c.group === "model" ? "Responded correctly" : "Passed a live test") : c.detail}</span>
      </span>
    </li>
  );
}

export default function Benchmark({ onAsk }: { onAsk: (q: string, focus: string) => void }) {
  const [card, setCard] = useState<Scorecard | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [metricKey, setMetricKey] = useState("faithfulness");
  const [only, setOnly] = useState<"all" | "attention">("all");

  const load = (refresh = false) => {
    setLoading(true);
    setError(null);
    getScorecard(refresh).then(setCard).catch((e) => setError((e as Error).message || "The scorecard could not be loaded."))
      .finally(() => setLoading(false));
  };
  useEffect(() => { load(); }, []);

  const metric = card?.metrics.find((m) => m.key === metricKey) ?? card?.metrics[0];
  const shown = card ? (only === "all" ? card.questions : card.questions.filter((q) => q.status !== "pass")) : [];
  const attention = card ? card.questions.length - card.counts.pass : 0;
  const answered = card ? card.questions.filter((q) => q.answer_hit).length : 0;
  const groups: [ScoreCheck["group"], string][] = [["model", "NVIDIA models"], ["data", "Open data sources"], ["feature", "Features, end to end"]];

  return (
    <div className="scroll-thin flex-1 overflow-y-auto">
      <div className="mx-auto max-w-5xl px-4 pt-10 pb-24 md:px-8 md:pt-14">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv">
            <Gauge size={12} /> Scorecard · measured every day
          </span>
          <h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">
            How good is Prajna, <span className="text-nv">really?</span>
          </h1>
          <p className="mx-auto mt-3 max-w-2xl text-sm text-muted md:text-base">
            Every day Prajna answers the same {card?.summary.questions ?? 24} questions on the live NVIDIA stack and grades itself: are the
            answers right, is every sentence cited, do the sources actually say it, how fast was it. Every result is published here,
            good or bad. Chatbots don't show you their scores.
          </p>
        </div>

        {error && (
          <div className="mx-auto mt-8 max-w-xl rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-center text-sm text-amber-200">
            {error} <button onClick={() => load()} className="ms-2 underline">Try again</button>
          </div>
        )}
        {!card && !error && (
          <p className="mt-12 flex items-center justify-center gap-2 text-sm text-muted"><Loader2 size={16} className="animate-spin" /> Loading the latest results…</p>
        )}

        {card && metric && (
          <>
            <div className="mt-8 flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-xs text-muted">
              <span>Last run: <b className="font-medium text-text">{longDate(card.summary.date)}</b></span>
              <span className="inline-flex items-center gap-1.5">
                <span className={`h-2 w-2 rounded-full ${card.summary.nvidia ? "bg-nv" : "bg-amber-500"}`} />{card.summary.mode}
              </span>
              <span>{card.data_source === "github" ? "Latest results from GitHub" : "Results bundled with this build"}</span>
              <button onClick={() => load(true)} disabled={loading} className="inline-flex items-center gap-1 hover:text-nv disabled:opacity-50">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Refresh
              </button>
            </div>

            <div className="mt-6 grid gap-3 sm:grid-cols-3">
              <div className="rounded-2xl border border-nv/40 bg-gradient-to-br from-nv/10 to-panel p-4">
                <p className="text-xs text-muted">Answered correctly</p>
                <p className="mt-1 font-display text-3xl font-semibold">{answered}<span className="text-lg text-muted">/{card.questions.length}</span></p>
                <p className="mt-1 text-xs text-muted">{card.counts.pass} clean · {card.counts.weak} with warnings · {card.counts.fail + card.counts.error} failed</p>
              </div>
              <div className="rounded-2xl border border-line bg-panel p-4">
                <p className="text-xs text-muted">Days in a row at 100% accuracy</p>
                <p className="mt-1 font-display text-3xl font-semibold">{card.streak.perfect_days}</p>
                <p className="mt-1 text-xs text-muted">{card.streak.runs} runs over {card.streak.days_tracked} days{card.streak.first_day ? ` since ${shortDate(when(card.streak.first_day + " 00:00 UTC")!)}` : ""}</p>
              </div>
              <div className="rounded-2xl border border-line bg-panel p-4">
                <p className="text-xs text-muted">NVIDIA stack health today</p>
                <p className="mt-1 font-display text-3xl font-semibold">{card.health.ok}<span className="text-lg text-muted">/{card.health.total}</span></p>
                <p className="mt-1 text-xs text-muted">{card.health.total ? `live checks passed${card.health.date ? ` · ${longDate(card.health.date)}` : ""}` : "No health check yet"}</p>
              </div>
            </div>

            <div className="mt-6 grid grid-cols-2 gap-2.5 md:grid-cols-4 lg:grid-cols-7">
              {card.metrics.map((m) => <MetricTile key={m.key} m={m} active={m.key === metric.key} onClick={() => setMetricKey(m.key)} />)}
            </div>

            <section className="mt-6 rounded-2xl border border-line bg-panel p-4 md:p-5">
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <h2 className="font-medium">{metric.label} over time</h2>
                <p className="text-[11px] text-muted">
                  <span className="me-3 inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full bg-nv" /> Run on NVIDIA NIM</span>
                  <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full border-2 border-amber-500" /> Run without NVIDIA</span>
                </p>
              </div>
              <p className="mb-3 text-xs text-muted">{metric.what}. {metric.higher_is_better ? "Higher is better." : "Lower is better."} Pick another tile to switch.</p>
              <TrendChart card={card} metric={metric} />
            </section>

            <div className="mt-6 grid gap-6 lg:grid-cols-[1fr_300px]">
              <section className="min-w-0">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="font-medium">Every question from the last run</h2>
                  <div className="flex rounded-lg border border-line bg-panel p-0.5 text-xs">
                    {([["all", `All ${card.questions.length}`], ["attention", `Needs attention ${attention}`]] as const).map(([k, label]) => (
                      <button key={k} onClick={() => setOnly(k)} aria-pressed={only === k}
                        className={`rounded-md px-2.5 py-1 ${only === k ? "bg-nv text-ink" : "text-muted hover:text-text"}`}>{label}</button>
                    ))}
                  </div>
                </div>
                <p className="mt-1 text-xs text-muted">Press <b className="font-medium text-text/80">Ask now</b> to run any question live and judge the answer yourself.</p>
                <ul className="mt-3 rounded-2xl border border-line bg-panel">
                  {shown.length ? shown.map((q) => <QuestionRow key={q.id} q={q} onAsk={onAsk} />)
                    : <li className="p-6 text-center text-sm text-muted">Nothing needs attention in the last run.</li>}
                </ul>
              </section>

              <aside className="space-y-6">
                <section>
                  <h2 className="font-medium">By kind of question</h2>
                  <table className="mt-3 w-full text-left text-xs">
                    <thead className="text-muted"><tr><th className="py-1.5 font-medium">Focus</th><th className="font-medium">Correct</th><th className="font-medium">Faithful</th><th className="font-medium">Time</th></tr></thead>
                    <tbody>
                      {card.focus.map((f) => (
                        <tr key={f.focus} className="border-t border-line">
                          <td className="py-1.5">{f.label} <span className="text-muted">({f.questions})</span></td>
                          <td>{pct(f.answer_accuracy)}</td><td>{pct(f.faithfulness)}</td><td>{secs(f.latency_p50)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </section>
                {card.health.checks.length > 0 && (
                  <section>
                    <h2 className="font-medium">Today's live checks</h2>
                    {groups.map(([g, title]) => {
                      const cs = card.health.checks.filter((c) => c.group === g);
                      return cs.length ? (
                        <div key={g} className="mt-3">
                          <p className="text-[11px] font-medium tracking-wider text-muted uppercase">{title}</p>
                          <ul>{cs.map((c) => <CheckDot key={c.check} c={c} />)}</ul>
                        </div>
                      ) : null;
                    })}
                  </section>
                )}
              </aside>
            </div>

            <section className="mt-8 rounded-2xl border border-line bg-panel/60 p-4 text-xs leading-relaxed text-muted md:p-5">
              <h2 className="mb-2 text-sm font-medium text-text">How this is measured</h2>
              <p>A GitHub Actions job runs the full pipeline once a day: Nemotron 3.5 Bolt plans the searches, Embed 1B and Rerank 8B pick the
                passages, Nemotron 3.5 Lightning writes the answer. Each answer is checked in code, not by a model: the expected facts must appear
                in the answer (accuracy) and in the sources found (recall); every sentence should carry a [n] citation (coverage) that points at a
                real source (validity); and the key words of each cited sentence must appear in the cited passage (faithfulness, a strict lexical test).
                The questions are fixed so days can be compared, and they mix encyclopedia, research, tech news and non-English questions.</p>
              <p className="mt-2 flex flex-wrap gap-x-4 gap-y-1">
                <a className="inline-flex items-center gap-1 text-nv hover:underline" href={`${REPO}/blob/main/backend/eval/questions.jsonl`} target="_blank" rel="noreferrer">The questions <ExternalLink size={11} /></a>
                <a className="inline-flex items-center gap-1 text-nv hover:underline" href={`${REPO}/blob/main/backend/eval/results/history.csv`} target="_blank" rel="noreferrer">Full history (CSV) <ExternalLink size={11} /></a>
                <a className="inline-flex items-center gap-1 text-nv hover:underline" href={`${REPO}/blob/main/backend/eval/run_eval.py`} target="_blank" rel="noreferrer">The grading code <ExternalLink size={11} /></a>
              </p>
            </section>
          </>
        )}
      </div>
    </div>
  );
}
