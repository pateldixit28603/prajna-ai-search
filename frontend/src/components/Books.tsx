import { AlertTriangle, BookOpen, Check, Copy, ExternalLink, Library, Loader2, MapPin, RefreshCw } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { getBooks, type Book, type BookAccess, type BookLevel, type BooksResult, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also keeps them with the answer for 6 hours)
const memo = new Map<number, BooksResult>();

const ACCESS: Record<BookAccess, { label: string; chip: string; hint: string }> = {
  public: { label: "Free to read", chip: "border-emerald-500/50 bg-emerald-500/10 text-emerald-400", hint: "A public domain scan on the Internet Archive: read or download it free" },
  borrowable: { label: "Borrow free", chip: "border-sky-500/50 bg-sky-500/10 text-sky-400", hint: "A free loan from the Internet Archive's lending library (a free account is needed)" },
  printdisabled: { label: "Print-disabled access", chip: "border-line bg-panel-2 text-text/80", hint: "The scan is open only to people with a print disability; find the book in a library" },
  no_ebook: { label: "Print only", chip: "border-line bg-panel-2 text-text/80", hint: "No free ebook: find it in a library near you" },
  unknown: { label: "Not in Open Library", chip: "border-line bg-panel-2 text-text/80", hint: "Wikipedia cites this book, but Open Library has no record of it yet" },
};
const LEVEL: Record<BookLevel, string> = { intro: "For beginners", general: "General readers", specialist: "Specialist", reference: "Reference" };

type Filter = "all" | "wiki" | "free" | "easy";
const FILTERS: { id: Filter; label: string }[] = [
  { id: "all", label: "All" }, { id: "wiki", label: "Cited on Wikipedia" }, { id: "free", label: "Free to read or borrow" },
  { id: "easy", label: "For beginners & general readers" },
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

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const plain = (s: string) => s.replace(/\*([^*]+)\*/g, "$1");
const rich = (s: string) => esc(s).replace(/\*([^*]+)\*/g, "<i>$1</i>");

async function copyRefs(list: Book[]) {
  const text = list.map((b) => plain(b.apa)).join("\n");
  const htmlText = list.map((b) => rich(b.apa)).join("<br>");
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

function CopyButton({ books, label, className = "" }: { books: Book[]; label: string; className?: string }) {
  const [done, setDone] = useState(false);
  return (
    <button
      onClick={async () => { try { await copyRefs(books); setDone(true); setTimeout(() => setDone(false), 1500); } catch { /* clipboard blocked */ } }}
      className={`inline-flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-[12px] font-medium transition hover:border-nv/60 hover:text-text ${done ? "text-nv" : "text-text/85"} ${className}`}
      title="Copy the reference in APA 7 (keeps italics when pasted into Word or Google Docs)">
      {done ? <Check size={12} /> : <Copy size={12} />} {done ? "Copied" : label}
    </button>
  );
}

function Cover({ b }: { b: Book }) {
  const [broken, setBroken] = useState(false);
  if (b.cover && !broken) {
    return <img src={b.cover} alt={`Cover of ${b.title}`} loading="lazy" decoding="async" referrerPolicy="no-referrer"
      onError={() => setBroken(true)} className="h-full w-full object-cover" />;
  }
  return (
    <span className="flex h-full w-full flex-col items-center justify-center gap-1 bg-gradient-to-b from-panel-2 to-panel p-1.5 text-center">
      <BookOpen size={18} className="text-muted" />
      <span className="line-clamp-3 text-[9.5px] leading-tight text-muted">{b.title}</span>
    </span>
  );
}

function WikiNote({ w }: { w: NonNullable<Book["wiki"]> }) {
  return (
    <a href={w.url} target="_blank" rel="noreferrer" className="hover:text-text"
      title={w.notes ? `Wikipedia's article cites this book in ${w.notes} footnote${w.notes === 1 ? "" : "s"}${w.pages.length ? ` (${w.pages.join(", ")})` : ""}` : "Listed in the article's bibliography or Further reading"}>
      {w.notes ? <>Cited {w.notes}× in Wikipedia's <span className="text-text/85">[{w.n}] {w.title}</span>{w.pages.length ? ` · ${w.pages.slice(0, 2).join(", ")}` : ""}</>
        : <>In the reading list of Wikipedia's <span className="text-text/85">[{w.n}] {w.title}</span></>}
    </a>
  );
}

function Card({ b }: { b: Book }) {
  const a = ACCESS[b.access] ?? ACCESS.no_ebook;
  const meta = [b.authors.length ? b.authors.slice(0, 3).join(", ") + (b.authors.length > 3 ? " et al." : "") : "Unknown author",
    b.year ? `first published ${b.year}` : "", b.pages ? `${b.pages} pages` : "",
    b.editions > 1 ? `${b.editions} editions` : ""].filter(Boolean).join(" · ");
  return (
    <article className="flex gap-3 rounded-xl border border-line bg-panel/60 p-3 transition hover:border-nv/40">
      <a href={b.links.openlibrary || b.links.library || undefined} target="_blank" rel="noreferrer"
        className="block h-[112px] w-[76px] shrink-0 overflow-hidden rounded-md border border-line bg-panel-2 shadow-sm" aria-label={`Open ${b.title}`}>
        <Cover b={b} />
      </a>
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <div className="flex flex-wrap items-center gap-1">
          {b.fit === 3 && <span className="rounded-full bg-nv px-2 py-px text-[10.5px] font-semibold text-white">Best fit</span>}
          <span title={a.hint} className={`rounded-full border px-2 py-px text-[10.5px] font-medium ${a.chip}`}>{a.label}</span>
          {b.level && <span title="Level estimated by NVIDIA Nemotron from the book's record" className="rounded-full border border-line px-2 py-px text-[10.5px] text-muted">{LEVEL[b.level]}</span>}
        </div>
        <h4 className="line-clamp-2 text-[14px] font-semibold leading-snug" title={b.title + (b.subtitle ? `: ${b.subtitle}` : "")}>
          {b.title}{b.subtitle && <span className="font-normal text-text/75">: {b.subtitle}</span>}
        </h4>
        <p className="line-clamp-2 text-[11.5px] text-muted" title={meta}>{meta}</p>
        {b.first_sentence && <p className="line-clamp-2 text-[11.5px] italic text-text/75" title={b.first_sentence}>“{b.first_sentence}”</p>}
        {!b.first_sentence && b.subjects.length > 0 && (
          <p className="line-clamp-1 text-[11px] text-muted" title={b.subjects.join(" · ")}>{b.subjects.slice(0, 4).join(" · ")}</p>
        )}
        <p className="text-[11px] text-muted">
          {b.wiki ? <WikiNote w={b.wiki} /> : <>Found on Open Library for “{b.topic}”</>}
          {b.also.length > 0 && <span> · also in {b.also.map((x) => x.title).join(", ")}</span>}
        </p>
        <div className="mt-auto flex flex-wrap items-center gap-1.5 pt-1">
          {b.links.read && (
            <a href={b.links.read} target="_blank" rel="noreferrer" title={a.hint}
              className="inline-flex items-center gap-1 rounded-lg bg-nv px-2.5 py-1 text-[12px] font-medium text-white hover:opacity-90">
              <BookOpen size={12} /> {b.access === "public" ? "Read free" : "Borrow free"}
            </a>
          )}
          {b.links.library && (
            <a href={b.links.library} target="_blank" rel="noreferrer" title="Libraries near you that have it (WorldCat)"
              className="inline-flex items-center gap-1 rounded-lg border border-line px-2 py-1 text-[12px] text-text/85 hover:border-nv/60 hover:text-text">
              <MapPin size={12} /> Find in a library
            </a>
          )}
          <CopyButton books={[b]} label="Copy reference" />
          {b.links.openlibrary && (
            <a href={b.links.openlibrary} target="_blank" rel="noreferrer" title="The book's record on Open Library: editions, subjects, lists"
              className="inline-flex items-center gap-1 rounded-lg px-1.5 py-1 text-[12px] text-muted hover:text-text">
              Open Library <ExternalLink size={10} />
            </a>
          )}
        </div>
      </div>
    </article>
  );
}

export default function Books({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<BooksResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState<Filter>("all");
  const [showAll, setShowAll] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getBooks({ turn_id: id, thread_id: threadId, refresh });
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

  const related = useMemo(() => (res?.books ?? []).filter((b) => (b.fit == null && !b.unrated) || (b.fit ?? 0) > 0), [res]);
  const pool = showAll ? res?.books ?? [] : related;
  const shown = pool.filter((b) => filter === "all" || (filter === "wiki" ? !!b.wiki
    : filter === "free" ? b.access === "public" || b.access === "borrowable" : b.level === "intro" || b.level === "general"));

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there are no books to find." : "Books load when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Reading the books Wikipedia cites and looking them up in Open Library…</p>
        <div className="shimmer h-20 rounded-xl" />
        <div className="grid gap-3 lg:grid-cols-2">{[0, 1, 2, 3].map((i) => <div key={i} className="shimmer h-36 rounded-xl" />)}</div>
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
    ? <>ordered and rated by {res.rerank && <span className="text-nv">NVIDIA Nemotron Rerank 8B</span>}{res.rerank && res.model ? " and " : ""}{res.model && <span className="text-nv">NVIDIA {modelName(res.model)}</span>}</>
    : "ordered by Wikipedia citations and shared words (NVIDIA not used)";
  const stats: [string | number, string, string][] = [
    [s.wiki, "Cited on Wikipedia", "Books the Wikipedia articles behind this answer cite in footnotes or list to read further"],
    [s.free, "Free to read", "Public domain scans you can read or download free on the Internet Archive"],
    [s.borrow, "Borrow free", "Free loans from the Internet Archive's lending library"],
    [s.books, "Books in all", "Every book is a real library record from Open Library or a reference on Wikipedia"],
  ];

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Library size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1 basis-56">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {s.books ? `${s.books} real book${s.books === 1 ? "" : "s"} to read next` : "No books found for this answer"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              The books Wikipedia's editors cite for this topic come first, then more from Open Library, each with where to read, borrow or find it · {how}
            </p>
          </div>
          {related.length > 0 && <CopyButton books={related} label="Copy reading list" className="ms-[34px] shrink-0 sm:ms-0" />}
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

      {res.books.length > 0 && (
        <div className="mt-4 flex flex-wrap items-center gap-1.5 text-[12px]" role="group" aria-label="Filter books">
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
          {shown.map((b) => <Card key={`${b.work}|${b.title}`} b={b} />)}
        </div>
      ) : res.books.length > 0 ? (
        <p className="mt-4 text-sm text-muted">No book matches this filter.</p>
      ) : null}

      <p className="mt-4 text-[11px] text-muted">
        Every title, author, year and link comes from the book's record on Open Library or from the reference on Wikipedia (checked {ago(res.checked_at)}); no model writes them, and the references are built in code.
        {res.topics.length > 0 && <> The library search looked for “{res.topics.join("”, “")}”; books that don't have it in their title or subjects, and novels, are left out.</>}
        {" "}Free reading and loans are from the Internet Archive; “Find in a library” opens WorldCat.
      </p>
    </div>
  );
}
