import { AlertTriangle, ArrowRight, CalendarClock, ChevronDown, CircleMinus, CirclePlus, FilePenLine, Loader2, RefreshCw, Search } from "lucide-react";
import { useEffect, useState } from "react";
import { getUpdateCheck, type Turn, type UpdateCheckResult, type UpdateSource, type UpdateStatus } from "../lib/api";
import { langDir } from "../lib/langs";
import type { ShareSnapshot } from "../lib/share";
import Answer from "./Answer";
import { Marked } from "./SecondOpinion";

// results survive tab switches within the session (the server also keeps them for 10 minutes)
const memo = new Map<string, UpdateCheckResult>();

const STATUS: Record<UpdateStatus, { label: string; tone: string; bar: string; dot: string }> = {
  still: { label: "Still says this", tone: "text-nv", bar: "bg-nv", dot: "bg-nv" },
  changed: { label: "Changed", tone: "text-amber-300", bar: "bg-amber-400", dot: "bg-amber-400" },
  dropped: { label: "No longer said", tone: "text-muted", bar: "bg-muted/50", dot: "bg-muted/60" },
  new: { label: "New today", tone: "text-sky-300", bar: "bg-sky-400/70", dot: "bg-sky-400" },
};

const day = (at: string) => {
  const d = new Date(at.replace(/Z$/, ":00Z"));
  return isNaN(d.getTime()) ? at.slice(0, 10) : d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" });
};

function Cites({ nums, sources }: { nums: number[]; sources: UpdateSource[] }) {
  return (
    <>
      {nums.map((n) => {
        const s = sources.find((x) => x.n === n);
        return s?.url
          ? <a key={n} href={s.url} target="_blank" rel="noreferrer" className="cite" title={s.title}>{n}</a>
          : <span key={n} className="cite">{n}</span>;
      })}
    </>
  );
}

function Meter({ s }: { s: UpdateCheckResult["summary"] }) {
  const parts: [UpdateStatus, number][] = [["still", s.still], ["changed", s.changed], ["dropped", s.dropped], ["new", s.new]];
  const total = parts.reduce((a, [, v]) => a + v, 0) || 1;
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={`${s.still} points still said, ${s.changed} changed, ${s.dropped} no longer said, ${s.new} new today`}>
        {parts.map(([k, v]) => v > 0 && <span key={k} className={`${STATUS[k].bar} h-full`} style={{ width: `${(v / total) * 100}%` }} />)}
      </div>
      <div className="mt-2.5 flex flex-wrap gap-x-4 gap-y-1.5 text-xs">
        {parts.map(([k, v]) => (
          <span key={k} className="flex items-center gap-1.5 text-muted">
            <span className={`h-2 w-2 rounded-full ${STATUS[k].dot}`} />
            <span className="font-mono text-text">{v}</span> {STATUS[k].label.toLowerCase()}
          </span>
        ))}
      </div>
    </div>
  );
}

/** "Is this answer still true?" The same question goes through Prajna again today and the two answers are compared
 *  point by point. Works on a stored answer (turn) or on a shared link's snapshot. */
export default function UpdateCheck({ turn, threadId, snapshot, onAsk, auto = true }: {
  turn?: Turn; threadId?: string | null; snapshot?: ShareSnapshot; onAsk?: (q: string) => void; auto?: boolean;
}) {
  const key = snapshot ? `s:${snapshot.q}:${snapshot.at}:${snapshot.lang}` : turn?.turnId != null ? `t:${turn.turnId}` : "";
  const ready = snapshot ? true : !!(turn && turn.stage === "done" && turn.turnId != null && threadId);
  const [res, setRes] = useState<UpdateCheckResult | null>(key ? memo.get(key) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const question = snapshot?.q ?? turn?.question ?? "";

  const load = async (refresh = false) => {
    if (!ready || !key) return;
    setLoading(true);
    setError("");
    try {
      const r = await getUpdateCheck(snapshot ? { snapshot, refresh } : { turn_id: turn!.turnId!, thread_id: threadId!, refresh });
      memo.set(key, r);
      setRes(r);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!key) return;
    const m = memo.get(key);
    if (m) setRes(m);
    else if (auto && ready && !loading) { setRes(null); load(); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key, ready]);

  if (!ready) {
    return <p className="mt-6 text-sm text-muted">{turn?.stage === "error" ? "This answer did not finish, so there is nothing to check." : "The update check starts when the answer is finished."}</p>;
  }

  if (!res) {
    if (error) return (
      <div className="mt-6 flex flex-wrap items-center gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
        <AlertTriangle size={16} /> {error}
        <button onClick={() => load()} className="ms-auto rounded-lg border border-red-800 px-2.5 py-1 text-xs hover:bg-red-900/40">Try again</button>
      </div>
    );
    if (!loading && !auto) return (
      <section className="mt-6 flex flex-wrap items-center gap-3 rounded-2xl border border-nv/40 bg-nv-soft/40 p-4">
        <CalendarClock size={20} className="shrink-0 text-nv" />
        <div className="min-w-0 flex-1">
          <p className="text-sm font-semibold">Is this answer still true?</p>
          <p className="mt-0.5 text-xs text-muted">Prajna asks the question again today, from fresh sources, and shows point by point what changed since this answer was made.</p>
        </div>
        <button onClick={() => load()} className="flex items-center gap-1.5 rounded-lg bg-nv px-3 py-1.5 text-xs font-semibold text-ink hover:brightness-110">
          <RefreshCw size={13} /> Check for updates
        </button>
      </section>
    );
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted">
          <Loader2 size={14} className="animate-spin text-nv" />
          Asking the question again today: searching the open sources, ranking them and writing a fresh answer with NVIDIA Nemotron, then comparing it with this one. This takes about 10-30 seconds…
        </p>
        <div className="shimmer h-28 rounded-xl" />
        <div className="shimmer h-40 rounded-xl" />
      </div>
    );
  }

  const s = res.summary;
  const dir = langDir(res.lang);
  const changed = res.points.filter((p) => p.status === "changed" && p.match !== null);
  const added = res.new.filter((x) => x.status === "new");
  const dropped = res.points.filter((p) => p.status === "dropped");
  const still = res.points.filter((p) => p.status === "still");
  const d = res.source_diff;
  const tone = s.changed ? "text-amber-300" : s.holds >= 60 ? "text-nv" : "text-text";
  const then = `Then · ${day(res.made_at)}`;

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-[10.5px] uppercase tracking-wide text-muted">Update check</p>
            <p className="mt-1 flex flex-wrap items-baseline gap-x-3">
              <span className={`font-display text-3xl font-semibold leading-none ${tone}`}>{s.holds}%</span>
              <span className="text-sm font-medium">{s.verdict}</span>
            </p>
            <p className="mt-1 text-[12px] text-muted">
              {s.still} of {s.points} points are still in today's answer · answer from <span className="text-text">{day(res.made_at)}</span> ({res.age} ago), checked <span className="text-text">{day(res.checked_at)}</span>
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {onAsk && (
              <button onClick={() => onAsk(question)} title="Open today's answer as a new search, with every tab"
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text">
                <Search size={12} /> Open as new search
              </button>
            )}
            <button onClick={() => load(true)} disabled={loading} title="Ask the question again now"
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
              <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Check again
            </button>
          </div>
        </div>
        <div className="mt-4"><Meter s={s} /></div>
        <p className="mt-3 text-xs text-muted">
          Today's answer by {res.model_name ? <span className="text-nv">NVIDIA {res.model_name}</span> : <>the sources' own sentences (no NVIDIA model available)</>}
          {" "}from {res.sources.length} fresh source{res.sources.length !== 1 ? "s" : ""}{res.queries.length ? <> (searched {res.queries.map((q) => `"${q}"`).join(", ")})</> : null}
          {" "}· matched {res.rerank ? <>by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span> and shared words</> : <>by shared words and numbers</>}
          {res.old_model ? <> · the original answer was written by NVIDIA {res.old_model}</> : null}
        </p>
        {s.note && <p className="mt-2 text-xs text-muted">{s.note}</p>}
        {res.warnings.length > 0 && <p className="mt-2 text-xs text-amber-300/90">{res.warnings.join(" · ")}</p>}
      </section>

      {changed.length > 0 && (
        <section className="mt-5 rounded-2xl border border-amber-400/40 bg-amber-950/20 p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold"><AlertTriangle size={15} className="text-amber-300" /> What changed</h3>
          <p className="mt-1 text-xs text-muted">Same topic, different figures. Open both sources to see which is current.</p>
          <ul className="mt-3 space-y-3">
            {changed.map((p) => {
              const b = res.new[p.match!];
              return (
                <li key={p.i} className="grid items-stretch gap-2 md:grid-cols-[1fr_auto_1fr]">
                  <div className="rounded-xl border border-line bg-panel/70 p-3">
                    <p className="text-[10.5px] uppercase tracking-wide text-muted">{then}</p>
                    <p dir={dir} className="mt-1 text-[14px] leading-relaxed text-muted"><Marked text={p.text} nums={p.numbers?.first} /><Cites nums={p.cites} sources={res.old_sources} /></p>
                  </div>
                  <ArrowRight size={16} className="hidden self-center text-amber-300 md:block" aria-hidden />
                  <div className="rounded-xl border border-amber-400/40 bg-panel/70 p-3">
                    <p className="text-[10.5px] uppercase tracking-wide text-amber-300">Today · {day(res.checked_at)}</p>
                    <p dir={dir} className="mt-1 text-[14px] leading-relaxed"><Marked text={b.text} nums={p.numbers?.second} /><Cites nums={b.cites} sources={res.sources} /></p>
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      )}

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <section className="min-w-0 rounded-2xl border border-line p-3">
          <h3 className="flex items-center gap-2 px-1 pb-2 text-sm font-medium"><CirclePlus size={14} className="text-sky-300" /> New today <span className="font-mono text-xs font-normal text-muted">{added.length}</span></h3>
          {added.length ? (
            <ul className="space-y-1">
              {added.map((x) => (
                <li key={x.j} dir={dir} className="rounded-lg px-2 py-1.5 text-[14px] leading-relaxed">
                  <span className="me-2 inline-block h-2 w-2 rounded-full bg-sky-400 align-middle" aria-hidden />{x.text}<Cites nums={x.cites} sources={res.sources} />
                </li>
              ))}
            </ul>
          ) : <p className="px-1 text-sm text-muted">Today's answer adds nothing the old one didn't say.</p>}
        </section>
        <section className="min-w-0 rounded-2xl border border-line p-3">
          <h3 className="flex items-center gap-2 px-1 pb-2 text-sm font-medium"><CircleMinus size={14} className="text-muted" /> No longer in today's answer <span className="font-mono text-xs font-normal text-muted">{dropped.length}</span></h3>
          {dropped.length ? (
            <ul className="space-y-1">
              {dropped.map((p) => (
                <li key={p.i} dir={dir} className="rounded-lg px-2 py-1.5 text-[14px] leading-relaxed text-muted">
                  <span className="me-2 inline-block h-2 w-2 rounded-full bg-muted/60 align-middle" aria-hidden />{p.text}<Cites nums={p.cites} sources={res.old_sources} />
                </li>
              ))}
            </ul>
          ) : <p className="px-1 text-sm text-muted">Every point of the old answer is still there.</p>}
          {dropped.length > 0 && <p className="mt-2 px-1 text-[11px] text-muted">Not said today does not mean wrong: today's answer may simply have chosen other details.</p>}
        </section>
      </div>

      <section className="mt-5 rounded-2xl border border-line p-4">
        <h3 className="flex items-center gap-2 text-sm font-medium"><FilePenLine size={14} className="text-nv" /> Sources then and now</h3>
        <div className="mt-2 flex flex-wrap gap-2 text-xs">
          <span className="rounded-full border border-line px-2.5 py-0.5"><span className="font-mono text-text">{d.kept.length}</span> <span className="text-muted">still used</span></span>
          <span className="rounded-full border border-sky-400/40 px-2.5 py-0.5"><span className="font-mono text-text">{d.added.length}</span> <span className="text-muted">new</span></span>
          <span className="rounded-full border border-line px-2.5 py-0.5"><span className="font-mono text-text">{d.gone.length}</span> <span className="text-muted">not used today</span></span>
          {d.compared_text && <span className={`rounded-full border px-2.5 py-0.5 ${d.edited.length ? "border-amber-400/50 text-amber-300" : "border-line text-muted"}`}><span className="font-mono">{d.edited.length}</span> edited since</span>}
        </div>
        {d.edited.length > 0 && (
          <ul className="mt-3 space-y-1.5 text-[13px]">
            {d.edited.map((e) => (
              <li key={e.url} className="flex flex-wrap items-center gap-2">
                <FilePenLine size={13} className="text-amber-300" />
                <a href={e.url} target="_blank" rel="noreferrer" className="font-medium hover:text-nv">{e.title}</a>
                <span className="text-xs text-muted">{Math.round(e.changed * 100)}% of the text Prajna read is different today</span>
              </li>
            ))}
          </ul>
        )}
        <div className="mt-3 grid gap-3 text-[13px] md:grid-cols-2">
          {d.added.length > 0 && (
            <div>
              <p className="text-[10.5px] uppercase tracking-wide text-muted">New sources</p>
              <ul className="mt-1 space-y-1">{d.added.map((x) => <li key={x.url} className="truncate"><span className="cite">{x.n}</span> <a href={x.url} target="_blank" rel="noreferrer" className="hover:text-nv">{x.title || x.domain}</a> <span className="text-xs text-muted">{x.domain}</span></li>)}</ul>
            </div>
          )}
          {d.gone.length > 0 && (
            <div>
              <p className="text-[10.5px] uppercase tracking-wide text-muted">Not used today</p>
              <ul className="mt-1 space-y-1 text-muted">{d.gone.map((x) => <li key={x.url} className="truncate"><span className="cite">{x.old_n}</span> <a href={x.url} target="_blank" rel="noreferrer" className="hover:text-text">{x.title || x.domain}</a> <span className="text-xs">{x.domain}</span></li>)}</ul>
            </div>
          )}
        </div>
        {!d.compared_text && <p className="mt-3 text-[11px] text-muted">Shared links don't carry the pages' text, so page edits can only be measured on answers made on this server.</p>}
      </section>

      {still.length > 0 && (
        <details className="group mt-5 rounded-2xl border border-line p-3">
          <summary className="flex cursor-pointer list-none items-center gap-2 px-1 text-sm font-medium">
            <span className="h-2 w-2 rounded-full bg-nv" /> Still true today <span className="font-mono text-xs font-normal text-muted">{still.length}</span>
            <ChevronDown size={14} className="ms-auto text-muted transition group-open:rotate-180" />
          </summary>
          <ul className="mt-2 space-y-1">
            {still.map((p) => (
              <li key={p.i} dir={dir} className="rounded-lg px-2 py-1.5 text-[14px] leading-relaxed">{p.text}<Cites nums={p.cites} sources={res.old_sources} /></li>
            ))}
          </ul>
        </details>
      )}

      {res.answer && (
        <details className="group mt-3 rounded-2xl border border-line p-3">
          <summary className="flex cursor-pointer list-none items-center gap-2 px-1 text-sm font-medium">
            <CalendarClock size={14} className="text-nv" /> Read today's full answer
            <ChevronDown size={14} className="ms-auto text-muted transition group-open:rotate-180" />
          </summary>
          <div className="mt-3 px-1"><Answer text={res.answer} sources={res.sources} streaming={false} dir={dir} /></div>
        </details>
      )}

      <p className="mt-4 text-[11px] text-muted">
        Today's answer goes through the full pipeline again (NVIDIA Nemotron plans the searches, the open sources are searched again, NVIDIA Embed 1B and Rerank 8B rank the passages, Nemotron writes) and never sees the old answer.
        Points are then matched in code: 60% NVIDIA Rerank 8B + 40% shared words; a point has <b className="font-medium">changed</b> when today's answer talks about the same thing but none of its numbers or dates is the same.
        Citations are compared by page address, because the numbering differs. Changed figures and edited pages are the strong signals; a model may word or pick details differently from day to day.
      </p>
    </div>
  );
}
