import { AlertTriangle, CircleHelp, Copy as CopyIcon, ExternalLink, Loader2, RefreshCw, ShieldAlert, ShieldCheck, Users } from "lucide-react";
import { useEffect, useState } from "react";
import { getSourceMix, type MixPoint, type SourceMixResult, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, SourceMixResult>();

const VOICE_COLORS = ["#3b82f6", "#a855f7", "#f59e0b", "#ec4899", "#14b8a6", "#f97316", "#6366f1", "#84cc16"];
const voiceColor = (id: number | null | undefined) => (id == null ? "#9ca3af" : VOICE_COLORS[id % VOICE_COLORS.length]);

type S = MixPoint["status"];
const STYLE: Record<S, { label: (n: number) => string; chip: string; bar: string; stripe: string }> = {
  corroborated: { label: (n) => `${n} independent voices`, chip: "border-nv/50 bg-nv/10 text-nv", bar: "bg-nv", stripe: "border-s-nv" },
  single: { label: () => "One voice", chip: "border-amber-500/50 bg-amber-500/10 text-amber-300", bar: "bg-amber-400", stripe: "border-s-amber-400" },
  unbacked: { label: () => "Not clearly backed", chip: "border-red-500/50 bg-red-500/10 text-red-300", bar: "bg-red-500", stripe: "border-s-red-500" },
};
const ORDER: S[] = ["corroborated", "single", "unbacked"];
const LEGEND: Record<S, string> = { corroborated: "backed by 2+ independent voices", single: "rest on one voice", unbacked: "not clearly backed" };

function headline(r: SourceMixResult) {
  const s = r.summary;
  if (!s.sources) return { icon: CircleHelp, tone: "text-muted" };
  if (s.voices <= 1 || (s.score !== null && s.score < 40)) return { icon: ShieldAlert, tone: "text-amber-300" };
  if (s.score !== null && s.score >= 70) return { icon: ShieldCheck, tone: "text-nv" };
  return { icon: Users, tone: "text-text" };
}

function Meter({ r }: { r: SourceMixResult }) {
  const total = Math.max(1, r.summary.points);
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={ORDER.map((k) => `${r.summary[k]} points ${LEGEND[k]}`).join(", ")}>
        {ORDER.map((k) => r.summary[k] > 0 && (
          <span key={k} className={`${STYLE[k].bar} border-e border-ink/60 last:border-0`} style={{ width: `${(r.summary[k] / total) * 100}%` }} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        {ORDER.map((k) => (
          <span key={k} className="flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-sm ${STYLE[k].bar}`} /> <b className="font-mono text-text/85">{r.summary[k]}</b> {LEGEND[k]}
          </span>
        ))}
      </div>
    </div>
  );
}

function Dot({ id, size = 9 }: { id: number | null | undefined; size?: number }) {
  return <span className="inline-block shrink-0 rounded-full" style={{ width: size, height: size, background: voiceColor(id) }} aria-hidden />;
}

function Voices({ r }: { r: SourceMixResult }) {
  const src = (n: number) => r.sources.find((s) => s.n === n);
  return (
    <section className="mt-5">
      <h4 className="text-xs font-semibold uppercase tracking-wide text-muted">Who the sources really are</h4>
      <div className="mt-2 grid gap-2 sm:grid-cols-2">
        {r.voices.map((v) => (
          <div key={v.id} className="min-w-0 rounded-xl border border-line bg-panel/40 p-3">
            <div className="flex items-center gap-2">
              <Dot id={v.id} size={10} />
              <p className="min-w-0 flex-1 truncate text-[13.5px] font-medium" title={v.origins.join(", ")}>{v.label}</p>
              <span className="shrink-0 rounded-full border border-line px-2 py-0.5 text-[10.5px] text-muted">{v.kind}</span>
            </div>
            <ul className="mt-2 space-y-1">
              {v.members.map((n) => {
                const s = src(n);
                return (
                  <li key={n} className="min-w-0">
                    <a href={s?.url} target="_blank" rel="noreferrer" className="group flex min-w-0 items-center gap-1.5 text-[12.5px] text-text/80">
                      <span className="cite !m-0">{n}</span>
                      <span className="truncate group-hover:text-nv">{s?.title || s?.domain}</span>
                      {s?.year && <span className="shrink-0 font-mono text-[10.5px] text-muted">{s.year}</span>}
                      <ExternalLink size={10} className="shrink-0 opacity-50" />
                    </a>
                  </li>
                );
              })}
            </ul>
            {v.members.length > 1 && (
              <p className="mt-2 text-[11.5px] text-muted">
                {v.members.length} sources, one voice{v.reason ? `: ${v.reason}` : ""}
              </p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}

function Echoes({ r }: { r: SourceMixResult }) {
  if (!r.echoes.length) return null;
  const title = (n: number) => r.sources.find((s) => s.n === n)?.title || `Source ${n}`;
  return (
    <section className="mt-5">
      <h4 className="text-xs font-semibold uppercase tracking-wide text-muted">Sources that echo each other</h4>
      <ul className="mt-2 space-y-2">
        {r.echoes.map((e) => (
          <li key={`${e.a}-${e.b}`} className="flex flex-wrap items-center gap-x-2 gap-y-1 rounded-xl border border-amber-500/30 bg-amber-500/[0.05] p-3 text-[12.5px]">
            <CopyIcon size={13} className="shrink-0 text-amber-300" />
            <span className="cite !m-0">{e.a}</span><span className="max-w-[14rem] truncate">{title(e.a)}</span>
            <span className="text-muted">and</span>
            <span className="cite !m-0">{e.b}</span><span className="max-w-[14rem] truncate">{title(e.b)}</span>
            <span className="text-muted">say nearly the same thing</span>
            <span className="ms-auto flex gap-2 font-mono text-[11px] text-muted">
              {e.cosine !== null && <span title="Cosine similarity of their passages, NVIDIA Nemotron Embed 1B">{Math.round(e.cosine * 100)}% similar</span>}
              {e.shared > 0 && <span title="Share of 6-word runs found word for word in both">{Math.round(e.shared * 100)}% same wording</span>}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function Point({ p, r }: { p: MixPoint; r: SourceMixResult }) {
  const voice = (id: number) => r.voices.find((v) => v.id === id);
  const extra = p.backing.filter((b) => !b.cited);
  const best = extra[0];
  return (
    <article className={`rounded-xl border border-line border-s-4 ${STYLE[p.status].stripe} bg-panel/40 p-3.5`}>
      <div className="flex flex-wrap items-start gap-2">
        <p dir="auto" className="min-w-0 flex-1 text-[14.5px] leading-snug">
          <span className="me-1.5 font-mono text-xs text-muted">P{p.i + 1}</span>{p.text}
          {p.cites.map((n) => <span key={n} className="cite">{n}</span>)}
        </p>
        <span className={`shrink-0 whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${STYLE[p.status].chip}`}>
          {STYLE[p.status].label(p.voices.length)}
        </span>
      </div>
      {p.voices.length > 0 ? (
        <div className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-1.5 text-[12px] text-text/80">
          <span className="text-muted">Backed by</span>
          {p.voices.map((id) => {
            const ns = p.backing.filter((b) => b.voice === id).map((b) => b.n);
            return (
              <span key={id} className="flex items-center gap-1.5">
                <Dot id={id} /> {voice(id)?.label}
                {ns.map((n) => <span key={n} className="cite !m-0">{n}</span>)}
              </span>
            );
          })}
        </div>
      ) : (
        <p className="mt-2.5 text-[12px] text-muted">
          None of the passages Prajna read clearly says this{p.cites.length ? ", including the cited one" : ""}. Check the source before you rely on it.
        </p>
      )}
      {best && (
        <div className="mt-2 rounded-lg border border-nv/30 bg-nv/[0.05] p-2.5 text-[12.5px]">
          <p className="flex flex-wrap items-center gap-1.5 font-medium text-nv">
            Also backed by {extra.length > 1 ? "sources" : "a source"} the answer doesn't cite:
            {extra.slice(0, 3).map((b) => <span key={b.n} className="cite !m-0">{b.n}</span>)}
          </p>
          {best.quote && <p dir="auto" className="mt-1 leading-relaxed text-text/75">“{best.quote}”</p>}
        </div>
      )}
    </article>
  );
}

export default function SourceMix({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<SourceMixResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [only, setOnly] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getSourceMix({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!res && turn.stage === "done" && turn.sources.length) load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, threadId, turn.stage]);

  if (turn.stage !== "done" || id == null || !threadId || !turn.sources.length) return null;
  if (loading && !res) {
    return (
      <div className="space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Counting independent voices: NVIDIA Embed is comparing the sources, Rerank is reading every point…</p>
        <div className="shimmer h-24 rounded-2xl" />
      </div>
    );
  }
  if (error && !res) {
    return (
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
        <AlertTriangle size={16} /> {error}
        <button onClick={() => load()} className="ms-auto rounded-lg border border-red-800 px-2.5 py-1 text-xs hover:bg-red-900/40">Try again</button>
      </div>
    );
  }
  if (!res) return null;
  const s = res.summary;
  const h = headline(res);
  const Icon = h.icon;
  const flagged = res.points.filter((p) => p.status !== "corroborated");
  const shown = only ? flagged : res.points;
  return (
    <div>
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <p className="text-[10.5px] font-semibold uppercase tracking-wide text-muted">Source mix · how independent are these sources?</p>
            <h3 className={`mt-0.5 font-display text-lg font-semibold leading-tight ${h.tone}`}>{s.verdict}</h3>
            <p className="mt-1 text-xs text-muted">
              <b className="text-text/85">{s.sources}</b> source{s.sources === 1 ? "" : "s"} ·{" "}
              <b className="text-text/85">{s.voices}</b> independent voice{s.voices === 1 ? "" : "s"}
              {s.echoes > 0 && <> · <b className="text-text/85">{s.echoes}</b> echo{s.echoes === 1 ? "" : "es"}</>}
              {res.mode === "nvidia"
                ? <> · compared by <span className="text-nv">NVIDIA Nemotron Embed 1B</span> and <span className="text-nv">Rerank 8B</span></>
                : " · identical wording and shared words only"}
            </p>
          </div>
          {s.score !== null && (
            <div className="flex w-full items-baseline gap-2 ps-[34px] sm:block sm:w-auto sm:shrink-0 sm:ps-0 sm:text-end"
              title="Share of the answer's points backed by two or more independent voices">
              <div className="font-display text-2xl font-semibold leading-none">{s.score}%</div>
              <div className="text-[10.5px] uppercase tracking-wide text-muted sm:mt-1">Corroborated</div>
            </div>
          )}
        </div>
        {s.points > 0 && <div className="mt-4"><Meter r={res} /></div>}
        {s.kinds.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5 text-[11px]">
            {s.kinds.map((k) => (
              <span key={k.kind} className="rounded-full border border-line bg-ink/20 px-2 py-0.5 text-text/80">
                {k.kind} <b className="font-mono">{k.count}</b>
              </span>
            ))}
          </div>
        )}
        {s.voices === 1 && s.sources > 1 && (
          <p className="mt-3 text-[12.5px] text-text/80">
            Every source comes from the same publisher, so nothing here is confirmed by an independent voice. For a cross-check,
            search again with <b>All sources</b> or <b>Academic</b>.
          </p>
        )}
        {res.warnings.length > 0 && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-amber-300/90">
            <span>{res.warnings.join(" · ")}</span>
            {res.mode !== "nvidia" && (
              <button onClick={() => load(true)} disabled={loading}
                className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
                <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Retry with NVIDIA
              </button>
            )}
          </div>
        )}
      </section>

      <Voices r={res} />
      <Echoes r={res} />

      {res.points.length > 0 && (
        <section className="mt-5">
          <div className="flex flex-wrap items-center gap-2 text-xs" role="group" aria-label="Show points">
            <h4 className="me-1 text-xs font-semibold uppercase tracking-wide text-muted">Each point, and who backs it</h4>
            <button onClick={() => setOnly(false)} aria-pressed={!only}
              className={`ms-auto rounded-full border px-2.5 py-1 transition ${!only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
              All points <span className="font-mono">{res.points.length}</span>
            </button>
            <button onClick={() => setOnly(true)} aria-pressed={only}
              className={`rounded-full border px-2.5 py-1 transition ${only ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:text-text"}`}>
              Rest on one voice <span className="font-mono">{flagged.length}</span>
            </button>
          </div>
          <div className="mt-3 space-y-3">
            {shown.map((p) => <Point key={p.i} p={p} r={res} />)}
            {only && !flagged.length && <p className="text-sm text-muted">Every point is backed by at least two independent voices.</p>}
          </div>
        </section>
      )}
      <p className="mt-4 text-[11px] text-muted">
        One voice = one publisher (a Wikipedia edition, a website), one lead author, or sources that copy each other. Echoes are
        sources whose passages are near-identical (NVIDIA Nemotron Embed 1B, cosine ≥ {res.thresholds.echo_cosine}) or share long runs
        of identical words. A point counts as backed by a source when NVIDIA Rerank 8B and shared words say its passage supports it,
        cited or not. Prajna weighs only the passages it retrieved.
      </p>
    </div>
  );
}
