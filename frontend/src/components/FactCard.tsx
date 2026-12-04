import { AlertTriangle, BadgeCheck, ChevronDown, Database, ExternalLink, Globe, Loader2, RefreshCw, Check } from "lucide-react";
import { useEffect, useState } from "react";
import { getFacts, type Fact, type FactCardResult } from "../lib/api";

// cards survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, FactCardResult>();
const SHOW = 7;

/** "nvidia/nemotron-3.5-rerank-8b" -> "Nemotron 3.5 Rerank 8B" */
const modelName = (m: string | null) =>
  m ? m.split("/").pop()!.split("-").map((w) => (/^\d+b$/i.test(w) ? w.toUpperCase() : w[0].toUpperCase() + w.slice(1))).join(" ") : "";

function CheckBadge({ f }: { f: Fact }) {
  if (!f.check) return null;
  return f.check.status === "match" ? (
    <span className="inline-flex items-center gap-1 rounded-full border border-nv/40 bg-nv/10 px-1.5 py-px text-[10.5px] font-medium text-nv"
      title="The answer gives the same value">
      <Check size={10} /> Answer matches
    </span>
  ) : (
    <span className="inline-flex items-center gap-1 rounded-full border border-amber-500/50 bg-amber-500/10 px-1.5 py-px text-[10.5px] font-medium text-amber-300"
      title="The answer gives a different value. Check the reference before you rely on either.">
      <AlertTriangle size={10} /> Answer says {f.check.answer_says}
    </span>
  );
}

function Row({ f }: { f: Fact }) {
  return (
    <div className={`grid grid-cols-[7.5rem_1fr] gap-3 py-2 sm:grid-cols-[9rem_1fr] ${f.check?.status === "differs" ? "rounded-md bg-amber-500/[0.06] px-2 -mx-2" : ""}`}>
      <dt className="pt-px text-[12.5px] text-muted">{f.label}</dt>
      <dd className="min-w-0 text-[13.5px] leading-snug">
        <span>
          {f.values.map((v, i) => (
            <span key={i}>
              {i > 0 && ", "}
              {v.url ? <a href={v.url} target="_blank" rel="noreferrer" className="hover:text-nv hover:underline underline-offset-2">{v.text}</a> : v.text}
            </span>
          ))}
          {f.more > 0 && <span className="text-muted"> +{f.more} more</span>}
        </span>
        {f.as_of && <span className="ms-1.5 text-[11px] text-muted">as of {f.as_of}</span>}
        <span className="mt-1 flex flex-wrap items-center gap-x-2 gap-y-1">
          {f.ref ? (
            <a href={f.ref.url} target="_blank" rel="noreferrer" title="The reference Wikidata gives for this statement"
              className="inline-flex max-w-full items-center gap-1 text-[11px] text-muted hover:text-text">
              <BadgeCheck size={11} className="shrink-0 text-nv/80" /> <span className="truncate">{f.ref.label}</span>
            </a>
          ) : (
            <span className="text-[11px] text-muted/70" title="Wikidata gives no reference for this statement">no reference</span>
          )}
          <CheckBadge f={f} />
        </span>
      </dd>
    </div>
  );
}

/** Wikidata infobox for the entity the answer is about, with references, "as of" dates and an answer check. */
export default function FactCard({ turnId, threadId }: { turnId?: number; threadId: string | null }) {
  const [res, setRes] = useState<FactCardResult | null>(turnId != null ? memo.get(turnId) ?? null : null);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  const [all, setAll] = useState(false);

  const load = async (refresh = false) => {
    if (turnId == null || !threadId) return;
    setLoading(true);
    setErr("");
    try {
      const r = await getFacts({ turn_id: turnId, thread_id: threadId, refresh });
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

  if (turnId == null || !threadId) return null;
  if (loading && !res) {
    return (
      <div className="mt-6 flex items-center gap-2 rounded-xl border border-line bg-panel/60 p-3.5 text-xs text-muted">
        <Loader2 size={13} className="animate-spin text-nv" /> Looking up the fact card on Wikidata…
      </div>
    );
  }
  if (err) {
    return (
      <div className="mt-6 flex items-center gap-2 text-xs text-muted">
        <Database size={13} /> Fact card unavailable: {err}
        <button onClick={() => load(true)} className="inline-flex items-center gap-1 underline underline-offset-2 hover:text-text"><RefreshCw size={11} /> Retry</button>
      </div>
    );
  }
  if (!res?.entity || res.facts.length < 2) return null;     // not about one specific thing: no card

  const e = res.entity;
  const facts = all ? res.facts : res.facts.slice(0, SHOW);
  const c = res.check;
  const pb = res.picked_by;

  return (
    <section aria-label={`Fact card: ${e.label}`} className="mt-7 overflow-hidden rounded-2xl border border-line bg-panel/60">
      <header className="flex gap-3.5 border-b border-line p-4">
        {e.image && (
          <a href={e.image_page ?? e.image} target="_blank" rel="noreferrer" className="shrink-0">
            <img src={e.image} alt={e.label} loading="lazy"
              className="h-16 w-16 rounded-lg border border-line bg-white/90 object-contain sm:h-20 sm:w-20"
              onError={(ev) => ((ev.currentTarget.parentElement as HTMLElement).style.display = "none")} />
          </a>
        )}
        <div className="min-w-0 flex-1">
          <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-nv">
            <Database size={12} /> Fact card
          </div>
          <h3 className="mt-0.5 font-display text-lg font-semibold leading-tight">{e.label}</h3>
          {e.description && <p className="mt-0.5 text-[13px] text-muted first-letter:uppercase">{e.description}</p>}
          <div className="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11.5px] text-muted">
            <a href={e.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-text">Wikidata {e.id} <ExternalLink size={10} /></a>
            {e.wikipedia && <a href={e.wikipedia} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-text">Wikipedia <ExternalLink size={10} /></a>}
            {e.website && <a href={e.website} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:text-text"><Globe size={10} /> Official website</a>}
          </div>
        </div>
      </header>

      {c && c.checked > 0 && (
        <div className={`flex flex-wrap items-center gap-x-3 gap-y-1 border-b border-line px-4 py-2.5 text-[12.5px] ${c.differs ? "bg-amber-500/[0.06]" : "bg-nv/[0.05]"}`}>
          {c.differs ? <AlertTriangle size={14} className="text-amber-300" /> : <BadgeCheck size={14} className="text-nv" />}
          <span className={c.differs ? "text-amber-200" : "text-text"}>
            {c.differs
              ? `The answer differs from Wikidata on ${c.differs} fact${c.differs > 1 ? "s" : ""}`
              : `The answer matches Wikidata on ${c.match} fact${c.match > 1 ? "s" : ""}`}
          </span>
          {c.differs > 0 && c.match > 0 && <span className="text-muted">· matches on {c.match}</span>}
        </div>
      )}

      <dl className="divide-y divide-line/60 px-4">
        {facts.map((f) => <Row key={f.pid} f={f} />)}
      </dl>
      {res.facts.length > SHOW && (
        <button onClick={() => setAll(!all)} aria-expanded={all}
          className="flex w-full items-center justify-center gap-1 border-t border-line py-2 text-xs text-muted hover:text-text">
          {all ? "Show fewer" : `Show all ${res.facts.length} facts`} <ChevronDown size={13} className={all ? "rotate-180" : ""} />
        </button>
      )}

      <footer className="border-t border-line px-4 py-2.5 text-[11px] leading-relaxed text-muted">
        Structured data from Wikidata (CC0) · {res.referenced ?? 0} of {res.facts.length} facts carry a reference
        {pb && (pb.mode === "nvidia"
          ? <> · entity matched by NVIDIA {modelName(pb.model)} from {pb.candidates.length} candidates</>
          : <> · entity matched by word overlap{pb.candidates.length > 1 ? " (NVIDIA reranker unavailable)" : ""}</>)}
        {res.check && res.check.checked === 0 && <> · the answer gives no dates or figures to check</>}
      </footer>
    </section>
  );
}
