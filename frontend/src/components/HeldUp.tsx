import { AlertTriangle, BookCheck, ExternalLink, FileWarning, FlaskConical, Hourglass, Loader2, OctagonAlert, Quote, RefreshCw, ShieldCheck, Sparkles, TrendingDown, TrendingUp, Minus } from "lucide-react";
import { useEffect, useState } from "react";
import { getHeldUp, type HeldLater, type HeldPaper, type HeldStance, type HeldUpResult, type HeldVerdict, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer for 6 hours)
const memo = new Map<number, HeldUpResult>();

const STANCE: Record<HeldStance, { label: string; chip: string; dot: string; hint: string }> = {
  confirms: { label: "Confirms it", chip: "border-nv/50 bg-nv/10 text-nv", dot: "bg-nv", hint: "Reproduces it or finds results consistent with it" },
  builds: { label: "Builds on it", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", dot: "bg-sky-400", hint: "Extends or applies its method, relying on it" },
  questions: { label: "Questions it", chip: "border-red-500/50 bg-red-500/10 text-red-300", dot: "bg-red-400", hint: "Reports limitations, errors, failed replications or contrary results" },
  mentions: { label: "Mentions it", chip: "border-line bg-panel-2 text-text/80", dot: "bg-line", hint: "Cites it as background, or the abstract does not say" },
  unjudged: { label: "Not judged", chip: "border-line text-muted", dot: "bg-line", hint: "Listed without a stance" },
};
const STANCE_ORDER: HeldStance[] = ["confirms", "builds", "questions", "mentions", "unjudged"];
const VERDICT: Record<HeldVerdict, { label: string; chip: string; hint: string }> = {
  retracted: { label: "Retracted", chip: "border-red-500/60 bg-red-500/15 text-red-300", hint: "The paper was retracted: do not rely on it" },
  questioned: { label: "Questioned by later work", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", hint: "Later works that question it outweigh the ones that rely on it" },
  holding: { label: "Holding up", chip: "border-nv/50 bg-nv/10 text-nv", hint: "Later works confirm it or build on it" },
  cited: { label: "Widely cited", chip: "border-line bg-panel-2 text-text/85", hint: "Often cited, but the works read here mostly mention it" },
  early: { label: "Too early to tell", chip: "border-line text-muted", hint: "Little follow-up research so far" },
};
const KIND: Record<string, { label: string; chip: string }> = {
  published: { label: "Published", chip: "border-line bg-panel-2 text-text/85" },
  preprint: { label: "Preprint only", chip: "border-amber-500/40 bg-amber-500/10 text-amber-300" },
  retracted: { label: "Retracted", chip: "border-red-500/60 bg-red-500/15 text-red-300" },
  unknown: { label: "Venue unknown", chip: "border-line text-muted" },
};

const fmt = (n: number) => n.toLocaleString("en-US");

function ago(iso?: string | null) {
  if (!iso) return "";
  const m = (Date.now() - new Date(iso).getTime()) / 6e4;
  if (m < 60) return m < 1 ? "just now" : `${Math.round(m)} min ago`;
  const h = Math.round(m / 60);
  return h < 24 ? `${h} hour${h === 1 ? "" : "s"} ago` : `${Math.round(h / 24)} days ago`;
}

function headline(r: HeldUpResult) {
  const s = r.summary;
  const of = s.papers === 1 ? "The paper" : `${s.papers} papers`;
  switch (s.verdict) {
    case "retracted": return { tone: "text-red-300", icon: OctagonAlert, text: `${s.retracted === 1 ? "A paper" : `${s.retracted} papers`} behind this answer ${s.retracted === 1 ? "was" : "were"} retracted` };
    case "questioned": return { tone: "text-amber-300", icon: FileWarning, text: `Later research questions ${s.questioned === 1 ? "a paper" : `${s.questioned} papers`} behind this answer` };
    case "holding": return { tone: "text-nv", icon: ShieldCheck, text: `${of} behind this answer ${s.papers === 1 ? "is" : "are"} holding up in later research` };
    case "early": return { tone: "text-muted", icon: Hourglass, text: "Too early to tell: little follow-up research so far" };
    case "mixed": return { tone: "text-text", icon: BookCheck, text: `${of} behind this answer: no retraction, mixed follow-up` };
    default: return { tone: "text-muted", icon: FlaskConical, text: s.rate_limited ? "OpenAlex is limiting requests right now: try again in a minute" : r.papers.length ? "The papers could not be found in OpenAlex" : "This answer cites no research paper" };
  }
}

function Sparkline({ p }: { p: HeldPaper }) {
  const ys = p.citations?.years ?? [];
  if (ys.length < 2) return null;
  const max = Math.max(1, ...ys.map((y) => y.count));
  const t = p.citations!.trend;
  const TIcon = t === "rising" ? TrendingUp : t === "fading" ? TrendingDown : Minus;
  return (
    <div className="min-w-0">
      <div className="flex h-11 items-end gap-[3px]" role="img"
        aria-label={`Citations per year: ${ys.map((y) => `${y.year} ${y.count}${y.partial ? " so far" : ""}`).join(", ")}`}>
        {ys.map((y) => (
          <span key={y.year} title={`${y.year}: ${fmt(y.count)} citation${y.count === 1 ? "" : "s"}${y.partial ? " so far" : ""}`}
            className={`w-2.5 rounded-t-sm sm:w-3 ${y.partial ? "bg-nv/35" : "bg-nv/80"}`} style={{ height: `${Math.max(4, (y.count / max) * 100)}%` }} />
        ))}
      </div>
      <p className="mt-1 flex items-center gap-1 whitespace-nowrap text-[11px] text-muted">
        <TIcon size={11} className={t === "rising" ? "text-nv" : t === "fading" ? "text-amber-300" : ""} />
        {p.citations!.last_full != null ? <>{fmt(p.citations!.last_full)} in {p.citations!.last_full_year} · {t === "rising" ? "rising" : t === "fading" ? "fading" : t === "steady" ? "steady" : "new"}</> : "citations per year"}
        <span className="hidden sm:inline">· citations per year, {ys[0].year}–{ys[ys.length - 1].year}</span>
      </p>
    </div>
  );
}

function Later({ w }: { w: HeldLater }) {
  const st = STANCE[w.stance];
  return (
    <li className="rounded-lg border border-line bg-ink/20 p-3">
      <div className="flex flex-wrap items-start gap-2">
        <a href={w.url || w.openalex_url} target="_blank" rel="noreferrer" dir="auto" className="min-w-0 flex-1 text-[13.5px] font-medium leading-snug hover:text-nv">
          {w.title}
        </a>
        <span className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${st.chip}`} title={st.hint}>{st.label}</span>
      </div>
      <p className="mt-0.5 text-[11.5px] text-muted">
        {[w.authors.join(", "), w.venue, w.year].filter(Boolean).join(" · ")} · cited {fmt(w.cited_by)}×
        {w.about && w.notice_kind && <span className="ms-1.5 rounded-full border border-red-500/50 px-1.5 text-[10.5px] text-red-300">{w.notice_kind} notice</span>}
        {w.retracted && <span className="ms-1.5 rounded-full border border-red-500/50 px-1.5 text-[10.5px] text-red-300">itself retracted</span>}
      </p>
      {w.quote ? (
        <p dir="auto" className="mt-2 flex gap-1.5 text-[12.5px] leading-relaxed text-text/85">
          <Quote size={12} className="mt-1 shrink-0 text-muted" /> <span>“{w.quote}”</span>
        </p>
      ) : w.abstract ? (
        <p dir="auto" className="mt-2 line-clamp-2 text-[12px] leading-relaxed text-muted">{w.abstract}</p>
      ) : null}
      {w.dropped && <p className="mt-1.5 text-[11px] text-muted">The model said “{STANCE[w.dropped as HeldStance]?.label ?? w.dropped}”, but its quote is not in this abstract, so no stance is shown.</p>}
    </li>
  );
}

function PaperCard({ p }: { p: HeldPaper }) {
  const [all, setAll] = useState(false);
  if (!p.ok || !p.status) {
    return (
      <div className="rounded-xl border border-line bg-panel/40 p-3.5 text-[12.5px] text-muted">
        <a href={p.url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">[{p.n}] {p.title}</a>: not found in OpenAlex, so its later research could not be read.
      </div>
    );
  }
  const v = VERDICT[p.verdict!];
  const k = KIND[p.status.kind] ?? KIND.unknown;
  const later = p.later ?? [];
  const shown = all ? later : later.slice(0, 4);
  const st = p.stances!;
  const judged = STANCE_ORDER.filter((x) => x !== "unjudged").reduce((a, x) => a + st[x], 0);
  return (
    <section className={`rounded-2xl border p-4 ${p.verdict === "retracted" ? "border-red-500/50 bg-red-500/5" : "border-line bg-panel/40"}`}>
      <div className="flex flex-wrap items-start gap-2">
        <div className="min-w-0 flex-1">
          <a href={p.url} target="_blank" rel="noreferrer" dir="auto" className="inline-flex items-baseline gap-1 font-medium leading-snug hover:text-nv">
            <span className="font-mono text-xs text-muted">[{p.n}]</span> <span>{p.title}</span> <ExternalLink size={11} className="shrink-0 opacity-60" />
          </a>
          <p className="mt-0.5 text-[12px] text-muted">{[(p.authors ?? []).join(", "), p.year].filter(Boolean).join(" · ")}</p>
        </div>
        <span className={`shrink-0 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${v.chip}`} title={v.hint}>{v.label}</span>
      </div>

      <div className="mt-3 flex flex-wrap items-end justify-between gap-3">
        <div className="flex flex-wrap gap-1.5 text-[11px]">
          <span className={`rounded-full border px-2 py-0.5 ${k.chip}`} title={p.status.kind === "preprint" ? "Only found on a preprint server: not shown to be peer-reviewed" : undefined}>
            {k.label}{p.status.venue && p.status.kind !== "unknown" ? ` · ${p.status.venue}` : ""}
          </span>
          <span className="rounded-full border border-line px-2 py-0.5 text-text/85">Cited by {fmt(p.cited_by ?? 0)}</span>
          {p.status.oa_url && <a href={p.status.oa_url} target="_blank" rel="noreferrer" className="flex items-center gap-1 rounded-full border border-nv/40 px-2 py-0.5 text-nv hover:bg-nv/10">Free full text <ExternalLink size={9} /></a>}
        </div>
        <Sparkline p={p} />
      </div>

      {(p.used_for ?? []).length > 0 && (
        <div className="mt-3 rounded-lg border border-line bg-ink/20 p-3">
          <p className="text-[11px] font-medium uppercase tracking-wide text-muted">What this answer uses it for</p>
          <ul className="mt-1 space-y-1 text-[12.5px] leading-snug text-text/85">
            {p.used_for!.map((u) => <li key={u.i} dir="auto"><span className="me-1 font-mono text-[11px] text-muted">S{u.i + 1}</span>{u.text}</li>)}
          </ul>
        </div>
      )}

      <div className="mt-4">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
          <h4 className="text-[11px] font-semibold uppercase tracking-wide text-muted">What later research says</h4>
          {judged > 0 && (
            <div className="flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-muted">
              {STANCE_ORDER.filter((x) => st[x] > 0).map((x) => (
                <span key={x} className="flex items-center gap-1"><span className={`h-2 w-2 rounded-sm ${STANCE[x].dot}`} /><b className="font-mono text-text/85">{st[x]}</b> {STANCE[x].label.toLowerCase()}</span>
              ))}
            </div>
          )}
        </div>
        {later.length ? (
          <ul className="mt-2 space-y-2">{shown.map((w) => <Later key={w.id} w={w} />)}</ul>
        ) : (
          <p className="mt-2 text-[12.5px] text-muted">OpenAlex lists no work citing this paper yet.</p>
        )}
        <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[12px]">
          {later.length > 4 && (
            <button onClick={() => setAll(!all)} className="text-muted hover:text-text">{all ? "Show fewer" : `Show all ${later.length} read`}</button>
          )}
          {p.all_citing_url && <a href={p.all_citing_url} target="_blank" rel="noreferrer" className="flex items-center gap-1 text-nv hover:underline">All {fmt(p.cited_by ?? 0)} citing works on OpenAlex <ExternalLink size={10} /></a>}
        </div>
      </div>
    </section>
  );
}

export default function HeldUp({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<HeldUpResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getHeldUp({ turn_id: id, thread_id: threadId, refresh });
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to check." : "The later research check starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Following the papers forward in time: reading the works that cite them…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="shimmer h-48 rounded-xl" />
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
  const judge = res.model ? (res.model.includes("bolt") ? "Nemotron 3.5 Bolt" : "Nemotron 3.5 Lightning") : null;
  const how = res.mode === "nvidia" || res.mode === "partial"
    ? <>{res.rerank ? <>later works picked by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span></> : "later works picked by shared words"}{judge ? <>, read by <span className="text-nv">{judge}</span></> : null}</>
    : res.mode === "lexical" ? "later works picked by shared words, listed without a stance" : null;

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              Papers get retracted, corrected, questioned or built on after they come out. Prajna looked up {s.papers || "no"} research paper{s.papers === 1 ? "" : "s"} this answer cites in OpenAlex,
              the open scholarly record, and read {s.later_read} of the {fmt(s.citing_works)} later works that cite {s.papers === 1 ? "it" : "them"}{how ? <> · {how}</> : null}
            </p>
          </div>
          {s.papers > 0 && (
            <div className="flex w-full flex-wrap gap-2 ps-[34px] sm:w-auto sm:shrink-0 sm:ps-0">
              {(["retracted", "questioned", "holding", "cited", "early"] as HeldVerdict[]).filter((v) => s[v] > 0).map((v) => (
                <span key={v} className={`rounded-full border px-2 py-0.5 text-[11px] ${VERDICT[v].chip}`}><b className="font-mono">{s[v]}</b> {VERDICT[v].label.toLowerCase()}</span>
              ))}
            </div>
          )}
        </div>
        {s.preprints > 0 && (
          <p className="mt-3 flex items-center gap-1.5 text-xs text-amber-300/90">
            <AlertTriangle size={12} className="shrink-0" /> {s.preprints === 1 ? "One paper is" : `${s.preprints} papers are`} only on a preprint server: not shown to have passed peer review.
          </p>
        )}
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            {res.papers.length > 0 && (
              <button onClick={() => load(true)} disabled={loading}
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Try again
              </button>
            )}
          </div>
        )}
      </section>

      {res.papers.length > 0 ? (
        <div className="mt-5 space-y-4">{res.papers.map((p) => <PaperCard key={p.n} p={p} />)}</div>
      ) : (
        <p className="mt-5 text-sm text-muted">Try a research question with the <b className="text-text/85">Academic</b> focus, for example <i>“What is retrieval-augmented generation?”</i>, to see how the papers behind it held up.</p>
      )}
      <p className="mt-4 flex gap-1.5 text-[11px] text-muted">
        <Sparkles size={11} className="mt-0.5 shrink-0" />
        <span>Retraction, venue, citation counts and the list of citing works come from OpenAlex (CC0), checked {ago(res.checked_at)}. The model only reads abstracts, and a stance is shown only
        with the abstract's own words. A later work that questions a paper is not proof it is wrong: it is a reason to read both.</span>
      </p>
    </div>
  );
}
