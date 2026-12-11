import { BookA, ExternalLink, MessageCircleQuestion, Quote, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Evidence, GlossaryTerm, Source } from "../lib/api";
import CodeBlock, { mapProse } from "./CodeBlock";

/** Turn "[3]" citations into markdown links "#cite-3-k", where k counts earlier [3]s (evidence key). */
function linkCitations(md: string) {
  const seen = new Map<string, number>();
  // code is skipped, exactly like the backend's evidence keys: `arr[1]` is not citation 1
  return mapProse(md, (prose) => prose.replace(/\[(\d{1,2})\](?!\()/g, (_m, n: string) => {
    const k = seen.get(n) ?? 0;
    seen.set(n, k + 1);
    return `[${n}](#cite-${n}-${k})`;
  }));
}

const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const MD_LINK = /\[[^\]\n]*\]\([^)\s]*\)/g;

/** Turn the first use of each key term into a markdown link "#term-n" (code and existing links are left alone). */
export function markTerms(md: string, terms: { n: number; term: string }[]): string {
  if (!terms.length) return md;
  const left = [...terms].sort((a, b) => b.term.length - a.term.length);
  const done = new Set<number>();
  return mapProse(md, (prose) => {
    let out = prose;
    for (const t of left) {
      if (done.has(t.n) || !t.term.trim()) continue;
      const re = new RegExp(`(?<![\\p{L}\\p{N}_])(${t.term.trim().split(/\s+/).map(escapeRe).join("\\s+")})(?![\\p{L}\\p{N}_])`, "iu");
      let res = "", pos = 0;
      const once = (seg: string) => {
        if (done.has(t.n)) return seg;
        return seg.replace(re, (m) => { done.add(t.n); return `[${m}](#term-${t.n})`; });
      };
      for (const m of out.matchAll(MD_LINK)) {
        res += once(out.slice(pos, m.index!)) + m[0];
        pos = m.index! + m[0].length;
      }
      out = res + once(out.slice(pos));
    }
    return out;
  });
}

type Open = { key: string; rect: DOMRect; pinned: boolean };

const canHover = () => typeof window !== "undefined" && window.matchMedia?.("(hover: hover)").matches;

function EvidenceCard({ ev, source, rect, onClose, onEnter, onLeave }: {
  ev: Evidence; source: Source; rect: DOMRect; onClose: () => void; onEnter: () => void; onLeave: () => void;
}) {
  const width = Math.min(400, window.innerWidth - 16);
  const left = Math.max(8, Math.min(rect.left - 24, window.innerWidth - width - 8));
  const below = rect.bottom + 8;
  const placeAbove = below + 260 > window.innerHeight && rect.top > 300;
  const style: React.CSSProperties = placeAbove
    ? { left, width, bottom: window.innerHeight - rect.top + 8 }
    : { left, width, top: below };
  const [a, b] = ev.highlight ?? [0, 0];
  const pct = Math.round(ev.overlap * 100);
  return createPortal(
    <div
      role="dialog"
      aria-label={`Evidence for citation ${ev.n}`}
      style={style}
      onMouseEnter={onEnter}
      onMouseLeave={onLeave}
      className="evidence-card fixed z-50 rounded-xl border border-line bg-panel p-3.5 text-sm shadow-2xl shadow-black/60"
    >
      <div className="flex items-start gap-2">
        <span className="cite shrink-0">{ev.n}</span>
        <a href={source.url} target="_blank" rel="noreferrer" className="min-w-0 flex-1 font-medium leading-snug text-text hover:text-nv">
          <span className="line-clamp-2">{source.title}</span>
          <span className="mt-0.5 flex items-center gap-1 text-xs font-normal text-muted">{source.domain} <ExternalLink size={11} /></span>
        </a>
        <button onClick={onClose} aria-label="Close evidence" className="rounded p-0.5 text-muted hover:text-text"><X size={14} /></button>
      </div>
      <p dir="auto" className="mt-3 flex gap-1.5 text-xs text-muted">
        <Quote size={12} className="mt-0.5 shrink-0 text-nv" /> <span className="line-clamp-2">{ev.claim}</span>
      </p>
      <blockquote dir="auto" className="mt-2 max-h-56 overflow-y-auto border-s-2 border-nv/60 ps-3 text-[13.5px] leading-relaxed text-text/85">
        {ev.cut_before && "… "}
        {ev.highlight ? (
          <>
            {ev.passage.slice(0, a)}
            <mark className="evidence-mark">{ev.passage.slice(a, b)}</mark>
            {ev.passage.slice(b)}
          </>
        ) : ev.passage}
        {ev.cut_after && " …"}
      </blockquote>
      <p className="mt-2.5 text-[11px] text-muted">
        {ev.highlight
          ? `Exact passage Prajna read from this source · ${pct}% of the sentence's key words appear in the highlighted text`
          : "Closest passage Prajna read from this source · no shared key words (it may be in another language), so check the source"}
      </p>
    </div>,
    document.body,
  );
}

function TermCard({ t, rect, onClose, onEnter, onLeave, onAsk }: {
  t: GlossaryTerm; rect: DOMRect; onClose: () => void; onEnter: () => void; onLeave: () => void; onAsk?: (q: string) => void;
}) {
  const width = Math.min(380, window.innerWidth - 16);
  const left = Math.max(8, Math.min(rect.left - 24, window.innerWidth - width - 8));
  const below = rect.bottom + 8;
  const placeAbove = below + 240 > window.innerHeight && rect.top > 280;
  const style: React.CSSProperties = placeAbove
    ? { left, width, bottom: window.innerHeight - rect.top + 8 }
    : { left, width, top: below };
  const name = t.title.replace(/\s*\(.*?\)\s*$/, "");
  return createPortal(
    <div role="dialog" aria-label={`Key term: ${t.term}`} style={style} onMouseEnter={onEnter} onMouseLeave={onLeave}
      className="term-card fixed z-50 rounded-xl border border-line bg-panel p-3.5 text-sm shadow-2xl shadow-black/60">
      <div className="flex items-start gap-2.5">
        {t.thumb && <img src={t.thumb} alt="" className="h-10 w-10 shrink-0 rounded-md border border-line bg-white/90 object-cover"
          onError={(ev) => (ev.currentTarget.style.display = "none")} />}
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-1 text-[10.5px] font-medium uppercase tracking-wide text-nv"><BookA size={11} /> Key term</div>
          <div className="font-semibold leading-snug">{t.title}</div>
          {t.description && <div className="text-[11.5px] text-muted first-letter:uppercase">{t.description}</div>}
        </div>
        <button onClick={onClose} aria-label="Close definition" className="rounded p-0.5 text-muted hover:text-text"><X size={14} /></button>
      </div>
      <blockquote className="mt-2.5 border-s-2 border-nv/60 ps-3 text-[13.5px] leading-relaxed text-text/90">{t.definition}</blockquote>
      <div className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11.5px] text-muted">
        <a href={t.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-text">From Wikipedia <ExternalLink size={10} /></a>
        {onAsk && (
          <button onClick={() => { onClose(); onAsk(`What is ${name}?`); }} className="inline-flex items-center gap-1 hover:text-nv">
            <MessageCircleQuestion size={11} /> Ask about {name.length > 28 ? "it" : name}
          </button>
        )}
      </div>
    </div>,
    document.body,
  );
}

export default function Answer({ text, sources, streaming, dir, evidence, terms, onAsk }: {
  text: string; sources: Source[]; streaming: boolean; dir?: "ltr" | "rtl"; evidence?: Evidence[];
  terms?: GlossaryTerm[]; onAsk?: (q: string) => void;
}) {
  const byTerm = new Map((terms ?? []).map((t) => [String(t.n), t]));
  const byN = new Map(sources.map((s) => [String(s.n), s]));
  const byKey = new Map((evidence ?? []).map((e) => [`${e.n}-${e.k}`, e]));
  const [open, setOpen] = useState<Open | null>(null);
  const closeTimer = useRef<number | undefined>(undefined);

  const cancelClose = () => window.clearTimeout(closeTimer.current);
  const closeSoon = () => {
    cancelClose();
    closeTimer.current = window.setTimeout(() => setOpen((o) => (o && !o.pinned ? null : o)), 180);
  };

  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setOpen(null);
    const away = (e: MouseEvent) => {
      const t = e.target as HTMLElement;
      if (!t.closest(".evidence-card") && !t.closest(".cite") && !t.closest(".term-card") && !t.closest(".term-link")) setOpen(null);
    };
    const scroll = () => setOpen(null);
    window.addEventListener("keydown", esc);
    window.addEventListener("mousedown", away);
    window.addEventListener("scroll", scroll, true);
    return () => {
      window.removeEventListener("keydown", esc);
      window.removeEventListener("mousedown", away);
      window.removeEventListener("scroll", scroll, true);
    };
  }, [open]);

  useEffect(() => setOpen(null), [text]);

  const openTerm = open?.key.startsWith("term-") ? byTerm.get(open.key.slice(5)) : undefined;
  const openEv = open ? byKey.get(open.key) : undefined;
  const openSrc = openEv ? byN.get(String(openEv.n)) : undefined;

  return (
    <div dir={dir ?? "auto"} className={`prose-answer ${streaming ? "caret" : ""}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          pre({ children }) {
            const child = Array.isArray(children) ? children[0] : children;
            const props = (child as any)?.props ?? {};
            const lang = /language-([\w+#-]+)/.exec(props.className ?? "")?.[1] ?? "";
            const code = String(props.children ?? "").replace(/\n$/, "");
            return <CodeBlock lang={lang} code={code} streaming={streaming} />;
          },
          a({ href, children }) {
            const tm = href?.match(/^#term-(\d+)$/);
            if (tm) {
              const t = byTerm.get(tm[1]);
              if (!t) return <>{children}</>;
              const key = `term-${tm[1]}`;
              const active = open?.key === key;
              return (
                <button type="button" className="term-link" aria-expanded={active}
                  aria-label={`${t.term}: show the Wikipedia definition`}
                  onClick={(e) => {
                    const rect = e.currentTarget.getBoundingClientRect();
                    setOpen((o) => (o?.key === key && o.pinned ? null : { key, rect, pinned: true }));
                  }}
                  onMouseEnter={(e) => {
                    if (!canHover()) return;
                    cancelClose();
                    const rect = e.currentTarget.getBoundingClientRect();
                    setOpen((o) => (o?.pinned && o.key !== key ? o : o?.key === key ? o : { key, rect, pinned: false }));
                  }}
                  onMouseLeave={closeSoon}
                >{children}</button>
              );
            }
            const m = href?.match(/^#cite-(\d+)-(\d+)$/);
            if (m) {
              const s = byN.get(m[1]);
              if (!s) return <span className="cite">{m[1]}</span>;
              const key = `${m[1]}-${m[2]}`;
              if (!byKey.has(key)) {
                return (
                  <a className="cite" href={s.url} target="_blank" rel="noreferrer" title={`${s.title} — ${s.domain}`}>
                    {m[1]}
                  </a>
                );
              }
              const active = open?.key === key;
              return (
                <button
                  type="button"
                  className={`cite ${active ? "cite-active" : ""}`}
                  aria-expanded={active}
                  aria-label={`Citation ${m[1]}: show the supporting passage from ${s.title}`}
                  onClick={(e) => {
                    const rect = e.currentTarget.getBoundingClientRect();
                    setOpen((o) => (o?.key === key && o.pinned ? null : { key, rect, pinned: true }));
                  }}
                  onMouseEnter={(e) => {
                    if (!canHover()) return;
                    cancelClose();
                    const rect = e.currentTarget.getBoundingClientRect();
                    setOpen((o) => (o?.pinned && o.key !== key ? o : o?.key === key ? o : { key, rect, pinned: false }));
                  }}
                  onMouseLeave={closeSoon}
                >
                  {m[1]}
                </button>
              );
            }
            return (
              <a href={href} target="_blank" rel="noreferrer">
                {children}
              </a>
            );
          },
        }}
      >
        {linkCitations(terms?.length && !streaming ? markTerms(text, terms) : text)}
      </ReactMarkdown>
      {open && openTerm && (
        <TermCard t={openTerm} rect={open.rect} onClose={() => setOpen(null)} onEnter={cancelClose} onLeave={closeSoon} onAsk={onAsk} />
      )}
      {open && openEv && openSrc && (
        <EvidenceCard
          ev={openEv} source={openSrc} rect={open.rect}
          onClose={() => setOpen(null)} onEnter={cancelClose} onLeave={closeSoon}
        />
      )}
    </div>
  );
}
