import { AlertTriangle, Archive, BookMarked, Check, CircleHelp, Copy, ExternalLink, FileText, Loader2, RefreshCw, ScrollText } from "lucide-react";
import { useEffect, useState } from "react";
import { getOrigins, type OriginItem, type OriginRef, type OriginsResult, type OriginStatus, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, OriginsResult>();

const STYLE: Record<OriginStatus, { label: string; chip: string; bar: string; stripe: string }> = {
  traced: { label: "Traced to the original", chip: "border-nv/50 bg-nv/10 text-nv", bar: "bg-nv", stripe: "border-s-nv" },
  primary: { label: "Already a primary source", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", bar: "bg-sky-400", stripe: "border-s-sky-400" },
  unreferenced: { label: "No reference on Wikipedia", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", bar: "bg-amber-400", stripe: "border-s-amber-400" },
  citation_needed: { label: "Citation needed", chip: "border-red-500/50 bg-red-500/10 text-red-300", bar: "bg-red-500", stripe: "border-s-red-500" },
  not_found: { label: "Not found on the page", chip: "border-line text-muted", bar: "bg-line", stripe: "border-s-line" },
};
const ORDER: OriginStatus[] = ["traced", "primary", "unreferenced", "citation_needed", "not_found"];
const LEGEND: Record<OriginStatus, string> = {
  traced: "traced", primary: "primary source", unreferenced: "no reference", citation_needed: "citation needed", not_found: "not found",
};
const KIND_LABEL: Record<string, string> = {
  news: "News", web: "Web page", book: "Book", journal: "Journal", magazine: "Magazine", paper: "Paper", report: "Report",
  thesis: "Thesis", "press release": "Press release", video: "Video", interview: "Interview", encyclopedia: "Encyclopedia",
  audio: "Audio", speech: "Speech", patent: "Patent", map: "Map", court: "Court record", document: "Document",
  social: "Social post", note: "Note", other: "Reference",
};
const kindLabel = (k: string) => KIND_LABEL[k] ?? k.charAt(0).toUpperCase() + k.slice(1);

function byline(r: OriginRef) {
  const who = r.authors.length > 2 ? `${r.authors[0]} et al.` : r.authors.join(" & ");
  return [who, r.work, r.publisher && r.publisher !== r.work ? r.publisher : "", r.date].filter(Boolean).join(" · ");
}

function headline(r: OriginsResult) {
  const s = r.summary;
  if (!s.wiki_sentences && s.primary) return { tone: "text-sky-400", text: `This answer cites ${s.primary === 1 ? "a paper" : "papers"} directly: already primary sources` };
  if (!s.wiki_sentences) return { tone: "text-muted", text: "No sentence of this answer cites Wikipedia" };
  if (!s.traced) return { tone: "text-amber-300", text: "No sentence could be traced to a reference Wikipedia gives" };
  return {
    tone: s.traced === s.wiki_sentences ? "text-nv" : "text-text",
    text: `${s.traced} of ${s.wiki_sentences} Wikipedia-backed sentence${s.wiki_sentences === 1 ? "" : "s"} traced to ${s.originals} original source${s.originals === 1 ? "" : "s"}`,
  };
}

function RefCard({ r, compact = false }: { r: OriginRef; compact?: boolean }) {
  const href = r.url || (r.doi ? `https://doi.org/${r.doi}` : "");
  return (
    <div className="min-w-0 rounded-lg border border-line bg-ink/30 p-3">
      <div className="flex flex-wrap items-start gap-2">
        <span className="shrink-0 rounded-md border border-line bg-panel px-1.5 py-0.5 text-[10.5px] font-medium uppercase tracking-wide text-muted">{kindLabel(r.kind)}</span>
        <div className="min-w-0 flex-1">
          {href ? (
            <a href={href} target="_blank" rel="noreferrer" className="group inline-flex max-w-full items-start gap-1 text-[13.5px] font-medium leading-snug hover:text-nv">
              <span dir="auto" className="min-w-0 break-words">{r.title || r.text}</span>
              <ExternalLink size={11} className="mt-1 shrink-0 opacity-60" />
            </a>
          ) : (
            <span dir="auto" className="text-[13.5px] font-medium leading-snug">{r.title || r.text}</span>
          )}
          {byline(r) && <p dir="auto" className="mt-0.5 text-[12px] text-muted">{byline(r)}{r.page ? ` · ${r.page}` : ""}</p>}
        </div>
      </div>
      <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11.5px] text-muted">
        {r.doi && <a href={`https://doi.org/${r.doi}`} target="_blank" rel="noreferrer" className="font-mono hover:text-nv">doi:{r.doi}</a>}
        {r.isbn && <a href={`https://search.worldcat.org/search?q=bn:${encodeURIComponent(r.isbn)}`} target="_blank" rel="noreferrer" className="font-mono hover:text-nv">ISBN {r.isbn}</a>}
        {r.archive_url && <a href={r.archive_url} target="_blank" rel="noreferrer" className="flex items-center gap-1 hover:text-nv"><Archive size={11} /> Archived copy</a>}
        {!compact && r.note_url && <a href={r.note_url} target="_blank" rel="noreferrer" className="hover:text-nv">Wikipedia footnote [{r.note_label}]</a>}
        {!href && !r.isbn && <span>No link: find it in a library or the publisher's archive</span>}
      </div>
    </div>
  );
}

function Sentence({ x, r }: { x: OriginItem; r: OriginsResult }) {
  const st = STYLE[x.status];
  const src = r.sources.find((s) => s.n === x.n);
  const refs = (x.refs ?? []).map((j) => r.originals[j]).filter(Boolean);
  return (
    <article className={`rounded-xl border border-line border-s-4 ${st.stripe} bg-panel/40 p-3.5`}>
      <div className="flex flex-wrap items-start gap-2">
        <p dir="auto" className="min-w-0 flex-1 text-[14.5px] leading-snug">
          <span className="me-1.5 font-mono text-xs text-muted">S{x.i + 1}</span>{x.text}
          {x.cites.map((c) => <span key={c} className="cite">{c}</span>)}
        </p>
        <span className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${st.chip}`}>{st.label}</span>
      </div>

      {x.status === "primary" ? (
        <p className="mt-2 text-[12.5px] text-muted">
          It cites <a href={src?.url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">[{x.n}] {src?.title}</a>, a research paper: that is the original, there is nothing further back to trace.
        </p>
      ) : x.status === "not_found" ? (
        <p className="mt-2 text-[12.5px] text-muted">
          Prajna read Wikipedia's article <a href={x.page_url} target="_blank" rel="noreferrer" className="text-text hover:text-nv">{x.page_title}</a> but found no passage that states this sentence. Check it there yourself.
        </p>
      ) : (
        <>
          {x.passage && (
            <div className="mt-3 rounded-lg border border-line bg-ink/20 p-3">
              <p className="flex flex-wrap items-center gap-1.5 text-[11.5px] text-muted">
                <BookMarked size={12} className="shrink-0" /> On Wikipedia:
                <a href={x.section_url || x.page_url} target="_blank" rel="noreferrer" className="flex min-w-0 items-center gap-1 text-text/85 hover:text-nv">
                  <span className="truncate">{x.page_title} · {x.section}</span><ExternalLink size={10} className="shrink-0 opacity-60" />
                </a>
                {(x.notes ?? []).map((nt) => (
                  <a key={nt.url} href={nt.url} target="_blank" rel="noreferrer" className="font-mono text-[11px] text-nv hover:underline" title="Open this footnote on Wikipedia">[{nt.label}]</a>
                ))}
              </p>
              <p dir="auto" className="mt-1.5 text-[12.5px] leading-relaxed text-text/75">“{x.passage}”</p>
              {x.lead_unreferenced && (
                <p className="mt-1.5 text-[11.5px] text-muted">
                  The article's opening says this without a footnote{x.lead_quote ? <> (<i dir="auto">“{x.lead_quote.length > 160 ? `${x.lead_quote.slice(0, 160)}…` : x.lead_quote}”</i>)</> : ""}; this is where its body gives the reference.
                </p>
              )}
              {(x.missing ?? []).length > 0 && (
                <p className="mt-1.5 flex items-center gap-1.5 text-[12px] text-amber-300">
                  <AlertTriangle size={12} className="shrink-0" /> {x.missing!.join(", ")} {x.missing!.length === 1 ? "is" : "are"} not in this Wikipedia passage
                </p>
              )}
            </div>
          )}
          {refs.length > 0 ? (
            <div className={`mt-2 grid gap-2 ${refs.length > 1 ? "md:grid-cols-2" : ""}`}>
              {refs.map((o) => <RefCard key={o.note_url + o.title} r={o} />)}
            </div>
          ) : x.status === "citation_needed" ? (
            <p className="mt-2 text-[12.5px] text-red-300">Wikipedia's own editors flagged this passage as <i>citation needed</i>: no source backs it there yet. Treat this sentence with care.</p>
          ) : (
            <p className="mt-2 text-[12.5px] text-muted">Wikipedia gives no footnote for this passage, so there is no original to point to. Look for another source before you cite it.</p>
          )}
        </>
      )}
    </article>
  );
}

function asMarkdown(r: OriginsResult) {
  return r.originals.map((o) => {
    const href = o.url || (o.doi ? `https://doi.org/${o.doi}` : "");
    const title = href ? `[${o.title || o.text}](${href})` : o.title || o.text;
    const extra = [byline(o), o.page, o.isbn && `ISBN ${o.isbn}`, o.doi && !o.url && `doi:${o.doi}`].filter(Boolean).join(" · ");
    return `- ${kindLabel(o.kind)}: ${title}${extra ? ` — ${extra}` : ""}`;
  }).join("\n");
}

export default function Origins({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<OriginsResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [only, setOnly] = useState(false);
  const [copied, setCopied] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getOrigins({ turn_id: id, thread_id: threadId, refresh });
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to trace." : "Tracing starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Reading the Wikipedia articles and their footnotes…</p>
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
  const s = res.summary;
  const h = headline(res);
  const flagged = res.items.filter((x) => x.status !== "traced" && x.status !== "primary");
  const shown = only ? flagged : res.items;
  const total = Math.max(1, s.sentences);
  const copy = async () => {
    await navigator.clipboard.writeText(`Original sources behind: ${res.question}\n\n${asMarkdown(res)}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          {s.traced ? <ScrollText size={22} className={`mt-0.5 shrink-0 ${h.tone}`} /> : <CircleHelp size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />}
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              Wikipedia summarises other sources. Prajna read {res.pages.filter((p) => p.ok).length || "no"} article{res.pages.filter((p) => p.ok).length === 1 ? "" : "s"}
              {res.pages.some((p) => p.ok) && <> ({res.pages.filter((p) => p.ok).reduce((a, p) => a + p.footnotes, 0)} footnotes)</>}
              {" "}and found the references Wikipedia gives right where it says each thing
              {res.mode === "nvidia" ? <> · passages found by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span> + a number check</> : " · passages matched by shared words and numbers"}
            </p>
          </div>
          {s.score !== null && (
            <div className="flex w-full items-baseline gap-2 ps-[34px] sm:block sm:w-auto sm:shrink-0 sm:ps-0 sm:text-end" title="Share of Wikipedia-backed sentences traced to a reference">
              <div className="font-display text-2xl font-semibold leading-none">{s.score}%</div>
              <div className="text-[10.5px] uppercase tracking-wide text-muted sm:mt-1">Traced</div>
            </div>
          )}
        </div>
        {s.sentences > 0 && (
          <div className="mt-4">
            <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
              aria-label={ORDER.map((k) => `${s[k]} ${LEGEND[k]}`).join(", ")}>
              {ORDER.map((k) => s[k] > 0 && (
                <span key={k} className={`${STYLE[k].bar} border-e border-ink/60 last:border-0`} style={{ width: `${(s[k] / total) * 100}%` }} />
              ))}
            </div>
            <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
              {ORDER.filter((k) => s[k] > 0 || k === "traced").map((k) => (
                <span key={k} className="flex items-center gap-1.5">
                  <span className={`h-2 w-2 rounded-sm ${STYLE[k].bar}`} /> <b className="font-mono text-text/85">{s[k]}</b> {LEGEND[k]}
                </span>
              ))}
            </div>
          </div>
        )}
        {Object.keys(s.kinds).length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-1.5 text-[11.5px]">
            <span className="text-muted">Originals:</span>
            {Object.entries(s.kinds).map(([k, v]) => (
              <span key={k} className="rounded-full border border-line px-2 py-0.5 text-text/85"><b className="font-mono">{v}</b> {kindLabel(k).toLowerCase()}{v === 1 ? "" : k === "news" ? "" : "s"}</span>
            ))}
          </div>
        )}
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            {(res.mode !== "nvidia" || res.pages.some((p) => !p.ok)) && (
              <button onClick={() => load(true)} disabled={loading}
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Try again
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
            No original found <span className="font-mono">{flagged.length}</span>
          </button>
        </div>
      )}
      <div className="mt-3 space-y-3">
        {shown.map((x) => <Sentence key={x.i} x={x} r={res} />)}
        {only && !flagged.length && <p className="text-sm text-muted">Every sentence was traced to an original source.</p>}
      </div>

      {res.originals.length > 0 && (
        <section className="mt-6">
          <div className="mb-2 flex items-center gap-2">
            <h4 className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-muted"><FileText size={13} /> All original sources <span className="font-mono">{res.originals.length}</span></h4>
            <button onClick={copy} className="ms-auto flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs text-muted hover:bg-panel hover:text-text">
              {copied ? <Check size={13} className="text-nv" /> : <Copy size={13} />} {copied ? "Copied" : "Copy list"}
            </button>
          </div>
          <div className="grid gap-2 md:grid-cols-2">
            {res.originals.map((o) => <RefCard key={o.note_url + o.title} r={o} />)}
          </div>
        </section>
      )}
      <p className="mt-4 text-[11px] text-muted">
        Every reference is Wikipedia's own record (its footnotes and their citation data), never written by a model. Prajna shows the footnotes placed right after the
        passage that states the sentence; a footnote backs Wikipedia's wording, so open the original to confirm it says the same.
      </p>
    </div>
  );
}
