import { AlertTriangle, BadgeCheck, CircleSlash, CornerDownRight, FileSearch, Globe, Loader2, Quote, Send, X } from "lucide-react";
import { useState } from "react";
import { askSources, type AskSourcesResult, type Source, type Turn } from "../lib/api";

// follow-ups survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, AskSourcesResult[]>();

function Verdict({ r }: { r: AskSourcesResult }) {
  if (r.verdict === "answered") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-nv/40 bg-nv/10 px-2 py-0.5 text-[11px] font-medium text-nv">
        <BadgeCheck size={11} /> Answered from the sources
      </span>
    );
  }
  if (r.verdict === "partial") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-amber-500/50 bg-amber-500/10 px-2 py-0.5 text-[11px] font-medium text-amber-300">
        <AlertTriangle size={11} /> Partly in the sources
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full border border-line bg-bg px-2 py-0.5 text-[11px] font-medium text-muted">
      <CircleSlash size={11} /> These sources don't say
    </span>
  );
}

function Cite({ n, sources }: { n: number; sources: Source[] }) {
  const s = sources.find((x) => x.n === n);
  return s ? (
    <a href={s.url} target="_blank" rel="noreferrer" title={s.title}
      className="ms-0.5 inline-flex h-[18px] min-w-[18px] items-center justify-center rounded bg-nv-soft px-1 align-text-top font-mono text-[10.5px] text-nv hover:bg-nv hover:text-white">
      {n}
    </a>
  ) : null;
}

function Result({ r, sources, onAsk }: { r: AskSourcesResult; sources: Source[]; onAsk: (q: string) => void }) {
  const [showRemoved, setShowRemoved] = useState(false);
  const facts = r.sentences.filter((s) => s.status !== "gap");
  const engine = [r.model_name, r.rerank ? "Rerank 8B" : null].filter(Boolean).join(" + ");
  return (
    <li className="py-4 first:pt-3">
      <p dir="auto" className="flex items-start gap-2 text-[14.5px] font-medium">
        <CornerDownRight size={15} className="mt-0.5 shrink-0 text-muted" /> {r.question}
      </p>
      <div className="mt-2 ps-6">
        <Verdict r={r} />
        {facts.length > 0 && (
          <ul className="mt-2.5 space-y-3">
            {r.sentences.map((s, i) => s.status === "gap" ? (
              <li key={i} dir="auto" className="text-[13.5px] italic text-muted">{s.text}</li>
            ) : (
              <li key={i}>
                <p dir="auto" className="text-[14.5px] leading-relaxed">
                  {s.text}{s.cites.map((n) => <Cite key={n} n={n} sources={sources} />)}
                  {s.status === "partial" && (
                    <span className="ms-1.5 rounded bg-amber-500/10 px-1 py-px text-[10.5px] text-amber-300" title="Only some of this sentence's words are in its source: read the quote">
                      partly matches its source
                    </span>
                  )}
                </p>
                {s.quote && (
                  <p dir="auto" className="mt-1 flex gap-1.5 border-s-2 border-nv/40 ps-2.5 text-[12.5px] leading-snug text-muted">
                    <Quote size={11} className="mt-0.5 shrink-0 text-nv/70" />
                    <span><span className="font-medium text-text/80">Source [{s.n}]:</span> “{s.quote}”</span>
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
        {r.verdict === "not_found" && (
          <div className="mt-2.5 text-[13.5px] text-muted">
            <p>None of the {r.read.sources} sources of this answer covers this, so Prajna won't guess.</p>
            <button onClick={() => onAsk(r.question)}
              className="mt-2 inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv transition hover:border-nv">
              <Globe size={12} /> Search the web for it
            </button>
          </div>
        )}
        {r.verdict === "partial" && (
          <button onClick={() => onAsk(r.question)}
            className="mt-2.5 inline-flex items-center gap-1.5 text-xs text-muted underline-offset-2 hover:text-text hover:underline">
            <Globe size={12} /> Search the web for the rest
          </button>
        )}
        <p className="mt-3 flex flex-wrap items-center gap-x-2 gap-y-1 text-[11.5px] text-muted">
          <span>Read {r.read.sources} sources · {r.read.chunks} passages</span>
          {engine && <span>· {engine}</span>}
          {!r.model && <span>· quoted, no model</span>}
          <span>· {r.seconds.toFixed(1)}s</span>
          {r.removed.length > 0 && (
            <button onClick={() => setShowRemoved((v) => !v)} className="underline underline-offset-2 hover:text-text">
              · removed {r.removed.length} sentence{r.removed.length > 1 ? "s" : ""} its source doesn't back
            </button>
          )}
        </p>
        {showRemoved && (
          <ul className="mt-2 space-y-1.5 rounded-lg border border-line bg-bg/60 p-2.5 text-[12px]">
            {r.removed.map((x, i) => (
              <li key={i} dir="auto" className="text-muted">
                <span className="line-through decoration-muted/60">{x.text}</span>
                <span className="ms-1.5 text-amber-300/90">({x.reason})</span>
              </li>
            ))}
          </ul>
        )}
        {r.warnings.length > 0 && (
          <p className="mt-1.5 flex items-start gap-1 text-[11.5px] text-amber-300/90"><AlertTriangle size={11} className="mt-0.5 shrink-0" /> {r.warnings.join(" · ")}</p>
        )}
      </div>
    </li>
  );
}

/** Ask these sources: follow-ups answered only from the sources this answer already found, or "they don't say". */
export default function AskSources({ turn, threadId, onAsk }: { turn: Turn; threadId: string | null; onAsk: (q: string) => void }) {
  const id = turn.turnId;
  const [items, setItems] = useState<AskSourcesResult[]>(id != null ? memo.get(id) ?? [] : []);
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState("");
  const [err, setErr] = useState("");
  if (id == null || !threadId || turn.sources.length === 0) return null;

  const ask = async (question: string) => {
    const text = question.trim();
    if (text.length < 2 || busy) return;
    setBusy(text);
    setErr("");
    try {
      const r = await askSources({ turn_id: id, thread_id: threadId, question: text });
      const next = [r, ...items.filter((x) => x.question.toLowerCase() !== r.question.toLowerCase())].slice(0, 6);
      memo.set(id, next);
      setItems(next);
      setQ("");
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy("");
    }
  };

  const tries = turn.followups.slice(0, 2);
  return (
    <section aria-label="Ask these sources" className="mt-7 rounded-2xl border border-line bg-panel/60 p-4">
      <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-nv">
        <FileSearch size={12} /> Ask these sources
      </div>
      <p className="mt-1 text-[13px] text-muted">
        A follow-up answered only from the {turn.sources.length} source{turn.sources.length > 1 ? "s" : ""} above: no new search, a quote under every sentence, and a plain "they don't say" when they don't. NVIDIA Rerank 8B picks the passages, Nemotron answers from them.
      </p>
      <form className="mt-3 flex items-center gap-2" onSubmit={(e) => { e.preventDefault(); ask(q); }}>
        <div className="relative min-w-0 flex-1">
          <input value={q} onChange={(e) => setQ(e.target.value)} maxLength={300} dir="auto" aria-label="Question for these sources"
            placeholder="Ask these sources…"
            className="w-full rounded-xl border border-line bg-bg px-3.5 py-2.5 pe-8 text-[14px] outline-none transition placeholder:text-muted/70 focus:border-nv/60" />
          {q && (
            <button type="button" onClick={() => setQ("")} aria-label="Clear" className="absolute end-2.5 top-1/2 -translate-y-1/2 text-muted hover:text-text">
              <X size={14} />
            </button>
          )}
        </div>
        <button type="submit" disabled={!!busy || q.trim().length < 2}
          className="inline-flex shrink-0 items-center gap-1.5 rounded-xl bg-nv px-3.5 py-2.5 text-[13px] font-medium text-white transition hover:brightness-110 disabled:opacity-50">
          {busy ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />} Ask
        </button>
      </form>
      {tries.length > 0 && items.length === 0 && !busy && (
        <div className="mt-2.5 flex flex-wrap items-center gap-1.5 text-xs text-muted">
          Try:
          {tries.map((t) => (
            <button key={t} dir="auto" onClick={() => { setQ(t); ask(t); }}
              className="rounded-full border border-line px-2.5 py-1 text-left transition hover:border-nv/50 hover:text-text">{t}</button>
          ))}
        </div>
      )}
      {busy && (
        <p className="mt-3 flex items-center gap-2 text-xs text-muted">
          <Loader2 size={13} className="animate-spin text-nv" /> Reading the {turn.sources.length} sources for “{busy}”…
        </p>
      )}
      {err && <p className="mt-3 flex items-center gap-1.5 text-xs text-amber-300/90"><AlertTriangle size={12} /> {err}</p>}
      {items.length > 0 && (
        <ul className="mt-2 divide-y divide-line">
          {items.map((r) => <Result key={r.question} r={r} sources={turn.sources} onAsk={onAsk} />)}
        </ul>
      )}
    </section>
  );
}
