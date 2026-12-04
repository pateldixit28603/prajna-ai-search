import { AlertTriangle, ArrowRight, CheckCircle2, ExternalLink, Globe2, Loader2, Quote, Search, Sparkles } from "lucide-react";
import { useState } from "react";
import { getPerspectives, type Edition, type PerspectiveResult } from "../lib/api";

const EXAMPLES = ["Taj Mahal", "Cold War", "Bollywood", "Chandrayaan-3", "Artificial intelligence", "Space Race"];

// the last map survives switching tabs
let last: PerspectiveResult | null = null;

const modelName = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

function LangChip({ e, active }: { e: Pick<Edition, "lang" | "label">; active?: boolean }) {
  return (
    <span className={`inline-flex items-center rounded-md border px-1.5 py-px font-mono text-[10.5px] uppercase ${
      active === false ? "border-line text-muted/60 line-through" : "border-nv/40 bg-nv/10 text-nv"}`} title={e.label}>
      {e.lang}
    </span>
  );
}

function Coverage({ r }: { r: PerspectiveResult }) {
  const max = Math.max(1, ...r.editions.map((e) => e.chars));
  return (
    <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
      {r.editions.map((e) => (
        <a key={e.lang} href={e.url ?? undefined} target="_blank" rel="noreferrer"
          className={`rounded-xl border p-3 transition ${e.exists ? "border-line bg-panel/60 hover:border-nv/60" : "pointer-events-none border-dashed border-line/70 opacity-60"}`}>
          <div className="flex items-center justify-between gap-2">
            <span className="text-[13px] font-medium">{e.label}</span>
            <span className="font-mono text-[10px] uppercase text-muted">{e.lang}.wikipedia</span>
          </div>
          <p dir={e.dir} className="mt-1 truncate text-[12px] text-muted">{e.exists ? e.title : e.error ? "Couldn't load" : "No article"}</p>
          <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-panel-2">
            <div className="h-full rounded-full bg-nv" style={{ width: `${(e.chars / max) * 100}%` }} />
          </div>
          <p className="mt-1 text-[10.5px] text-muted">{e.exists ? `${e.chars.toLocaleString()} characters in the lead` : "—"}</p>
        </a>
      ))}
    </div>
  );
}

function Years({ r }: { r: PerspectiveResult }) {
  const have = r.editions.filter((e) => e.exists);
  if (!r.years.length || have.length < 2) return null;
  return (
    <section className="mt-8">
      <h3 className="text-sm font-semibold">Dates each edition mentions in its opening</h3>
      <p className="mt-1 text-xs text-muted">Counted in code from the original text. A year only some editions mention often shows what each one chose to lead with.</p>
      <div className="scroll-thin mt-3 overflow-x-auto rounded-xl border border-line">
        <table className="w-full min-w-[420px] text-[12.5px]">
          <thead>
            <tr className="border-b border-line text-muted">
              <th className="px-3 py-2 text-left font-medium">Year</th>
              {have.map((e) => <th key={e.lang} className="px-2 py-2 text-center font-mono text-[11px] font-medium uppercase">{e.lang}</th>)}
            </tr>
          </thead>
          <tbody>
            {r.years.map((y) => (
              <tr key={y.year} className="border-b border-line/60 last:border-0">
                <td className="px-3 py-1.5 font-mono">{y.year}</td>
                {have.map((e) => (
                  <td key={e.lang} className="px-2 py-1.5 text-center">
                    {y.langs.includes(e.lang) ? <span className={`inline-block h-2.5 w-2.5 rounded-full ${y.all ? "bg-nv" : "bg-amber-400"}`} /> : <span className="text-muted/40">·</span>}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export default function Perspectives({ nvidia }: { nvidia: boolean | null }) {
  const [topic, setTopic] = useState(last?.topic ?? "");
  const [res, setRes] = useState<PerspectiveResult | null>(last);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  const go = async (t = topic) => {
    t = t.trim();
    if (t.length < 2 || busy) return;
    setTopic(t);
    setBusy(true);
    setErr("");
    try {
      const r = await getPerspectives(t);
      last = r;
      setRes(r);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const ed = (code: string) => res?.editions.find((e) => e.lang === code);

  return (
    <div className="scroll-thin flex-1 overflow-y-auto">
      <div className="mx-auto max-w-5xl px-4 pt-10 pb-24 md:px-8 md:pt-14">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv">
            <Globe2 size={12} /> Perspective map · 6 Wikipedias + NVIDIA Nemotron
          </span>
          <h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">
            One topic. <span className="text-nv">Six points of view.</span>
          </h1>
          <p className="mx-auto mt-3 max-w-xl text-sm text-muted md:text-base">
            The English, Chinese, Hindi, Spanish, Arabic and Russian Wikipedias are written by different communities.
            See what they agree on, what each one stresses, and where they differ, quoted in the original words.
          </p>
        </div>

        <form onSubmit={(e) => { e.preventDefault(); go(); }}
          className="mx-auto mt-8 flex max-w-2xl items-center gap-2 rounded-2xl border border-line bg-panel p-2 glow focus-within:border-nv/70">
          <Search size={18} className="ms-2 shrink-0 text-muted" />
          <input value={topic} onChange={(e) => setTopic(e.target.value)} maxLength={120} dir="auto"
            placeholder="A topic, person, place or event…" aria-label="Topic"
            className="min-w-0 flex-1 bg-transparent px-1 py-2 text-[15px] outline-none placeholder:text-muted" />
          <button type="submit" disabled={busy || topic.trim().length < 2}
            className="flex shrink-0 items-center gap-1.5 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:opacity-50">
            {busy ? <Loader2 size={15} className="animate-spin" /> : <ArrowRight size={15} />} <span className="hidden sm:inline">Compare views</span>
          </button>
        </form>
        <div className="mx-auto mt-4 flex max-w-2xl flex-wrap justify-center gap-2">
          {EXAMPLES.map((x) => (
            <button key={x} onClick={() => go(x)} disabled={busy}
              className="rounded-full border border-line px-3 py-1.5 text-xs text-text/75 transition hover:border-nv/60 hover:text-text disabled:opacity-50">{x}</button>
          ))}
        </div>
        {nvidia === false && <p className="mt-3 text-center text-xs text-amber-300/90">NVIDIA is not connected, so only the editions themselves can be shown.</p>}
        {err && <p className="mx-auto mt-6 flex max-w-2xl items-center gap-2 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300"><AlertTriangle size={15} /> {err}</p>}

        {busy && (
          <div className="mx-auto mt-10 flex max-w-2xl items-center justify-center gap-2 text-sm text-muted">
            <Loader2 size={15} className="animate-spin text-nv" /> Reading six Wikipedias and comparing them with Nemotron…
          </div>
        )}

        {res && !busy && (
          <div className="mt-12">
            {!res.found ? (
              <p className="text-center text-sm text-muted">{res.note}</p>
            ) : (
              <>
                <div className="flex flex-wrap items-end justify-between gap-3">
                  <div>
                    <h2 className="font-display text-2xl font-semibold">{res.title}</h2>
                    <p className="mt-1 text-sm text-muted">
                      {res.stats?.editions ?? 0} of 6 editions have this article
                      {res.stats && res.stats.differences > 0 && <> · <span className="text-amber-300">{res.stats.differences} difference{res.stats.differences > 1 ? "s" : ""} found</span></>}
                    </p>
                  </div>
                  {res.model && <span className="flex items-center gap-1 text-[11px] text-muted"><Sparkles size={11} className="text-nv" /> Compared by NVIDIA {modelName(res.model)} · {(res.ms / 1000).toFixed(1)}s</span>}
                </div>
                {res.note && <p className="mt-3 rounded-lg border border-amber-500/30 bg-amber-500/5 p-2.5 text-xs text-amber-200">{res.note}</p>}
                <div className="mt-5"><Coverage r={res} /></div>

                {res.differences.length > 0 && (
                  <section className="mt-9">
                    <h3 className="flex items-center gap-2 text-sm font-semibold text-amber-300"><AlertTriangle size={15} /> Where the editions differ</h3>
                    <p className="mt-1 text-xs text-muted">Paraphrased in English, with each edition's own words. Every quote is looked up in that edition's text.</p>
                    <div className="mt-3 space-y-4">
                      {res.differences.map((d, i) => (
                        <article key={i} className="rounded-xl border border-amber-500/30 bg-amber-500/[0.04] p-4">
                          <h4 className="text-[15px] font-semibold">{d.aspect}</h4>
                          <div className="mt-3 grid gap-3 md:grid-cols-2">
                            {d.views.map((v) => {
                              const e = ed(v.lang);
                              return (
                                <div key={v.lang} className="min-w-0 rounded-lg border border-line bg-ink/30 p-3">
                                  <div className="flex items-center gap-2 text-[12px] font-medium">
                                    <LangChip e={{ lang: v.lang, label: e?.label ?? v.lang }} /> {e?.label} Wikipedia
                                  </div>
                                  <p className="mt-2 text-[13.5px]">{v.says}</p>
                                  {v.quote && (
                                    <blockquote dir={e?.dir ?? "auto"} className="mt-2 flex gap-1.5 border-s-2 border-line ps-2 text-[12.5px] text-text/70">
                                      <Quote size={11} className="mt-1 shrink-0 text-muted" /> <span>{v.quote}</span>
                                    </blockquote>
                                  )}
                                  {v.quote && (
                                    <p className={`mt-1.5 flex items-center gap-1 text-[10.5px] ${v.quote_found ? "text-nv" : "text-amber-300"}`}>
                                      {v.quote_found ? <><CheckCircle2 size={10} /> Quote found in the article</> : <><AlertTriangle size={10} /> Quote not found word for word. Check the article</>}
                                    </p>
                                  )}
                                </div>
                              );
                            })}
                          </div>
                        </article>
                      ))}
                    </div>
                  </section>
                )}

                {res.common.length > 0 && (
                  <section className="mt-9">
                    <h3 className="text-sm font-semibold">What the editions agree on</h3>
                    <ul className="mt-3 divide-y divide-line rounded-xl border border-line">
                      {res.common.map((c, i) => (
                        <li key={i} className="flex flex-wrap items-start justify-between gap-2 px-4 py-2.5 text-[13.5px]">
                          <span className="min-w-0 flex-1">{c.text}</span>
                          <span className="flex flex-wrap gap-1">{c.langs.map((l) => <LangChip key={l} e={{ lang: l, label: ed(l)?.label ?? l }} />)}</span>
                        </li>
                      ))}
                    </ul>
                  </section>
                )}

                <section className="mt-9">
                  <h3 className="text-sm font-semibold">Each edition</h3>
                  <div className="mt-3 grid gap-3 md:grid-cols-2">
                    {res.editions.filter((e) => e.exists).map((e) => {
                      const p = res.per_edition[e.lang];
                      return (
                        <article key={e.lang} className="flex min-w-0 flex-col rounded-xl border border-line bg-panel/50 p-4">
                          <div className="flex items-center justify-between gap-2">
                            <span className="flex items-center gap-2 text-[13px] font-medium"><LangChip e={e} /> {e.label}</span>
                            {e.url && <a href={e.url} target="_blank" rel="noreferrer" className="flex items-center gap-1 text-[11px] text-muted hover:text-text">Open <ExternalLink size={10} /></a>}
                          </div>
                          {p?.emphasis && <p className="mt-2 text-[13px]"><span className="text-muted">Leads with: </span>{p.emphasis}</p>}
                          {p?.unique?.length ? (
                            <ul className="mt-2 space-y-1 text-[12.5px] text-text/85">
                              {p.unique.map((u, i) => <li key={i} className="flex gap-1.5"><span className="text-nv">+</span> {u}</li>)}
                            </ul>
                          ) : null}
                          <details className="mt-3 text-[12.5px]">
                            <summary className="cursor-pointer text-muted hover:text-text">Original opening ({e.label})</summary>
                            <p dir={e.dir} className="mt-2 leading-relaxed text-text/75">{e.intro}</p>
                          </details>
                        </article>
                      );
                    })}
                  </div>
                </section>

                <Years r={res} />
                <p className="mt-8 text-[11px] text-muted">
                  Text from Wikipedia (CC BY-SA 4.0), each edition in its own language. The comparison is written by AI; quotes and dates are checked in code.
                  {res.warnings.length > 0 && <> Unavailable: {res.warnings.join(", ")}.</>}
                </p>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
