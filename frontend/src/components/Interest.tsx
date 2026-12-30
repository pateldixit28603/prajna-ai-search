import { Activity, AlertTriangle, ExternalLink, Flame, Loader2, Newspaper, RefreshCw, Snowflake, Sparkles, TrendingDown, TrendingUp, Minus, FilePenLine } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { getInterest, type InterestPage, type InterestResult, type InterestSpike, type InterestTrend, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also keeps them with the answer for 6 hours)
const memo = new Map<number, InterestResult>();

const TREND: Record<InterestTrend, { label: string; chip: string; icon: typeof TrendingUp; hint: string }> = {
  surging: { label: "Surging", chip: "border-red-500/50 bg-red-500/10 text-red-300", icon: Flame, hint: "This week is at least twice a usual week: the topic is in the news" },
  rising: { label: "Rising", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", icon: TrendingUp, hint: "This week is clearly above a usual week" },
  steady: { label: "Steady", chip: "border-line bg-panel-2 text-text/85", icon: Minus, hint: "This week is close to a usual week" },
  cooling: { label: "Cooling", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", icon: Snowflake, hint: "This week is clearly below a usual week" },
  unknown: { label: "Not enough data", chip: "border-line text-muted", icon: Minus, hint: "Too few days on record to tell" },
};

const fmt = (n: number) => n.toLocaleString("en-US");
const short = (n: number) => (n >= 1e6 ? `${(n / 1e6).toFixed(n >= 1e7 ? 0 : 1)}M` : n >= 1e4 ? `${Math.round(n / 1e3)}k` : n >= 1e3 ? `${(n / 1e3).toFixed(1)}k` : `${n}`);
const day = (iso: string, year = true) => new Date(`${iso}T12:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(year ? { year: "numeric" } : {}), timeZone: "UTC" });
const month = (ym: string) => new Date(`${ym}-15T12:00:00Z`).toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "UTC" });

function ago(iso?: string | null) {
  if (!iso) return "";
  const h = (Date.now() - new Date(iso).getTime()) / 3.6e6;
  if (h < 1) return "less than an hour ago";
  if (h < 24) return `${Math.round(h)} hour${Math.round(h) === 1 ? "" : "s"} ago`;
  const d = Math.round(h / 24);
  return `${d} day${d === 1 ? "" : "s"} ago`;
}

function headline(r: InterestResult) {
  const lead = r.pages.find((p) => p.n === r.summary.lead && p.ok);
  if (!lead || !lead.trend) {
    return { tone: "text-muted", icon: Activity, text: r.pages.length ? "Wikipedia's readership record could not be read" : "This answer cites no Wikipedia article" };
  }
  const t = lead.trend;
  switch (r.summary.verdict) {
    case "surging": return { tone: "text-red-300", icon: Flame, text: `In the news right now: ${lead.title} has ${t.ratio}× its usual readers this week` };
    case "rising": return { tone: "text-amber-300", icon: TrendingUp, text: `Interest in ${lead.title} is rising: ${t.ratio}× a usual week` };
    case "spiked": {
      const all = r.pages.filter((x) => x.ok).flatMap((x) => (x.spikes ?? []).map((s) => ({ p: x, s })));
      const best = all.sort((a, b) => b.s.ratio - a.s.ratio)[0];
      return best ? { tone: "text-text", icon: Activity, text: `${best.p.title} had a burst of attention on ${day(best.s.date)}: ${best.s.ratio}× a usual day` }
        : { tone: "text-nv", icon: Activity, text: `Steady interest in ${lead.title}` };
    }
    case "cooling": return { tone: "text-sky-400", icon: TrendingDown, text: `Interest in ${lead.title} is cooling: ${t.ratio}× a usual week` };
    default: return { tone: "text-nv", icon: Activity, text: `Steady interest: ${lead.title} draws about ${fmt(lead.usual ?? 0)} readers a day` };
  }
}

/** 90 days of daily readers: one area, the usual level as a dashed line, spikes numbered; hover for the day. */
function DailyChart({ p, active, onSpike }: { p: InterestPage; active: number | null; onSpike: (k: number) => void }) {
  const [hover, setHover] = useState<number | null>(null);
  const d = p.daily ?? [];
  const W = 640, H = 170, L = 6, R = 6, T = 14, B = 22;
  const max = Math.max(1, ...d.map((x) => x.views));
  const x = (i: number) => L + (i / Math.max(1, d.length - 1)) * (W - L - R);
  const y = (v: number) => T + (1 - v / max) * (H - T - B);
  const line = d.map((pt, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(pt.views).toFixed(1)}`).join("");
  const area = `${line}L${x(d.length - 1).toFixed(1)},${H - B}L${x(0).toFixed(1)},${H - B}Z`;
  const idx = (iso: string) => d.findIndex((pt) => pt.date === iso);
  const ticks = d.map((pt, i) => ({ i, pt })).filter(({ pt }) => pt.date.endsWith("-01"));
  const h = hover != null ? d[hover] : null;
  return (
    <div className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full select-none" role="img"
        aria-label={`Daily readers of ${p.title} over the last ${d.length} days, peaking at ${fmt(max)}`}
        onMouseLeave={() => setHover(null)}
        onMouseMove={(e) => {
          const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect();
          const fx = ((e.clientX - r.left) / r.width) * W;
          setHover(Math.max(0, Math.min(d.length - 1, Math.round(((fx - L) / (W - L - R)) * (d.length - 1)))));
        }}>
        <defs>
          <linearGradient id={`ig-${p.n}`} x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="var(--color-nv)" stopOpacity="0.35" />
            <stop offset="1" stopColor="var(--color-nv)" stopOpacity="0.02" />
          </linearGradient>
        </defs>
        <line x1={L} x2={W - R} y1={H - B} y2={H - B} stroke="var(--color-line)" />
        {ticks.map(({ i, pt }) => (
          <g key={pt.date}>
            <line x1={x(i)} x2={x(i)} y1={T} y2={H - B} stroke="var(--color-line)" strokeDasharray="2 4" />
            <text x={x(i) + 3} y={H - 7} fontSize="10" fill="var(--color-muted)">{new Date(`${pt.date}T12:00:00Z`).toLocaleDateString("en-GB", { month: "short", timeZone: "UTC" })}</text>
          </g>
        ))}
        <path d={area} fill={`url(#ig-${p.n})`} />
        <path d={line} fill="none" stroke="var(--color-nv)" strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />
        {p.usual != null && p.usual / max > 0.02 && (
          <line x1={L} x2={W - R} y1={y(p.usual)} y2={y(p.usual)} stroke="var(--color-muted)" strokeDasharray="4 4" strokeWidth={1} />
        )}
        {(p.spikes ?? []).map((s, k) => {
          const i = idx(s.date);
          if (i < 0) return null;
          const cx = x(i), cy = y(s.views);
          return (
            <g key={s.date} className="cursor-pointer" onClick={() => onSpike(k)}>
              <circle cx={cx} cy={Math.max(cy, 10)} r={14} fill="transparent" />
              <circle cx={cx} cy={Math.max(cy, 10)} r={8} fill={active === k ? "var(--color-nv)" : "var(--color-panel)"} stroke="var(--color-nv)" strokeWidth={2} />
              <text x={cx} y={Math.max(cy, 10) + 3.5} textAnchor="middle" fontSize="10" fontWeight="700" fill={active === k ? "var(--color-ink)" : "var(--color-nv)"}>{k + 1}</text>
            </g>
          );
        })}
        {h && hover != null && (
          <g pointerEvents="none">
            <line x1={x(hover)} x2={x(hover)} y1={T} y2={H - B} stroke="var(--color-muted)" strokeWidth={1} />
            <circle cx={x(hover)} cy={y(h.views)} r={4} fill="var(--color-nv)" stroke="var(--color-panel)" strokeWidth={2} />
          </g>
        )}
      </svg>
      {h && hover != null && (
        <div className="pointer-events-none absolute top-0 rounded-md border border-line bg-panel px-2 py-1 text-[11px] shadow-lg"
          style={{ left: `${Math.min(78, Math.max(0, (x(hover) / W) * 100 - 10))}%` }}>
          <span className="text-muted">{day(h.date)}</span> · <b className="font-mono">{fmt(h.views)}</b> readers
        </div>
      )}
    </div>
  );
}

/** Full months on record as thin bars; the busiest month marked. */
function MonthlyChart({ p }: { p: InterestPage }) {
  const m = p.months ?? [];
  const [hover, setHover] = useState<number | null>(null);
  if (m.length < 3) return <p className="py-6 text-center text-xs text-muted">Not enough months on record.</p>;
  const W = 640, H = 150, B = 20, T = 10;
  const max = Math.max(1, ...m.map((x) => x.views));
  const bw = (W - 4) / m.length;
  const hv = hover != null ? m[hover] : null;
  return (
    <div className="relative">
      <svg viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full select-none" role="img"
        aria-label={`Monthly readers of ${p.title} since ${month(m[0].month)}, busiest ${p.peak_month ? month(p.peak_month.month) : ""}`}
        onMouseLeave={() => setHover(null)}>
        <line x1={0} x2={W} y1={H - B} y2={H - B} stroke="var(--color-line)" />
        {m.map((pt, i) => {
          const h = Math.max(1, (pt.views / max) * (H - T - B));
          const peak = p.peak_month?.month === pt.month;
          return (
            <g key={pt.month} onMouseEnter={() => setHover(i)}>
              <rect x={2 + i * bw} y={T} width={bw} height={H - T - B} fill="transparent" />
              <rect x={2 + i * bw + Math.min(1, bw * 0.15)} y={H - B - h} width={Math.max(1, bw - Math.min(2, bw * 0.3))} height={h} rx={Math.min(2, bw / 3)}
                fill={peak ? "var(--color-nv)" : hover === i ? "var(--color-text)" : "var(--color-muted)"} opacity={peak || hover === i ? 1 : 0.55} />
            </g>
          );
        })}
        {m.map((pt, i) => pt.month.endsWith("-01") && Number(pt.month.slice(0, 4)) % (m.length > 60 ? 2 : 1) === 0 && (
          <text key={`t${pt.month}`} x={2 + i * bw} y={H - 6} fontSize="10" fill="var(--color-muted)">{pt.month.slice(0, 4)}</text>
        ))}
      </svg>
      {hv && hover != null && (
        <div className="pointer-events-none absolute top-0 rounded-md border border-line bg-panel px-2 py-1 text-[11px] shadow-lg"
          style={{ left: `${Math.min(78, Math.max(0, ((2 + hover * bw) / W) * 100 - 10))}%` }}>
          <span className="text-muted">{month(hv.month)}</span> · <b className="font-mono">{fmt(hv.views)}</b> readers
        </div>
      )}
    </div>
  );
}

function SpikeCard({ s, k, active, onPick }: { s: InterestSpike; k: number; active: boolean; onPick: () => void }) {
  return (
    <article onClick={onPick} className={`cursor-pointer rounded-xl border p-3.5 transition ${active ? "border-nv/60 bg-nv/5" : "border-line bg-ink/20 hover:border-nv/40"}`}>
      <div className="flex flex-wrap items-center gap-2">
        <span className="flex h-5 w-5 items-center justify-center rounded-full border-2 border-nv font-mono text-[10px] font-bold text-nv">{k + 1}</span>
        <span className="font-medium">{day(s.date)}</span>
        <span className="rounded-full border border-line px-2 py-0.5 font-mono text-[11px]">{fmt(s.views)} readers</span>
        <span className="rounded-full border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 text-[11px] font-semibold text-amber-300">{s.ratio}× a usual day</span>
        {s.days > 1 && <span className="text-[11px] text-muted">burst of {s.days} days from {day(s.start, false)} · {short(s.burst_views)} readers</span>}
        {s.ongoing && <span className="rounded-full border border-red-500/40 bg-red-500/10 px-2 py-0.5 text-[11px] text-red-300">still going</span>}
      </div>
      {s.why && (
        <p className="mt-2.5 flex gap-2 rounded-lg border border-nv/25 bg-nv/5 p-2.5 text-[13.5px] leading-snug">
          <Sparkles size={13} className="mt-0.5 shrink-0 text-nv" />
          <span><span className="text-[11px] font-medium uppercase tracking-wide text-nv">Most likely why · </span>{s.why}
            {s.why_items.map((i) => <span key={i} className="cite">{i}</span>)}</span>
        </p>
      )}
      {s.news.length > 0 ? (
        <ol className="mt-2.5 space-y-2">
          {s.news.map((it, i) => (
            <li key={it.text} className="flex gap-2 text-[12.5px] leading-relaxed">
              <span className="mt-0.5 shrink-0 font-mono text-[10.5px] text-muted">{i + 1}.</span>
              <div className="min-w-0">
                <p className="text-[11px] text-muted"><Newspaper size={10} className="me-1 inline" />In the news · {day(it.date)}{it.category ? ` · ${it.category}` : ""}{it.topics.length ? ` · ${it.topics.join(" › ")}` : ""}</p>
                <p dir="auto" className="text-text/85">{it.text}</p>
                {it.sources.length > 0 && (
                  <p className="mt-0.5 flex flex-wrap gap-x-3 text-[11px]">
                    {it.sources.map((src) => (
                      <a key={src.url} href={src.url} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()} className="inline-flex items-center gap-1 text-nv hover:underline">
                        {src.name || new URL(src.url).hostname.replace(/^www\./, "")} <ExternalLink size={9} />
                      </a>
                    ))}
                  </p>
                )}
              </div>
            </li>
          ))}
        </ol>
      ) : (
        <p className="mt-2.5 text-[12.5px] text-muted">
          {s.portal_urls.length ? "No news item on Wikipedia's Current events for those days mentions this article. The cause may be a TV show, a viral post, a holiday or a link from a popular page." : "News is looked up on English Wikipedia only."}
        </p>
      )}
      {s.edits && s.edits.count > 0 && (
        <p className="mt-2 flex flex-wrap items-center gap-x-1.5 text-[11.5px] text-muted">
          <FilePenLine size={11} /> {s.edits.count}{s.edits.truncated ? "+" : ""} edit{s.edits.count === 1 ? "" : "s"} to the article around that day
          {s.edits.notes.length > 0 && <>, such as <i className="text-text/75">“{s.edits.notes[0]}”</i></>}
          <a href={s.edits.url} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()} className="text-nv hover:underline">see edits</a>
        </p>
      )}
      {s.portal_urls.length > 0 && (
        <p className="mt-1.5 flex flex-wrap gap-x-2 text-[11px] text-muted">
          Current events:
          {s.portal_urls.map((u) => <a key={u.date} href={u.url} target="_blank" rel="noreferrer" onClick={(e) => e.stopPropagation()} className="hover:text-nv">{day(u.date, false)}</a>)}
        </p>
      )}
    </article>
  );
}

function PageCard({ p }: { p: InterestPage }) {
  const [view, setView] = useState<"90" | "years">("90");
  const [active, setActive] = useState<number | null>(null);
  if (!p.ok || !p.trend) {
    return (
      <div className="rounded-xl border border-line bg-panel/40 p-3.5 text-[12.5px] text-muted">
        <a href={p.url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">[{p.n}] {p.title}</a>: its readership could not be read.
      </div>
    );
  }
  const t = TREND[p.trend.verdict];
  const TIcon = t.icon;
  const stats: [string, string, string?][] = [
    [short(p.usual ?? 0), "usual day", "Median daily readers over the last 90 days"],
    [p.trend.week != null ? short(p.trend.week) : "–", "a day this week", "Average daily readers over the last 7 days"],
    [short(p.views_90d ?? 0), "in 90 days"],
    [p.yoy != null ? `${p.yoy > 0 ? "+" : ""}${Math.round(p.yoy * 100)}%` : "–", "last 12 months vs the 12 before"],
  ];
  return (
    <section className="rounded-xl border border-line bg-panel/40 p-4">
      <div className="flex flex-wrap items-start gap-2">
        <div className="min-w-0 flex-1">
          <a href={p.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-medium hover:text-nv">
            <span className="font-mono text-xs text-muted">[{p.n}]</span> {p.title} <ExternalLink size={11} className="opacity-60" />
          </a>
          <p className="mt-0.5 text-[12px] text-muted">{t.hint}{p.trend.ratio != null && p.trend.verdict !== "unknown" ? ` (${p.trend.ratio}×)` : ""}</p>
        </div>
        <span className={`flex shrink-0 items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${t.chip}`} title={t.hint}><TIcon size={11} /> {t.label}</span>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
        {stats.map(([n, l, tip]) => (
          <div key={l} className="rounded-lg border border-line bg-ink/20 px-2 py-1.5 text-center" title={tip}>
            <div className="font-display text-lg font-semibold leading-none">{n}</div>
            <div className="mt-1 text-[10.5px] leading-tight text-muted">{l}</div>
          </div>
        ))}
      </div>
      <div className="mt-3 flex items-center gap-1 text-[11px]" role="group" aria-label="Time range">
        {(["90", "years"] as const).map((v) => (
          <button key={v} onClick={() => setView(v)} aria-pressed={view === v}
            className={`rounded-full border px-2.5 py-0.5 transition ${view === v ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
            {v === "90" ? "Last 90 days" : "Since 2016"}
          </button>
        ))}
        <span className="ms-auto text-muted">{view === "90" ? <>daily readers{p.usual != null && p.usual / Math.max(1, ...(p.daily ?? []).map((x) => x.views)) > 0.02 && <> · <span className="inline-block w-4 border-t border-dashed border-muted align-middle" /> usual day</>} · tap a number</> : p.peak_month ? <>busiest month: <b className="text-text/85">{month(p.peak_month.month)}</b> ({short(p.peak_month.views)})</> : null}</span>
      </div>
      <div className="mt-2">
        {view === "90" ? <DailyChart p={p} active={active} onSpike={(k) => setActive(k === active ? null : k)} /> : <MonthlyChart p={p} />}
      </div>
      {(p.spikes ?? []).length > 0 ? (
        <div className="mt-3 space-y-2">
          <p className="text-[11px] font-medium uppercase tracking-wide text-muted">Spikes, and what happened</p>
          {p.spikes!.map((s, k) => <SpikeCard key={s.date} s={s} k={k} active={active === k} onPick={() => setActive(k === active ? null : k)} />)}
        </div>
      ) : (
        <p className="mt-3 text-[12.5px] text-muted">No spike in the last 90 days: no day reached {fmt(p.level ?? 0)} readers.</p>
      )}
      <div className="mt-3 text-[12px]">
        {p.pageviews_url && <a href={p.pageviews_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-muted hover:text-text">Open in Wikimedia Pageviews <ExternalLink size={10} /></a>}
      </div>
    </section>
  );
}

export default function Interest({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<InterestResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getInterest({ turn_id: id, thread_id: threadId, refresh });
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

  const h = useMemo(() => (res ? headline(res) : null), [res]);

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to measure." : "Interest starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Reading 90 days of Wikipedia readership and the news around its spikes…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="shimmer h-56 rounded-xl" />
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
  if (!res || !h) return null;
  const Icon = h.icon;
  const ok = res.pages.filter((p) => p.ok);
  const how = res.mode === "nvidia"
    ? <>news ordered by {res.rerank ? <span className="text-nv">NVIDIA Nemotron Rerank 8B</span> : "how directly it links the article"}{res.model ? <>, summed up by <span className="text-nv">{res.model.includes("bolt") ? "Nemotron 3.5 Bolt" : "Nemotron 3.5 Lightning"}</span></> : null}</>
    : "news items shown as recorded";
  const hot = res.summary.verdict === "surging" || res.summary.verdict === "rising";

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              How many people read the {ok.length || "no"} Wikipedia article{ok.length === 1 ? "" : "s"} behind this answer, day by day (human readers, bots excluded), the days it spiked
              and what was in the news then · {how}
            </p>
            {hot && <p className="mt-2 text-xs text-amber-300/90">A topic in the news changes fast: facts in this answer may already be out of date. Try <b>Update check</b> or <b>Edit watch</b>.</p>}
          </div>
          {res.summary.views_90d > 0 && (
            <div className="flex w-full items-baseline gap-2 ps-[34px] sm:block sm:w-auto sm:shrink-0 sm:ps-0 sm:text-end" title="Readers of these articles in the last 90 days">
              <div className="font-display text-2xl font-semibold leading-none">{short(res.summary.views_90d)}</div>
              <div className="text-[10.5px] uppercase tracking-wide text-muted sm:mt-1">readers, 90 days</div>
            </div>
          )}
        </div>
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            <button onClick={() => load(true)} disabled={loading}
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
              <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Try again
            </button>
          </div>
        )}
      </section>

      {res.pages.length > 0 && (
        <div className="mt-5 space-y-3">
          {res.pages.map((p) => <PageCard key={p.n} p={p} />)}
        </div>
      )}
      <p className="mt-4 text-[11px] text-muted">
        Readers come from the Wikimedia Pageviews API and news from Wikipedia's daily Current events record (checked {ago(res.checked_at)}). Trends and spikes are computed in code;
        the model only sums up the recorded news items it cites, and a line with a number not in them is dropped. A spike shows attention, not truth.
      </p>
    </div>
  );
}
