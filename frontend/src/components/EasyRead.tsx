import { AlertTriangle, Check, ChevronDown, Copy, Loader2, RefreshCw, ShieldCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { getEasyRead, type EasyLevel, type EasyReadResult, type EasySentence, type Readability, type Turn } from "../lib/api";
import { langDir } from "../lib/langs";
import ListenButton from "./Listen";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<string, EasyReadResult>();
const LEVELS: { id: EasyLevel; label: string; hint: string }[] = [
  { id: "simple", label: "Simple", hint: "Short sentences and everyday words, for about age 12 or someone learning English" },
  { id: "child", label: "For a child", hint: "Very short sentences, for about age 8" },
];

/** "nvidia/nemotron-3.5-lightning-30b-a3b" -> "Nemotron 3.5 Lightning" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const MAX_GRADE = 18;
const age = (g: number) => (g >= 13 ? "university" : `age ${Math.round(g) + 5}-${Math.round(g) + 6}`);
const BAND_TONE: Record<string, string> = { Easy: "text-nv", Plain: "text-sky-300", "Fairly hard": "text-amber-300", Hard: "text-red-300" };

function Level({ title, r, accent }: { title: string; r: Readability; accent?: boolean }) {
  return (
    <div className={`min-w-0 flex-1 rounded-xl border p-3 ${accent ? "border-nv/40 bg-nv-soft/40" : "border-line bg-ink/30"}`}>
      <p className="text-[10.5px] uppercase tracking-wide text-muted">{title}</p>
      {r.grade !== null ? (
        <p className="mt-1 flex flex-wrap items-baseline gap-x-2">
          <span className="font-display text-2xl font-semibold leading-none">Grade {Math.round(r.grade)}</span>
          <span className={`text-sm font-medium ${BAND_TONE[r.band ?? ""] ?? ""}`}>{r.band}</span>
        </p>
      ) : (
        <p className="mt-1 font-display text-2xl font-semibold leading-none">{r.words_per_sentence} <span className="text-sm font-normal text-muted">words / sentence</span></p>
      )}
      <p className="mt-1.5 text-[11.5px] text-muted">
        {r.grade !== null && <>{age(r.grade)} · {r.words_per_sentence} words / sentence · {r.long_words_pct}% long words · </>}
        {r.words} words
      </p>
    </div>
  );
}

function Scale({ before, after, target }: { before: number; after: number; target: number }) {
  const pos = (g: number) => `${(Math.min(MAX_GRADE, Math.max(0, g)) / MAX_GRADE) * 100}%`;
  return (
    <div className="mt-4" role="img" aria-label={`Reading grade from ${Math.round(before)} to ${Math.round(after)}; the level aims for about grade ${target}`}>
      <div className="relative h-2 rounded-full bg-gradient-to-r from-nv/70 via-amber-400/70 to-red-500/70">
        <span className="absolute top-1/2 h-3.5 w-0.5 -translate-y-1/2 bg-text/40" style={{ left: pos(target) }} title={`Aim: about grade ${target}`} />
        <span className="absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-ink bg-red-300 shadow" style={{ left: pos(before) }} />
        <span className="absolute top-1/2 h-4 w-4 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-ink bg-nv shadow" style={{ left: pos(after) }} />
      </div>
      <div className="mt-1.5 flex justify-between text-[10.5px] text-muted">
        <span>Easy</span><span>Plain</span><span>Fairly hard</span><span>Hard</span>
      </div>
    </div>
  );
}

function Cites({ nums, r }: { nums: number[]; r: EasyReadResult }) {
  return (
    <>
      {nums.map((n) => {
        const s = r.sources.find((x) => x.n === n);
        return s?.url
          ? <a key={n} href={s.url} target="_blank" rel="noreferrer" className="cite" title={s.title} onClick={(e) => e.stopPropagation()}>{n}</a>
          : <span key={n} className="cite">{n}</span>;
      })}
    </>
  );
}

function Trace({ x, r }: { x: EasySentence; r: EasyReadResult }) {
  const pct = x.score === null ? null : Math.round(x.score * 100);
  return (
    <div className="mt-3 rounded-xl border border-nv/30 bg-ink/30 p-3" aria-live="polite">
      <div className="flex flex-wrap items-center gap-2 text-[10.5px] uppercase tracking-wide text-muted">
        <span>Comes from the answer</span>
        {pct !== null && (
          <span className="flex items-center gap-1.5 normal-case tracking-normal" title={r.rerank ? "Trace = 60% NVIDIA Rerank 8B match + 40% shared words" : "Trace = shared words"}>
            · trace
            <span className="h-1.5 w-12 overflow-hidden rounded-full bg-panel-2">
              <span className={`block h-full ${x.score! >= r.threshold ? "bg-nv" : "bg-amber-400"}`} style={{ width: `${Math.max(4, pct)}%` }} />
            </span>
            <span className="font-mono text-[11px] text-text/80">{pct}</span>
          </span>
        )}
      </div>
      {x.from.map((k) => (
        <p key={k} dir="auto" className="mt-1.5 text-[13px] leading-relaxed text-text/80">
          <span className="me-1.5 font-mono text-[11px] text-muted">#{k + 1}</span>
          {r.original[k]?.text}<Cites nums={r.original[k]?.cites ?? []} r={r} />
        </p>
      ))}
    </div>
  );
}

export default function EasyRead({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [level, setLevel] = useState<EasyLevel>("simple");
  const key = `${id}:${level}`;
  const [res, setRes] = useState<EasyReadResult | null>(memo.get(key) ?? null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [active, setActive] = useState<number | null>(null);
  const [copied, setCopied] = useState(false);

  const load = async (lv: EasyLevel, refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getEasyRead({ turn_id: id, thread_id: threadId, level: lv, refresh });
      memo.set(`${id}:${lv}`, r);
      setRes(r);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setActive(null);
    const m = memo.get(key);
    if (m) setRes(m);
    else if (turn.stage === "done") { setRes(null); load(level); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, threadId, turn.stage, level]);

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to rewrite." : "Easy read starts when the answer is finished."}</p>;
  }

  const picker = (
    <div className="flex flex-wrap items-center gap-1.5" role="group" aria-label="Reading level">
      {LEVELS.map((l) => (
        <button key={l.id} onClick={() => setLevel(l.id)} aria-pressed={level === l.id} title={l.hint} disabled={loading}
          className={`rounded-full border px-3 py-1 text-xs transition disabled:cursor-wait ${level === l.id ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:border-nv/50 hover:text-text"}`}>
          {l.label}
        </button>
      ))}
    </div>
  );

  if (!res) {
    return (
      <div className="mt-6">
        {picker}
        {error ? (
          <div className="mt-4 flex flex-wrap items-center gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
            <AlertTriangle size={16} /> {error}
            <button onClick={() => load(level)} className="ms-auto rounded-lg border border-red-800 px-2.5 py-1 text-xs hover:bg-red-900/40">Try again</button>
          </div>
        ) : (
          <div className="mt-4 space-y-3" aria-busy="true">
            <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> NVIDIA Nemotron is rewriting the answer in plain words, and Prajna is checking every sentence against it…</p>
            <div className="shimmer h-28 rounded-xl" />
            <div className="shimmer h-40 rounded-xl" />
          </div>
        )}
      </div>
    );
  }

  const dir = langDir(res.lang);
  const plain = res.sentences.map((x) => x.text + x.cites.map((n) => `[${n}]`).join("")).join(" ");
  const copy = async () => {
    const refs = res.sources.filter((s) => res.sentences.some((x) => x.cites.includes(s.n))).map((s) => `[${s.n}] ${s.title} — ${s.url}`).join("\n");
    await navigator.clipboard.writeText(`${plain}${refs ? `\n\nSources:\n${refs}` : ""}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };
  const cur = active !== null ? res.sentences[active] : null;
  const leftOut = res.left_out.map((k) => res.original[k]).filter(Boolean);
  const b = res.before, a = res.after;

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          {picker}
          <p className="flex items-center gap-1.5 text-xs text-muted">
            <ShieldCheck size={13} className="text-nv" /> {res.summary.kept} of {res.summary.points} points kept · {res.summary.cited} of {res.summary.sentences} sentences cited
          </p>
        </div>
        <div className="mt-4 flex flex-col gap-2.5 sm:flex-row">
          <Level title="Original answer" r={b} />
          <Level title={`Easy read · ${res.levels[res.level]}`} r={a} accent />
        </div>
        {b.grade !== null && a.grade !== null
          ? <Scale before={b.grade} after={a.grade} target={res.target_grade} />
          : <p className="mt-3 text-[11.5px] text-muted">The reading grade is measured for English text only; sentence length is shown instead.</p>}
        <p className="mt-3 text-xs text-muted">
          {res.model
            ? <>Rewritten by <span className="text-nv">NVIDIA {short(res.model)}</span>, every sentence checked in code</>
            : <>Long sentences shortened in code</>}
          {res.rerank ? <> and traced back to the answer by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span></> : res.model ? <> and traced by shared words</> : null}
          {" "}· citations carried over from the answer
        </p>
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            {res.mode !== "nvidia" && (
              <button onClick={() => load(level, true)} disabled={loading}
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Retry with NVIDIA
              </button>
            )}
          </div>
        )}
      </section>

      <section className="relative mt-5">
        {loading && <div className="absolute inset-0 z-10 flex items-start justify-center rounded-xl bg-ink/40 pt-8"><Loader2 className="animate-spin text-nv" /></div>}
        <div dir={dir} className={`text-[17px] leading-[1.85] ${res.level === "child" ? "sm:text-[18px]" : ""}`}>
          {res.sentences.map((x) => (
            <span key={x.i}>
              <span role="button" tabIndex={0} aria-pressed={active === x.i}
                onClick={() => setActive(active === x.i ? null : x.i)}
                onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); setActive(active === x.i ? null : x.i); } }}
                title="Show where this sentence comes from"
                className={`cursor-pointer rounded px-0.5 transition ${active === x.i ? "bg-nv/20 text-text" : x.score !== null && x.score < res.threshold ? "decoration-amber-400/60 underline decoration-dotted underline-offset-4 hover:bg-panel" : "hover:bg-panel"}`}>
                {x.text}
              </span>
              <Cites nums={x.cites} r={res} />{" "}
            </span>
          ))}
        </div>
        {cur ? <Trace x={cur} r={res} /> : <p className="mt-3 text-[12px] text-muted">Tap any sentence to see the answer sentence it comes from.{res.sentences.some((x) => x.score !== null && x.score < res.threshold) && <> A dotted line marks a loose trace: worth a look.</>}</p>}
        <div className="mt-4 flex flex-wrap items-center gap-3 text-xs text-muted">
          <button onClick={copy} className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text">
            {copied ? <Check size={13} className="text-nv" /> : <Copy size={13} />} {copied ? "Copied" : "Copy"}
          </button>
          <ListenButton text={plain} lang={res.lang} />
        </div>
      </section>

      {(res.removed.length > 0 || leftOut.length > 0) && (
        <div className="mt-5 space-y-2">
          {res.removed.length > 0 && (
            <details className="group rounded-xl border border-line bg-panel/40 p-3">
              <summary className="flex cursor-pointer list-none items-center gap-2 text-sm font-medium">
                <ChevronDown size={14} className="transition group-open:rotate-180" />
                Removed by the checks <span className="font-mono text-xs text-muted">{res.removed.length}</span>
              </summary>
              <ul className="mt-2 space-y-2">
                {res.removed.map((x, i) => (
                  <li key={i} className="text-[13px]">
                    <p dir="auto" className="text-text/70 line-through decoration-red-400/60">{x.text}</p>
                    <p className="text-[11.5px] text-red-300/90">{x.reason[0].toUpperCase() + x.reason.slice(1)}</p>
                  </li>
                ))}
              </ul>
            </details>
          )}
          {leftOut.length > 0 && (
            <details className="group rounded-xl border border-line bg-panel/40 p-3">
              <summary className="flex cursor-pointer list-none items-center gap-2 text-sm font-medium">
                <ChevronDown size={14} className="transition group-open:rotate-180" />
                Left out of the easy version <span className="font-mono text-xs text-muted">{leftOut.length}</span>
              </summary>
              <ul className="mt-2 space-y-2">
                {leftOut.map((o) => (
                  <li key={o.i} dir="auto" className="text-[13px] text-text/75">
                    <span className="me-1.5 font-mono text-[11px] text-muted">#{o.i + 1}</span>{o.text}<Cites nums={o.cites} r={res} />
                  </li>
                ))}
              </ul>
            </details>
          )}
        </div>
      )}

      <p className="mt-4 text-[11px] text-muted">
        Before you see it, every sentence is checked: one with a number or a name that is not in the answer, or one that can't be
        traced to an answer sentence, is removed. Each sentence keeps the [n] sources of the answer sentences it comes from. The grade
        is the Flesch-Kincaid reading grade (US school years), computed in code.
      </p>
    </div>
  );
}
