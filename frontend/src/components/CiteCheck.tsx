import { AlertTriangle, ArrowRight, BadgeCheck, CircleHelp, ExternalLink, Loader2, RefreshCw, ShieldAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { getCiteCheck, type CiteCheckResult, type CiteItem, type CiteScore, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, CiteCheckResult>();

type V = CiteItem["verdict"];
const STYLE: Record<V, { label: string; chip: string; bar: string; stripe: string }> = {
  backed: { label: "Backed", chip: "border-nv/50 bg-nv/10 text-nv", bar: "bg-nv", stripe: "border-s-nv" },
  partial: { label: "Partly backed", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", bar: "bg-amber-400", stripe: "border-s-amber-400" },
  weak: { label: "Not found in source", chip: "border-red-500/50 bg-red-500/10 text-red-300", bar: "bg-red-500", stripe: "border-s-red-500" },
  uncited: { label: "No citation", chip: "border-line text-muted", bar: "bg-line", stripe: "border-s-line" },
};
const ORDER: V[] = ["backed", "partial", "weak", "uncited"];
const LEGEND: Record<V, string> = { backed: "backed", partial: "partly backed", weak: "not in cited source", uncited: "no citation" };

function headline(r: CiteCheckResult) {
  const s = r.summary;
  if (!s.sentences) return { icon: CircleHelp, tone: "text-muted", text: "No sentences to check" };
  if (!s.citations) return { icon: CircleHelp, tone: "text-muted", text: "This answer has no citations to check" };
  if (s.citations_backed === s.citations && !s.weak)
    return { icon: BadgeCheck, tone: "text-nv", text: `All ${s.citations} citations back their sentence` };
  if (s.weak || s.better)
    return { icon: ShieldAlert, tone: "text-amber-300", text: `${s.citations_backed} of ${s.citations} citations back their sentence` };
  return { icon: BadgeCheck, tone: "text-nv", text: `${s.citations_backed} of ${s.citations} citations fully back their sentence` };
}

function Meter({ r }: { r: CiteCheckResult }) {
  const total = Math.max(1, r.summary.sentences);
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={ORDER.map((k) => `${r.summary[k]} ${LEGEND[k]}`).join(", ")}>
        {ORDER.map((k) => r.summary[k] > 0 && (
          <span key={k} className={`${STYLE[k].bar} border-e border-ink/60 last:border-0`} style={{ width: `${(r.summary[k] / total) * 100}%` }} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        {ORDER.map((k) => (
          <span key={k} className="flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-sm ${STYLE[k].bar}`} /> <b className="font-mono text-text/85">{r.summary[k]}</b> {LEGEND[k]}
          </span>
        ))}
      </div>
    </div>
  );
}

function Score({ v }: { v: number }) {
  const pct = Math.round(v * 100);
  return (
    <span className="flex items-center gap-1.5" title={`Support score ${pct} / 100`}>
      <span className="h-1.5 w-14 overflow-hidden rounded-full bg-panel-2">
        <span className={`block h-full ${pct >= 55 ? "bg-nv" : pct >= 33 ? "bg-amber-400" : "bg-red-500"}`} style={{ width: `${Math.max(4, pct)}%` }} />
      </span>
      <span className="font-mono text-[11px] text-text/80">{pct}</span>
    </span>
  );
}

function CiteRow({ c, src }: { c: CiteScore; src?: { title: string; url: string; domain: string } }) {
  return (
    <div className="min-w-0 rounded-lg border border-line bg-ink/30 p-3">
      <div className="flex flex-wrap items-center gap-2 text-[13px]">
        <a href={src?.url} target="_blank" rel="noreferrer" className="group flex min-w-0 items-center gap-1.5 font-medium">
          <span className="cite !m-0">{c.n}</span>
          <span className="truncate group-hover:text-nv">{src?.title || `Source ${c.n}`}</span>
          <ExternalLink size={11} className="shrink-0 opacity-60" />
        </a>
        <span className="ms-auto flex items-center gap-2">
          <Score v={c.score} />
          <span className={`whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${STYLE[c.verdict].chip}`}>{STYLE[c.verdict].label}</span>
        </span>
      </div>
      {c.no_text ? (
        <p className="mt-2 text-[12.5px] text-muted">Prajna kept no text from this source, so the citation can't be checked.</p>
      ) : c.quote ? (
        <p dir="auto" className="mt-2 text-[12.5px] leading-relaxed text-text/75">“{c.quote}”</p>
      ) : null}
      {c.missing.length > 0 && (
        <p className="mt-2 flex items-center gap-1.5 text-[12px] text-amber-300">
          <AlertTriangle size={12} className="shrink-0" />
          {c.missing.join(", ")} {c.missing.length === 1 ? "is" : "are"} not in the text Prajna read from this source
        </p>
      )}
    </div>
  );
}

function Sentence({ x, r }: { x: CiteItem; r: CiteCheckResult }) {
  const src = (n: number) => r.sources.find((s) => s.n === n);
  const b = x.better ? src(x.better.n) : undefined;
  return (
    <article className={`rounded-xl border border-line border-s-4 ${STYLE[x.verdict].stripe} bg-panel/40 p-3.5`}>
      <div className="flex flex-wrap items-start gap-2">
        <p dir="auto" className="min-w-0 flex-1 text-[14.5px] leading-snug">
          <span className="me-1.5 font-mono text-xs text-muted">S{x.i + 1}</span>{x.text}
          {x.cites.map((c) => <span key={c.n} className="cite">{c.n}</span>)}
        </p>
        <span className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${STYLE[x.verdict].chip}`}>{STYLE[x.verdict].label}</span>
      </div>
      {x.cites.length > 0 && (
        <div className={`mt-3 grid gap-2 ${x.cites.length > 1 ? "md:grid-cols-2" : ""}`}>
          {x.cites.map((c) => <CiteRow key={c.n} c={c} src={src(c.n)} />)}
        </div>
      )}
      {x.better && (
        <div className="mt-2 rounded-lg border border-nv/30 bg-nv/[0.05] p-3 text-[12.5px]">
          <p className="flex flex-wrap items-center gap-1.5 font-medium text-nv">
            <ArrowRight size={12} /> {x.cites.length ? "A better source for this sentence:" : "A source that backs this sentence:"}
            <a href={b?.url} target="_blank" rel="noreferrer" className="flex min-w-0 items-center gap-1 text-text hover:text-nv">
              <span className="cite !m-0">{x.better.n}</span><span className="truncate">{b?.title}</span>
            </a>
            <span className="ms-auto"><Score v={x.better.score} /></span>
          </p>
          {x.better.quote && <p dir="auto" className="mt-1.5 leading-relaxed text-text/75">“{x.better.quote}”</p>}
        </div>
      )}
    </article>
  );
}

export default function CiteCheck({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<CiteCheckResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [only, setOnly] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getCiteCheck({ turn_id: id, thread_id: threadId, refresh });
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to check." : "The citation check starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> NVIDIA Rerank is reading every sentence against its sources…</p>
        <div className="shimmer h-16 rounded-xl" />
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
  const h = headline(res);
  const Icon = h.icon;
  const flagged = res.items.filter((x) => x.verdict !== "backed" || x.better);
  const shown = only ? flagged : res.items;
  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              {res.summary.sentences} sentence{res.summary.sentences === 1 ? "" : "s"} checked against the passages Prajna read
              {res.mode === "nvidia" ? <> · scored by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span> + a number check</> : " · word overlap and numbers only"}
              {res.summary.better > 0 && <> · <b className="text-text/85">{res.summary.better}</b> better source{res.summary.better === 1 ? "" : "s"} found</>}
            </p>
          </div>
          {res.summary.score !== null && (
            <div className="flex w-full items-baseline gap-2 ps-[34px] sm:block sm:w-auto sm:shrink-0 sm:ps-0 sm:text-end" title="Average support score of the cited sentences, 0-100">
              <div className="font-display text-2xl font-semibold leading-none">{res.summary.score}</div>
              <div className="text-[10.5px] uppercase tracking-wide text-muted sm:mt-1">Support score</div>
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
        <div className="mt-5 flex flex-wrap items-center gap-2 text-xs" role="group" aria-label="Show sentences">
          <button onClick={() => setOnly(false)} aria-pressed={!only}
            className={`rounded-full border px-2.5 py-1 transition ${!only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
            All sentences <span className="font-mono">{res.items.length}</span>
          </button>
          <button onClick={() => setOnly(true)} aria-pressed={only}
            className={`rounded-full border px-2.5 py-1 transition ${only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
            Needs a look <span className="font-mono">{flagged.length}</span>
          </button>
        </div>
      )}
      <div className="mt-3 space-y-3">
        {shown.map((x) => <Sentence key={x.i} x={x} r={res} />)}
        {only && !flagged.length && <p className="text-sm text-muted">Nothing to look at: every sentence is backed by the source it cites.</p>}
      </div>
      <p className="mt-4 text-[11px] text-muted">
        Support score = 60% NVIDIA Rerank 8B (how strongly the cited passage matches the sentence, and whether it is the best
        match among the passages Prajna has) + 40% shared words; a number in the sentence that is missing from the source caps it at "partly backed". Prajna checks only the passages it retrieved; a source may say more elsewhere.
      </p>
    </div>
  );
}
