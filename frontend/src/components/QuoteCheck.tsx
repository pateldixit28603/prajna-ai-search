import {
  AlertTriangle, BadgeCheck, BookOpen, CircleHelp, ExternalLink, Loader2, MessageSquareQuote, SearchX, UserRoundX, Users, XCircle, Zap,
} from "lucide-react";
import type { QuoteCheckResult, QuoteMatch, QuoteSeg } from "../lib/api";

export const QUOTE_EXAMPLES: { quote: string; author: string }[] = [
  { quote: "Insanity is doing the same thing over and over again and expecting different results.", author: "Albert Einstein" },
  { quote: "Imagination is more important than knowledge.", author: "Albert Einstein" },
  { quote: "Be the change that you wish to see in the world.", author: "Mahatma Gandhi" },
  { quote: "The only thing we have to fear is fear itself.", author: "Franklin D. Roosevelt" },
];

export type QuoteItem = { quote: string; author?: string; result?: QuoteCheckResult };

type Verdict = QuoteCheckResult["verdict"];
const STYLE: Record<Verdict, { cls: string; icon: typeof BadgeCheck; blurb: string }> = {
  sourced: { cls: "border-nv/60 bg-nv/10 text-nv", icon: BadgeCheck, blurb: "Recorded with a source on Wikiquote." },
  misattributed: { cls: "border-red-500/60 bg-red-500/10 text-red-300", icon: XCircle, blurb: "Wikiquote says this person didn't say it." },
  disputed: { cls: "border-amber-500/60 bg-amber-500/10 text-amber-300", icon: AlertTriangle, blurb: "Credited to them, but without a reliable source." },
  about: { cls: "border-sky-500/60 bg-sky-500/10 text-sky-300", icon: Users, blurb: "Someone said this about them." },
  elsewhere: { cls: "border-amber-500/60 bg-amber-500/10 text-amber-300", icon: UserRoundX, blurb: "Not on their page, but found elsewhere on Wikiquote." },
  not_found: { cls: "border-line bg-panel-2 text-text/80", icon: SearchX, blurb: "No record on Wikiquote." },
};
const KIND_CLS: Record<QuoteMatch["kind"], string> = {
  sourced: "border-nv/40 text-nv", misattributed: "border-red-500/50 text-red-300",
  disputed: "border-amber-500/50 text-amber-300", about: "border-sky-500/50 text-sky-300",
};
const WORDING: Record<QuoteMatch["wording"], string> = {
  exact: "Same wording", close: "Slightly different wording", reworded: "Reworded version",
};

const short = (m: string | null) => (m ? m.split("/").pop()!.replace("nemotron-3.5-", "Nemotron ").replace(/-/g, " ") : "");

function Segs({ segs, mark }: { segs: QuoteSeg[]; mark: string }) {
  return <>{segs.map((s, i) => (s.same ? <span key={i}>{s.t}</span> : <mark key={i} className={`rounded px-0.5 ${mark}`}>{s.t}</mark>))}</>;
}

function MatchCard({ m, quoteDiff }: { m: QuoteMatch; quoteDiff: boolean }) {
  const changed = m.diff.some((s) => !s.same && /\w/.test(s.t));
  return (
    <article className={`rounded-xl border bg-panel p-3.5 md:p-4 ${m.best ? "border-nv/40" : "border-line"}`}>
      <header className="mb-2 flex flex-wrap items-center gap-2">
        <span className={`rounded-full border px-2 py-0.5 text-[10px] font-medium ${KIND_CLS[m.kind]}`}>{m.kind_label}</span>
        <a href={m.url} target="_blank" rel="noreferrer" className="group flex min-w-0 items-center gap-1 text-sm font-medium hover:text-nv">
          <span className="truncate">{m.page}</span>
          {m.section && m.section.toLowerCase() !== m.kind_label.toLowerCase() && <span className="truncate text-xs font-normal text-muted">· {m.section}</span>}
          <ExternalLink size={12} className="shrink-0 opacity-60" />
        </a>
        {m.best && <span className="ms-auto text-[10px] font-medium tracking-wider text-nv uppercase">Best match</span>}
      </header>
      <blockquote dir="auto" className="border-s-2 border-line ps-3 text-[14px] leading-relaxed text-text/90">
        {changed ? <Segs segs={m.diff} mark="bg-amber-500/20 text-text" /> : m.text}
      </blockquote>
      {m.notes.length > 0 && (
        <ul className="mt-2 space-y-1">
          {m.notes.map((n) => (
            <li key={n} dir="auto" className="flex items-start gap-1.5 text-[12px] text-muted">
              <BookOpen size={12} className="mt-0.5 shrink-0 text-nv/70" /> <span>{n}</span>
            </li>
          ))}
        </ul>
      )}
      <footer className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-muted">
        <span>{m.wording === "exact" && changed ? "Nearly the same wording" : WORDING[m.wording]}</span>
        <span className="font-mono" title="Share of your quote's words found in runs in this entry">words matched {Math.round(m.similarity * 100)}%</span>
        {m.rerank !== null && <span className="font-mono" title="NVIDIA Rerank 8B relevance">rerank {m.rerank.toFixed(2)}</span>}
        {m.note && <span className="w-full text-text/70" title="Written by NVIDIA Nemotron">Nemotron: {m.note}</span>}
        {quoteDiff && changed && <span className="w-full">Words highlighted in amber differ from the quote you entered.</span>}
      </footer>
    </article>
  );
}

export function QuoteResultView({ id, item, status, error }: { id: string; item: QuoteItem; status: "pending" | "done" | "error"; error?: string }) {
  if (status === "pending") {
    return (
      <div className="rounded-2xl border border-line bg-panel p-5">
        <p dir="auto" className="font-display text-lg">“{item.quote}”{item.author && <span className="text-muted"> — {item.author}</span>}</p>
        <p className="mt-3 flex items-center gap-2 text-sm text-muted">
          <Loader2 size={15} className="animate-spin text-nv" /> Looking it up on Wikiquote and comparing it with every recorded quote…
        </p>
        <div className="shimmer mt-4 h-2.5 rounded-full" />
      </div>
    );
  }
  if (status === "error" || !item.result) {
    return (
      <div className="rounded-2xl border border-red-500/40 bg-red-950/20 p-5 text-sm text-red-300">
        <p dir="auto" className="mb-1 text-text/90">“{item.quote}”</p>
        <span className="flex items-center gap-2"><AlertTriangle size={15} /> {error}</span>
      </div>
    );
  }
  const r = item.result;
  const v = STYLE[r.verdict] ?? STYLE.not_found;
  const Icon = v.icon;
  const best = r.matches.find((m) => m.best);
  const quoteChanged = best && best.quote_diff.some((s) => !s.same && /\w/.test(s.t));
  return (
    <div id={`qc-${id}`} className="space-y-5 rounded-2xl border border-line bg-panel/60 p-4 md:p-5">
      <div className="flex flex-col gap-3 md:flex-row md:items-start">
        <div className={`flex shrink-0 items-center gap-2.5 rounded-xl border px-3.5 py-2.5 ${v.cls}`}>
          <Icon size={22} />
          <span>
            <span className="block max-w-[14rem] text-base leading-tight font-semibold">{r.label}</span>
            <span className="block text-[11px] opacity-80">{v.blurb}</span>
          </span>
        </div>
        <div className="min-w-0 flex-1">
          <p dir="auto" className="font-display text-lg leading-snug">
            “{quoteChanged ? <Segs segs={best!.quote_diff} mark="bg-amber-500/20" /> : r.quote}”
            {r.author && <span className="text-muted"> — {r.author}</span>}
          </p>
          <p className="mt-1.5 text-[15px] leading-relaxed text-text/90">{r.headline}</p>
        </div>
      </div>

      {r.matches.length > 0 ? (
        <section className="space-y-2.5">
          <h3 className="text-xs font-medium tracking-wider text-muted uppercase">What Wikiquote records <span className="font-mono">({r.matches.length})</span></h3>
          {r.matches.map((m) => <MatchCard key={`${m.page}-${m.section}-${m.text.slice(0, 30)}`} m={m} quoteDiff={!!quoteChanged} />)}
        </section>
      ) : (
        <p className="flex items-start gap-2 rounded-xl border border-line bg-panel p-3.5 text-[13px] text-text/75">
          <CircleHelp size={15} className="mt-0.5 shrink-0 text-muted" />
          None of the {r.entries_compared.toLocaleString()} quotes on the pages checked matches this one. Many viral quotes have no known source;
          if you saw it credited to someone, treat it with care.
        </p>
      )}

      {r.pages_checked.length > 0 && (
        <p className="text-[12px] text-muted">
          Pages checked:{" "}
          {r.pages_checked.map((p, i) => (
            <span key={p.title}>{i > 0 && ", "}<a href={p.url} target="_blank" rel="noreferrer" className="text-text/80 underline decoration-line underline-offset-2 hover:text-nv">{p.title}</a></span>
          ))}
        </p>
      )}

      {r.warnings.map((w) => <p key={w} className="flex items-start gap-2 text-xs text-amber-400"><AlertTriangle size={13} className="mt-0.5 shrink-0" /> {w}</p>)}

      <footer className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line pt-3 text-[11px] text-muted">
        <span className="flex items-center gap-1"><Zap size={11} className="text-nv" /> {r.timings.total?.toFixed(1)}s</span>
        <span>{r.entries_compared.toLocaleString()} recorded quotes compared</span>
        {r.models.hints && <span><b className="font-medium text-text/80">{short(r.models.hints)}</b> suggested pages to look up</span>}
        {r.models.rerank && <span><b className="font-medium text-text/80">Rerank 8B</b> ordered the closest entries</span>}
        {r.models.judge && <span><b className="font-medium text-text/80">{short(r.models.judge)}</b> compared reworded versions</span>}
        <span className="w-full text-[10px] md:ms-auto md:w-auto">The verdict comes from the Wikiquote section the quote is listed in, not from a model.</span>
      </footer>
    </div>
  );
}

export const QuoteIcon = MessageSquareQuote;
