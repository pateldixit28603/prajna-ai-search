import { AlertTriangle, ArrowLeftRight, Check, Columns2, Copy, ExternalLink, Loader2, Zap } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { compareThings, type CompareCell, type CompareEvidence, type CompareResult } from "../lib/api";

export type CompareItem = { id: string; a: string; b: string; status: "pending" | "done" | "error"; result?: CompareResult; error?: string };

const EXAMPLES: [string, string][] = [
  ["CUDA", "OpenCL"],
  ["Rust", "Go"],
  ["Nuclear power", "Solar power"],
  ["BM25", "Dense retrieval"],
];

const FOCUS = [
  { id: "all", label: "All sources" },
  { id: "wiki", label: "Encyclopedia" },
  { id: "academic", label: "Academic" },
  { id: "tech", label: "Tech news" },
];

const short = (m: string | null) => (m ? m.split("/").pop()!.replace("nemotron-3.5-", "Nemotron ").replace(/-/g, " ") : "");

function jump(id: string, n: string) {
  document.getElementById(`cmp-${id}-${n}`)?.scrollIntoView({ behavior: "smooth", block: "center" });
}

/** "[n]" citations become chips that jump to the evidence card. */
function withCites(text: string, id: string): ReactNode[] {
  return text.split(/(\[\d{1,2}\])/g).map((part, i) => {
    const m = part.match(/^\[(\d{1,2})\]$/);
    if (!m) return part;
    return (
      <a key={i} href={`#cmp-${id}-${m[1]}`} onClick={(e) => { e.preventDefault(); jump(id, m[1]); }}
        className="mx-0.5 inline-grid h-[18px] min-w-[18px] place-items-center rounded bg-panel-2 px-1 align-[2px] font-mono text-[10px] text-nv hover:bg-nv hover:text-ink">
        {m[1]}
      </a>
    );
  });
}

function Cell({ c, id }: { c: CompareCell; id: string }) {
  if (c.status === "missing") return <span className="text-[13px] text-muted italic">Not in sources</span>;
  return (
    <span dir="auto" className="text-[14px] leading-relaxed text-text/90">
      {withCites(c.text, id)}
      {c.status === "uncited" && (
        <span title="The model wrote this without citing a passage. Treat it with care."
          className="ms-1.5 inline-block rounded border border-amber-500/40 px-1 align-[1px] text-[9px] font-medium tracking-wide text-amber-300 uppercase">
          no citation
        </span>
      )}
    </span>
  );
}

function EvidenceCard({ e, id }: { e: CompareEvidence; id: string }) {
  const [a, b] = e.highlight ?? [0, 0];
  return (
    <article id={`cmp-${id}-${e.n}`} className="min-w-0 scroll-mt-24 rounded-xl border border-line bg-panel p-3">
      <header className="mb-1.5 flex items-start gap-2">
        <span className="mt-0.5 grid h-5 min-w-5 place-items-center rounded bg-panel-2 px-1 font-mono text-[10px] text-nv">{e.n}</span>
        <a href={e.url} target="_blank" rel="noreferrer" className="group min-w-0 flex-1">
          <span className="flex items-center gap-1 text-sm font-medium group-hover:text-nv">
            <span className="truncate">{e.title}</span> <ExternalLink size={12} className="shrink-0 opacity-60" />
          </span>
          <span className="block truncate text-[11px] text-muted">{e.domain}{e.published ? ` · ${e.published}` : ""}</span>
        </a>
        {e.score !== null && <span className="shrink-0 font-mono text-[10px] text-muted" title="Relevance score from NVIDIA Rerank 8B">{e.score.toFixed(2)}</span>}
      </header>
      <p dir="auto" className="line-clamp-4 text-[12.5px] leading-relaxed text-text/70">
        {e.cut_before && "… "}
        {e.highlight ? <>{e.passage.slice(0, a)}<mark className="rounded bg-nv/20 px-0.5 text-text">{e.passage.slice(a, b)}</mark>{e.passage.slice(b)}</> : e.passage}
        {e.cut_after && " …"}
      </p>
    </article>
  );
}

function toMarkdown(r: CompareResult): string {
  const esc = (s: string) => s.replace(/\|/g, "\\|");
  const lines = [`# ${r.a} vs ${r.b}`, "", r.summary, "", `| Aspect | ${esc(r.a)} | ${esc(r.b)} |`, "|---|---|---|",
    ...r.rows.map((x) => `| ${esc(x.aspect)} | ${esc(x.a.text)} | ${esc(x.b.text)} |`), "", "Sources:",
    ...r.evidence.map((e) => `[${e.n}] ${e.title}: ${e.url}`), "", "Made with Prajna Compare (NVIDIA Nemotron + Rerank 8B)."];
  return lines.join("\n");
}

function ResultView({ item }: { item: CompareItem }) {
  const [copied, setCopied] = useState(false);
  if (item.status === "pending") {
    return (
      <div className="rounded-2xl border border-line bg-panel p-5">
        <p className="font-display text-lg">{item.a} <span className="text-muted">vs</span> {item.b}</p>
        <p className="mt-3 flex items-center gap-2 text-sm text-muted">
          <Loader2 size={15} className="animate-spin text-nv" /> Searching both sides, reranking passages and building the table…
        </p>
        <div className="shimmer mt-4 h-2.5 rounded-full" />
      </div>
    );
  }
  if (item.status === "error" || !item.result) {
    return (
      <div className="rounded-2xl border border-red-500/40 bg-red-950/20 p-5 text-sm text-red-300">
        <p className="mb-1 text-text/90">{item.a} vs {item.b}</p>
        <span className="flex items-center gap-2"><AlertTriangle size={15} /> {item.error}</span>
      </div>
    );
  }
  const r = item.result;
  const cov = r.coverage;
  const sideA = r.evidence.filter((e) => e.side === "a");
  const sideB = r.evidence.filter((e) => e.side === "b");
  const copy = async () => {
    try { await navigator.clipboard.writeText(toMarkdown(r)); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch { /* clipboard blocked */ }
  };
  return (
    <div className="space-y-5 rounded-2xl border border-line bg-panel/60 p-4 md:p-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <h2 dir="auto" className="font-display text-xl leading-snug font-semibold md:text-2xl">
          {r.a} <span className="mx-1 text-base font-normal text-muted">vs</span> {r.b}
        </h2>
        <button onClick={copy} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1.5 text-xs text-muted transition hover:border-nv/60 hover:text-text">
          {copied ? <Check size={13} className="text-nv" /> : <Copy size={13} />} {copied ? "Copied" : "Copy as Markdown"}
        </button>
      </div>

      {cov.total > 0 && (
        <div>
          <div className="flex h-2 overflow-hidden rounded-full bg-panel-2" role="img"
            aria-label={`${cov.cited} of ${cov.total} cells cited, ${cov.uncited} without citation, ${cov.missing} not in sources`}>
            <span className="bg-nv" style={{ width: `${(cov.cited / cov.total) * 100}%` }} />
            <span className="bg-amber-500" style={{ width: `${(cov.uncited / cov.total) * 100}%` }} />
            <span className="bg-line" style={{ width: `${(cov.missing / cov.total) * 100}%` }} />
          </div>
          <p className="mt-1.5 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
            <span><b className="text-nv">{cov.cited}</b> of {cov.total} cells cited</span>
            {cov.uncited > 0 && <span><b className="text-amber-300">{cov.uncited}</b> without citation</span>}
            {cov.missing > 0 && <span><b className="text-text/80">{cov.missing}</b> not in sources</span>}
          </p>
        </div>
      )}

      {r.summary && <p dir="auto" className="text-[15px] leading-relaxed text-text/90">{withCites(r.summary, item.id)}</p>}

      {r.rows.length > 0 && (
        <>
          {/* desktop: real table */}
          <div className="hidden overflow-hidden rounded-xl border border-line md:block">
            <table className="w-full table-fixed text-left">
              <thead className="bg-panel-2/70 text-xs tracking-wide text-muted uppercase">
                <tr>
                  <th className="w-[22%] px-4 py-2.5 font-medium">Aspect</th>
                  <th dir="auto" className="px-4 py-2.5 font-medium text-text normal-case">{r.a}</th>
                  <th dir="auto" className="px-4 py-2.5 font-medium text-text normal-case">{r.b}</th>
                </tr>
              </thead>
              <tbody>
                {r.rows.map((row) => (
                  <tr key={row.aspect} className="border-t border-line align-top">
                    <th scope="row" dir="auto" className="px-4 py-3 text-[13px] font-medium text-text/80">{row.aspect}</th>
                    <td className="px-4 py-3"><Cell c={row.a} id={item.id} /></td>
                    <td className="border-l border-line/60 px-4 py-3"><Cell c={row.b} id={item.id} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {/* phone: one card per aspect */}
          <div className="space-y-2.5 md:hidden">
            {r.rows.map((row) => (
              <section key={row.aspect} className="rounded-xl border border-line bg-panel p-3">
                <h3 dir="auto" className="mb-2 text-xs font-medium tracking-wide text-muted uppercase">{row.aspect}</h3>
                <div className="space-y-2">
                  <div><span dir="auto" className="mb-0.5 block text-[11px] font-semibold text-nv">{r.a}</span><Cell c={row.a} id={item.id} /></div>
                  <div className="border-t border-line/60 pt-2"><span dir="auto" className="mb-0.5 block text-[11px] font-semibold text-nv">{r.b}</span><Cell c={row.b} id={item.id} /></div>
                </div>
              </section>
            ))}
          </div>
        </>
      )}

      {r.evidence.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2">
          {([[r.a, sideA], [r.b, sideB]] as const).map(([name, list]) => (
            <section key={name} className="min-w-0">
              <h3 dir="auto" className="mb-2 text-xs font-medium tracking-wider text-muted uppercase">Sources on {name} <span className="font-mono">({list.length})</span></h3>
              <div className="space-y-2">
                {list.length ? list.map((e) => <EvidenceCard key={e.n} e={e} id={item.id} />) : <p className="text-xs text-muted">No passages found.</p>}
              </div>
            </section>
          ))}
        </div>
      )}

      <footer className="flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-line pt-3 text-[11px] text-muted">
        <span className="flex items-center gap-1"><Zap size={11} className="text-nv" /> {r.timings.total?.toFixed(1)}s</span>
        {r.models.plan && <span><b className="font-medium text-text/80">{short(r.models.plan)}</b> planned {r.queries.a.length + r.queries.b.length} queries</span>}
        <span>{r.sources.a + r.sources.b} sources read</span>
        {r.models.rerank && <span><b className="font-medium text-text/80">Rerank 8B</b> picked {r.evidence.length} passages</span>}
        {r.models.write ? <span><b className="font-medium text-text/80">{short(r.models.write)}</b> filled the table</span>
          : <span className="text-amber-400">NVIDIA unavailable: quoted passages instead</span>}
        <span className="w-full text-[10px] md:ms-auto md:w-auto">Citation numbers are checked in code; invented ones are removed.</span>
      </footer>
    </div>
  );
}

export default function Compare({ nvidia, items, setItems, seed, onSeedUsed }: {
  nvidia: boolean | null; items: CompareItem[]; setItems: (fn: (xs: CompareItem[]) => CompareItem[]) => void;
  seed: [string, string] | null; onSeedUsed: () => void;
}) {
  const [a, setA] = useState("");
  const [b, setB] = useState("");
  const [aspects, setAspects] = useState("");
  const [focus, setFocus] = useState("all");
  const busy = items.some((x) => x.status === "pending");
  const ready = a.trim() && b.trim() && a.trim().toLowerCase() !== b.trim().toLowerCase();

  const run = async (x = a, y = b) => {
    const A = x.trim(), B = y.trim();
    if (!A || !B || busy) return;
    const id = `${Date.now()}`;
    setItems((xs) => [{ id, a: A, b: B, status: "pending" }, ...xs]);
    setA(""); setB("");
    const patch = (p: Partial<CompareItem>) => setItems((xs) => xs.map((it) => (it.id === id ? { ...it, ...p } : it)));
    try {
      const list = aspects.split(",").map((s) => s.trim()).filter(Boolean).slice(0, 6);
      patch({ status: "done", result: await compareThings({ a: A, b: B, focus, aspects: list }) });
    } catch (err) {
      patch({ status: "error", error: (err as Error).message || "Compare failed." });
    }
  };

  useEffect(() => {
    if (seed && !busy) { onSeedUsed(); run(seed[0], seed[1]); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seed]);

  const onKey = (e: React.KeyboardEvent) => { if (e.key === "Enter") { e.preventDefault(); if (ready) run(); } };
  const input = "w-full min-w-0 rounded-xl border border-line bg-ink/40 px-3.5 py-3 text-[1.02rem] outline-none transition placeholder:text-muted focus:border-nv/70";

  return (
    <div className="scroll-thin flex-1 overflow-y-auto">
      <div className="mx-auto max-w-4xl px-4 pt-10 pb-24 md:px-8 md:pt-14">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv">
            <Columns2 size={12} /> Compare · NVIDIA Rerank + Nemotron
          </span>
          <h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">
            This or that? <span className="text-nv">Compare it.</span>
          </h1>
          <p className="mx-auto mt-3 max-w-xl text-sm text-muted md:text-base">
            Name two things. Prajna researches each side separately and builds a side-by-side table where every cell
            links to the passage it came from.
          </p>
        </div>

        <div className="mx-auto mt-8 max-w-3xl rounded-2xl border border-line bg-panel p-3 glow focus-within:border-nv/70">
          <div className="flex flex-col items-stretch gap-2 sm:flex-row sm:items-center">
            <input value={a} onChange={(e) => setA(e.target.value)} onKeyDown={onKey} maxLength={80}
              placeholder="First, e.g. CUDA" aria-label="First thing to compare" className={input} />
            <button onClick={() => { setA(b); setB(a); }} aria-label="Swap sides" title="Swap sides"
              className="mx-auto grid h-9 w-9 shrink-0 place-items-center rounded-full border border-line bg-panel-2 text-[11px] font-semibold text-muted transition hover:border-nv/60 hover:text-nv">
              <span className="sm:hidden"><ArrowLeftRight size={14} className="rotate-90" /></span>
              <span className="hidden sm:inline">vs</span>
            </button>
            <input value={b} onChange={(e) => setB(e.target.value)} onKeyDown={onKey} maxLength={80}
              placeholder="Second, e.g. OpenCL" aria-label="Second thing to compare" className={input} />
          </div>
          <input value={aspects} onChange={(e) => setAspects(e.target.value)} onKeyDown={onKey} maxLength={200}
            placeholder="Compare on (optional), e.g. speed, cost, ease of use"
            aria-label="Aspects to compare on, separated by commas"
            className="mt-2 w-full rounded-lg bg-transparent px-3.5 py-1.5 text-sm outline-none placeholder:text-muted" />
          <div className="mt-1 flex flex-wrap items-center justify-between gap-2 border-t border-line px-1 pt-2.5">
            <div className="scroll-thin -mx-1 flex gap-1.5 overflow-x-auto px-1" role="group" aria-label="Sources to use">
              {FOCUS.map((f) => (
                <button key={f.id} onClick={() => setFocus(f.id)} aria-pressed={focus === f.id}
                  className={`shrink-0 rounded-full border px-3 py-1 text-xs transition ${
                    focus === f.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:border-nv/40 hover:text-text"
                  }`}>
                  {f.label}
                </button>
              ))}
            </div>
            <button onClick={() => run()} disabled={busy || !ready}
              className="flex w-full items-center justify-center gap-2 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:bg-panel-2 disabled:text-muted sm:w-auto">
              {busy ? <Loader2 size={15} className="animate-spin" /> : <Columns2 size={15} />}
              {busy ? "Comparing…" : "Compare"}
            </button>
          </div>
        </div>
        {nvidia === false && (
          <p className="mx-auto mt-3 max-w-3xl text-center text-xs text-amber-400">
            NVIDIA NIM is not configured here, so Prajna will quote the best passage for each side instead of a full table.
          </p>
        )}

        {items.length === 0 ? (
          <div className="mx-auto mt-6 grid max-w-3xl gap-2 sm:grid-cols-2">
            {EXAMPLES.map(([x, y]) => (
              <button key={x} onClick={() => run(x, y)}
                className="group flex items-center gap-3 rounded-xl border border-line bg-panel/40 px-3.5 py-3 text-left transition hover:border-nv/60 hover:bg-panel">
                <Columns2 size={16} className="shrink-0 text-muted group-hover:text-nv" />
                <span className="text-[13px] text-text/85 group-hover:text-text">{x} <span className="text-muted">vs</span> {y}</span>
              </button>
            ))}
          </div>
        ) : (
          <div className="mx-auto mt-8 max-w-3xl space-y-6">
            {items.map((it) => <ResultView key={it.id} item={it} />)}
          </div>
        )}
      </div>
    </div>
  );
}
