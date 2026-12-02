import { AlertTriangle, Check, CircleHelp, ExternalLink, Loader2, RefreshCw, Scale, ShieldCheck, X } from "lucide-react";
import { useEffect, useState } from "react";
import { getAgreement, type AgreementResult, type AgreementSide, type AgreementStatus, type Turn } from "../lib/api";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, AgreementResult>();

const STATUS: Record<AgreementStatus, { label: string; cls: string; bar: string }> = {
  consensus: { label: "Sources agree", cls: "border-nv/50 bg-nv/10 text-nv", bar: "bg-nv" },
  single: { label: "One source", cls: "border-nv/30 text-nv/80", bar: "bg-nv/45" },
  disputed: { label: "Sources disagree", cls: "border-amber-500/50 bg-amber-500/10 text-amber-300", bar: "bg-amber-400" },
  contradicted: { label: "Contradicted", cls: "border-red-500/50 bg-red-500/10 text-red-300", bar: "bg-red-500" },
  unsupported: { label: "Not in sources", cls: "border-line text-muted", bar: "bg-line" },
};
const LEGEND: Record<AgreementStatus, string> = {
  consensus: "backed by 2+ sources", single: "backed by one source", disputed: "disputed",
  contradicted: "contradicted", unsupported: "not in sources",
};
const ORDER: AgreementStatus[] = ["consensus", "single", "disputed", "contradicted", "unsupported"];

/** "nvidia/nemotron-3.5-lightning-30b-a3b" -> "Nemotron 3.5 Lightning" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

function headline(r: AgreementResult) {
  const n = r.claims.length;
  const bad = r.counts.disputed + r.counts.contradicted;
  if (!n) return { icon: CircleHelp, tone: "text-muted", text: "Nothing to compare" };
  if (bad) return { icon: Scale, tone: "text-amber-300", text: `Sources disagree on ${bad} of ${n} claim${n > 1 ? "s" : ""}` };
  if (r.counts.consensus === n) return { icon: ShieldCheck, tone: "text-nv", text: `Every claim is backed by 2+ sources` };
  if (r.counts.consensus + r.counts.single === n) return { icon: ShieldCheck, tone: "text-nv", text: `All ${n} claims are backed, no source disagrees` };
  return { icon: CircleHelp, tone: "text-text", text: `${n - r.counts.unsupported} of ${n} claims are backed by a source` };
}

function Meter({ r }: { r: AgreementResult }) {
  const total = Math.max(1, r.claims.length);
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={ORDER.map((k) => `${r.counts[k]} ${LEGEND[k]}`).join(", ")}>
        {ORDER.map((k) => r.counts[k] > 0 && (
          <span key={k} className={`${STATUS[k].bar} border-e border-ink/60 last:border-0`} style={{ width: `${(r.counts[k] / total) * 100}%` }} />
        ))}
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        {ORDER.map((k) => (
          <span key={k} className="flex items-center gap-1.5">
            <span className={`h-2 w-2 rounded-sm ${STATUS[k].bar}`} /> <b className="font-mono text-text/85">{r.counts[k]}</b> {LEGEND[k]}
          </span>
        ))}
      </div>
    </div>
  );
}

function Quote({ s, against }: { s: AgreementSide; against?: boolean }) {
  const [a, b] = s.highlight ?? [0, 0];
  return (
    <div className="min-w-0 rounded-lg border border-line bg-ink/30 p-3">
      <a href={s.url} target="_blank" rel="noreferrer" className="group flex items-center gap-1.5 text-[13px] font-medium">
        <span className="cite !m-0">{s.n}</span>
        <span className="truncate group-hover:text-nv">{s.title}</span>
        <ExternalLink size={11} className="shrink-0 opacity-60" />
        <span className="ms-auto shrink-0 truncate text-[11px] font-normal text-muted">{s.domain}</span>
      </a>
      {s.says && <p dir="auto" className={`mt-2 text-[13px] ${against ? "text-red-200" : "text-text/90"}`}>“{s.says}”</p>}
      <p dir="auto" className="mt-2 text-[12.5px] leading-relaxed text-text/70">
        {s.cut_before && "… "}
        {s.highlight ? (
          <>{s.passage.slice(0, a)}<mark className={`rounded px-0.5 text-text ${against ? "bg-red-500/25" : "bg-nv/20"}`}>{s.passage.slice(a, b)}</mark>{s.passage.slice(b)}</>
        ) : s.passage}
        {s.cut_after && " …"}
      </p>
    </div>
  );
}

function Disagreements({ r }: { r: AgreementResult }) {
  if (!r.disagreements.length) return null;
  return (
    <section className="mt-6">
      <h3 className="flex items-center gap-2 text-sm font-semibold text-amber-300"><AlertTriangle size={15} /> Where sources disagree</h3>
      <p className="mt-1 text-xs text-muted">Both sides, quoted from the passages Prajna read. Check the originals before you rely on either.</p>
      <div className="mt-3 space-y-4">
        {r.disagreements.map((d) => (
          <article key={d.c} className="rounded-xl border border-amber-500/30 bg-amber-500/[0.04] p-3.5">
            <p dir="auto" className="text-[14.5px] leading-snug"><span className="me-1.5 font-mono text-xs text-muted">C{d.c}</span>{d.claim}</p>
            <div className="mt-3 grid gap-3 md:grid-cols-2">
              <div className="min-w-0 space-y-2">
                <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-nv"><Check size={12} /> Says this ({d.for.length})</div>
                {d.for.length ? d.for.map((s) => <Quote key={s.n} s={s} />) : <p className="text-xs text-muted">No source backs the claim as written.</p>}
              </div>
              <div className="min-w-0 space-y-2">
                <div className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-wide text-red-300"><X size={12} /> Says otherwise ({d.against.length})</div>
                {d.against.map((s) => <Quote key={s.n} s={s} against />)}
              </div>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function Cell({ v }: { v: "agree" | "differ" | "silent" }) {
  if (v === "agree") return <span title="Says the same" className="mx-auto grid h-6 w-6 place-items-center rounded-md bg-nv/15 text-nv"><Check size={13} /></span>;
  if (v === "differ") return <span title="Says something different" className="mx-auto grid h-6 w-6 place-items-center rounded-md bg-red-500/15 text-red-300"><X size={13} /></span>;
  return <span title="Doesn't mention it" className="mx-auto block h-1.5 w-1.5 rounded-full bg-line" />;
}

function Matrix({ r }: { r: AgreementResult }) {
  if (!r.claims.length || !r.sources.length) return null;
  return (
    <section className="mt-6">
      <h3 className="text-sm font-semibold">Claim × source matrix</h3>
      <p className="mt-1 text-xs text-muted">Each row is a claim from the answer, each column a source it was checked against.</p>
      <div className="scroll-thin mt-3 overflow-x-auto rounded-xl border border-line">
        <table className="w-full min-w-[34rem] border-collapse text-[13px]">
          <thead>
            <tr className="bg-panel-2/60 text-[11px] text-muted">
              <th className="px-3 py-2 text-start font-medium">Claim</th>
              {r.sources.map((s) => (
                <th key={s.n} className="w-9 px-1 py-2 font-medium" title={`${s.title} · ${s.domain}`}>
                  <a href={s.url} target="_blank" rel="noreferrer" className="cite !m-0">{s.n}</a>
                </th>
              ))}
              <th className="px-3 py-2 text-end font-medium">Verdict</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {r.claims.map((c) => (
              <tr key={c.c} className="align-middle">
                <td dir="auto" className="max-w-[22rem] px-3 py-2.5 leading-snug text-text/90">
                  <span className="me-1.5 font-mono text-[11px] text-muted">C{c.c}</span>{c.text}
                </td>
                {r.sources.map((s) => <td key={s.n} className="px-1 py-2.5 text-center"><Cell v={c.cells[String(s.n)] ?? "silent"} /></td>)}
                <td className="px-3 py-2.5 text-end">
                  <span className={`inline-block whitespace-nowrap rounded-full border px-2 py-0.5 text-[10.5px] font-medium ${STATUS[c.status].cls}`}>{STATUS[c.status].label}</span>
                  {c.status === "consensus" && c.sites > 0 && (
                    <span className="mt-1 block text-[10px] text-muted">{c.supports.length} sources · {c.sites} site{c.sites > 1 ? "s" : ""}</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
        <span className="flex items-center gap-1.5"><Cell v="agree" /> says the same</span>
        <span className="flex items-center gap-1.5"><Cell v="differ" /> says something different</span>
        <span className="flex items-center gap-1.5"><Cell v="silent" /> doesn't mention it</span>
      </div>
    </section>
  );
}

export default function Agreement({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<AgreementResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getAgreement({ turn_id: id, thread_id: threadId, refresh });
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

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to compare." : "The agreement check starts when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Nemotron is reading every claim against every source…</p>
        <div className="shimmer h-16 rounded-xl" />
        <div className="shimmer h-40 rounded-xl" />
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
  const h = headline(res);
  const Icon = h.icon;
  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <Icon size={22} className={`mt-0.5 shrink-0 ${h.tone}`} />
          <div className="min-w-0 flex-1">
            <h3 className={`font-display text-lg font-semibold leading-tight ${h.tone}`}>{h.text}</h3>
            <p className="mt-1 text-xs text-muted">
              {res.claims.length} claim{res.claims.length === 1 ? "" : "s"} from this answer checked against {res.sources.length} source{res.sources.length === 1 ? "" : "s"}
              {res.mode === "nvidia" ? <> · by <span className="text-nv">{short(res.model)}</span></> : " · word overlap only"}
              {res.agreement !== null && <> · agreement <b className="font-mono text-text/85">{Math.round(res.agreement * 100)}%</b></>}
            </p>
          </div>
          {res.mode === "lexical" && (
            <button onClick={() => load(true)} disabled={loading}
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
              <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Retry with NVIDIA
            </button>
          )}
        </div>
        <div className="mt-4"><Meter r={res} /></div>
        {res.note && <p className="mt-3 text-xs text-amber-300/90">{res.note}</p>}
      </section>
      <Disagreements r={res} />
      <Matrix r={res} />
      <p className="mt-4 text-[11px] text-muted">
        Agreement = claims backed by at least one source with no source saying otherwise, out of the claims any source talks about.
        Prajna judges only from the passages it retrieved; a source may say more elsewhere.
      </p>
    </div>
  );
}
