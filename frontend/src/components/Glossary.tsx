import { BookA, ChevronDown, ExternalLink, Loader2, MessageCircleQuestion, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import { getGlossary, type GlossaryResult, type GlossaryTerm } from "../lib/api";

// lists survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, GlossaryResult>();
const SHOW = 4;

/** "nvidia/nemotron-3.5-rerank-8b" -> "Nemotron 3.5 Rerank 8B" */
export const modelName = (m: string | null) =>
  m ? m.split("/").pop()!.split("-").map((w) => (/^\d+b$/i.test(w) ? w.toUpperCase() : w[0].toUpperCase() + w.slice(1))).join(" ") : "";

/** "GPU" explained by the "Graphics processing unit" page: show both names. */
export const sameName = (t: GlossaryTerm) =>
  t.term.toLowerCase() === t.title.replace(/\s*\(.*?\)\s*$/, "").toLowerCase();

function TermItem({ t, onAsk }: { t: GlossaryTerm; onAsk?: (q: string) => void }) {
  return (
    <li className="flex gap-3 rounded-xl border border-line bg-ink/40 p-3.5">
      {t.thumb && (
        <img src={t.thumb} alt="" loading="lazy" className="mt-0.5 h-11 w-11 shrink-0 rounded-lg border border-line bg-white/90 object-cover"
          onError={(ev) => (ev.currentTarget.style.display = "none")} />
      )}
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-baseline gap-x-2">
          <h4 className="font-semibold leading-snug">{t.term}</h4>
          {!sameName(t) && <span className="text-xs text-muted">{t.title}</span>}
        </div>
        {t.description && <p className="text-[11.5px] text-muted first-letter:uppercase">{t.description}</p>}
        <p className="mt-1.5 text-[13.5px] leading-relaxed text-text/90">{t.definition}</p>
        <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11.5px] text-muted">
          <a href={t.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-text">
            Wikipedia <ExternalLink size={10} />
          </a>
          {onAsk && (
            <button onClick={() => onAsk(`What is ${t.title.replace(/\s*\(.*?\)\s*$/, "")}?`)}
              className="inline-flex items-center gap-1 hover:text-nv">
              <MessageCircleQuestion size={11} /> Ask about it
            </button>
          )}
          {t.field && <span className="rounded-full bg-panel px-1.5 py-px">{t.field}</span>}
        </div>
      </div>
    </li>
  );
}

/** Key terms: the specialist words in the answer, each defined by a quote from Wikipedia (not the model's memory). */
export default function Glossary({ turnId, threadId, onTerms, onAsk }: {
  turnId?: number; threadId: string | null; onTerms?: (terms: GlossaryTerm[]) => void; onAsk?: (q: string) => void;
}) {
  const [res, setRes] = useState<GlossaryResult | null>(turnId != null ? memo.get(turnId) ?? null : null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [all, setAll] = useState(false);

  const load = async (refresh = false) => {
    if (turnId == null || !threadId) return;
    setLoading(true);
    setErr("");
    try {
      const r = await getGlossary({ turn_id: turnId, thread_id: threadId, refresh });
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

  useEffect(() => {
    if (res) onTerms?.(res.terms);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [res]);

  if (turnId == null || !threadId) return null;
  if (loading && !res) {
    return (
      <div className="mt-6 flex items-center gap-2 rounded-xl border border-line bg-panel/60 p-3.5 text-xs text-muted">
        <Loader2 size={13} className="animate-spin text-nv" /> Finding the key terms and their Wikipedia definitions…
      </div>
    );
  }
  if (err) {
    return (
      <div className="mt-6 flex items-center gap-2 text-xs text-muted">
        <BookA size={13} /> Key terms unavailable: {err}
        <button onClick={() => load(true)} className="inline-flex items-center gap-1 underline underline-offset-2 hover:text-text"><RefreshCw size={11} /> Retry</button>
      </div>
    );
  }
  if (!res || !res.terms.length) return null;      // nothing to explain: no panel

  const terms = all ? res.terms : res.terms.slice(0, SHOW);

  return (
    <section aria-label="Key terms" className="mt-7 overflow-hidden rounded-2xl border border-line bg-panel/60">
      <header className="flex flex-wrap items-center gap-x-3 gap-y-1 border-b border-line px-4 py-3">
        <span className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-nv">
          <BookA size={13} /> Key terms
        </span>
        <span className="text-[12.5px] text-muted">
          {res.terms.length} term{res.terms.length > 1 ? "s" : ""} in this answer, explained in Wikipedia's own words.
          <span className="hidden sm:inline"> Underlined words in the answer open the same card.</span>
        </span>
      </header>
      <ul className="grid gap-2.5 p-3 sm:grid-cols-2">
        {terms.map((t) => <TermItem key={t.n} t={t} onAsk={onAsk} />)}
      </ul>
      {res.terms.length > SHOW && (
        <button onClick={() => setAll(!all)} aria-expanded={all}
          className="flex w-full items-center justify-center gap-1 border-t border-line py-2 text-xs text-muted hover:text-text">
          {all ? "Show fewer" : `Show all ${res.terms.length} terms`} <ChevronDown size={13} className={all ? "rotate-180" : ""} />
        </button>
      )}
      <footer className="border-t border-line px-4 py-2.5 text-[11px] leading-relaxed text-muted">
        {res.mode === "nvidia"
          ? <>Terms picked by NVIDIA {modelName(res.model)}{res.dropped > 0 && <> ({res.dropped} not found in the answer, removed)</>}</>
          : <>{res.note}</>}
        {res.rerank && <> · right Wikipedia page chosen by NVIDIA {modelName(res.rerank)}</>}
        {" "}· definitions are the opening sentences of Wikipedia articles (CC BY-SA), not written by the AI
      </footer>
    </section>
  );
}
