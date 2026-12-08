import { AlertTriangle, BookOpenCheck, Check, ExternalLink, Loader2, RefreshCw, RotateCcw, Trophy, X } from "lucide-react";
import { useEffect, useState } from "react";
import { getQuiz, type QuizQuestion, type QuizResult, type Turn } from "../lib/api";

// quizzes and picks survive tab switches within the session (the server also caches the quiz on the answer)
const memo = new Map<number, QuizResult>();
const picksMemo = new Map<number, Record<number, number>>();

/** "nvidia/nemotron-3.5-lightning-30b-a3b" -> "Nemotron 3.5 Lightning" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const LETTERS = ["A", "B", "C", "D"];

function verdict(score: number, total: number) {
  const r = score / Math.max(1, total);
  if (r === 1) return "Perfect. You really read this answer.";
  if (r >= 0.6) return "Good grasp. Check the proof under the ones you missed.";
  return "Worth another read. Each question links to the passage that settles it.";
}

function Question({ q, i, pick, onPick, source }: {
  q: QuizQuestion; i: number; pick: number | undefined; onPick: (o: number) => void;
  source?: QuizResult["sources"][number];
}) {
  const done = pick !== undefined;
  const right = done && pick === q.answer;
  return (
    <li className="rounded-2xl border border-line bg-panel/60 p-4">
      <div className="flex items-start gap-3">
        <span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-full bg-panel-2 font-mono text-[11px] text-muted">{i + 1}</span>
        <p dir="auto" className="min-w-0 flex-1 text-[15px] font-medium leading-snug">{q.q}</p>
        {done && (right
          ? <span className="flex shrink-0 items-center gap-1 rounded-full bg-nv/15 px-2 py-0.5 text-[11px] font-medium text-nv"><Check size={12} /> Correct</span>
          : <span className="flex shrink-0 items-center gap-1 rounded-full bg-red-500/15 px-2 py-0.5 text-[11px] font-medium text-red-300"><X size={12} /> Not quite</span>)}
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-2" role="group" aria-label={`Options for question ${i + 1}`}>
        {q.options.map((o, k) => {
          const isAnswer = k === q.answer;
          const chosen = pick === k;
          const cls = !done
            ? "border-line hover:border-nv/60 hover:bg-nv-soft"
            : isAnswer
              ? "border-nv/70 bg-nv/10 text-text"
              : chosen
                ? "border-red-500/60 bg-red-500/10 text-text"
                : "border-line opacity-60";
          return (
            <button key={k} onClick={() => !done && onPick(k)} disabled={done} aria-pressed={chosen}
              className={`flex min-h-[2.75rem] items-center gap-2.5 rounded-xl border px-3 py-2 text-start text-[14px] transition disabled:cursor-default ${cls}`}>
              <span className={`grid h-6 w-6 shrink-0 place-items-center rounded-md font-mono text-[11px] ${
                done && isAnswer ? "bg-nv text-white" : done && chosen ? "bg-red-500 text-white" : "bg-panel-2 text-muted"}`}>
                {done && isAnswer ? <Check size={13} /> : done && chosen ? <X size={13} /> : LETTERS[k]}
              </span>
              <span dir="auto" className="min-w-0">{o}</span>
            </button>
          );
        })}
      </div>
      {done && (
        <div className="mt-3 rounded-xl border border-line bg-ink/20 p-3 text-[13px]">
          {q.why && <p dir="auto" className="text-text/90">{q.why}</p>}
          {q.quote && (
            <blockquote dir="auto" className={`${q.why ? "mt-2" : ""} border-s-2 border-nv/60 ps-3 text-text/75`}>“{q.quote}”</blockquote>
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
      )}
    </li>
  );
}

export default function Quiz({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<QuizResult | null>(id != null ? memo.get(id) ?? null : null);
  const [picks, setPicks] = useState<Record<number, number>>(id != null ? picksMemo.get(id) ?? {} : {});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getQuiz({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
      reset();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };
  const reset = () => {
    setPicks({});
    if (id != null) picksMemo.delete(id);
  };
  const pick = (qi: number, o: number) => {
    setPicks((p) => {
      const next = { ...p, [qi]: o };
      if (id != null) picksMemo.set(id, next);
      return next;
    });
  };

  useEffect(() => {
    if (!res && turn.stage === "done") load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, threadId, turn.stage]);

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to quiz you on." : "The quiz is ready when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Nemotron is writing questions, and Prajna is checking each one against its source…</p>
        <div className="shimmer h-28 rounded-2xl" />
        <div className="shimmer h-28 rounded-2xl" />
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

  const total = res.questions.length;
  const answered = Object.keys(picks).length;
  const score = res.questions.reduce((n, q, i) => n + (picks[i] === q.answer ? 1 : 0), 0);
  const finished = total > 0 && answered === total;
  const src = (n: number) => res.sources.find((s) => s.n === n);

  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          {finished ? <Trophy size={22} className="mt-0.5 shrink-0 text-nv" /> : <BookOpenCheck size={22} className="mt-0.5 shrink-0 text-nv" />}
          <div className="min-w-0 flex-1">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {!total ? "No quiz for this answer" : finished ? `You scored ${score} / ${total}` : "Quiz me on this answer"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              {finished ? verdict(score, total) + " " : ""}
              {total > 0 && <>{total} question{total === 1 ? "" : "s"}, each proven by a quote Prajna found in the cited source</>}
              {res.mode === "nvidia" ? <> · written by <span className="text-nv">{short(res.model)}</span></> : total ? " · built from the answer's numbers" : ""}
              {res.dropped > 0 && <> · {res.dropped} unproven question{res.dropped === 1 ? "" : "s"} removed</>}
            </p>
          </div>
          <div className="flex w-full shrink-0 gap-2 ps-[34px] sm:w-auto sm:ps-0">
            {answered > 0 && (
              <button onClick={reset} className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text">
                <RotateCcw size={12} /> Start over
              </button>
            )}
            <button onClick={() => load(true)} disabled={loading}
              className="flex items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
              <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> {res.mode === "nvidia" ? "New questions" : "Retry with NVIDIA"}
            </button>
          </div>
        </div>
        {total > 0 && (
          <div className="mt-4 flex gap-1.5" role="img" aria-label={`${answered} of ${total} answered, ${score} correct`}>
            {res.questions.map((q, i) => (
              <span key={i} className={`h-1.5 flex-1 rounded-full ${
                picks[i] === undefined ? "bg-panel-2" : picks[i] === q.answer ? "bg-nv" : "bg-red-500"}`} />
            ))}
          </div>
        )}
        {res.note && <p className="mt-3 text-xs text-amber-300/90">{res.note}</p>}
        {error && <p className="mt-3 text-xs text-red-300">{error}</p>}
      </section>

      {total > 0 && (
        <ol className="mt-4 space-y-3">
          {res.questions.map((q, i) => (
            <Question key={`${q.q}-${i}`} q={q} i={i} pick={picks[i]} onPick={(o) => pick(i, o)} source={src(q.cite)} />
          ))}
        </ol>
      )}
      <p className="mt-4 text-[11px] text-muted">
        Questions come only from the sources behind this answer. Prajna keeps a question only if its proof quote is really in the
        cited passage and the right option is backed by it; the order of the options is shuffled in code.
      </p>
    </div>
  );
}
