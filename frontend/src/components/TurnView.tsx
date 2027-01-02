import { AlertTriangle, BadgeCheck, BookA, Library, BookOpenCheck, Check, Copy, CornerDownRight, GraduationCap, Languages, Layers, Loader2, ScanEye, Sparkles, Zap, Columns2, History, Scale, MapPinned, Network, Waypoints, TrendingUp, ListChecks, Users, Shapes, FileSearch, CalendarClock, ScrollText, FilePenLine, FlaskConical, Activity, Images, Database } from "lucide-react";
import { useRef, useState } from "react";
import { isPaper, splitPair, timelineTopic, translateAnswer, type GlossaryTerm, type Turn } from "../lib/api";
import { LANGS, langDir, langName } from "../lib/langs";
import Agreement from "./Agreement";
import AskSources from "./AskSources";
import CiteCheck from "./CiteCheck";
import Origins from "./Origins";
import EditWatch from "./EditWatch";
import Interest from "./Interest";
import Pictures from "./Pictures";
import Books from "./Books";
import Datasets from "./Datasets";
import HeldUp from "./HeldUp";
import Coverage from "./Coverage";
import EasyRead from "./EasyRead";
import SecondOpinion from "./SecondOpinion";
import UpdateCheck from "./UpdateCheck";
import SourceMix from "./SourceMix";
import Answer from "./Answer";
import FactCard from "./FactCard";
import Glossary from "./Glossary";
import Freshness from "./Freshness";
import InfographicButton from "./Infographic";
import ListenButton from "./Listen";
import GlassBox from "./GlassBox";
import Quiz from "./Quiz";
import Places from "./Places";
import Connections from "./Connections";
import Trends from "./Trends";
import MindMap from "./MindMap";
import ResearchPanel from "./ResearchPanel";
import { ShareButton } from "./Share";
import Sources, { SourceList, SourceSkeleton } from "./Sources";
import SearchProgress from "./SearchProgress";

const STEPS = [
  { id: "planning", label: "Plan" },
  { id: "reading", label: "Search & rank" },
  { id: "writing", label: "Write" },
];

function Steps({ stage, status }: { stage: Turn["stage"]; status: string }) {
  const idx = STEPS.findIndex((s) => s.id === stage);
  return (
    <div className="flex items-center gap-3 text-xs text-muted">
      {STEPS.map((s, i) => (
        <span key={s.id} className={`flex items-center gap-1.5 ${i <= idx ? "text-text" : ""}`}>
          {i < idx ? <Check size={12} className="text-nv" /> : i === idx ? <Loader2 size={12} className="animate-spin text-nv" /> : <span className="h-1.5 w-1.5 rounded-full bg-line" />}
          {s.label}
        </span>
      ))}
      <span className="hidden truncate sm:inline">· {status}</span>
    </div>
  );
}

/** One-click answer language switch: re-rendered by the NIM LLM, same sources, same [n] citations. */
function LangBar({ turn, threadId, onLang }: {
  turn: Turn; threadId: string | null; onLang: (code: string, text?: string) => void;
}) {
  const [pending, setPending] = useState<string | null>(null);
  const [note, setNote] = useState("");
  const original = turn.lang ?? "en";
  const shown = turn.shownLang ?? original;

  const pick = async (code: string) => {
    if (pending || code === shown) return;
    setNote("");
    if (code === original || turn.translations?.[code]) {
      onLang(code);
      if (turn.turnId != null) translateAnswer({ text: turn.answer, lang: code, n_sources: turn.sources.length, turn_id: turn.turnId, thread_id: threadId }).catch(() => {});
      return;
    }
    setPending(code);
    try {
      const r = await translateAnswer({
        text: turn.answer, lang: code, n_sources: turn.sources.length, turn_id: turn.turnId, thread_id: threadId,
      });
      if (r.ok) onLang(code, r.text);
      else setNote(r.message || "Translation unavailable right now.");
    } catch (e) {
      setNote((e as Error).message);
    } finally {
      setPending(null);
    }
  };

  return (
    <div className="mt-5">
      <div className="flex flex-wrap items-center gap-1" role="group" aria-label="Answer language">
        <Languages size={14} className="me-1 text-muted" />
        {LANGS.map((l) => (
          <button
            key={l.code}
            onClick={() => pick(l.code)}
            disabled={!!pending}
            aria-pressed={shown === l.code}
            title={l.code === original ? `${l.label} (original)` : `Show this answer in ${l.label}`}
            className={`flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs transition disabled:cursor-wait ${
              shown === l.code ? "border-nv/70 bg-nv-soft text-nv" : "border-line text-muted hover:border-nv/50 hover:text-text"
            }`}
          >
            {pending === l.code && <Loader2 size={11} className="animate-spin" />}
            <span>{l.label}</span>
          </button>
        ))}
      </div>
      {shown !== original && (
        <p className="mt-2 text-xs text-muted">
          Translated from {langName(original)} by NVIDIA NIM · same sources, every [n] citation kept ·{" "}
          <button className="underline underline-offset-2 hover:text-text" onClick={() => pick(original)}>show original</button>
        </p>
      )}
      {note && <p className="mt-2 text-xs text-amber-300/90">{note}</p>}
    </div>
  );
}

type Tab = "answer" | "easyread" | "sources" | "citations" | "origins" | "edits" | "interest" | "pictures" | "books" | "datasets" | "heldup" | "coverage" | "second" | "updates" | "agreement" | "quiz" | "mindmap" | "map" | "connections" | "trends" | "research" | "glassbox";
const TABS: { id: Tab; label: string; icon: typeof Sparkles }[] = [
  { id: "answer", label: "Answer", icon: Sparkles },
  { id: "easyread", label: "Easy read", icon: BookA },
  { id: "sources", label: "Sources", icon: Layers },
  { id: "citations", label: "Citations", icon: BadgeCheck },
  { id: "origins", label: "Originals", icon: ScrollText },
  { id: "edits", label: "Edit watch", icon: FilePenLine },
  { id: "interest", label: "Interest", icon: Activity },
  { id: "pictures", label: "Pictures", icon: Images },
  { id: "books", label: "Books", icon: Library },
  { id: "datasets", label: "Datasets", icon: Database },
  { id: "heldup", label: "Held up?", icon: FlaskConical },
  { id: "coverage", label: "Coverage", icon: ListChecks },
  { id: "second", label: "Second opinion", icon: Users },
  { id: "updates", label: "Update check", icon: CalendarClock },
  { id: "agreement", label: "Agreement", icon: Scale },
  { id: "quiz", label: "Quiz", icon: BookOpenCheck },
  { id: "mindmap", label: "Mind map", icon: Network },
  { id: "map", label: "Map", icon: MapPinned },
  { id: "connections", label: "Connections", icon: Waypoints },
  { id: "trends", label: "Trends", icon: TrendingUp },
  { id: "research", label: "Research", icon: GraduationCap },
  { id: "glassbox", label: "Glass box", icon: ScanEye },
];

export default function TurnView({ turn, onFollowup, live, threadId, onLang, onCompare, onTimeline }: {
  turn: Turn; onFollowup: (q: string) => void; live: boolean;
  threadId: string | null; onLang: (code: string, text?: string) => void;
  onCompare?: (a: string, b: string) => void;
  onTimeline?: (topic: string) => void;
}) {
  const pair = splitPair(turn.question);
  const tlTopic = pair ? null : timelineTopic(turn.question);
  const [tab, setTab] = useState<Tab>("answer");
  const top = useRef<HTMLElement>(null);
  const askRef = useRef<HTMLDivElement>(null);
  const [copied, setCopied] = useState(false);
  const [terms, setTerms] = useState<GlossaryTerm[]>([]);
  const streaming = live && turn.stage === "writing";
  const done = turn.stage === "done";
  const chat = turn.meta?.kind === "chat";          // small talk: a friendly reply, nothing to check
  const shown = turn.shownLang ?? turn.lang;
  const text = (shown && shown !== turn.lang && turn.translations?.[shown]) || turn.answer;
  const dir = langDir(shown && turn.translations?.[shown] ? shown : turn.lang);

  const copy = async () => {
    const refs = turn.sources.map((s) => `[${s.n}] ${s.title} — ${s.url}`).join("\n");
    await navigator.clipboard.writeText(`${text}\n\nSources:\n${refs}`);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <article ref={top} className="scroll-mt-20 border-b border-line pb-10">
      <h2 dir="auto" className="font-display text-[1.7rem] leading-tight font-semibold tracking-tight md:text-3xl">{turn.question}</h2>
      {pair && onCompare && (
        <button onClick={() => onCompare(pair[0], pair[1])}
          className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv transition hover:border-nv">
          <Columns2 size={13} /> See {pair[0]} vs {pair[1]} as a cited table
        </button>
      )}
      {tlTopic && onTimeline && (
        <button onClick={() => onTimeline(tlTopic)}
          className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-nv/40 bg-nv-soft px-3 py-1 text-xs font-medium text-nv transition hover:border-nv">
          <History size={13} /> See {tlTopic.length < turn.question.trim().length - 3 ? tlTopic : "this"} as a dated timeline
        </button>
      )}

      <div className="scroll-thin mt-4 flex items-center gap-3.5 overflow-x-auto border-b border-line text-[13px] sm:gap-5 sm:text-sm">
        {TABS.filter((x) => (!chat || x.id === "answer") && (x.id !== "heldup" || turn.sources.some(isPaper)) && (x.id !== "interest" || turn.sources.some((s) => /wikipedia\.org\/wiki\//.test(s.url)))).map(({ id: t, label, icon: Icon }) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            aria-pressed={tab === t}
            title={t === "sources" ? "Every source, and how independent they really are: publishers, sources that echo each other, and which points two or more independent voices back (NVIDIA Embed 1B + Rerank 8B)"
              : t === "glassbox" ? "See every step behind this answer: NVIDIA models, timings, rerank scores"
              : t === "easyread" ? "The same answer in short sentences and everyday words, every sentence checked and traced back to its source (NVIDIA Nemotron + Rerank 8B)"
              : t === "citations" ? "Check every citation: does the cited source really back its sentence? Scored by NVIDIA Rerank 8B"
              : t === "origins" ? "Go one step further back than Wikipedia: the news articles, books and papers Wikipedia itself cites for each sentence"
              : t === "edits" ? "Was the Wikipedia text behind this answer edited in the last 30 days, or is the article being fought over? From Wikipedia's own edit history (NVIDIA Rerank 8B + Nemotron)"
              : t === "interest" ? "How many people are reading about this right now, the days it spiked and what was in the news then (Wikimedia Pageviews + Wikipedia Current events + NVIDIA Rerank 8B + Nemotron)"
              : t === "pictures" ? "Free pictures you can reuse: photos, maps and diagrams from Wikimedia Commons with their author, licence and a ready credit line (NVIDIA Rerank 8B + Nemotron)"
              : t === "books" ? "Real books to read next: the books Wikipedia's editors cite for this topic and more from Open Library, with where to read or borrow them free (NVIDIA Rerank 8B + Nemotron)"
              : t === "datasets" ? "Real open datasets to work with: from Hugging Face and Zenodo, each with its licence, size, formats, a download link or Python code and a citation (NVIDIA Nemotron + Rerank 8B)"
              : t === "heldup" ? "Has the research behind this answer held up? Retractions, preprints, and what later papers citing it say (OpenAlex + NVIDIA Rerank 8B + Nemotron)"
              : t === "coverage" ? "What a complete answer to this question needs, and which parts the answer and its sources really cover (NVIDIA Nemotron + Rerank 8B)"
              : t === "second" ? "A second, independent NVIDIA model answers from the same sources without seeing this answer: see where the two agree and differ"
              : t === "updates" ? "Is this answer still true? Prajna asks the question again today and shows point by point what changed since"
              : t === "agreement" ? "Where the sources agree and disagree, claim by claim"
              : t === "quiz" ? "Test yourself on this answer: every question is proven by a quote from its source"
              : t === "mindmap" ? "The answer's key facts as a mind map: every fact is backed by a quote from its source"
              : t === "map" ? "Every place this answer names, on a map, linked to the sentence and source that name it"
              : t === "connections" ? "How the people, places and organisations in this answer are linked, from Wikidata's record"
              : t === "trends" ? "Population, revenue, GDP and more over time, from Wikidata, with a source for every point and the answer's figures checked" : undefined}
            className={`-mb-px flex shrink-0 items-center gap-1.5 border-b-2 pb-2.5 transition ${
              tab === t ? "border-nv text-text" : "border-transparent text-muted hover:text-text"
            }`}
          >
            <Icon size={14} />
            {label}
            {t === "sources" && turn.sources.length > 0 && <span className="font-mono text-xs text-muted">{turn.sources.length}</span>}
          </button>
        ))}
        {!done && turn.stage !== "error" && turn.answer && (
          <div className="ml-auto hidden pb-2.5 sm:block">
            <Steps stage={turn.stage} status={turn.status} />
          </div>
        )}
      </div>

      {tab === "easyread" ? (
        <EasyRead turn={turn} threadId={threadId} />
      ) : tab === "citations" ? (
        <CiteCheck turn={turn} threadId={threadId} />
      ) : tab === "origins" ? (
        <Origins turn={turn} threadId={threadId} />
      ) : tab === "edits" ? (
        <EditWatch turn={turn} threadId={threadId} />
      ) : tab === "interest" ? (
        <Interest turn={turn} threadId={threadId} />
      ) : tab === "pictures" ? (
        <Pictures turn={turn} threadId={threadId} />
      ) : tab === "books" ? (
        <Books turn={turn} threadId={threadId} />
      ) : tab === "datasets" ? (
        <Datasets turn={turn} threadId={threadId} />
      ) : tab === "heldup" ? (
        <HeldUp turn={turn} threadId={threadId} />
      ) : tab === "coverage" ? (
        <Coverage turn={turn} threadId={threadId} onAsk={onFollowup} />
      ) : tab === "second" ? (
        <SecondOpinion turn={turn} threadId={threadId} />
      ) : tab === "updates" ? (
        <UpdateCheck turn={turn} threadId={threadId} onAsk={onFollowup} />
      ) : tab === "agreement" ? (
        <Agreement turn={turn} threadId={threadId} />
      ) : tab === "quiz" ? (
        <Quiz turn={turn} threadId={threadId} />
      ) : tab === "mindmap" ? (
        <MindMap turn={turn} threadId={threadId} />
      ) : tab === "map" ? (
        <Places turn={turn} threadId={threadId} />
      ) : tab === "connections" ? (
        <Connections turn={turn} threadId={threadId} onAsk={onFollowup} />
      ) : tab === "trends" ? (
        <Trends turn={turn} threadId={threadId} />
      ) : tab === "glassbox" ? (
        <GlassBox turn={turn} />
      ) : tab === "research" ? (
        <ResearchPanel query={turn.queries[0] || turn.question} />
      ) : tab === "sources" ? (
        <div className="mt-5">
          {!chat && <SourceMix turn={turn} threadId={threadId} />}
          <h4 className={`${!chat && turn.stage === "done" && turn.turnId != null && threadId ? "mt-6" : ""} mb-2 text-xs font-semibold uppercase tracking-wide text-muted`}>All sources</h4>
          <SourceList sources={turn.sources} />
        </div>
      ) : (
        <>
          {turn.queries.length > 0 && (
            <p className="mt-4 flex flex-wrap items-center gap-1.5 text-xs text-muted">
              Searched:
              {turn.queries.map((q) => (
                <span key={q} className="rounded-md bg-panel px-2 py-0.5 font-mono">{q}</span>
              ))}
            </p>
          )}
          <div className="mt-4">
            {turn.sources.length ? <Sources sources={turn.sources} /> : turn.stage !== "done" && turn.stage !== "error" ? <SourceSkeleton /> : null}
          </div>

          <div className="mt-6">
            {turn.answer ? (
              <Answer text={text} sources={turn.sources} streaming={streaming} dir={dir} evidence={done ? turn.evidence : undefined}
                terms={done && text === turn.answer ? terms : undefined} onAsk={onFollowup} />
            ) : turn.stage !== "error" ? (
              <SearchProgress turn={turn} />
            ) : null}
          </div>

          {turn.error && (
            <div className="mt-4 flex items-center gap-2 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
              <AlertTriangle size={16} /> {turn.error}
            </div>
          )}

          {done && turn.answer && <LangBar turn={turn} threadId={threadId} onLang={onLang} />}

          {done && (
            <div className="mt-5 flex flex-wrap items-center gap-3 text-xs text-muted">
              <button onClick={copy} className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text">
                {copied ? <Check size={13} className="text-nv" /> : <Copy size={13} />} {copied ? "Copied" : "Copy"}
              </button>
              {turn.answer && <ListenButton text={text} lang={shown} />}
              {turn.answer && !chat && turn.turnId != null && (
                <button onClick={() => { setTab("quiz"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Test yourself: multiple-choice questions, each proven by a source">
                  <BookOpenCheck size={13} /> Quiz me
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && (
                <button onClick={() => { setTab("easyread"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Read this answer in plain words, with the reading level before and after">
                  <BookA size={13} /> Easy read
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && /\[\d{1,2}\]/.test(turn.answer) && (
                <button onClick={() => { setTab("citations"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Does each cited source really back its sentence? Scored by NVIDIA Rerank 8B">
                  <BadgeCheck size={13} /> Check citations
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.some((x) => /wikipedia\.org\/wiki\//.test(x.url)) && (
                <button onClick={() => { setTab("origins"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="The original news articles, books and papers Wikipedia cites for each sentence">
                  <ScrollText size={13} /> Original sources
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.some((x) => /wikipedia\.org\/wiki\//.test(x.url)) && (
                <button onClick={() => { setTab("edits"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Was the Wikipedia text behind this answer edited in the last 30 days? Is the article contested?">
                  <FilePenLine size={13} /> Recently edited?
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.some((x) => /wikipedia\.org\/wiki\//.test(x.url)) && (
                <button onClick={() => { setTab("interest"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="How many people are reading about this right now, and what happened on the days it spiked?">
                  <Activity size={13} /> Why the buzz?
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && (
                <button onClick={() => { setTab("pictures"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Freely licensed pictures for this answer, with their author, licence and a ready credit line">
                  <Images size={13} /> Free pictures
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && (
                <button onClick={() => { setTab("books"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Real books on this topic, the ones Wikipedia cites first, with where to read or borrow them free">
                  <Library size={13} /> Books to read
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && (
                <button onClick={() => { setTab("datasets"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Open datasets on this topic you can download and analyse, with their licence, size and a citation">
                  <Database size={13} /> Get the data
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.some(isPaper) && (
                <button onClick={() => { setTab("heldup"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Was a paper behind this answer retracted, or questioned by later research?">
                  <FlaskConical size={13} /> Has it held up?
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && (
                <button onClick={() => { setTab("coverage"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Which parts of this question does the answer cover, and what is missing? NVIDIA Nemotron + Rerank 8B">
                  <ListChecks size={13} /> What's missing?
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.length > 0 && (
                <button onClick={() => { setTab("second"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Ask a second NVIDIA model to answer from the same sources, and compare the two point by point">
                  <Users size={13} /> Second opinion
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.length > 0 && (
                <button onClick={() => { setTab("updates"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Ask the question again today and see point by point what changed since this answer was made">
                  <CalendarClock size={13} /> Still true?
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.length > 1 && (
                <button onClick={() => { setTab("sources"); top.current?.scrollIntoView({ behavior: "smooth", block: "start" }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="How many independent voices are behind this answer, and which points rest on just one?">
                  <Shapes size={13} /> Source mix
                </button>
              )}
              {turn.answer && !chat && turn.turnId != null && turn.sources.length > 0 && (
                <button onClick={() => { askRef.current?.scrollIntoView({ behavior: "smooth", block: "center" }); askRef.current?.querySelector("input")?.focus({ preventScroll: true }); }}
                  className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
                  title="Ask a follow-up that only this answer's sources may answer: no new search, a quote under every sentence">
                  <FileSearch size={13} /> Ask these sources
                </button>
              )}
              {turn.answer && !chat && <InfographicButton turnId={turn.turnId} threadId={threadId} />}
              {turn.answer && <ShareButton turnId={turn.turnId} threadId={threadId} lang={shown} />}
              {turn.meta?.total != null && (
                <span className="flex items-center gap-1">
                  <Zap size={12} className={turn.meta.nvidia ? "text-nv" : ""} />
                  {turn.meta.total.toFixed(1)}s{turn.meta.nvidia ? " · NVIDIA NIM" : " · extractive"}
                  {turn.meta.timings?.rerank ? " · reranked" : ""}
                </span>
              )}
              {(() => {
                // NVIDIA Embed / Rerank were down or too slow: say so instead of quietly ranking by keywords
                const off = (turn.trace?.stages ?? []).filter((st) => (st.id === "embed" || st.id === "rerank") && st.status === "fallback");
                if (!turn.meta?.nvidia || off.length === 0) return null;
                return (
                  <span className="flex items-center gap-1 rounded-md bg-amber-500/10 px-1.5 py-0.5 text-amber-300"
                    title={off.map((st) => `${st.model ?? st.title}: ${st.note}`).join("\n")}>
                    <AlertTriangle size={12} /> Ranked by keywords · {off.map((st) => st.model ?? st.title).join(" and ")} unavailable at NVIDIA
                  </span>
                );
              })()}
              {turn.warnings.length > 0 && <span title={turn.warnings.join(", ")}>· {turn.warnings.length} source(s) unavailable</span>}
            </div>
          )}

          {done && turn.answer && !chat && <Glossary turnId={turn.turnId} threadId={threadId} onTerms={setTerms} onAsk={onFollowup} />}

          {done && turn.answer && !chat && <Freshness turnId={turn.turnId} threadId={threadId} />}

          {done && turn.answer && !chat && <FactCard turnId={turn.turnId} threadId={threadId} />}

          {done && turn.answer && !chat && (
            <div ref={askRef}><AskSources turn={turn} threadId={threadId} onAsk={onFollowup} /></div>
          )}

          {done && turn.followups.length > 0 && (
            <div className="mt-7">
              <h3 className="mb-2 flex items-center gap-2 text-sm font-medium"><Layers size={15} className="text-nv" /> Related</h3>
              <ul className="divide-y divide-line border-y border-line">
                {turn.followups.map((f) => (
                  <li key={f}>
                    <button dir="auto" onClick={() => onFollowup(f)} className="flex w-full items-center gap-3 py-3 text-left text-[15px] text-text/90 transition hover:text-nv">
                      <CornerDownRight size={15} className="shrink-0 text-muted" /> {f}
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}
    </article>
  );
}
