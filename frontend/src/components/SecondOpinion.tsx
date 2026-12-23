import { AlertTriangle, Check, CircleDot, Copy, Loader2, Plus, RefreshCw, Users } from "lucide-react";
import { useEffect, useState } from "react";
import { getSecondOpinion, type OpinionStatus, type SecondOpinionResult, type Turn } from "../lib/api";
import { langDir } from "../lib/langs";

// results survive tab switches within the session (the server also caches them on the answer)
const memo = new Map<number, SecondOpinionResult>();

const STATUS: Record<OpinionStatus, { label: string; tone: string; bar: string; dot: string }> = {
  agree: { label: "Both say this", tone: "text-nv", bar: "bg-nv", dot: "bg-nv" },
  differs: { label: "They differ", tone: "text-amber-300", bar: "bg-amber-400", dot: "bg-amber-400" },
  only_first: { label: "Only this answer", tone: "text-muted", bar: "bg-muted/50", dot: "bg-muted/60" },
  only_second: { label: "Only the second opinion", tone: "text-sky-300", bar: "bg-sky-400/70", dot: "bg-sky-400" },
};

type Side = "first" | "second";
type Sources = SecondOpinionResult["sources"];

function Cites({ nums, sources }: { nums: number[]; sources: Sources }) {
  return (
    <>
      {nums.map((n) => {
        const s = sources.find((x) => x.n === n);
        return s?.url
          ? <a key={n} href={s.url} target="_blank" rel="noreferrer" className="cite" title={s.title} onClick={(e) => e.stopPropagation()}>{n}</a>
          : <span key={n} className="cite">{n}</span>;
      })}
    </>
  );
}

/** Highlights the numbers that differ between the two sentences. */
export function Marked({ text, nums }: { text: string; nums?: string[] }) {
  if (!nums?.length) return <>{text}</>;
  const esc = nums.map((n) => n.replace(/\d(?=(\d{3})+(?!\d))/g, "$&,?").replace(/\./g, "\\.")).join("|");
  const rx = new RegExp(`(${esc})`, "g");
  return (
    <>
      {text.split(rx).map((part, k) => (k % 2 ? <mark key={k} className="rounded bg-amber-400/25 px-0.5 font-medium text-text">{part}</mark> : <span key={k}>{part}</span>))}
    </>
  );
}

function Meter({ s }: { s: SecondOpinionResult["summary"] }) {
  const total = s.points + s.only_second || 1;
  const parts: [OpinionStatus, number][] = [["agree", s.agree], ["differs", s.differs], ["only_first", s.only_first], ["only_second", s.only_second]];
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-panel-2" role="img"
        aria-label={`${s.agree} points in both answers, ${s.differs} differ, ${s.only_first} only in this answer, ${s.only_second} only in the second opinion`}>
        {parts.map(([k, v]) => v > 0 && <span key={k} className={`${STATUS[k].bar} h-full`} style={{ width: `${(v / total) * 100}%` }} />)}
      </div>
      <div className="mt-2.5 flex flex-wrap gap-x-4 gap-y-1.5 text-xs">
        {parts.map(([k, v]) => (
          <span key={k} className="flex items-center gap-1.5 text-muted">
            <span className={`h-2 w-2 rounded-full ${STATUS[k].dot}`} />
            <span className="font-mono text-text">{v}</span> {STATUS[k].label.toLowerCase()}
          </span>
        ))}
      </div>
    </div>
  );
}

export default function SecondOpinion({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<SecondOpinionResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [active, setActive] = useState<{ side: Side; k: number } | null>(null);
  const [copied, setCopied] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getSecondOpinion({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
      setActive(null);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (id == null) return;
    const m = memo.get(id);
    if (m) setRes(m);
    else if (turn.stage === "done" && !loading) { setRes(null); load(); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, threadId, turn.stage]);

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to compare." : "The second opinion starts when the answer is finished."}</p>;
  }

  if (!res) {
    return error ? (
      <div className="mt-6 flex flex-wrap items-center gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
        <AlertTriangle size={16} /> {error}
        <button onClick={() => load()} className="ms-auto rounded-lg border border-red-800 px-2.5 py-1 text-xs hover:bg-red-900/40">Try again</button>
      </div>
    ) : (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted">
          <Loader2 size={14} className="animate-spin text-nv" />
          A second, independent NVIDIA model is writing its own answer from the same {turn.sources.length || ""} sources, without seeing this one. This takes about 15-45 seconds…
        </p>
        <div className="shimmer h-28 rounded-xl" />
        <div className="grid gap-3 md:grid-cols-2"><div className="shimmer h-56 rounded-xl" /><div className="shimmer h-56 rounded-xl" /></div>
      </div>
    );
  }

  const s = res.summary;
  const dir = langDir(res.lang);
  const differs = res.points.filter((p) => p.status === "differs" && p.match !== null);
  const linked = (side: Side, k: number) => {
    if (!active) return false;
    if (active.side === side) return active.k === k;
    if (active.side === "first") return res.points[active.k]?.match === k;
    return res.second[active.k]?.match === k;
  };
  const pick = (side: Side, k: number) => setActive(active && active.side === side && active.k === k ? null : { side, k });
  const copy = async () => {
    const refs = res.sources.map((x) => `[${x.n}] ${x.title} — ${x.url}`).join("\n");
    await navigator.clipboard.writeText(`Second opinion (${res.model_name ? `NVIDIA ${res.model_name}` : "the sources' own sentences"}):\n\n${res.answer}\n\nSources:\n${refs}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };
  const tone = s.differs ? "text-amber-300" : s.consensus >= 75 ? "text-nv" : s.consensus >= 50 ? "text-text" : "text-muted";

  const row = (side: Side, k: number, text: string, cites: number[], status: OpinionStatus, nums?: string[]) => (
    <li key={k}>
      <button onClick={() => pick(side, k)} aria-pressed={linked(side, k)} dir={dir}
        title={status === "agree" || status === "differs" ? "Show the matching point in the other answer" : STATUS[status].label}
        className={`w-full rounded-lg border px-3 py-2 text-left text-[14px] leading-relaxed transition ${
          linked(side, k) ? "border-nv/60 bg-nv-soft" : "border-transparent hover:bg-panel"}`}>
        <span className={`me-2 inline-block h-2 w-2 rounded-full align-middle ${STATUS[status].dot}`} aria-hidden />
        <Marked text={text} nums={nums} /><Cites nums={cites} sources={res.sources} />
        <span className={`mt-0.5 block text-[11px] ${STATUS[status].tone}`}>{STATUS[status].label}</span>
      </button>
    </li>
  );

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-[10.5px] uppercase tracking-wide text-muted">Second opinion</p>
            <p className="mt-1 flex flex-wrap items-baseline gap-x-3">
              <span className={`font-display text-3xl font-semibold leading-none ${tone}`}>{s.consensus}%</span>
              <span className="text-sm font-medium">{s.verdict}</span>
            </p>
            <p className="mt-1 text-[12px] text-muted">{s.agree} of {s.points} points in this answer are confirmed by the second opinion</p>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={copy} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text">
              {copied ? <Check size={12} className="text-nv" /> : <Copy size={12} />} {copied ? "Copied" : "Copy second opinion"}
            </button>
            <button onClick={() => load(true)} disabled={loading} title="Ask the second model again"
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
              <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> Ask again
            </button>
          </div>
        </div>
        <div className="mt-4"><Meter s={s} /></div>
        <p className="mt-3 text-xs text-muted">
          Answer by <span className="text-text">NVIDIA {res.first_model ?? "Nemotron"}</span> ·{" "}
          {res.model_name
            ? <>second opinion by <span className="text-nv">NVIDIA {res.model_name}</span>, written from the same sources without seeing the answer{res.seconds ? ` (${res.seconds}s)` : ""}</>
            : <>second opinion: the sources' own sentences (no second model available)</>}
          {" "}· matched {res.rerank ? <>by <span className="text-nv">NVIDIA Nemotron Rerank 8B</span> and shared words</> : <>by shared words</>}
        </p>
        {res.warnings.length > 0 && <p className="mt-2 text-xs text-amber-300/90">{res.warnings.join(" · ")}</p>}
      </section>

      {differs.length > 0 && (
        <section className="mt-5 rounded-2xl border border-amber-400/40 bg-amber-950/20 p-4">
          <h3 className="flex items-center gap-2 text-sm font-semibold"><AlertTriangle size={15} className="text-amber-300" /> Where the two answers differ</h3>
          <p className="mt-1 text-xs text-muted">Both models read the same sources and still wrote different figures. Open the cited sources to see which one is right.</p>
          <ul className="mt-3 space-y-3">
            {differs.map((p) => {
              const b = res.second[p.match!];
              return (
                <li key={p.i} className="grid gap-2 md:grid-cols-2">
                  <div className="rounded-xl border border-line bg-panel/70 p-3">
                    <p className="text-[10.5px] uppercase tracking-wide text-muted">This answer</p>
                    <p dir={dir} className="mt-1 text-[14px] leading-relaxed"><Marked text={p.text} nums={p.numbers?.first} /><Cites nums={p.cites} sources={res.sources} /></p>
                  </div>
                  <div className="rounded-xl border border-line bg-panel/70 p-3">
                    <p className="text-[10.5px] uppercase tracking-wide text-muted">Second opinion</p>
                    <p dir={dir} className="mt-1 text-[14px] leading-relaxed"><Marked text={b.text} nums={p.numbers?.second} /><Cites nums={b.cites} sources={res.sources} /></p>
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      )}

      <section className="relative mt-5 grid gap-4 md:grid-cols-2">
        {loading && <div className="absolute inset-0 z-10 flex items-start justify-center rounded-xl bg-ink/40 pt-8"><Loader2 className="animate-spin text-nv" /></div>}
        <div className="min-w-0 rounded-2xl border border-line p-3">
          <h3 className="flex items-center gap-2 px-1 pb-2 text-sm font-medium"><CircleDot size={14} className="text-muted" /> This answer <span className="font-normal text-muted">· {res.first_model ?? "Nemotron"}</span></h3>
          <ul className="space-y-0.5">{res.points.map((p) => row("first", p.i, p.text, p.cites, p.status, p.numbers?.first))}</ul>
        </div>
        <div className="min-w-0 rounded-2xl border border-line p-3">
          <h3 className="flex items-center gap-2 px-1 pb-2 text-sm font-medium"><Users size={14} className="text-nv" /> Second opinion <span className="font-normal text-muted">· {res.model_name ?? "the sources"}</span></h3>
          {res.second.length ? (
            <ul className="space-y-0.5">
              {res.second.map((b) => row("second", b.j, b.text, b.cites, b.status,
                b.status === "differs" && b.match !== null ? res.points[b.match]?.numbers?.second : undefined))}
            </ul>
          ) : <p className="px-1 text-sm text-muted">No second answer could be written for this question.</p>}
        </div>
      </section>
      <p className="mt-3 flex items-center gap-1.5 text-[12px] text-muted"><Plus size={12} /> Tap a point to see the matching point in the other answer.</p>

      <p className="mt-4 text-[11px] text-muted">
        The second model gets the same numbered passages and the same instructions as the first, but never sees the first answer.
        Every point is then matched in code: match = 60% NVIDIA Rerank 8B + 40% shared words; two points agree from a match of{" "}
        {Math.round(res.agree_at * 100)} out of 100 and differ when they talk about the same thing but none of their numbers or dates is the same. Two models agreeing is not proof;
        two models disagreeing is a good reason to check the source.
      </p>
    </div>
  );
}
