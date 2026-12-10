import { AlertTriangle, Check, Copy, ExternalLink, Loader2, Network, RefreshCw, X } from "lucide-react";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { getMindMap, type MindMapBranch, type MindMapResult, type Turn } from "../lib/api";

// maps survive tab switches within the session (the server also caches the map on the answer)
const memo = new Map<number, MindMapResult>();

/** "nvidia/nemotron-3.5-lightning-30b-a3b" -> "Nemotron 3.5 Lightning" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

// one hue per branch; readable on the light and the dark theme
const HUES = ["#76b900", "#3b82f6", "#a855f7", "#f59e0b", "#ec4899"];
const WIDE = 560;            // below this width the map becomes an outline

type Sel = { b: number; f: number } | null;
type Src = MindMapResult["sources"][number];

function Proof({ quote, source, color }: { quote: string; source?: Src; color: string }) {
  return (
    <div className="rounded-xl border border-line bg-panel/70 p-3 text-[13px]">
      {quote ? (
        <blockquote dir="auto" className="border-s-2 ps-3 text-text/80" style={{ borderColor: color }}>“{quote}”</blockquote>
      ) : (
        <p className="text-muted">This fact is the answer's own sentence that cites this source.</p>
      )}
      {source && (
        <a href={source.url} target="_blank" rel="noreferrer" className="group mt-2 flex items-center gap-1.5 text-[12px] text-muted">
          <span className="cite !m-0">{source.n}</span>
          <span className="truncate group-hover:text-nv">{source.title}</span>
          <ExternalLink size={11} className="shrink-0 opacity-60" />
          <span className="ms-auto shrink-0 truncate">{source.domain}</span>
        </a>
      )}
    </div>
  );
}

function Leaf({ text, cite, color, active, onClick, refFn }: {
  text: string; cite: number; color: string; active: boolean; onClick: () => void; refFn?: (el: HTMLElement | null) => void;
}) {
  return (
    <button ref={refFn} onClick={onClick} aria-pressed={active}
      className={`group flex w-full items-start gap-2 rounded-xl border bg-panel px-3 py-2 text-start text-[13px] leading-snug shadow-sm transition hover:-translate-y-px ${
        active ? "text-text" : "border-line text-text/90"}`}
      style={active ? { borderColor: color, boxShadow: `0 0 0 3px color-mix(in srgb, ${color} 22%, transparent)` } : undefined}>
      <span dir="auto" className="min-w-0 flex-1">{text}</span>
      <span className="cite !m-0 shrink-0" aria-label={`source ${cite}`}>{cite}</span>
    </button>
  );
}

function BranchNode({ b, color, refFn }: { b: MindMapBranch; color: string; refFn?: (el: HTMLElement | null) => void }) {
  return (
    <div ref={refFn} className="w-[8.5rem] shrink-0 rounded-xl border-2 px-3 py-2 text-center"
      style={{ borderColor: color, background: `color-mix(in srgb, ${color} 12%, var(--color-panel))` }}
      title={b.relevance != null ? `Relevance to your question: ${b.relevance}/100 (NVIDIA Rerank 8B)` : undefined}>
      <p dir="auto" className="text-[13px] font-semibold leading-tight">{b.label}</p>
      {b.relevance != null && (
        <span className="mx-auto mt-1.5 block h-1 w-14 overflow-hidden rounded-full bg-line" aria-hidden>
          <span className="block h-full rounded-full" style={{ width: `${Math.max(8, b.relevance)}%`, background: color }} />
        </span>
      )}
    </div>
  );
}

type Path = { d: string; color: string; w: number; dim: boolean };

/** The wide layout: a left-to-right tree (topic → branches → facts), curves measured from the DOM. */
function Radial({ res, sel, setSel }: { res: MindMapResult; sel: Sel; setSel: (s: Sel) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const center = useRef<HTMLDivElement>(null);
  const bRefs = useRef<(HTMLElement | null)[]>([]);
  const fRefs = useRef<Record<string, HTMLElement | null>>({});
  const [paths, setPaths] = useState<Path[]>([]);
  const [size, setSize] = useState({ w: 0, h: 0 });
  const right = res.branches.map((_, i) => i);

  const measure = useCallback(() => {
    const root = box.current, c = center.current;
    if (!root || !c) return;
    const o = root.getBoundingClientRect();
    const r = (el: Element) => { const x = el.getBoundingClientRect(); return { l: x.left - o.left, r: x.right - o.left, y: x.top - o.top + x.height / 2 }; };
    const cr = r(c);
    const curve = (x1: number, y1: number, x2: number, y2: number) => {
      const k = (x2 - x1) * 0.5;
      return `M${x1},${y1} C${x1 + k},${y1} ${x2 - k},${y2} ${x2},${y2}`;
    };
    const out: Path[] = [];
    res.branches.forEach((b, i) => {
      const el = bRefs.current[i];
      if (!el) return;
      const onRight = true;
      const br = r(el);
      const color = HUES[i % HUES.length];
      const dimB = sel != null && sel.b !== i;
      out.push({ d: onRight ? curve(cr.r, cr.y, br.l, br.y) : curve(cr.l, cr.y, br.r, br.y), color, w: 2.5, dim: dimB });
      b.facts.forEach((_, j) => {
        const f = fRefs.current[`${i}-${j}`];
        if (!f) return;
        const fr = r(f);
        out.push({ d: onRight ? curve(br.r, br.y, fr.l, fr.y) : curve(br.l, br.y, fr.r, fr.y), color, w: 1.5,
          dim: sel != null && !(sel.b === i && sel.f === j) });
      });
    });
    setPaths(out);
    setSize({ w: o.width, h: o.height });
  }, [res, sel]);

  useLayoutEffect(() => {
    measure();
    const ro = new ResizeObserver(measure);
    if (box.current) ro.observe(box.current);
    return () => ro.disconnect();
  }, [measure]);

  const side = (ids: number[], onRight: boolean) => (
    <div className="flex min-w-0 flex-col justify-center gap-5">
      {ids.map((i) => {
        const b = res.branches[i];
        const color = HUES[i % HUES.length];
        return (
          <div key={i} className={`flex items-center gap-8 ${onRight ? "" : "flex-row-reverse"}`}>
            <BranchNode b={b} color={color} refFn={(el) => { bRefs.current[i] = el; }} />
            <div className="flex min-w-0 flex-1 flex-col gap-2">
              {b.facts.map((f, j) => (
                <Leaf key={j} text={f.text} cite={f.cite} color={color} active={sel?.b === i && sel?.f === j}
                  refFn={(el) => { fRefs.current[`${i}-${j}`] = el; }}
                  onClick={() => setSel(sel?.b === i && sel?.f === j ? null : { b: i, f: j })} />
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );

  return (
    <div ref={box} className="relative grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-10 py-2">
      <svg className="pointer-events-none absolute inset-0" width={size.w} height={size.h} aria-hidden>
        {paths.map((p, k) => (
          <path key={k} d={p.d} fill="none" stroke={p.color} strokeWidth={p.w} strokeLinecap="round"
            opacity={p.dim ? 0.22 : 0.75} style={{ transition: "opacity .2s" }} />
        ))}
      </svg>
      <div ref={center} className="relative z-10 max-w-[9.5rem] rounded-2xl border-2 border-nv bg-nv-soft px-4 py-3 text-center shadow-[0_0_0_6px_var(--color-nv-soft)]">
        <Network size={16} className="mx-auto mb-1 text-nv" />
        <p dir="auto" className="font-display text-[17px] font-semibold leading-tight">{res.center}</p>
      </div>
      {side(right, true)}
    </div>
  );
}

/** The narrow layout (phones): an outline with coloured rails, proof shown under the tapped fact. */
function Outline({ res, sel, setSel, src }: { res: MindMapResult; sel: Sel; setSel: (s: Sel) => void; src: (n: number) => Src | undefined }) {
  return (
    <div>
      <div className="mx-auto w-fit max-w-full rounded-2xl border-2 border-nv bg-nv-soft px-4 py-2.5 text-center">
        <p dir="auto" className="flex items-center justify-center gap-2 font-display text-[17px] font-semibold leading-tight">
          <Network size={15} className="shrink-0 text-nv" /> {res.center}
        </p>
      </div>
      <ol className="mt-4 space-y-4">
        {res.branches.map((b, i) => {
          const color = HUES[i % HUES.length];
          return (
            <li key={i} className="border-s-2 ps-3" style={{ borderColor: color }}>
              <div className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 shrink-0 rounded-full" style={{ background: color }} />
                <p dir="auto" className="text-[14px] font-semibold">{b.label}</p>
                {b.relevance != null && <span className="ms-auto font-mono text-[11px] text-muted" title="Relevance to your question (NVIDIA Rerank 8B)">{b.relevance}</span>}
              </div>
              <ul className="mt-2 space-y-2">
                {b.facts.map((f, j) => {
                  const on = sel?.b === i && sel?.f === j;
                  return (
                    <li key={j}>
                      <Leaf text={f.text} cite={f.cite} color={color} active={on} onClick={() => setSel(on ? null : { b: i, f: j })} />
                      {on && <div className="mt-2"><Proof quote={f.quote} source={src(f.cite)} color={color} /></div>}
                    </li>
                  );
                })}
              </ul>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function outline(res: MindMapResult): string {
  const src = new Map(res.sources.map((s) => [s.n, s]));
  const lines = [`# ${res.center}`, "", `_Mind map of: ${res.question}_`, ""];
  for (const b of res.branches) {
    lines.push(`- **${b.label}**`);
    for (const f of b.facts) {
      const s = src.get(f.cite);
      lines.push(`  - ${f.text} ${s ? `[[${f.cite}]](${s.url})` : `[${f.cite}]`}`);
    }
  }
  lines.push("", "Sources:", ...res.sources.map((s) => `[${s.n}] ${s.title} — ${s.url}`));
  return lines.join("\n");
}

export default function MindMap({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<MindMapResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [sel, setSel] = useState<Sel>(null);
  const [copied, setCopied] = useState(false);
  const wrap = useRef<HTMLDivElement>(null);
  const [wide, setWide] = useState(true);

  useLayoutEffect(() => {
    const el = wrap.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setWide(el.clientWidth >= WIDE));
    ro.observe(el);
    setWide(el.clientWidth >= WIDE);
    return () => ro.disconnect();
  }, [res]);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getMindMap({ turn_id: id, thread_id: threadId, refresh });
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
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to map." : "The mind map is ready when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Nemotron is grouping the key facts, and Prajna is checking each one against its source…</p>
        <div className="shimmer h-64 rounded-2xl" />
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

  const src = (n: number) => res.sources.find((s) => s.n === n);
  const picked = sel ? res.branches[sel.b]?.facts[sel.f] : null;
  const copy = async () => {
    await navigator.clipboard.writeText(outline(res));
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Network size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1">
            <h3 className="font-display text-lg font-semibold leading-tight">{res.facts ? "Mind map of this answer" : "No mind map for this answer"}</h3>
            <p className="mt-1 text-xs text-muted">
              {res.facts > 0 && <>{res.facts} key fact{res.facts === 1 ? "" : "s"} in {res.branches.length} branch{res.branches.length === 1 ? "" : "es"}{res.mode === "nvidia" ? ", each backed by a quote Prajna found in its source" : ", one branch per source"}</>}
              {res.mode === "nvidia" && <> · grouped by <span className="text-nv">{short(res.model)}</span></>}
              {res.rerank && <> · branches ordered by <span className="text-nv">Rerank 8B</span></>}
              {res.dropped > 0 && <> · {res.dropped} unproven fact{res.dropped === 1 ? "" : "s"} removed</>}
            </p>
          </div>
          <div className="flex w-full shrink-0 gap-2 ps-[34px] sm:w-auto sm:ps-0">
            {res.facts > 0 && (
              <button onClick={copy} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text"
                title="Copy the map as a Markdown outline with source links">
                {copied ? <Check size={12} className="text-nv" /> : <Copy size={12} />} {copied ? "Copied" : "Copy outline"}
              </button>
            )}
            <button onClick={() => load(true)} disabled={loading}
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
              <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> {res.mode === "nvidia" ? "New map" : "Retry with NVIDIA"}
            </button>
          </div>
        </div>
        {res.note && <p className="mt-3 text-xs text-amber-300/90">{res.note}</p>}
        {error && <p className="mt-3 text-xs text-red-300">{error}</p>}
      </section>

      {res.facts > 0 && (
        <div ref={wrap} className="mt-4 rounded-2xl border border-line bg-[radial-gradient(circle_at_center,var(--color-nv-soft),transparent_60%)] p-4 sm:p-5">
          {wide ? <Radial res={res} sel={sel} setSel={setSel} /> : <Outline res={res} sel={sel} setSel={setSel} src={src} />}
          {wide && (
            <div className="mt-5 min-h-[4.5rem]">
              {picked && sel ? (
                <div className="relative">
                  <p className="mb-1.5 flex items-center gap-2 text-[12px] text-muted">
                    <span className="h-2 w-2 rounded-full" style={{ background: HUES[sel.b % HUES.length] }} />
                    {res.branches[sel.b].label} · <span dir="auto" className="text-text">{picked.text}</span>
                    <button onClick={() => setSel(null)} className="ms-auto rounded p-0.5 hover:bg-panel-2 hover:text-text" aria-label="Close proof"><X size={13} /></button>
                  </p>
                  <Proof quote={picked.quote} source={src(picked.cite)} color={HUES[sel.b % HUES.length]} />
                </div>
              ) : (
                <p className="pt-4 text-center text-[12px] text-muted">Click any fact to see the exact words from its source that back it.</p>
              )}
            </div>
          )}
        </div>
      )}
      <p className="mt-4 text-[11px] text-muted">
        Facts come only from the sources behind this answer. Prajna keeps a fact only if its quote is really in the cited passage
        and the fact's numbers, names and key words are backed by it.
      </p>
    </div>
  );
}
