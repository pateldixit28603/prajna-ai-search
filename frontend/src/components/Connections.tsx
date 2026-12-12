import { AlertTriangle, ArrowRight, CheckCircle2, ExternalLink, Info, Loader2, RefreshCw, Waypoints, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { getConnections, type ConnLink, type ConnNode, type ConnectionsResult, type Turn } from "../lib/api";

// graphs survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, ConnectionsResult>();

/** "nvidia/nemotron-3.5-bolt-e4b" -> "Nemotron 3.5 Bolt" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b-a\d+b$|-e\d+b$/i, "").replace(/-(\d+)b$/i, "-$1B").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const base = (t: string) => t.replace(/\s*\(.*?\)\s*$/, "").replace(/,\s.*$/, "");
const clip = (t: string, n: number) => (t.length > n ? t.slice(0, n - 1) + "…" : t);

type Sel = { kind: "node"; qid: string } | { kind: "link"; n: number } | null;

function useNarrow() {
  const [narrow, setNarrow] = useState(() => typeof window !== "undefined" && window.innerWidth < 640);
  useEffect(() => {
    const on = () => setNarrow(window.innerWidth < 640);
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);
  return narrow;
}

/** Hub (most links) in the middle when it has 2+ links; everything else on a ring, in answer order. */
function layout(nodes: ConnNode[], W: number, H: number) {
  const pos = new Map<string, { x: number; y: number; hub: boolean }>();
  const hub = [...nodes].sort((a, b) => b.degree - a.degree || a.n - b.n)[0];
  const center = hub && hub.degree >= 2 && nodes.length > 2;
  const ring = nodes.filter((n) => !(center && n.qid === hub.qid));
  const rx = W / 2 - 70, ry = H / 2 - 48;
  if (center) pos.set(hub.qid, { x: W / 2, y: H / 2, hub: true });
  ring.forEach((n, i) => {
    const a = -Math.PI / 2 + (2 * Math.PI * i) / Math.max(1, ring.length) + (ring.length === 2 && !center ? Math.PI / 2 : 0);
    pos.set(n.qid, { x: W / 2 + rx * Math.cos(a), y: H / 2 + ry * Math.sin(a), hub: false });
  });
  return pos;
}

function Graph({ res, sel, setSel, narrow }: { res: ConnectionsResult; sel: Sel; setSel: (s: Sel) => void; narrow: boolean }) {
  const W = narrow ? 420 : 720, H = narrow ? 400 : 400;
  const pos = useMemo(() => layout(res.nodes, W, H), [res, W, H]);
  // one drawn line per pair of things; its label lists every link between them
  const pairs = useMemo(() => {
    const m = new Map<string, { a: string; b: string; links: ConnLink[] }>();
    for (const l of res.links) {
      const key = [l.from, l.to].sort().join("|");
      if (!m.has(key)) m.set(key, { a: l.from, b: l.to, links: [] });
      m.get(key)!.links.push(l);
    }
    return [...m.values()];
  }, [res]);
  const on = (l: ConnLink) =>
    !sel || (sel.kind === "link" ? sel.n === l.n : l.from === sel.qid || l.to === sel.qid);
  const nodeOn = (q: string) =>
    !sel || (sel.kind === "node" ? sel.qid === q || res.links.some((l) => on(l) && (l.from === q || l.to === q))
      : res.links.some((l) => l.n === sel.n && (l.from === q || l.to === q)));
  const R = narrow ? 20 : 24;

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="block h-auto w-full select-none" role="img"
      aria-label={`Graph of ${res.links.length} links between ${res.nodes.length} things in this answer`}>
      <defs>
        <marker id="conn-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--color-nv)" />
        </marker>
        <marker id="conn-arrow-dim" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" fill="var(--color-line)" />
        </marker>
      </defs>
      {pairs.map((p) => {
        const A = pos.get(p.a), B = pos.get(p.b);
        if (!A || !B) return null;
        const dx = B.x - A.x, dy = B.y - A.y, d = Math.hypot(dx, dy) || 1;
        const ra = (A.hub ? R + 8 : R) + 3, rb = (B.hub ? R + 8 : R) + 5;
        const x1 = A.x + (dx / d) * ra, y1 = A.y + (dy / d) * ra, x2 = B.x - (dx / d) * rb, y2 = B.y - (dy / d) * rb;
        const lit = p.links.some(on);
        const fwd = p.links.some((l) => l.from === p.a), back = p.links.some((l) => l.from === p.b);
        const label = [...new Set(p.links.map((l) => l.label))].join(" · ");
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
        const showLabel = lit && (!!sel || res.links.length <= 8);
        const stated = p.links.some((l) => l.in_answer);
        return (
          <g key={p.a + p.b} className="cursor-pointer" onClick={() => setSel({ kind: "link", n: p.links[0].n })}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="transparent" strokeWidth={14} />
            <line x1={x1} y1={y1} x2={x2} y2={y2}
              stroke={lit ? "var(--color-nv)" : "var(--color-line)"} strokeWidth={lit && sel ? 2.4 : 1.6}
              strokeDasharray={stated ? undefined : "5 4"} opacity={lit ? 0.95 : 0.5}
              markerEnd={fwd ? `url(#${lit ? "conn-arrow" : "conn-arrow-dim"})` : undefined}
              markerStart={back ? `url(#${lit ? "conn-arrow" : "conn-arrow-dim"})` : undefined} />
            {showLabel && (
              <g transform={`translate(${mx},${my})`}>
                <rect x={-Math.min(label.length, 30) * 3.2 - 6} y={-9} width={Math.min(label.length, 30) * 6.4 + 12} height={18} rx={9}
                  fill="var(--color-panel)" stroke="var(--color-line)" />
                <text textAnchor="middle" dy="4" fontSize="11" fill="var(--color-text)">{clip(label, 30)}</text>
              </g>
            )}
          </g>
        );
      })}
      {res.nodes.map((n) => {
        const p = pos.get(n.qid)!;
        const r = p.hub ? R + 8 : R;
        const lit = nodeOn(n.qid);
        const picked = sel?.kind === "node" && sel.qid === n.qid;
        return (
          <g key={n.qid} transform={`translate(${p.x},${p.y})`} className="cursor-pointer" opacity={lit ? 1 : 0.35}
            onClick={() => setSel(picked ? null : { kind: "node", qid: n.qid })}
            role="button" aria-label={`${n.title}: ${n.degree} link${n.degree === 1 ? "" : "s"}`}>
            <circle r={r + (picked ? 5 : 0)} fill={p.hub ? "var(--color-nv-soft)" : "var(--color-panel)"}
              stroke={n.degree ? "var(--color-nv)" : "var(--color-line)"} strokeWidth={picked ? 3 : 2} />
            <text textAnchor="middle" dy="5" fontSize={p.hub ? 15 : 13} fontWeight={700}
              fill={n.degree ? "var(--color-nv)" : "var(--color-muted)"} className="font-mono">{n.n}</text>
            <text textAnchor="middle" y={!p.hub && p.y < H / 2 - 5 ? -(r + 8) : r + 15} fontSize={narrow ? 12 : 12.5} fontWeight={600} fill="var(--color-text)"
              stroke="var(--color-ink)" strokeWidth={3} paintOrder="stroke">{clip(base(n.title), narrow ? 16 : 22)}</text>
          </g>
        );
      })}
    </svg>
  );
}

function LinkItem({ l, res, turn, active, onSelect }: {
  l: ConnLink; res: ConnectionsResult; turn: Turn; active: boolean; onSelect: () => void;
}) {
  const node = (q: string) => res.nodes.find((n) => n.qid === q)!;
  const a = node(l.from), b = node(l.to);
  return (
    <li className={`rounded-2xl border p-3.5 transition ${active ? "border-nv/70 bg-nv-soft" : "border-line bg-panel/60 hover:border-nv/40"}`}>
      <button onClick={onSelect} className="flex w-full flex-wrap items-center gap-x-2 gap-y-1 text-start">
        <span className="font-semibold leading-snug">{base(a.title)}</span>
        <span className="inline-flex items-center gap-1 rounded-full border border-nv/40 px-2 py-0.5 text-[12px] text-nv">
          {l.label} <ArrowRight size={12} />
        </span>
        <span className="font-semibold leading-snug">{base(b.title)}</span>
        {l.when && <span className="rounded-full bg-panel-2 px-2 py-0.5 font-mono text-[11px] text-muted">{l.when}</span>}
      </button>
      {l.in_answer ? (
        <div className="mt-2">
          <p className="flex items-center gap-1 text-[11px] font-medium text-nv"><CheckCircle2 size={12} /> The answer says this too</p>
          <p dir="auto" className="mt-1 border-s-2 border-nv/50 ps-2.5 text-[13px] leading-snug text-text/80">
            {l.in_answer.text}
            {l.in_answer.cites.map((c) => {
              const s = turn.sources.find((x) => x.n === c);
              return s ? <a key={c} href={s.url} target="_blank" rel="noreferrer" title={s.title} className="cite">{c}</a>
                : <span key={c} className="cite">{c}</span>;
            })}
          </p>
        </div>
      ) : (
        <p className="mt-2 flex items-center gap-1 text-[12px] text-muted"><Info size={12} /> Extra context from Wikidata: no single sentence of the answer names both</p>
      )}
      <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-muted">
        <a href={l.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">Wikidata statement {l.pid} <ExternalLink size={10} /></a>
        <a href={a.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">{clip(base(a.title), 24)} <ExternalLink size={10} /></a>
        <a href={b.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">{clip(base(b.title), 24)} <ExternalLink size={10} /></a>
      </div>
    </li>
  );
}

/** Connections: the people, organisations and places an answer names, linked by Wikidata's own statements. */
export default function Connections({ turn, threadId, onAsk }: { turn: Turn; threadId: string | null; onAsk?: (q: string) => void }) {
  const id = turn.turnId;
  const [res, setRes] = useState<ConnectionsResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [sel, setSel] = useState<Sel>(null);
  const narrow = useNarrow();

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getConnections({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
      setSel(null);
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to connect." : "Connections are ready when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Nemotron is finding the people, places and organisations in this answer, and Prajna is checking Wikidata for links between them…</p>
        <div className="shimmer h-72 rounded-2xl" />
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

  const k = res.links.length;
  const selNode = sel?.kind === "node" ? res.nodes.find((n) => n.qid === sel.qid) : undefined;
  const shown = res.links.filter((l) => !sel || (sel.kind === "node" ? l.from === sel.qid || l.to === sel.qid : true));
  const unlinked = res.nodes.filter((n) => !n.degree);
  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Waypoints size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {k ? `${k} link${k === 1 ? "" : "s"} between ${res.nodes.length} things in this answer` : "No connections to show"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              {res.mode === "nvidia" ? <>names found by <span className="text-nv">{short(res.model)}</span></> : "names found with text rules"}
              {" "}· every link is a Wikidata statement, not written by the AI
              {res.link_rerank && <> · ordered by relevance to your question with <span className="text-nv">{short(res.rerank)}</span></>}
              {k > 0 && <> · {res.stated} of {k} also stated in the answer</>}
              {res.dropped > 0 && <> · {res.dropped} name{res.dropped === 1 ? "" : "s"} not in the answer removed</>}
            </p>
          </div>
          <button onClick={() => load(true)} disabled={loading}
            className="flex shrink-0 items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
            <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> {res.mode === "nvidia" ? "Check again" : "Retry with NVIDIA"}
          </button>
        </div>
        {res.note && <p className="mt-3 text-xs text-amber-300/90">{res.note}</p>}
        {res.warnings.length > 0 && <p className="mt-2 text-xs text-muted">Some lookups failed: {res.warnings.join(", ")}. Try again in a moment.</p>}
        {error && <p className="mt-2 text-xs text-red-400">{error}</p>}
      </section>

      {res.nodes.length > 1 && (
        <div className="mt-4 rounded-2xl border border-line bg-ink/40 p-2">
          <Graph res={res} sel={sel} setSel={setSel} narrow={narrow} />
          <p className="px-2 pb-1 text-[11px] text-muted">
            Tap a circle to see its links, or a line to see one link. Solid lines: the answer says it too · dashed: extra context from Wikidata.
          </p>
        </div>
      )}

      {sel && (
        <div className="mt-4 flex flex-wrap items-center gap-2 text-sm">
          {selNode ? (
            <>
              <span className="font-medium">{selNode.title}</span>
              {selNode.description && <span className="text-xs text-muted first-letter:uppercase">{selNode.description}</span>}
              <a href={selNode.wikidata} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 text-xs text-muted hover:text-nv">Wikidata <ExternalLink size={10} /></a>
              {onAsk && <button onClick={() => onAsk(`Who or what is ${base(selNode.title)}?`)} className="text-xs text-nv hover:underline">Ask about it</button>}
            </>
          ) : <span className="text-xs text-muted">One link selected</span>}
          <button onClick={() => setSel(null)} className="ms-auto flex items-center gap-1 rounded-lg border border-line px-2 py-0.5 text-xs text-muted hover:text-text">
            <X size={12} /> Show all
          </button>
        </div>
      )}

      {k > 0 && (
        <ol className="mt-4 grid gap-3 md:grid-cols-2">
          {shown.map((l) => (
            <LinkItem key={l.n} l={l} res={res} turn={turn} active={sel?.kind === "link" && sel.n === l.n}
              onSelect={() => setSel(sel?.kind === "link" && sel.n === l.n ? null : { kind: "link", n: l.n })} />
          ))}
        </ol>
      )}

      {unlinked.length > 0 && k > 0 && (
        <p className="mt-4 text-xs text-muted">
          No direct Wikidata link to the others: {unlinked.map((n) => base(n.title)).join(", ")}.
        </p>
      )}
      <p className="mt-4 text-[11px] text-muted">
        A thing is shown only if the answer really names it. The links come from Wikidata, the structured database behind Wikipedia,
        with their dates; the AI only finds the names. {res.attribution}
      </p>
    </div>
  );
}
