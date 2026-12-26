import {
  AlertTriangle, BookMarked, BookOpen, Check, CircleHelp, Copy, ExternalLink, FileText, GraduationCap, Library, Loader2, Scale, XCircle, Zap,
} from "lucide-react";
import { Fragment, useState, type ReactNode } from "react";
import type { CiteReference, CiteResult, CiteStyle } from "../lib/api";

export const CITE_EXAMPLES: { label: string; text: string }[] = [
  { label: "Computer science essay", text: "The Transformer architecture, introduced in 2017, relies entirely on attention mechanisms instead of recurrence." },
  { label: "Biology report", text: "CRISPR-Cas9 allows scientists to edit DNA at precise locations in the genome." },
  { label: "History assignment", text: "The printing press, developed by Johannes Gutenberg around 1440, made books far cheaper to produce." },
  { label: "Climate paragraph", text: "Rising atmospheric carbon dioxide levels are the main cause of recent global warming." },
];

export type CiteItem = { text: string; focus: string; result?: CiteResult };

const STYLE_ORDER: CiteStyle[] = ["apa", "mla", "chicago", "harvard", "bibtex"];
const STYLE_LABEL: Record<CiteStyle, string> = { apa: "APA 7", mla: "MLA 9", chicago: "Chicago", harvard: "Harvard", bibtex: "BibTeX" };

const STATUS_STYLE: Record<CiteResult["status"], { cls: string; icon: typeof BookMarked; blurb: string }> = {
  backed: { cls: "border-nv/60 bg-nv/10 text-nv", icon: BookMarked, blurb: "Real sources back your text." },
  contested: { cls: "border-amber-500/60 bg-amber-500/10 text-amber-300", icon: Scale, blurb: "Some sources say otherwise." },
  related_only: { cls: "border-line bg-panel-2 text-text/80", icon: CircleHelp, blurb: "Sources on the topic, none says this directly." },
  none: { cls: "border-line bg-panel-2 text-text/80", icon: CircleHelp, blurb: "Nothing citable was found." },
  unjudged: { cls: "border-line bg-panel-2 text-text/80", icon: AlertTriangle, blurb: "Read the passages before you cite them." },
};
const SUPPORT_CLS: Record<CiteReference["support"], string> = {
  backs: "border-nv/40 text-nv", mixed: "border-amber-500/50 text-amber-300", related: "border-line text-muted",
  disagrees: "border-red-500/50 text-red-300", unjudged: "border-line text-muted",
};
const KIND: Record<CiteReference["kind"], { label: string; icon: typeof FileText }> = {
  article: { label: "Research paper", icon: GraduationCap },
  preprint: { label: "Preprint", icon: FileText },
  encyclopedia: { label: "Encyclopedia", icon: Library },
};

const short = (m: string | null) => (m ? m.split("/").pop()!.replace("nemotron-3.5-", "Nemotron ").replace(/-/g, " ") : "");

const loadStyle = (): CiteStyle => {
  try {
    const v = localStorage.getItem("prajna.citeStyle") as CiteStyle | null;
    return v && STYLE_ORDER.includes(v) ? v : "apa";
  } catch { return "apa"; }
};

/** "*Journal*" marks italics in a formatted citation. */
function Italics({ text }: { text: string }) {
  const parts = text.split(/\*([^*]+)\*/g);
  return <>{parts.map((p, i) => (i % 2 ? <i key={i}>{p}</i> : <Fragment key={i}>{p}</Fragment>))}</>;
}

const plain = (t: string) => t.replace(/\*([^*]+)\*/g, "$1");
const esc = (t: string) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const rich = (t: string) => esc(t).replace(/\*([^*]+)\*/g, "<i>$1</i>").replace(/\n/g, "<br>");

/** Copies plain text and, where the browser allows, rich text, so italics survive a paste into Word or Docs. */
async function copyCitation(text: string, isCode: boolean) {
  try {
    if (!isCode && typeof ClipboardItem !== "undefined" && navigator.clipboard.write) {
      await navigator.clipboard.write([new ClipboardItem({
        "text/plain": new Blob([plain(text)], { type: "text/plain" }),
        "text/html": new Blob([rich(text)], { type: "text/html" }),
      })]);
      return true;
    }
    await navigator.clipboard.writeText(plain(text));
    return true;
  } catch {
    try { await navigator.clipboard.writeText(plain(text)); return true; } catch { return false; }
  }
}

function CopyButton({ text, code, label = "Copy" }: { text: string; code: boolean; label?: string }) {
  const [done, setDone] = useState(false);
  return (
    <button onClick={async () => { if (await copyCitation(text, code)) { setDone(true); setTimeout(() => setDone(false), 1500); } }}
      className="flex shrink-0 items-center gap-1 rounded-lg border border-line px-2 py-1 text-[11px] text-muted transition hover:border-nv/50 hover:text-text"
      aria-label={`${label} citation`}>
      {done ? <Check size={12} className="text-nv" /> : <Copy size={12} />} {done ? "Copied" : label}
    </button>
  );
}

function Passage({ r }: { r: CiteReference }) {
  let body: ReactNode = r.passage;
  if (r.highlight) {
    const [a, b] = r.highlight;
    body = <>{r.passage.slice(0, a)}<mark className="rounded bg-nv/15 px-0.5 text-text">{r.passage.slice(a, b)}</mark>{r.passage.slice(b)}</>;
  }
  return (
    <blockquote dir="auto" className="border-s-2 border-line ps-3 text-[13px] leading-relaxed text-text/80">
      {r.cut_before && "… "}{body}{r.cut_after && " …"}
    </blockquote>
  );
}

function RefCard({ r, style }: { r: CiteReference; style: CiteStyle }) {
  const k = KIND[r.kind];
  const KIcon = k.icon;
  const who = r.authors.length
    ? r.authors.slice(0, 3).join(", ") + (r.authors.length > 3 || r.more_authors ? " et al." : "")
    : r.kind === "encyclopedia" ? "Wikipedia contributors" : "";
  const cite = r.citations[style];
  return (
    <article id={`cite-ref-${r.key}`} className={`rounded-xl border bg-panel p-3.5 md:p-4 ${r.support === "backs" ? "border-nv/40" : "border-line"}`}>
      <header className="flex flex-wrap items-center gap-2">
        <span className={`rounded-full border px-2 py-0.5 text-[10px] font-medium ${SUPPORT_CLS[r.support]}`}>{r.support_label}</span>
        <span className="flex items-center gap-1 text-[11px] text-muted"><KIcon size={12} /> {k.label}</span>
        {r.cited_by != null && r.cited_by > 0 && <span className="font-mono text-[10px] text-muted">cited by {r.cited_by.toLocaleString()}</span>}
      </header>
      <a href={r.url} target="_blank" rel="noreferrer" className="group mt-1.5 flex items-start gap-1 text-[15px] leading-snug font-medium hover:text-nv">
        <span dir="auto">{r.title}</span> <ExternalLink size={12} className="mt-1 shrink-0 opacity-60" />
      </a>
      <p className="mt-0.5 text-[12px] text-muted">
        {[who, r.year, r.venue && r.venue !== "Wikipedia" ? r.venue : "", r.doi ? `DOI ${r.doi}` : r.domain].filter(Boolean).join(" · ")}
      </p>
      <div className="mt-2.5"><Passage r={r} /></div>
      {r.reason && <p className="mt-1.5 text-[12px] text-text/70" title="Written by NVIDIA Nemotron"><span className="text-muted">Nemotron:</span> {r.reason}</p>}
      <div className="mt-3 rounded-lg border border-line bg-panel-2/60 p-2.5">
        <div className="mb-1.5 flex items-center justify-between gap-2">
          <span className="text-[10px] font-medium tracking-wider text-muted uppercase">{STYLE_LABEL[style]} · in text {style !== "bibtex" ? r.in_text[style] : `\\cite{${r.key}}`}</span>
          <CopyButton text={cite} code={style === "bibtex"} />
        </div>
        {style === "bibtex"
          ? <pre className="scroll-thin overflow-x-auto font-mono text-[11px] leading-relaxed whitespace-pre text-text/85">{cite}</pre>
          : <p dir="auto" className="text-[13px] leading-relaxed break-words text-text/90"><Italics text={cite} /></p>}
      </div>
      {r.references_url && (
        <p className="mt-2 flex items-start gap-1.5 text-[11px] text-muted">
          <BookOpen size={12} className="mt-0.5 shrink-0 text-nv/70" />
          <span>Many teachers prefer the original source. <a href={r.references_url} target="_blank" rel="noreferrer" className="text-text/80 underline decoration-line underline-offset-2 hover:text-nv">See this article's own references</a>.</span>
        </p>
      )}
    </article>
  );
}

export function CiteResultView({ item, status, error }: { item: CiteItem; status: "pending" | "done" | "error"; error?: string }) {
  const [style, setStyleState] = useState<CiteStyle>(loadStyle);
  const setStyle = (s: CiteStyle) => { setStyleState(s); try { localStorage.setItem("prajna.citeStyle", s); } catch { /* storage blocked */ } };

  if (status === "pending") {
    return (
      <div className="rounded-2xl border border-line bg-panel p-5">
        <p dir="auto" className="font-display text-lg">{item.text}</p>
        <p className="mt-3 flex items-center gap-2 text-sm text-muted">
          <Loader2 size={15} className="animate-spin text-nv" /> Searching Wikipedia, OpenAlex and arXiv, and reading every passage against your text…
        </p>
        <div className="shimmer mt-4 h-2.5 rounded-full" />
      </div>
    );
  }
  if (status === "error" || !item.result) {
    return (
      <div className="rounded-2xl border border-red-500/40 bg-red-950/20 p-5 text-sm text-red-300">
        <p dir="auto" className="mb-1 text-text/90">{item.text}</p>
        <span className="flex items-center gap-2"><AlertTriangle size={15} /> {error}</span>
      </div>
    );
  }
  const r = item.result;
  const v = STATUS_STYLE[r.status] ?? STATUS_STYLE.none;
  const Icon = v.icon;
  const backing = r.references.filter((x) => x.support === "backs" || x.support === "mixed");
  const listed = backing.length ? backing : r.references.filter((x) => x.support !== "disagrees");
  const sortKey = (x: CiteReference) => plain(x.citations[style]).replace(/^[“"‘']/, "").toLowerCase();
  const refList = [...listed].sort((a, b) => sortKey(a).localeCompare(sortKey(b))).map((x) => x.citations[style]).join(style === "bibtex" ? "\n\n" : "\n");
  const against = r.references.filter((x) => x.support === "disagrees");

  return (
    <div className="space-y-5 rounded-2xl border border-line bg-panel/60 p-4 md:p-5">
      <div className="flex flex-col gap-3 md:flex-row md:items-start">
        <div className={`flex shrink-0 items-center gap-2.5 rounded-xl border px-3.5 py-2.5 ${v.cls}`}>
          <Icon size={22} />
          <span>
            <span className="block max-w-[14rem] text-base leading-tight font-semibold">{r.label}</span>
            <span className="block text-[11px] opacity-80">{v.blurb}</span>
          </span>
        </div>
        <div className="min-w-0 flex-1">
          <p dir="auto" className="font-display text-lg leading-snug">{r.text}</p>
          <p className="mt-1.5 text-[15px] leading-relaxed text-text/90">{r.headline}</p>
        </div>
      </div>

      {r.references.length > 0 && (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs text-muted">Citation style</span>
            <div className="scroll-thin flex max-w-full gap-1 overflow-x-auto rounded-lg border border-line bg-panel p-0.5" role="group" aria-label="Citation style">
              {STYLE_ORDER.map((s) => (
                <button key={s} onClick={() => setStyle(s)} aria-pressed={style === s}
                  className={`shrink-0 rounded-md px-2.5 py-1 text-xs transition ${style === s ? "bg-nv font-semibold text-ink" : "text-muted hover:text-text"}`}>
                  {STYLE_LABEL[s]}
                </button>
              ))}
            </div>
          </div>

          {r.cited_text && (
            <section className="rounded-xl border border-nv/40 bg-nv/5 p-3.5">
              <div className="mb-1.5 flex items-center justify-between gap-2">
                <h3 className="text-xs font-medium tracking-wider text-nv uppercase">Your text, cited</h3>
                <CopyButton text={r.cited_text[style]} code={style === "bibtex"} />
              </div>
              <p dir="auto" className="text-[14px] leading-relaxed [overflow-wrap:anywhere] text-text/90">{r.cited_text[style]}</p>
            </section>
          )}

          <section className="rounded-xl border border-line bg-panel p-3.5">
            <div className="mb-2 flex items-center justify-between gap-2">
              <h3 className="text-xs font-medium tracking-wider text-muted uppercase">
                {backing.length ? "Reference list" : "Sources on the topic"} <span className="font-mono">({listed.length})</span>
              </h3>
              <CopyButton text={refList} code={style === "bibtex"} label="Copy all" />
            </div>
            {style === "bibtex"
              ? <pre className="scroll-thin max-h-72 overflow-auto font-mono text-[11px] leading-relaxed whitespace-pre text-text/85">{refList}</pre>
              : <ol className="space-y-1.5">{refList.split("\n").map((c, i) => (
                  <li key={i} dir="auto" className="ps-6 -indent-6 text-[13px] leading-relaxed break-words text-text/90"><Italics text={c} /></li>
                ))}</ol>}
            {!backing.length && <p className="mt-2 text-[11px] text-muted">None of these states your sentence directly. Reword it to match what a source says before you cite it.</p>}
          </section>

          {against.length > 0 && (
            <p className="flex items-start gap-2 rounded-xl border border-red-500/40 bg-red-500/5 p-3 text-[13px] text-text/85">
              <XCircle size={15} className="mt-0.5 shrink-0 text-red-300" />
              <span>{against.length === 1 ? "One source says" : `${against.length} sources say`} otherwise: {against.map((x, i) => (
                <span key={x.key}>{i > 0 && ", "}<button onClick={() => document.getElementById(`cite-ref-${x.key}`)?.scrollIntoView({ behavior: "smooth", block: "center" })} className="underline decoration-red-500/50 underline-offset-2 hover:text-red-300">{x.title}</button></span>
              ))}. Check your facts before citing.</span>
            </p>
          )}

          <section className="space-y-2.5">
            <h3 className="text-xs font-medium tracking-wider text-muted uppercase">Every source, with the passage <span className="font-mono">({r.references.length})</span></h3>
            {r.references.map((x) => <RefCard key={x.key} r={x} style={style} />)}
          </section>
        </>
      )}

      {r.warnings.map((w) => <p key={w} className="flex items-start gap-2 text-xs text-amber-400"><AlertTriangle size={13} className="mt-0.5 shrink-0" /> {w}</p>)}

      <footer className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line pt-3 text-[11px] text-muted">
        <span className="flex items-center gap-1"><Zap size={11} className="text-nv" /> {r.timings.total?.toFixed(1)}s</span>
        <span>{r.sources} sources read{r.skipped ? ` (${r.skipped} news ${r.skipped === 1 ? "post" : "posts"} left out)` : ""}</span>
        {r.models.plan && <span><b className="font-medium text-text/80">{short(r.models.plan)}</b> planned {r.queries.length} {r.queries.length === 1 ? "search" : "searches"}</span>}
        {r.models.rerank && <span><b className="font-medium text-text/80">Rerank 8B</b> picked the passages</span>}
        {r.models.judge && <span><b className="font-medium text-text/80">{short(r.models.judge)}</b> read each passage against your text</span>}
        <span className="w-full text-[10px] md:ms-auto md:w-auto">Every reference comes from the source's own record and is formatted in code. No model writes a title, an author or a DOI.</span>
      </footer>
    </div>
  );
}

export const CiteIcon = BookMarked;
