import { AlertTriangle, BadgeCheck, CalendarClock, ChevronDown, Clock, Info, Loader2, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import { getFreshness, type FreshSource, type FreshStatement, type FreshnessResult } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer, per day)
const memo = new Map<number, FreshnessResult>();

const BANDS: { key: "fresh" | "recent" | "aging" | "old"; label: string; bar: string; dot: string }[] = [
  { key: "fresh", label: "This month", bar: "bg-nv", dot: "bg-nv" },
  { key: "recent", label: "This year", bar: "bg-nv/45", dot: "bg-nv/45" },
  { key: "aging", label: "1-3 years", bar: "bg-amber-400/80", dot: "bg-amber-400/80" },
  { key: "old", label: "Over 3 years", bar: "bg-red-400/70", dot: "bg-red-400/70" },
];
const STATUS: Record<FreshStatement["status"], string> = {
  current: "border-nv/40 bg-nv/10 text-nv",
  stale: "border-amber-500/50 bg-amber-500/10 text-amber-300",
  undated: "border-line bg-panel-2 text-muted",
  uncited: "border-line bg-panel-2 text-muted",
};
const TONE = {
  good: { icon: BadgeCheck, cls: "text-nv" },
  warn: { icon: AlertTriangle, cls: "text-amber-300" },
  info: { icon: Info, cls: "text-text" },
};

/** "nvidia/nemotron-3.5-bolt-e4b" -> "Nemotron 3.5 Bolt E4B" */
const modelName = (m: string | null) =>
  m ? m.split("/").pop()!.split("-").map((w) => (/^[a-z]?\d+b$/i.test(w) ? w.toUpperCase() : w[0].toUpperCase() + w.slice(1))).join(" ") : "";

const fmtDay = (iso: string | null) => {
  if (!iso) return "";
  const d = new Date(`${iso}T00:00:00Z`);
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
};

const when = (s: { kind: string | null; age: string | null }) => `${s.kind === "edited" ? "edited" : "published"} ${s.age ?? ""}`.trim();

function AgeBar({ res }: { res: FreshnessResult }) {
  const undated = res.total - res.dated;
  if (!res.total) return null;
  return (
    <div>
      <div className="flex h-2 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={`Source ages: ${BANDS.map((b) => `${res.bands[b.key]} ${b.label.toLowerCase()}`).join(", ")}, ${undated} undated`}>
        {BANDS.map((b) => res.bands[b.key] > 0 && (
          <span key={b.key} className={b.bar} style={{ width: `${(res.bands[b.key] / res.total) * 100}%` }} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-3.5 gap-y-1 text-[11.5px] text-muted">
        {BANDS.map((b) => res.bands[b.key] > 0 && (
          <span key={b.key} className="inline-flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-full ${b.dot}`} /> {b.label} <span className="font-mono text-text/80">{res.bands[b.key]}</span>
          </span>
        ))}
        {undated > 0 && (
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-line" /> Undated <span className="font-mono text-text/80">{undated}</span>
          </span>
        )}
      </div>
    </div>
  );
}

function Statement({ s, urls }: { s: FreshStatement; urls: Record<number, string> }) {
  return (
    <li className="py-2.5">
      <div className="flex flex-wrap items-start gap-2">
        <span className={`mt-px inline-flex shrink-0 items-center rounded-full border px-1.5 py-px text-[10.5px] font-medium ${STATUS[s.status]}`}>
          {s.label}
        </span>
        <p dir="auto" className="min-w-0 flex-1 text-[13.5px] leading-snug text-text/90">{s.text}</p>
      </div>
      <p className="mt-1 text-[11.5px] text-muted">
        {s.newest
          ? <>Newest cited source <a href={urls[s.newest.n]} target="_blank" rel="noreferrer" className="font-mono text-nv hover:underline">[{s.newest.n}]</a> {when(s.newest)}</>
          : s.status === "uncited" ? "This statement cites no source" : "Its sources carry no date"}
        {s.why && <> · {s.why}</>}
      </p>
    </li>
  );
}

function SourceRow({ s }: { s: FreshSource }) {
  const band = BANDS.find((b) => b.key === s.band);
  return (
    <li className="flex items-center gap-2.5 py-1.5 text-[12.5px]">
      <span className={`h-2 w-2 shrink-0 rounded-full ${band ? band.dot : "bg-line"}`} />
      <span className="w-6 shrink-0 font-mono text-[11px] text-nv">[{s.n}]</span>
      <a href={s.url} target="_blank" rel="noreferrer" className="min-w-0 flex-1 truncate hover:text-nv">{s.title}</a>
      <span className="shrink-0 text-right text-[11.5px] text-muted">
        {s.display ? <><span className="hidden sm:inline">{s.kind === "edited" ? "Edited" : "Published"} </span>{s.display}
          {s.precision === "day" && <span className="hidden sm:inline"> · {s.age}</span>}</> : "No date"}
      </span>
    </li>
  );
}

/** Freshness check: how old the information behind the answer is, and how fast this kind of answer goes stale. */
export default function Freshness({ turnId, threadId }: { turnId?: number; threadId: string | null }) {
  const [res, setRes] = useState<FreshnessResult | null>(turnId != null ? memo.get(turnId) ?? null : null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [open, setOpen] = useState(false);

  const load = async (refresh = false) => {
    if (turnId == null || !threadId) return;
    setLoading(true);
    setErr("");
    try {
      const r = await getFreshness({ turn_id: turnId, thread_id: threadId, refresh });
      memo.set(turnId, r);
      setRes(r);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (turnId != null && !memo.has(turnId)) load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [turnId, threadId]);

  if (turnId == null || !threadId) return null;
  if (loading && !res) {
    return (
      <div className="mt-6 flex items-center gap-2 rounded-xl border border-line bg-panel/60 p-3.5 text-xs text-muted">
        <Loader2 size={13} className="animate-spin text-nv" /> Checking how current the sources are…
      </div>
    );
  }
  if (err) {
    return (
      <div className="mt-6 flex items-center gap-2 text-xs text-muted">
        <Clock size={13} /> Freshness check unavailable: {err}
        <button onClick={() => load(true)} className="inline-flex items-center gap-1 underline underline-offset-2 hover:text-text"><RefreshCw size={11} /> Retry</button>
      </div>
    );
  }
  if (!res || !res.headline || !TONE[res.tone]) return null;

  const tone = TONE[res.tone];
  const ToneIcon = tone.icon;
  const stale = res.counts.stale;
  const urls = Object.fromEntries(res.sources.map((s) => [s.n, s.url]));

  return (
    <section aria-label="Freshness check" className="mt-7 overflow-hidden rounded-2xl border border-line bg-panel/60">
      <header className="border-b border-line p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-nv">
            <CalendarClock size={12} /> Freshness check
          </div>
          <span title={res.why || undefined}
            className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-medium ${
              res.volatility === "stable" ? "border-line text-muted" : res.volatility === "slow" ? "border-nv/40 text-nv" : "border-amber-500/50 text-amber-300"}`}>
            <Clock size={11} /> {res.label}
          </span>
        </div>
        <p className={`mt-1.5 flex items-start gap-2 text-[15px] font-medium leading-snug ${tone.cls}`}>
          <ToneIcon size={16} className="mt-0.5 shrink-0" /> {res.headline}
        </p>
        {res.why && <p className="mt-1 ps-6 text-[12.5px] text-muted first-letter:uppercase">{res.why}</p>}

        <dl className="mt-3.5 grid grid-cols-2 gap-x-4 gap-y-2.5 text-[12.5px] sm:grid-cols-3">
          <div>
            <dt className="text-[11px] text-muted">Answered</dt>
            <dd className="font-medium">{res.answered ? fmtDay(res.answered) : "Just now"}</dd>
          </div>
          <div>
            <dt className="text-[11px] text-muted">Newest source</dt>
            <dd className="font-medium">{res.newest ? <><span className="font-mono text-nv">[{res.newest.n}]</span> {res.newest.display}</> : "No dates"}</dd>
          </div>
          <div>
            <dt className="text-[11px] text-muted">Oldest source</dt>
            <dd className="font-medium">{res.oldest ? <><span className="font-mono text-nv">[{res.oldest.n}]</span> {res.oldest.display}</> : "No dates"}</dd>
          </div>
        </dl>
        <div className="mt-3.5"><AgeBar res={res} /></div>
      </header>

      {res.statements.length > 0 && (
        <div className="border-b border-line px-4 pt-3">
          <h4 className="text-[12.5px] font-medium">
            Time-sensitive statements
            <span className="ms-1.5 font-normal text-muted">
              {stale ? `${stale} of ${res.statements.length} may need checking` : `${res.statements.length} found`}
              {res.shelf_text && ` · this kind of fact changes within about ${res.shelf_text}`}
            </span>
          </h4>
          <ul className="divide-y divide-line/60">
            {res.statements.map((s) => <Statement key={s.c} s={s} urls={urls} />)}
          </ul>
        </div>
      )}

      {res.sources.length > 0 && (
        <>
          <button onClick={() => setOpen(!open)} aria-expanded={open}
            className="flex w-full items-center justify-between px-4 py-2.5 text-xs text-muted hover:text-text">
            <span>Date of every source ({res.dated} of {res.total} dated)</span>
            <ChevronDown size={14} className={open ? "rotate-180" : ""} />
          </button>
          {open && (
            <ul className="divide-y divide-line/50 border-t border-line px-4 py-1">
              {[...res.sources].sort((a, b) => (a.days ?? 1e9) - (b.days ?? 1e9)).map((s) => <SourceRow key={s.n} s={s} />)}
            </ul>
          )}
        </>
      )}

      <footer className="border-t border-line px-4 py-2.5 text-[11px] leading-relaxed text-muted">
        {res.mode === "nvidia"
          ? <>Shelf life and time-sensitive statements rated by NVIDIA {modelName(res.model)}; dates and verdicts counted in code.</>
          : <>Shelf life judged by keyword rules.</>}
        {" "}Wikipedia and MDN dates are the page's last edit; papers and posts use their publish date.
        {res.note && <span className="block text-amber-300/90">{res.note}</span>}
        {res.warnings.length > 0 && <span className="block">{res.warnings.join(" · ")}</span>}
        {(res.mode !== "nvidia" || res.warnings.length > 0) && (
          <button onClick={() => load(true)} disabled={loading}
            className="mt-1 inline-flex items-center gap-1 underline underline-offset-2 hover:text-text disabled:opacity-50">
            <RefreshCw size={11} className={loading ? "animate-spin" : ""} /> Check again
          </button>
        )}
      </footer>
    </section>
  );
}
