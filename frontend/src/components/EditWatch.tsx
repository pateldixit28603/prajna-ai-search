import { AlertTriangle, ExternalLink, FilePenLine, History, Loader2, Lock, RefreshCw, RotateCcw, ShieldAlert, ShieldCheck, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { getEditWatch, type EditItem, type EditPage, type EditStatus, type EditVerdict, type EditWatchResult, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer for an hour)
const memo = new Map<number, EditWatchResult>();

const STYLE: Record<EditStatus, { label: string; chip: string; bar: string; stripe: string }> = {
  unchanged: { label: "Unchanged for 30 days", chip: "border-nv/50 bg-nv/10 text-nv", bar: "bg-nv", stripe: "border-s-nv" },
  reworded: { label: "Edited recently", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", bar: "bg-amber-400", stripe: "border-s-amber-400" },
  new: { label: "New in the last 30 days", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", bar: "bg-sky-400", stripe: "border-s-sky-400" },
  not_found: { label: "Not found on the page", chip: "border-line text-muted", bar: "bg-line", stripe: "border-s-line" },
};
const ORDER: EditStatus[] = ["unchanged", "reworded", "new", "not_found"];
const LEGEND: Record<EditStatus, string> = { unchanged: "unchanged", reworded: "edited", new: "new", not_found: "not found" };
const VERDICT: Record<EditVerdict, { label: string; chip: string; hint: string }> = {
  quiet: { label: "Quiet", chip: "border-nv/50 bg-nv/10 text-nv", hint: "Few edits in the last 30 days" },
  active: { label: "Active", chip: "border-line bg-panel-2 text-text/85", hint: "Edited regularly, no sign of a dispute" },
  busy: { label: "Busy", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", hint: "A current event or many edits this week: details may still change" },
  contested: { label: "Contested", chip: "border-red-500/50 bg-red-500/10 text-red-300", hint: "Editors keep undoing each other's changes or flagged a dispute: read with care" },
};

function ago(iso?: string | null) {
  if (!iso) return "";
  const h = (Date.now() - new Date(iso).getTime()) / 3.6e6;
  if (h < 1) return "less than an hour ago";
  if (h < 24) return `${Math.round(h)} hour${Math.round(h) === 1 ? "" : "s"} ago`;
  const d = Math.round(h / 24);
  return `${d} day${d === 1 ? "" : "s"} ago`;
}
const day = (iso?: string | null) => (iso ? new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "");

function headline(r: EditWatchResult) {
  const s = r.summary;
  switch (s.verdict) {
    case "contested": return { tone: "text-red-300", icon: ShieldAlert, text: "A source article is contested right now: read with care" };
    case "changed": return { tone: "text-amber-300", icon: FilePenLine, text: `${s.reworded + s.new} of ${s.checked} sentence${s.checked === 1 ? "" : "s"} rest on text edited in the last ${r.window_days} days` };
    case "busy": return { tone: "text-sky-400", icon: History, text: "Nothing behind this answer changed, but the article is busy: details may still change" };
    case "stable": return { tone: "text-nv", icon: ShieldCheck, text: `Stable ground: nothing behind this answer changed in ${r.window_days} days` };
    default: return { tone: "text-muted", icon: History, text: r.pages.length ? "The Wikipedia edit history could not be read" : "This answer cites no Wikipedia article" };
  }
}

function Sentence({ x, pages }: { x: EditItem; pages: EditPage[] }) {
  const st = STYLE[x.status];
  const page = pages.find((p) => p.n === x.n);
  return (
    <article className={`rounded-xl border border-line border-s-4 ${st.stripe} bg-panel/40 p-3.5`}>
      <div className="flex flex-wrap items-start gap-2">
        <p dir="auto" className="min-w-0 flex-1 text-[14.5px] leading-snug">
          <span className="me-1.5 font-mono text-xs text-muted">S{x.i + 1}</span>{x.text}
          {x.cites.map((c) => <span key={c} className="cite">{c}</span>)}
        </p>
        <span className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${st.chip}`}>{st.label}</span>
      </div>
      {x.quiet_page ? (
        <p className="mt-2 text-[12.5px] text-muted">
          <a href={page?.url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">{x.page_title}</a> has not been edited in the last 30 days, so nothing behind this sentence changed.
        </p>
      ) : x.status === "not_found" ? (
        <p className="mt-2 text-[12.5px] text-muted">
          Prajna read today's version of <a href={page?.url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">{x.page_title}</a> but found no sentence that states this, so it could not compare it with the past. It may have been removed: check the article's history.
        </p>
      ) : (
        <div className="mt-3 grid gap-2 md:grid-cols-2">
          <div className="rounded-lg border border-line bg-ink/20 p-3">
            <p className="text-[11px] font-medium uppercase tracking-wide text-muted">Wikipedia today{x.section ? ` · ${x.section}` : ""}</p>
            <p dir="auto" className="mt-1 text-[12.5px] leading-relaxed text-text/80">“{x.now}”</p>
          </div>
          <div className={`rounded-lg border p-3 ${x.status === "unchanged" ? "border-line bg-ink/20" : x.status === "new" ? "border-sky-500/30 bg-sky-500/5" : "border-amber-500/30 bg-amber-500/5"}`}>
            <p className="text-[11px] font-medium uppercase tracking-wide text-muted">30 days ago{page?.since ? ` · ${day(page.since)}` : ""}</p>
            {x.status === "unchanged" ? (
              <p className="mt-1 text-[12.5px] text-muted">The same words were already there.</p>
            ) : x.before ? (
              <p dir="auto" className="mt-1 text-[12.5px] leading-relaxed text-text/80">“{x.before}”</p>
            ) : (
              <p className="mt-1 text-[12.5px] text-muted">{x.status === "new" ? "This sentence was not in the article yet." : "The wording was different; no close match was found."}</p>
            )}
            {(x.numbers_changed ?? []).length > 0 && (
              <p className="mt-1.5 flex items-center gap-1.5 text-[12px] text-amber-300">
                <AlertTriangle size={12} className="shrink-0" /> {x.numbers_changed!.join(", ")} {x.numbers_changed!.length === 1 ? "is" : "are"} new: the figure was changed
              </p>
            )}
          </div>
        </div>
      )}
    </article>
  );
}

function PageCard({ p }: { p: EditPage }) {
  if (!p.ok || !p.activity) {
    return (
      <div className="rounded-xl border border-line bg-panel/40 p-3.5 text-[12.5px] text-muted">
        <a href={p.url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">[{p.n}] {p.title}</a>: the edit history could not be read.
      </div>
    );
  }
  const a = p.activity;
  const v = VERDICT[a.verdict];
  const stats: [string, string][] = [
    [`${a.edits}${a.truncated ? "+" : ""}`, "edits, 30 days"], [`${a.edits_7d}`, "this week"],
    [`${a.editors}`, a.editors === 1 ? "editor" : "editors"], [`${a.disputes}`, a.disputes === 1 ? "edit undone" : "edits undone"],
  ];
  return (
    <section className="rounded-xl border border-line bg-panel/40 p-4">
      <div className="flex flex-wrap items-start gap-2">
        <div className="min-w-0 flex-1">
          <a href={p.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-medium hover:text-nv">
            <span className="font-mono text-xs text-muted">[{p.n}]</span> {p.title} <ExternalLink size={11} className="opacity-60" />
          </a>
          <p className="mt-0.5 text-[12px] text-muted">{a.last_edit ? `Last edited ${ago(a.last_edit)}` : "No edit in the last 30 days"} · {v.hint}</p>
        </div>
        <span className={`shrink-0 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${v.chip}`} title={v.hint}>{v.label}</span>
      </div>
      <div className="mt-3 grid grid-cols-4 gap-2">
        {stats.map(([n, l]) => (
          <div key={l} className="rounded-lg border border-line bg-ink/20 px-2 py-1.5 text-center">
            <div className="font-display text-lg font-semibold leading-none">{n}</div>
            <div className="mt-1 text-[10.5px] leading-tight text-muted">{l}</div>
          </div>
        ))}
      </div>
      {(a.flags.length > 0 || a.protection || a.citation_needed > 0 || a.vandalism > 0) && (
        <div className="mt-3 flex flex-wrap gap-1.5 text-[11px]">
          {a.flags.map((f) => <span key={f} className="rounded-full border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 text-amber-300">Tagged: {f}</span>)}
          {a.protection && <span className="flex items-center gap-1 rounded-full border border-line px-2 py-0.5 text-text/85"><Lock size={10} /> {a.protection}</span>}
          {a.citation_needed > 0 && <span className="rounded-full border border-line px-2 py-0.5 text-text/85">{a.citation_needed} × citation needed</span>}
          {a.vandalism > 0 && <span className="rounded-full border border-line px-2 py-0.5 text-muted" title="Reverts of vandalism or spam: routine on popular pages, not a dispute">{a.vandalism} vandal edit{a.vandalism === 1 ? "" : "s"} reverted</span>}
        </div>
      )}
      {(p.summary ?? []).length > 0 && (
        <div className="mt-3 rounded-lg border border-nv/25 bg-nv/5 p-3">
          <p className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-nv"><Sparkles size={11} /> What editors changed lately</p>
          <ul className="mt-1.5 space-y-1 text-[12.5px] leading-snug text-text/85">
            {p.summary!.map((pt) => (
              <li key={pt.text} className="flex gap-1.5">
                <span className="mt-[7px] h-1 w-1 shrink-0 rounded-full bg-nv" />
                <span>{pt.text}{" "}
                  {pt.edits.map((e) => (
                    <a key={e.revid} href={`${new URL(p.url).origin}/w/index.php?diff=${e.revid}`} target="_blank" rel="noreferrer"
                      title={`Open this edit on Wikipedia. Edit summary: ${e.comment}`}
                      className="me-1 inline-block whitespace-nowrap rounded border border-nv/30 px-1 font-mono text-[10px] leading-4 text-muted hover:text-nv">{day(e.timestamp)}</a>
                  ))}
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
      {(p.edits ?? []).length > 0 && (
        <details className="group mt-3">
          <summary className="cursor-pointer list-none text-[12px] text-muted hover:text-text">
            <span className="group-open:hidden">Show notable edits ({p.edits!.length})</span><span className="hidden group-open:inline">Hide notable edits</span>
          </summary>
          <ul className="mt-2 divide-y divide-line rounded-lg border border-line">
            {p.edits!.map((e) => (
              <li key={e.revid} className="px-3 py-2 text-[12px]">
                <div className="flex flex-wrap items-center gap-x-2 gap-y-0.5">
                  <span className="text-muted">{day(e.timestamp)}</span>
                  <span className={`font-mono ${e.delta > 0 ? "text-nv" : e.delta < 0 ? "text-red-300" : "text-muted"}`}>{e.delta > 0 ? "+" : ""}{e.delta.toLocaleString("en-US")}</span>
                  {e.revert && <span className={`flex items-center gap-1 rounded-full border px-1.5 text-[10.5px] ${e.vandalism ? "border-line text-muted" : "border-red-500/40 text-red-300"}`}><RotateCcw size={9} /> {e.vandalism ? "vandalism reverted" : "undone"}</span>}
                  <span className="ms-auto truncate text-[11px] text-muted">{e.anon ? "anonymous" : e.user}</span>
                </div>
                <a href={e.url} target="_blank" rel="noreferrer" dir="auto" className="mt-0.5 line-clamp-2 break-words text-text/85 hover:text-nv">{e.comment || <i className="text-muted">no edit summary</i>}</a>
              </li>
            ))}
          </ul>
        </details>
      )}
      <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[12px]">
        {p.diff_url && <a href={p.diff_url} target="_blank" rel="noreferrer" className="flex items-center gap-1 text-nv hover:underline">Every change since {day(p.since)} <ExternalLink size={10} /></a>}
        {p.history_url && <a href={p.history_url} target="_blank" rel="noreferrer" className="flex items-center gap-1 text-muted hover:text-text">Full history <ExternalLink size={10} /></a>}
      </div>
    </section>
  );
}

export default function EditWatch({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<EditWatchResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [only, setOnly] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getEditWatch({ turn_id: id, thread_id: threadId, refresh });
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to watch." : "Edit watch starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Reading 30 days of Wikipedia edit history…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="shimmer h-40 rounded-xl" />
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
  const s = res.summary;
  const h = headline(res);
  const Icon = h.icon;
  const flagged = res.items.filter((x) => x.status !== "unchanged");
  const shown = only ? flagged : res.items;
  const total = Math.max(1, s.sentences);
  const how = res.mode === "nvidia"
    ? <>sentences found by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span>{res.model ? <>, edits summed up by <span className="text-nv">{res.model.includes("bolt") ? "Nemotron 3.5 Bolt" : "Nemotron 3.5 Lightning"}</span></> : null}</>
    : res.mode === "history" ? "no article was edited, so there was nothing to compare" : "sentences matched by shared words";

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              Wikipedia changes every day. Prajna read the last {res.window_days} days of edits to {s.pages || "no"} article{s.pages === 1 ? "" : "s"} this answer cites
              {s.pages > 0 && <> ({s.edits} edit{s.edits === 1 ? "" : "s"}, {s.disputes} undone by another editor)</>} and compared each sentence with the version from {res.window_days} days ago · {how}
            </p>
          </div>
          {s.score !== null && (
            <div className="flex w-full items-baseline gap-2 ps-[34px] sm:block sm:w-auto sm:shrink-0 sm:ps-0 sm:text-end" title="Share of checked sentences whose Wikipedia text did not change">
              <div className="font-display text-2xl font-semibold leading-none">{s.score}%</div>
              <div className="text-[10.5px] uppercase tracking-wide text-muted sm:mt-1">Unchanged</div>
            </div>
          )}
        </div>
        {s.sentences > 0 && (
          <div className="mt-4">
            <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img" aria-label={ORDER.map((k) => `${s[k]} ${LEGEND[k]}`).join(", ")}>
              {ORDER.map((k) => s[k] > 0 && <span key={k} className={`${STYLE[k].bar} border-e border-ink/60 last:border-0`} style={{ width: `${(s[k] / total) * 100}%` }} />)}
            </div>
            <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
              {ORDER.filter((k) => s[k] > 0 || k === "unchanged").map((k) => (
                <span key={k} className="flex items-center gap-1.5"><span className={`h-2 w-2 rounded-sm ${STYLE[k].bar}`} /> <b className="font-mono text-text/85">{s[k]}</b> {LEGEND[k]}</span>
              ))}
            </div>
          </div>
        )}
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
        <div className={`mt-5 grid gap-3 ${res.pages.length > 1 ? "lg:grid-cols-2" : ""}`}>
          {res.pages.map((p) => <PageCard key={p.n} p={p} />)}
        </div>
      )}

      {res.items.length > 0 && (
        <>
          <div className="mt-6 flex flex-wrap items-center gap-2 text-xs" role="group" aria-label="Show sentences">
            <button onClick={() => setOnly(false)} aria-pressed={!only}
              className={`rounded-full border px-2.5 py-1 transition ${!only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
              All sentences <span className="font-mono">{res.items.length}</span>
            </button>
            <button onClick={() => setOnly(true)} aria-pressed={only}
              className={`rounded-full border px-2.5 py-1 transition ${only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
              Changed or not found <span className="font-mono">{flagged.length}</span>
            </button>
          </div>
          <div className="mt-3 space-y-3">
            {shown.map((x) => <Sentence key={x.i} x={x} pages={res.pages} />)}
            {only && !flagged.length && <p className="text-sm text-muted">Nothing behind this answer changed in the last {res.window_days} days.</p>}
          </div>
        </>
      )}
      <p className="mt-4 text-[11px] text-muted">
        Every number here comes from Wikipedia's own edit history (checked {ago(res.checked_at)}). Statuses are computed in code; the model only sums up the editors' own edit summaries,
        and each point links to the edits it comes from. An edited sentence is not wrong: it is a reason to open the article and see what changed.
      </p>
    </div>
  );
}
