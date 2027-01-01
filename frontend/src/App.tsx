import { AudioLines, Command as CommandIcon, Dices, Gauge, Code2, ScanSearch, Columns2, Globe2, History, Menu, MessageSquare, MessagesSquare, Laptop, Monitor, Moon, Plus, Waves, Search, ShieldCheck, Sun, Wand2 } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Build from "./components/Build";
import CodeReview from "./components/CodeReview";
import Compare, { type CompareItem } from "./components/Compare";
import FactCheck, { type CheckItem } from "./components/FactCheck";
import ImageTurn from "./components/ImageTurn";
import SearchBox from "./components/SearchBox";
import CommandPalette, { type Command } from "./components/CommandPalette";
import Home, { EXAMPLES, SURPRISES, TOOLS } from "./components/Home";
import VoiceMode, { type VoiceAnswer } from "./components/VoiceMode";
import { useTheme, type ThemePref } from "./lib/theme";
import { unlockAudio } from "./lib/voice";
import { calmMotion, setCalmMotion } from "./lib/motion";
import LaptopIntro, { wantIntro } from "./components/LaptopIntro";
import Sidebar, { Logo } from "./components/Sidebar";
import Studio, { type StudioItem } from "./components/Studio";
import Timeline, { type TimelineItem } from "./components/Timeline";
import Perspectives from "./components/Perspectives";
import Debate from "./components/Debate";
import Benchmark from "./components/Benchmark";
import TurnView from "./components/TurnView";
import { SharedAnswer } from "./components/Share";
import { createImage, deleteThread, getHealth, getThread, listThreads, streamSearch, type Health, type ThreadSummary, type Turn } from "./lib/api";

type View = "search" | "studio" | "factcheck" | "compare" | "timeline" | "build" | "code" | "perspectives" | "debate" | "scorecard";
const HASH: Record<View, string> = { search: "", studio: "#create", factcheck: "#factcheck", compare: "#compare", timeline: "#timeline", build: "#build", code: "#code", perspectives: "#perspectives", debate: "#debate", scorecard: "#scorecard" };
const viewFromHash = (): View =>
  (window.location.hash === "#cite" ? "factcheck"
    : (Object.keys(HASH) as View[]).find((v) => HASH[v] && HASH[v] === window.location.hash)) ?? "search";

const sharedFromHash = () => (window.location.hash.startsWith("#s=") ? window.location.hash.slice(3) : null);

const emptyTurn = (question: string): Turn => ({
  question, answer: "", sources: [], followups: [], queries: [], status: "Starting…", stage: "planning", warnings: [],
});

/** NVIDIA image models the server reports as not answering, for the Studio notice. */
function imageDown(h: Health | null): { names: string[]; retryIn: number; blocking?: boolean; backup?: boolean } | null {
  const backup = !!h?.image_status?.backup;
  const down = Object.entries(h?.image_status?.not_answering ?? {});
  if (!down.length && h?.image_status?.blocking_all) return { names: ["FLUX.2 klein"], retryIn: 0, blocking: true, backup };
  if (!down.length) return null;
  const name = (m: string) => { const n = m.split("/").pop() ?? m; return n.startsWith("flux") ? "FLUX" + n.slice(4).replace("-4b", "").replace(/-/g, " ") : n; };
  return { names: down.map(([m]) => name(m)), retryIn: Math.max(...down.map(([, v]) => v.retry_in_s)), backup };
}

export default function App() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [threadId, setThreadId] = useState<string | null>(null);
  const [focus, setFocus] = useState("all");
  const [lang, setLang] = useState("auto");
  const [aspect, setAspect] = useState("square");
  const [busy, setBusy] = useState(false);
  const [threads, setThreads] = useState<ThreadSummary[]>([]);
  const [health, setHealth] = useState<Health | null>(null);
  const [menu, setMenu] = useState(false);
  const [view, setViewState] = useState<View>(viewFromHash);
  const [shared, setShared] = useState<string | null>(sharedFromHash);
  const [studioItems, setStudioItems] = useState<StudioItem[]>([]);
  const [studioThread, setStudioThread] = useState<string | null>(null);
  const [studioBusy, setStudioBusy] = useState(false);
  const [checks, setChecks] = useState<CheckItem[]>([]);
  const [compares, setCompares] = useState<CompareItem[]>([]);
  const [compareSeed, setCompareSeed] = useState<[string, string] | null>(null);
  const [timelines, setTimelines] = useState<TimelineItem[]>([]);
  const [timelineSeed, setTimelineSeed] = useState<string | null>(null);
  const [voice, setVoice] = useState(false);
  const [intro, setIntro] = useState(wantIntro);
  const [palette, setPalette] = useState(false);
  const [theme, setTheme] = useTheme();
  const abortRef = useRef<AbortController | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  const setView = (v: View) => {
    setViewState(v);
    setShared(null);
    setMenu(false);
    const hash = HASH[v];
    if (window.location.hash !== hash) history.replaceState(null, "", hash || window.location.pathname);
  };

  useEffect(() => {
    const on = () => { setViewState(viewFromHash()); setShared(sharedFromHash()); };
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  const generate = async (idea: string, style: string, shape: string, enhance: boolean) => {
    if (studioBusy) return;
    const id = `${Date.now()}`;
    setStudioBusy(true);
    setStudioItems((xs) => [{ id, idea, style, aspect: shape, status: "pending" }, ...xs]);
    const patch = (fn: (x: StudioItem) => StudioItem) => setStudioItems((xs) => xs.map((x) => (x.id === id ? fn(x) : x)));
    try {
      const img = await createImage({ prompt: idea, aspect: shape, enhance, style, thread_id: studioThread });
      patch((x) => ({ ...x, status: "done", image: img }));
      if (img.thread_id) setStudioThread(img.thread_id);
      refreshThreads();
    } catch (err) {
      patch((x) => ({ ...x, status: "error", error: (err as Error).message || "Image generation failed." }));
      getHealth().then(setHealth).catch(() => {});      // shows the "not answering" notice when NVIDIA is down
    } finally {
      setStudioBusy(false);
    }
  };

  const refreshThreads = useCallback(() => listThreads().then(setThreads).catch(() => {}), []);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setHealth(null));
    refreshThreads();
  }, [refreshThreads]);

  const patchLast = (fn: (t: Turn) => Turn) =>
    setTurns((ts) => (ts.length ? [...ts.slice(0, -1), fn(ts[ts.length - 1])] : ts));

  const imagine = async (prompt: string, shape = aspect) => {
    if (busy) return;
    setBusy(true);
    setMenu(false);
    setTurns((ts) => [...ts, { ...emptyTurn(prompt), kind: "image", status: shape }]);
    setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: "smooth" }), 50);
    try {
      const img = await createImage({ prompt, aspect: shape, enhance: true, thread_id: threadId });
      patchLast((t) => ({ ...t, stage: "done", image: img, turnId: img.turn_id }));
      if (img.thread_id) setThreadId(img.thread_id);
      refreshThreads();
    } catch (err) {
      patchLast((t) => ({ ...t, stage: "error", error: (err as Error).message || "Image generation failed." }));
    } finally {
      setBusy(false);
    }
  };

  const ask = async (question: string, focusOverride?: string): Promise<VoiceAnswer | null> => {
    if (busy) return null;
    const out: VoiceAnswer = { answer: "", threadId, sources: [] };
    const useFocus = focusOverride ?? focus;
    if (focusOverride) setFocus(focusOverride);
    setView("search");
    setBusy(true);
    setMenu(false);
    setTurns((ts) => [...ts, emptyTurn(question)]);
    setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: "smooth" }), 50);
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    try {
      await streamSearch({ query: question, focus: useFocus, thread_id: threadId, lang: lang === "auto" ? null : lang }, (e) => {
        switch (e.type) {
          case "status":
            patchLast((t) => ({ ...t, status: e.message, stage: e.stage }));
            break;
          case "lang":
            out.lang = e.lang;
            patchLast((t) => ({ ...t, lang: e.lang, shownLang: e.lang }));
            break;
          case "queries":
            patchLast((t) => ({ ...t, queries: e.queries }));
            break;
          case "sources":
            out.sources = e.sources;
            patchLast((t) => ({ ...t, sources: e.sources, warnings: e.warnings ?? [] }));
            break;
          case "token":
            out.answer += e.text;
            patchLast((t) => ({ ...t, answer: t.answer + e.text, stage: "writing" }));
            break;
          case "replace":
            out.answer = e.text;
            patchLast((t) => ({ ...t, answer: e.text }));
            break;
          case "evidence":
            patchLast((t) => ({ ...t, evidence: e.items ?? [] }));
            break;
          case "followups":
            patchLast((t) => ({ ...t, followups: e.questions }));
            break;
          case "trace":
            patchLast((t) => ({ ...t, trace: e.trace }));
            break;
          case "done":
            out.turnId = e.turn_id;
            out.threadId = e.thread_id;
            patchLast((t) => ({ ...t, stage: "done", meta: e.meta, turnId: e.turn_id }));
            setThreadId(e.thread_id);
            refreshThreads();
            break;
          case "error":
            out.answer = "";
            patchLast((t) => ({ ...t, stage: "error", error: e.message }));
            break;
        }
      }, ctrl.signal);
    } catch (err) {
      out.answer = "";
      if ((err as Error).name !== "AbortError")
        patchLast((t) => ({ ...t, stage: "error", error: "Could not reach the Prajna backend. Is it running on :8000?" }));
    } finally {
      setBusy(false);
    }
    return out.turnId != null ? out : null;
  };

  const commands = useMemo<Command[]>(() => [
    { id: "new", label: "New search", hint: "/", group: "Start", icon: Plus, run: () => newThread() },
    { id: "voice", label: "Voice mode: talk to Prajna", hint: "V", group: "Start", icon: AudioLines, run: () => openVoice() },
    { id: "surprise", label: "Surprise me with a question", group: "Start", icon: Dices, run: () => surprise() },
    ...TOOLS.map((t) => ({ id: `tool-${t.view}`, label: t.title, hint: t.models, group: "Tools", icon: t.icon, run: () => setView(t.view) })),
    { id: "scorecard", label: "Daily scorecard", hint: "Benchmark + NVIDIA health", group: "Tools", icon: Gauge, run: () => setView("scorecard") },
    ...THEMES.map((t) => ({ id: `theme-${t.id}`, label: `${t.label} theme`, group: "Appearance", icon: t.icon, run: () => setTheme(t.id) })),
    { id: "motion", label: calmMotion() ? "Turn animations back on" : "Calm motion (turn off animations)", group: "Appearance", icon: Waves,
      run: () => setCalmMotion(!calmMotion()) },
    { id: "intro", label: "Replay the opening animation", group: "Appearance", icon: Laptop, run: () => setIntro(true) },
    ...EXAMPLES.map((e, i) => ({ id: `ex-${i}`, label: e.q, hint: e.tag, group: "Try asking", icon: e.icon, run: () => { ask(e.q); } })),
    ...threads.slice(0, 8).map((t) => ({ id: `th-${t.id}`, label: t.title, group: "Recent", icon: MessageSquare, run: () => { openThread(t.id); } })),
    // eslint-disable-next-line react-hooks/exhaustive-deps
  ], [threads, busy, threadId, focus, lang]);

  const openVoice = () => { unlockAudio(); setVoice(true); };

  const surprise = () => ask(SURPRISES[Math.floor(Math.random() * SURPRISES.length)]);

  // keyboard: ⌘K / Ctrl+K opens the menu, V opens voice mode (when not typing)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement as HTMLElement | null)?.tagName ?? "")
        || (document.activeElement as HTMLElement | null)?.isContentEditable;
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setPalette((p) => !p); }
      else if (!typing && !e.metaKey && !e.ctrlKey && !e.altKey && e.key.toLowerCase() === "v" && !palette) { e.preventDefault(); openVoice(); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [palette]);

  const newThread = () => {
    abortRef.current?.abort();
    setTurns([]);
    setThreadId(null);
    setLang("auto");
    setMenu(false);
    setView("search");
  };

  const openThread = async (id: string) => {
    abortRef.current?.abort();
    const t = await getThread(id);
    if (t.focus === "image") {   // image threads open in the Studio gallery
      setStudioThread(id);
      setStudioItems(t.turns.filter((x: any) => x.meta?.kind === "image").reverse().map((x: any): StudioItem => ({
        id: `t${x.id}`, idea: x.question, style: x.meta.style ?? "none", aspect: x.meta.aspect, status: "done",
        image: { image: x.meta.image, model: x.meta.model, seed: x.meta.seed, aspect: x.meta.aspect,
                 prompt: x.meta.prompt, enhanced: x.meta.enhanced, total: x.meta.total, style: x.meta.style,
                 provider: x.meta.provider, takes: x.meta.takes ?? [], picked_by: x.meta.picked_by },
      })));
      setView("studio");
      return;
    }
    setView("search");
    setThreadId(id);
    setFocus(t.focus);
    setLang(t.lang ?? "auto");
    setTurns(t.turns.map((x: any): Turn => x.meta?.kind === "image" ? ({
      ...emptyTurn(x.question), kind: "image", stage: "done", turnId: x.id,
      image: { image: x.meta.image, model: x.meta.model, seed: x.meta.seed, aspect: x.meta.aspect,
               prompt: x.meta.prompt, enhanced: x.meta.enhanced, total: x.meta.total,
               provider: x.meta.provider, takes: x.meta.takes ?? [], picked_by: x.meta.picked_by },
    }) : ({
      question: x.question, answer: x.answer, sources: x.sources, followups: x.followups,
      queries: x.meta?.queries ?? [], status: "", stage: "done", warnings: [], meta: x.meta,
      lang: x.meta?.lang, turnId: x.id, translations: x.meta?.translations ?? {},
      shownLang: x.meta?.shown_lang ?? x.meta?.lang, evidence: x.meta?.evidence ?? [],
      trace: x.meta?.trace ?? undefined,
    })));
    setMenu(false);
  };

  const removeThread = async (id: string) => {
    await deleteThread(id);
    if (id === threadId) newThread();
    if (id === studioThread) { setStudioThread(null); setStudioItems([]); }
    refreshThreads();
  };

  return (
    <div className="flex h-full">
      <Sidebar threads={threads} current={threadId} health={health} open={menu}
        onClose={() => setMenu(false)} onNew={newThread} onStudio={() => setView("studio")} onFactCheck={() => setView("factcheck")} onCompare={() => setView("compare")} onTimeline={() => setView("timeline")} onBuild={() => setView("build")} onCode={() => setView("code")} onPerspectives={() => setView("perspectives")} onDebate={() => setView("debate")} onScorecard={() => setView("scorecard")} onOpen={openThread} onDelete={removeThread} />

      <main className="relative flex min-w-0 flex-1 flex-col">
        <header className="flex items-center gap-3 border-b border-line bg-ink/80 px-3 py-2.5 backdrop-blur md:px-6">
          <button className="md:hidden" onClick={() => setMenu(true)} aria-label="Open menu"><Menu size={20} /></button>
          <span className="hidden sm:inline md:hidden"><Logo /></span>
          <nav className="scroll-thin mx-auto flex max-w-full overflow-x-auto rounded-xl border border-line bg-panel p-1 md:mx-0" aria-label="Mode">
            {([["search", "Search", "Search", Search], ["factcheck", "Fact-check", "Check", ShieldCheck], ["compare", "Compare", "Compare", Columns2],
               ["perspectives", "Perspectives", "Views", Globe2], ["debate", "Debate", "Debate", MessagesSquare],
               ["timeline", "Timeline", "Timeline", History], ["build", "Build site", "Build", Code2], ["code", "Review code", "Code", ScanSearch], ["studio", "Create image", "Create", Wand2]] as const).map(([v, label, phone, Icon]) => (
              <button key={v} onClick={() => setView(v)} aria-current={view === v && !shared ? "page" : undefined}
                className={`flex shrink-0 items-center gap-1.5 rounded-lg px-[7px] py-1.5 text-[12px] font-medium whitespace-nowrap transition min-[400px]:px-2 min-[400px]:text-[13px] sm:px-3 sm:text-sm ${
                  view === v && !shared ? "bg-nv text-ink" : "text-muted hover:text-text"
                }`}>
                <Icon size={14} className="hidden lg:block" /> <span className="2xl:hidden">{phone}</span><span className="hidden 2xl:inline">{label}</span>
              </button>
            ))}
          </nav>
          <div className="ms-auto flex shrink-0 items-center gap-1.5">
            <button onClick={() => setPalette(true)} title="Search or jump anywhere (Ctrl+K)"
              className="hidden items-center gap-2 rounded-lg border border-line bg-panel px-2.5 py-1.5 text-xs text-muted transition hover:text-text 2xl:flex">
              <Search size={13} /> Jump to… <kbd className="rounded border border-line px-1 font-mono text-[10px]">⌘K</kbd>
            </button>
            <button onClick={() => setPalette(true)} aria-label="Open menu of tools" title="Search or jump anywhere (Ctrl+K)" className="grid h-8 w-8 place-items-center rounded-lg text-muted hover:bg-panel hover:text-text 2xl:hidden">
              <CommandIcon size={15} />
            </button>
            <ThemeSwitch value={theme} onChange={setTheme} />
            <button onClick={() => setView("scorecard")} title="See Prajna's daily scorecard"
              className={`hidden items-center gap-2 rounded-lg px-2 py-1 text-xs transition hover:bg-panel hover:text-text 2xl:flex ${view === "scorecard" && !shared ? "text-text" : "text-muted"}`}>
              <span className={`h-2 w-2 rounded-full ${health?.nvidia ? "bg-nv shadow-[0_0_8px_#76b900]" : "bg-amber-500"}`} />
              {health ? (health.nvidia ? "NVIDIA NIM online" : "Extractive mode") : "Connecting…"}
              <span className="flex items-center gap-1 border-s border-line ps-2"><Gauge size={13} /> Scorecard</span>
            </button>
          </div>
        </header>

        {shared ? (
          <SharedAnswer data={shared} onAsk={(q) => ask(q)} onClose={() => setView("search")} />
        ) : view === "scorecard" ? (
          <Benchmark onAsk={(q, f) => ask(q, f)} />
        ) : view === "perspectives" ? (
          <Perspectives nvidia={health ? health.nvidia : null} />
        ) : view === "debate" ? (
          <Debate nvidia={health ? health.nvidia : null} />
        ) : view === "code" ? (
          <CodeReview nvidia={health ? health.nvidia : null} />
        ) : view === "build" ? (
          <Build nvidia={health ? health.nvidia : null} />
        ) : view === "timeline" ? (
          <Timeline nvidia={health ? health.nvidia : null} items={timelines} setItems={setTimelines}
            seed={timelineSeed} onSeedUsed={() => setTimelineSeed(null)} />
        ) : view === "compare" ? (
          <Compare nvidia={health ? health.nvidia : null} items={compares} setItems={setCompares}
            seed={compareSeed} onSeedUsed={() => setCompareSeed(null)} />
        ) : view === "factcheck" ? (
          <FactCheck nvidia={health ? health.nvidia : null} items={checks} setItems={setChecks} />
        ) : view === "studio" ? (
          <Studio items={studioItems} busy={studioBusy} nvidia={health ? health.nvidia : null} provider={health?.image_provider}
            imageDown={imageDown(health)} onGenerate={generate} />
        ) : turns.length === 0 ? (
          <Home onAsk={(q) => ask(q)} onOpen={(v) => setView(v)} onVoice={() => openVoice()} onSurprise={surprise}
            searchBox={<SearchBox onSubmit={ask} focus={focus} setFocus={setFocus} lang={lang} setLang={setLang} aspect={aspect} setAspect={setAspect} busy={busy} onVoice={() => openVoice()} hints={SURPRISES} />} />
        ) : (
          <>
            <div className="scroll-thin flex-1 overflow-y-auto">
              <div className="mx-auto max-w-3xl space-y-10 px-4 pt-8 pb-40 md:px-6">
                {turns.map((t, i) => t.kind === "image" ? (
                  <ImageTurn key={i} turn={t} busy={busy} onVariation={(p, a) => imagine(p, a)} />
                ) : (
                  <TurnView key={i} turn={t} live={i === turns.length - 1 && busy} onFollowup={ask}
                    onCompare={(a, b) => { setCompareSeed([a, b]); setView("compare"); }}
                    onTimeline={(topic) => { setTimelineSeed(topic); setView("timeline"); }}
                    threadId={threadId} onLang={(code, text) => {
                      setLang(code);
                      setTurns((ts) => ts.map((x, j) => j === i
                        ? { ...x, shownLang: code, translations: text ? { ...(x.translations ?? {}), [code]: text } : x.translations }
                        : x));
                    }} />
                ))}
                <div ref={bottomRef} />
              </div>
            </div>
            <div className="pointer-events-none absolute inset-x-0 bottom-0 bg-gradient-to-t from-ink via-ink/95 to-transparent pt-10 pb-5">
              <div className="pointer-events-auto mx-auto max-w-3xl px-4 md:px-6">
                <SearchBox compact onSubmit={ask} focus={focus} setFocus={setFocus} lang={lang} setLang={setLang} aspect={aspect} setAspect={setAspect} busy={busy} placeholder="Ask a follow-up…" onVoice={() => openVoice()} />
              </div>
            </div>
          </>
        )}
      </main>
      {intro && <LaptopIntro onDone={() => setIntro(false)} />}
      <VoiceMode open={voice} onClose={() => setVoice(false)} ask={(q) => ask(q)} lang={lang} />
      <CommandPalette open={palette} onClose={() => setPalette(false)} commands={commands} onSearch={(q) => ask(q)} />
    </div>
  );
}

const THEMES: { id: ThemePref; label: string; icon: typeof Sun }[] = [
  { id: "light", label: "Light", icon: Sun }, { id: "dark", label: "Dark", icon: Moon }, { id: "auto", label: "Auto", icon: Monitor },
];

function ThemeSwitch({ value, onChange }: { value: ThemePref; onChange: (t: ThemePref) => void }) {
  return (
    <div className="flex items-center rounded-lg border border-line bg-panel p-0.5" role="radiogroup" aria-label="Theme">
      {THEMES.map(({ id, label, icon: Icon }) => (
        <button key={id} role="radio" aria-checked={value === id} title={`${label} theme`} onClick={() => onChange(id)}
          className={`grid h-7 w-7 place-items-center rounded-md transition ${value === id ? "bg-panel-2 text-text" : "text-muted hover:text-text"} ${id === "auto" ? "hidden sm:grid" : ""}`}>
          <Icon size={14} />
        </button>
      ))}
    </div>
  );
}
