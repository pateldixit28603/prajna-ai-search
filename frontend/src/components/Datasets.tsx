import { AlertTriangle, Check, Code2, Copy, Database, Download, ExternalLink, Loader2, Lock, RefreshCw } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { getDatasets, type Dataset, type DatasetsResult, type LicenceKind, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also keeps them with the answer for 6 hours)
const memo = new Map<number, DatasetsResult>();

const LICENCE: Record<LicenceKind, { label: string; chip: string; hint: string }> = {
  open: { label: "Open licence", chip: "border-emerald-500/50 bg-emerald-500/10 text-emerald-400", hint: "Free to reuse, also commercially, if you follow the licence (usually: give credit)" },
  noncommercial: { label: "Non-commercial only", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", hint: "Free for study and research, but not for commercial use" },
  restricted: { label: "Access on request", chip: "border-red-500/50 bg-red-500/10 text-red-300", hint: "The files are not open: the owner must grant access" },
  unknown: { label: "Check the licence", chip: "border-line bg-panel-2 text-text/80", hint: "The record names no standard licence: read the terms on the dataset's page before reusing it" },
};
const SOURCE: Record<Dataset["source"], { label: string; hint: string }> = {
  huggingface: { label: "Hugging Face", hint: "Machine-learning dataset on the Hugging Face Hub" },
  zenodo: { label: "Zenodo", hint: "Research data on Zenodo (CERN), with a DOI" },
};

type Filter = "all" | "open" | "ml" | "research";
const FILTERS: { id: Filter; label: string }[] = [
  { id: "all", label: "All" }, { id: "open", label: "Open licence" }, { id: "ml", label: "For machine learning" },
  { id: "research", label: "Research data with a DOI" },
];

function ago(iso?: string | null) {
  if (!iso) return "";
  const h = (Date.now() - new Date(iso).getTime()) / 3.6e6;
  if (h < 1) return "less than an hour ago";
  if (h < 24) return `${Math.round(h)} hour${Math.round(h) === 1 ? "" : "s"} ago`;
  const d = Math.round(h / 24);
  return `${d} day${d === 1 ? "" : "s"} ago`;
}

function modelName(m: string | null) {
  if (!m) return "";
  return m.includes("bolt") ? "Nemotron 3.5 Bolt" : m.includes("ultra") ? "Nemotron 3 Ultra" : "Nemotron 3.5 Lightning";
}

function when(date: string) {
  if (!date) return "";
  const d = new Date(date + "T00:00:00Z");
  return isNaN(d.getTime()) ? date : d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
}

const count = (n: number) => (n >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : n >= 1e3 ? `${(n / 1e3).toFixed(n >= 1e4 ? 0 : 1)}K` : `${n}`);
const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const plain = (s: string) => s.replace(/\*([^*]+)\*/g, "$1");
const rich = (s: string) => esc(s).replace(/\*([^*]+)\*/g, "<i>$1</i>");

async function copyText(text: string, htmlText?: string) {
  try {
    if (htmlText && "ClipboardItem" in window) {
      await navigator.clipboard.write([new ClipboardItem({
        "text/plain": new Blob([text], { type: "text/plain" }), "text/html": new Blob([htmlText], { type: "text/html" }),
      })]);
      return;
    }
  } catch { /* fall back to plain text */ }
  await navigator.clipboard.writeText(text);
}

function CopyButton({ text, html, label, title, icon = "copy", className = "" }: {
  text: string; html?: string; label: string; title: string; icon?: "copy" | "code"; className?: string;
}) {
  const [done, setDone] = useState(false);
  return (
    <button
      onClick={async () => { try { await copyText(text, html); setDone(true); setTimeout(() => setDone(false), 1500); } catch { /* clipboard blocked */ } }}
      className={`inline-flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-[12px] font-medium transition hover:border-nv/60 hover:text-text ${done ? "text-nv" : "text-text/85"} ${className}`}
      title={title}>
      {done ? <Check size={12} /> : icon === "code" ? <Code2 size={12} /> : <Copy size={12} />} {done ? "Copied" : label}
    </button>
  );
}

function Card({ d }: { d: Dataset }) {
  const lic = LICENCE[d.licence_kind] ?? LICENCE.unknown;
  const facts = [
    d.size, d.formats.length ? d.formats.join(", ") : "",
    d.files ? `${d.files} file${d.files === 1 ? "" : "s"}` : "",
    d.updated ? `updated ${when(d.updated)}` : "",
    d.downloads ? `${count(d.downloads)} downloads${d.source === "huggingface" ? " in 30 days" : ""}` : "",
  ].filter(Boolean);
  const tags = [...d.tasks, ...d.keywords].slice(0, 4);
  return (
    <article className="flex flex-col gap-1.5 rounded-xl border border-line bg-panel/60 p-3 transition hover:border-nv/40">
      <div className="flex flex-wrap items-center gap-1">
        {d.fit === 3 && <span className="rounded-full bg-nv px-2 py-px text-[10.5px] font-semibold text-white">Best fit</span>}
        <span title={SOURCE[d.source].hint} className="rounded-full border border-line px-2 py-px text-[10.5px] font-medium text-text/85">{SOURCE[d.source].label}</span>
        <span title={`${lic.hint}${d.licence ? ` · licence in the record: ${d.licence}` : ""}`} className={`rounded-full border px-2 py-px text-[10.5px] font-medium ${lic.chip}`}>
          {lic.label}{d.licence && d.licence_kind !== "unknown" ? ` · ${d.licence.toUpperCase()}` : ""}
        </span>
        {d.gated && d.source === "huggingface" && (
          <span title="You must accept the owner's terms on Hugging Face before you can download it" className="inline-flex items-center gap-1 rounded-full border border-line px-2 py-px text-[10.5px] text-muted">
            <Lock size={10} /> Accept terms first
          </span>
        )}
      </div>
      <h4 className="line-clamp-2 break-words text-[14px] font-semibold leading-snug" title={d.source === "huggingface" ? d.id : d.title}>
        {d.title}
      </h4>
      {d.by && <p className="line-clamp-1 text-[11.5px] text-muted" title={d.by}>by {d.by}</p>}
      {d.description && <p className="line-clamp-3 text-[12px] leading-relaxed text-text/80" title={d.description}>{d.description}</p>}
      {facts.length > 0 && <p className="text-[11.5px] text-muted">{facts.join(" · ")}</p>}
      {tags.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {tags.map((t) => <span key={t} className="rounded-md bg-panel-2 px-1.5 py-px text-[10.5px] text-muted">{t}</span>)}
        </div>
      )}
      <div className="mt-auto flex flex-wrap items-center gap-1.5 pt-1">
        <a href={d.url} target="_blank" rel="noreferrer" title={`The dataset's page on ${SOURCE[d.source].label}`}
          className="inline-flex items-center gap-1 rounded-lg bg-nv px-2.5 py-1 text-[12px] font-medium text-white hover:opacity-90">
          <ExternalLink size={12} /> Open dataset
        </a>
        {d.download && (
          <a href={d.download} target="_blank" rel="noreferrer" title={d.files && d.files > 1 ? "Download every file as one ZIP from Zenodo" : "Download the file from Zenodo"}
            className="inline-flex items-center gap-1 rounded-lg border border-line px-2 py-1 text-[12px] text-text/85 hover:border-nv/60 hover:text-text">
            <Download size={12} /> Download{d.size ? ` (${d.size})` : ""}
          </a>
        )}
        {d.code && <CopyButton text={d.code} label="Copy Python" icon="code" title={`Python code that loads it with the Hugging Face datasets library:\n\n${d.code}`} />}
        <CopyButton text={plain(d.apa)} html={rich(d.apa)} label="Copy citation" title="Copy the reference in APA 7 (keeps italics when pasted into Word or Google Docs)" />
      </div>
    </article>
  );
}

export default function Datasets({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<DatasetsResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");
  const [showAll, setShowAll] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getDatasets({ turn_id: id, thread_id: threadId, refresh });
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

  const related = useMemo(() => (res?.datasets ?? []).filter((d) => (d.fit == null && !d.unrated) || (d.fit ?? 0) > 0), [res]);
  const pool = showAll ? res?.datasets ?? [] : related;
  const shown = pool.filter((d) => filter === "all" || (filter === "open" ? d.licence_kind === "open"
    : filter === "ml" ? d.source === "huggingface" : !!d.doi));

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there are no datasets to find." : "Datasets load when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Searching Hugging Face and Zenodo for open datasets…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="grid gap-3 lg:grid-cols-2">{[0, 1, 2, 3].map((i) => <div key={i} className="shimmer h-40 rounded-xl" />)}</div>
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
  const nvParts = [res.planner && `NVIDIA ${modelName(res.planner)} planned the search`, res.rerank && "NVIDIA Nemotron Rerank 8B ordered",
    res.model && `NVIDIA ${modelName(res.model)} rated every record`].filter(Boolean) as string[];
  const how = nvParts.length ? <span className="text-nv">{nvParts.join(" · ")}</span> : "ordered by shared words and downloads (NVIDIA not used)";
  const stats: [string | number, string, string][] = [
    [s.datasets, "Datasets", "Every dataset is a live catalogue record on Hugging Face or Zenodo"],
    [s.open, "Open licence", "Free to reuse, also commercially, if you follow the licence"],
    [s.download, "Download or code ready", "A direct download link or Python code that loads it"],
    [s.doi, "With a DOI", "A permanent identifier you can cite in a paper"],
  ];
  const citeAll = related.map((d) => d.apa);

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Database size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1 basis-56">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {s.datasets ? `${s.datasets} real open dataset${s.datasets === 1 ? "" : "s"} to work with` : "No open dataset found for this answer"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              Data you can download and analyse yourself, each with its licence, size and formats · {how}
            </p>
          </div>
          {citeAll.length > 0 && (
            <CopyButton text={citeAll.map(plain).join("\n")} html={citeAll.map(rich).join("<br>")} label="Copy all citations"
              title="Copy every related dataset's reference in APA 7" className="ms-[34px] shrink-0 sm:ms-0" />
          )}
        </div>
        <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
          {stats.map(([n, l, tip]) => (
            <div key={l} className="rounded-lg border border-line bg-ink/20 px-2 py-1.5 text-center" title={tip}>
              <div className="font-display text-lg font-semibold leading-none">{n}</div>
              <div className="mt-1 text-[10.5px] leading-tight text-muted">{l}</div>
            </div>
          ))}
        </div>
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            {res.warnings.some((w) => /could not/i.test(w)) && (
              <button onClick={() => load(true)} disabled={loading}
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Try again
              </button>
            )}
          </div>
        )}
      </section>

      {res.datasets.length > 0 && (
        <div className="mt-4 flex flex-wrap items-center gap-1.5 text-[12px]" role="group" aria-label="Filter datasets">
          {FILTERS.map((f) => (
            <button key={f.id} onClick={() => setFilter(f.id)} aria-pressed={filter === f.id}
              className={`rounded-full border px-2.5 py-0.5 transition ${filter === f.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
              {f.label}
            </button>
          ))}
          {s.unrelated > 0 && (
            <button onClick={() => setShowAll(!showAll)} className="ms-auto text-muted underline-offset-2 hover:text-text hover:underline">
              {showAll ? "Hide less related" : `Show ${s.unrelated} less related`}
            </button>
          )}
        </div>
      )}

      {shown.length > 0 ? (
        <div className="mt-3 grid gap-3 lg:grid-cols-2">
          {shown.map((d) => <Card key={`${d.source}:${d.id}`} d={d} />)}
        </div>
      ) : res.datasets.length > 0 ? (
        <p className="mt-4 text-sm text-muted">No dataset matches this filter.</p>
      ) : null}

      <p className="mt-4 text-[11px] text-muted">
        Every name, licence, size, date and link comes from the dataset's record on Hugging Face or Zenodo (checked {ago(res.checked_at)}); no model writes them, and the citations and code are built in code.
        {res.keywords.length > 0 && <> The catalogues were searched for “{[...res.keywords, res.search].filter((x, i, a) => x && a.indexOf(x) === i).join("”, “")}”; records that don't mention the topic are left out.</>}
        {" "}Always read the licence on the dataset's page before you publish anything made with it.
      </p>
    </div>
  );
}
