import { AlertTriangle, Check, Copy, Download, ExternalLink, ImageOff, Images, Loader2, RefreshCw, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { getPictures, type Picture, type PictureLicence, type PicturesResult, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also keeps them with the answer for 6 hours)
const memo = new Map<number, PicturesResult>();

const LIC: Record<PictureLicence, { label: string; chip: string; hint: string }> = {
  public: { label: "Public domain", chip: "border-emerald-500/50 bg-emerald-500/10 text-emerald-400", hint: "No copyright: use it any way you like. A credit is still polite." },
  by: { label: "CC BY", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", hint: "Free to reuse and change, with a credit to the author" },
  "by-sa": { label: "CC BY-SA", chip: "border-violet-500/50 bg-violet-500/10 text-violet-400", hint: "Free to reuse with a credit; changed versions must use the same licence" },
  other: { label: "Free licence", chip: "border-line bg-panel-2 text-text/85", hint: "A free licence (such as GFDL): see the file page for its terms" },
};

type Filter = "all" | "public" | "photo" | "diagram";
const FILTERS: { id: Filter; label: string }[] = [
  { id: "all", label: "All" }, { id: "public", label: "Public domain" }, { id: "photo", label: "Photos" }, { id: "diagram", label: "Maps & diagrams" },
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

async function copyCredit(p: Picture | Picture[]) {
  const list = Array.isArray(p) ? p : [p];
  const text = list.map((x) => x.credit_text).join("\n");
  const htmlText = list.map((x) => x.credit_html).join("<br>");
  try {
    if ("ClipboardItem" in window) {
      await navigator.clipboard.write([new ClipboardItem({
        "text/plain": new Blob([text], { type: "text/plain" }), "text/html": new Blob([htmlText], { type: "text/html" }),
      })]);
      return;
    }
  } catch { /* fall back to plain text */ }
  await navigator.clipboard.writeText(text);
}

function CopyButton({ pics, label, className = "" }: { pics: Picture | Picture[]; label: string; className?: string }) {
  const [done, setDone] = useState(false);
  return (
    <button
      onClick={async (e) => { e.stopPropagation(); try { await copyCredit(pics); setDone(true); setTimeout(() => setDone(false), 1500); } catch { /* clipboard blocked */ } }}
      className={`inline-flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-[12px] font-medium transition hover:border-nv/60 hover:text-text ${done ? "text-nv" : "text-text/85"} ${className}`}
      title="Copy the credit line its licence asks for (keeps links when pasted into Word or Google Docs)">
      {done ? <Check size={12} /> : <Copy size={12} />} {done ? "Copied" : label}
    </button>
  );
}

function LicenceChip({ p }: { p: Picture }) {
  const l = LIC[p.license_kind];
  return (
    <span title={`${p.license || l.label}: ${l.hint}`} className={`rounded-full border px-2 py-px text-[10.5px] font-medium ${l.chip}`}>
      {p.license_kind === "other" && p.license ? p.license : l.label}
    </span>
  );
}

function size(p: Picture) {
  return p.width && p.height ? `${p.width.toLocaleString("en-US")} × ${p.height.toLocaleString("en-US")}` : "";
}

function Card({ p, onOpen }: { p: Picture; onOpen: () => void }) {
  const [broken, setBroken] = useState(false);
  return (
    <figure className="group flex flex-col overflow-hidden rounded-xl border border-line bg-panel/60 transition hover:border-nv/40">
      <button onClick={onOpen} className="relative block aspect-[4/3] w-full overflow-hidden bg-panel-2" aria-label={`Open ${p.name}`}>
        {broken ? (
          <span className="flex h-full items-center justify-center text-muted"><ImageOff size={22} /></span>
        ) : (
          <img src={p.thumb} alt={p.description || p.name} loading="lazy" decoding="async" referrerPolicy="no-referrer"
            onError={() => setBroken(true)}
            className={`h-full w-full transition duration-300 group-hover:scale-[1.02] ${p.kind === "diagram" ? "object-contain p-2" : "object-cover"}`} />
        )}
        <span className="absolute start-2 top-2 flex flex-wrap gap-1">
          {p.fit === 3 && <span className="rounded-full bg-nv px-2 py-px text-[10.5px] font-semibold text-white shadow">Best fit</span>}
          {p.lead && <span className="rounded-full bg-black/60 px-2 py-px text-[10.5px] font-medium text-white">Article's lead image</span>}
        </span>
      </button>
      <figcaption className="flex flex-1 flex-col gap-1.5 p-3">
        <div className="flex items-start gap-2">
          <p className="line-clamp-2 min-w-0 flex-1 text-[13px] font-medium leading-snug" title={p.name}>{p.name}</p>
          <LicenceChip p={p} />
        </div>
        <p className="line-clamp-1 text-[11.5px] text-muted">
          {p.artist || "Unknown author"}{p.date ? ` · ${p.date.slice(0, 10)}` : ""}{size(p) ? ` · ${size(p)}` : ""}
        </p>
        {p.sentence && (
          <p className="line-clamp-2 border-s-2 border-nv/50 ps-2 text-[11.5px] text-text/80" title={p.sentence.text}>
            <span className="text-muted">Shows: </span>{p.sentence.text}
            {p.sentence.cites.length > 0 && <span className="font-mono text-[10.5px] text-nv"> {p.sentence.cites.map((c) => `[${c}]`).join("")}</span>}
          </p>
        )}
        <p className="text-[11px] text-muted">
          {p.from ? <>In <a href={p.from.url} target="_blank" rel="noreferrer" className="hover:text-text">[{p.from.n}] {p.from.title}</a></> : "Found on Wikimedia Commons"}
        </p>
        <div className="mt-auto flex flex-wrap items-center gap-1.5 pt-1">
          <CopyButton pics={p} label="Copy credit" />
          <a href={p.url} target="_blank" rel="noreferrer" title="Open the full-size file"
            className="inline-flex items-center gap-1 rounded-lg border border-line px-2 py-1 text-[12px] text-muted hover:border-nv/60 hover:text-text">
            <Download size={12} /> Full size
          </a>
          <a href={p.page} target="_blank" rel="noreferrer" title="The file's page on Wikimedia Commons: author, licence and history"
            className="inline-flex items-center gap-1 rounded-lg px-1.5 py-1 text-[12px] text-muted hover:text-text">
            Commons <ExternalLink size={10} />
          </a>
        </div>
      </figcaption>
    </figure>
  );
}

function Viewer({ p, onClose }: { p: Picture; onClose: () => void }) {
  useEffect(() => {
    const k = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [onClose]);
  const big = p.width > 0 && p.width <= 2400 && p.mime !== "image/tiff" ? p.url : p.thumb;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-3 backdrop-blur-sm" role="dialog" aria-modal="true" aria-label={p.name} onClick={onClose}>
      <div className="max-h-[94vh] w-full max-w-4xl overflow-y-auto rounded-2xl border border-line bg-panel shadow-2xl" onClick={(e) => e.stopPropagation()}>
        <div className="relative bg-panel-2">
          <img src={big} alt={p.description || p.name} referrerPolicy="no-referrer" className="mx-auto max-h-[62vh] w-auto object-contain" />
          <button onClick={onClose} aria-label="Close" className="absolute end-2 top-2 rounded-full bg-black/60 p-1.5 text-white hover:bg-black/80"><X size={16} /></button>
        </div>
        <div className="space-y-2 p-4">
          <div className="flex flex-wrap items-start gap-2">
            <h4 className="min-w-0 flex-1 font-display text-base font-semibold">{p.name}</h4>
            <LicenceChip p={p} />
          </div>
          {p.description && <p className="text-[13px] text-text/85">{p.description}</p>}
          <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 text-[12px]">
            <dt className="text-muted">Author</dt><dd>{p.artist || "Unknown"}</dd>
            {p.source_note && <><dt className="text-muted">Source</dt><dd>{p.source_note}</dd></>}
            <dt className="text-muted">Licence</dt>
            <dd>{p.license_url ? <a href={p.license_url} target="_blank" rel="noreferrer" className="text-nv hover:underline">{p.license || LIC[p.license_kind].label}</a> : (p.license || LIC[p.license_kind].label)} · {LIC[p.license_kind].hint}</dd>
            {p.date && <><dt className="text-muted">Date</dt><dd>{p.date}</dd></>}
            {size(p) && <><dt className="text-muted">Size</dt><dd>{size(p)} px · {p.mime.replace("image/", "").toUpperCase()}</dd></>}
            {p.restrictions && <><dt className="text-muted">Note</dt><dd className="text-amber-300/90">Other rights may apply ({p.restrictions})</dd></>}
          </dl>
          <div className="rounded-lg border border-line bg-ink/20 p-2.5">
            <p className="text-[10.5px] font-medium uppercase tracking-wide text-muted">Credit line</p>
            <p className="mt-1 break-words font-mono text-[11.5px] text-text/90">{p.credit_text}</p>
          </div>
          <div className="flex flex-wrap gap-2 pt-1">
            <CopyButton pics={p} label="Copy credit" />
            <a href={p.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-[12px] text-text/85 hover:border-nv/60"><Download size={12} /> Full size</a>
            <a href={p.page} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-[12px] text-text/85 hover:border-nv/60"><ExternalLink size={12} /> File page on Commons</a>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function Pictures({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<PicturesResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");
  const [showAll, setShowAll] = useState(false);
  const [open, setOpen] = useState<Picture | null>(null);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getPictures({ turn_id: id, thread_id: threadId, refresh });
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

  const related = useMemo(() => (res?.pictures ?? []).filter((p) => p.fit == null || p.fit > 0), [res]);
  const pool = showAll ? res?.pictures ?? [] : related;
  const shown = pool.filter((p) => filter === "all" || (filter === "public" ? p.license_kind === "public" : p.kind === filter));

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there are no pictures to find." : "Free pictures load when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Finding freely licensed pictures on Wikimedia Commons and reading their licences…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">{[0, 1, 2].map((i) => <div key={i} className="shimmer aspect-[4/3] rounded-xl" />)}</div>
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
  const how = res.mode === "nvidia"
    ? <>picked and matched to the answer by {res.rerank && <span className="text-nv">NVIDIA Nemotron Rerank 8B</span>}{res.rerank && res.model ? " and " : ""}{res.model && <span className="text-nv">NVIDIA {modelName(res.model)}</span>}</>
    : "ordered and matched by shared words (NVIDIA not used)";
  const stats: [string | number, string, string][] = [
    [s.public, "Public domain", "No copyright: free for any use"],
    [s.by + s.by_sa + s.other, "Free with credit", "CC BY, CC BY-SA and other free licences: reuse with the credit line"],
    [s.illustrating, "Show a sentence", "Pictures tied to a sentence of the answer"],
    [s.non_free_skipped, "Left out (not free)", "Files the articles show under fair use (such as logos): not offered, because you can't reuse them"],
  ];

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Images size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1 basis-56">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {s.pictures ? `${s.pictures} free picture${s.pictures === 1 ? "" : "s"} you can reuse for this answer` : "No free pictures found for this answer"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              Photos, maps and diagrams from Wikimedia Commons, each with its author, licence and a ready credit line, for slides, essays and posts · {how}
            </p>
          </div>
          {related.length > 0 && <CopyButton pics={related} label="Copy all credits" className="ms-[34px] shrink-0 sm:ms-0" />}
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

      {res.pictures.length > 0 && (
        <div className="mt-4 flex flex-wrap items-center gap-1.5 text-[12px]" role="group" aria-label="Filter pictures">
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
        <div className="mt-3 grid grid-cols-1 gap-3 min-[420px]:grid-cols-2 lg:grid-cols-3">
          {shown.map((p) => <Card key={p.title} p={p} onOpen={() => setOpen(p)} />)}
        </div>
      ) : res.pictures.length > 0 ? (
        <p className="mt-4 text-sm text-muted">No picture matches this filter.</p>
      ) : null}

      <p className="mt-4 text-[11px] text-muted">
        Every author, licence and credit line comes from the file's own record on Wikimedia Commons (checked {ago(res.checked_at)}); no model writes them.
        Pictures come from the Wikipedia articles this answer cites{res.search ? <> and a Commons search for “{res.search}”</> : null}. Files used under fair use are left out.
        Check the file page before commercial use: some pictures show trademarks or people, which have rights of their own.
      </p>
      {open && <Viewer p={open} onClose={() => setOpen(null)} />}
    </div>
  );
}
