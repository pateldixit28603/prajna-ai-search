import { ArrowRight, AudioLines, BookOpen, Code2, Columns2, Cpu, Dices, Gauge, Globe2, GraduationCap, History, Layers, MessagesSquare, ScanSearch, ShieldCheck, Sparkles, Wand2, type LucideIcon } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { getScorecard, type Scorecard } from "../lib/api";

export const EXAMPLES = [
  { q: "What is NVIDIA CUDA and why does it matter for AI?", tag: "Tech", icon: Cpu },
  { q: "How do retrieval-augmented generation systems reduce hallucinations?", tag: "Research", icon: GraduationCap },
  { q: "What are the 18 chapters of the Bhagavad Gita?", tag: "Encyclopedia", icon: BookOpen },
  { q: "How did India land Chandrayaan-3 near the Moon's south pole?", tag: "Science", icon: Globe2 },
];

/** Questions for "Surprise me" and the rotating placeholder: varied, and each one shows off a different source. */
export const SURPRISES = [
  "Why is the sky blue?",
  "Who is the CEO of Nvidia?",
  "How does a transformer neural network work?",
  "What caused the fall of the Roman Empire?",
  "How do vaccines train the immune system?",
  "What is the James Webb Space Telescope looking for?",
  "How tall is Mount Everest and is it still growing?",
  "What is quantum entanglement in simple words?",
  "How did the Indus Valley Civilisation plan its cities?",
  "What is the difference between TCP and UDP?",
  "How do black holes form?",
  "Why do we dream?",
  "How does UPI work in India?",
  "What is retrieval-augmented generation?",
];

export type ToolView = "factcheck" | "compare" | "perspectives" | "debate" | "timeline" | "build" | "code" | "studio" | "scorecard";
export const TOOLS: { view: ToolView; title: string; text: string; models: string; icon: LucideIcon }[] = [
  { view: "factcheck", title: "Fact-check", text: "Paste a claim, get a verdict with evidence for and against.", models: "Rerank 8B · Lightning", icon: ShieldCheck },
  { view: "compare", title: "Compare", text: "“CUDA vs OpenCL” as a side-by-side table, every cell cited.", models: "Rerank 8B · Lightning", icon: Columns2 },
  { view: "perspectives", title: "Perspectives", text: "One topic in six language Wikipedias, and where they differ.", models: "Lightning", icon: Globe2 },
  { view: "debate", title: "Debate", text: "Two AI agents argue; the evidence decides who wins.", models: "Bolt · Lightning", icon: MessagesSquare },
  { view: "timeline", title: "Timeline", text: "Any topic as dated events, each date checked in its source.", models: "Rerank 8B · Lightning", icon: History },
  { view: "build", title: "Build a website", text: "Describe a site, get a working page with real cited facts.", models: "Nemotron", icon: Code2 },
  { view: "code", title: "Review code", text: "Bugs pinned to real lines, a real parser and a checked fix.", models: "Nemotron", icon: ScanSearch },
  { view: "studio", title: "Create images", text: "Type an idea, pick one of 9 styles, get a picture in seconds.", models: "FLUX.2 · Bolt", icon: Wand2 },
];

const STEPS = [
  { n: "01", title: "Plan", text: "Nemotron Bolt turns your question into focused searches.", icon: Sparkles },
  { n: "02", title: "Search", text: "Wikipedia, OpenAlex, arXiv, Hacker News, MDN and Stack Overflow.", icon: Globe2 },
  { n: "03", title: "Rank", text: "Embed 1B and Rerank 8B pick the passages that actually answer it.", icon: Layers },
  { n: "04", title: "Write & check", text: "Nemotron Lightning writes a cited answer; code checks every citation.", icon: ShieldCheck },
];

const WORDS = ["check.", "cite.", "hear.", "trust."];

function Stat({ value, label }: { value: ReactNode; label: string }) {
  return (
    <div className="px-4 py-4 sm:px-5">
      <p className="font-display text-2xl font-semibold tracking-tight md:text-[1.75rem]">{value}</p>
      <p className="mt-0.5 text-[12px] leading-snug text-muted">{label}</p>
    </div>
  );
}

const pct = (sc: Scorecard | null, key: string) => {
  const m = sc?.metrics?.find((x) => x.key === key);
  return m?.value != null ? `${Math.round(m.value * (m.value <= 1 ? 100 : 1))}%` : "—";
};
const secs = (sc: Scorecard | null, key: string) => {
  const m = sc?.metrics?.find((x) => x.key === key);
  return m?.value != null ? `${m.value.toFixed(1)}s` : "—";
};

export default function Home({ searchBox, onAsk, onOpen, onVoice, onSurprise }: {
  searchBox: ReactNode; onAsk: (q: string) => void; onOpen: (v: ToolView) => void;
  onVoice: () => void; onSurprise: () => void;
}) {
  const [word, setWord] = useState(0);
  const [sc, setSc] = useState<Scorecard | null>(null);

  useEffect(() => {
    const t = setInterval(() => setWord((w) => (w + 1) % WORDS.length), 2600);
    getScorecard().then(setSc).catch(() => setSc(null));
    return () => clearInterval(t);
  }, []);

  return (
    <section className="scroll-thin relative flex-1 overflow-y-auto">
      <div className="hero-grid pointer-events-none absolute inset-x-0 top-0 h-[520px]" aria-hidden />
      <div className="relative mx-auto w-full max-w-5xl px-4 md:px-8">
        {/* Hero */}
        <div className="flex flex-col items-center pt-[9vh] text-center fade-up">
          <span className="inline-flex items-center gap-2 rounded-full border border-line bg-panel px-3 py-1 text-xs text-muted card-lift">
            <span className="h-1.5 w-1.5 rounded-full bg-nv" /> Open-source answer engine on NVIDIA NIM
          </span>
          <h1 className="mt-6 font-display text-[2.6rem] leading-[1.05] font-semibold tracking-tight md:text-7xl">
            Answers you can<br className="sm:hidden" />{" "}
            <span key={word} className="word-swap text-nv">{WORDS[word]}</span>
          </h1>
          <p className="mt-5 max-w-xl text-[15px] leading-relaxed text-muted md:text-base">
            Ask in your own words, or just say it. Prajna searches open sources, ranks them with NVIDIA Nemotron and
            answers with a citation on every sentence, in 6 languages.
          </p>
        </div>

        <div className="mx-auto mt-9 w-full max-w-2xl fade-up" style={{ animationDelay: ".08s" }}>
          {searchBox}
          <div className="mt-3 flex flex-wrap items-center justify-center gap-2 text-[13px]">
            <button onClick={onVoice}
              className="inline-flex items-center gap-1.5 rounded-full bg-text px-3.5 py-1.5 font-medium text-ink transition hover:opacity-90">
              <AudioLines size={14} /> Talk to Prajna
            </button>
            <button onClick={onSurprise}
              className="inline-flex items-center gap-1.5 rounded-full border border-line bg-panel px-3.5 py-1.5 text-text/85 transition hover:border-nv/60 hover:text-text">
              <Dices size={14} /> Surprise me
            </button>
            <span className="hidden items-center gap-1.5 text-xs text-muted sm:inline-flex">
              <kbd className="rounded border border-line bg-panel px-1.5 font-mono text-[10px]">⌘K</kbd> jump anywhere
            </span>
          </div>
        </div>

        <div className="mx-auto mt-8 grid w-full max-w-2xl gap-2 sm:grid-cols-2 fade-up" style={{ animationDelay: ".14s" }}>
          {EXAMPLES.map(({ q, tag, icon: Icon }) => (
            <button key={q} onClick={() => onAsk(q)} dir="auto"
              className="group flex items-start gap-3 rounded-xl border border-line bg-panel px-3.5 py-3 text-left transition hover:-translate-y-0.5 hover:border-nv/60 card-lift">
              <Icon size={16} className="mt-0.5 shrink-0 text-muted group-hover:text-nv" />
              <span className="min-w-0">
                <span className="block text-[13px] text-text/85 group-hover:text-text">{q}</span>
                <span className="mt-1 block text-[11px] text-muted">{tag}</span>
              </span>
            </button>
          ))}
        </div>

        {/* Stats (only once the live scorecard has loaded, so no empty tiles) */}
        {sc?.metrics?.length ? (<>
        <div className="mt-16 grid grid-cols-2 divide-line overflow-hidden rounded-2xl border border-line bg-panel card-lift sm:grid-cols-5 sm:divide-x [&>*:nth-child(n+3)]:border-t [&>*:nth-child(n+3)]:border-line sm:[&>*:nth-child(n+3)]:border-t-0">
          <Stat value={pct(sc, "answer_accuracy")} label="answer accuracy in today's benchmark" />
          <Stat value={pct(sc, "citation_validity")} label="of citations point at a real source" />
          <Stat value={sc?.health?.total ? `${sc.health.ok}/${sc.health.total}` : "—"} label="live NVIDIA and source checks passing" />
          <Stat value={secs(sc, "latency_p50")} label="typical time to a full answer" />
          <Stat value="6" label="answer languages, plus voice" />
        </div>
        <button onClick={() => onOpen("scorecard")} className="mx-auto mt-3 flex items-center gap-1.5 text-xs text-muted hover:text-text">
          <Gauge size={13} /> Measured every day, bad days included · See the scorecard <ArrowRight size={12} />
        </button>
        </>) : null}

        {/* Tools */}
        <div className="mt-20">
          <p className="text-xs font-medium tracking-[0.18em] text-nv uppercase">Beyond a chatbot</p>
          <h2 className="mt-2 font-display text-3xl font-semibold tracking-tight md:text-4xl">Tools that show their work.</h2>
          <p className="mt-2 max-w-2xl text-[15px] text-muted">Every tool reads real sources first, then checks the model's output in code before you see it.</p>
          <div className="mt-7 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {TOOLS.map(({ view, title, text, models, icon: Icon }) => (
              <button key={view} onClick={() => onOpen(view)}
                className="group flex flex-col rounded-2xl border border-line bg-panel p-4 text-left transition duration-200 hover:-translate-y-1 hover:border-nv/60 card-lift">
                <span className="grid h-10 w-10 place-items-center rounded-xl bg-nv-soft text-nv transition group-hover:bg-nv group-hover:text-ink"><Icon size={19} /></span>
                <span className="mt-4 flex items-center gap-1.5 font-medium">{title}
                  <ArrowRight size={14} className="-translate-x-1 text-nv opacity-0 transition group-hover:translate-x-0 group-hover:opacity-100" />
                </span>
                <span className="mt-1 text-[13px] leading-snug text-muted">{text}</span>
                <span className="mt-auto pt-4 font-mono text-[10.5px] text-muted/80">{models}</span>
              </button>
            ))}
          </div>
        </div>

        {/* How it works */}
        <div className="mt-20">
          <p className="text-xs font-medium tracking-[0.18em] text-nv uppercase">How Prajna answers</p>
          <h2 className="mt-2 font-display text-3xl font-semibold tracking-tight md:text-4xl">Four steps, all on NVIDIA NIM.</h2>
          <ol className="mt-7 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {STEPS.map(({ n, title, text, icon: Icon }) => (
              <li key={n} className="rounded-2xl border border-line bg-panel p-4 card-lift">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs text-muted">{n}</span>
                  <Icon size={16} className="text-nv" />
                </div>
                <p className="mt-6 font-medium">{title}</p>
                <p className="mt-1 text-[13px] leading-snug text-muted">{text}</p>
              </li>
            ))}
          </ol>
        </div>

        <footer className="mt-20 mb-10 flex flex-col items-center justify-between gap-3 border-t border-line pt-6 text-xs text-muted sm:flex-row">
          <span>Prajna · open source · answers from open data, written by NVIDIA Nemotron</span>
          <span className="flex items-center gap-3">
            <span><kbd className="font-mono">/</kbd> search</span><span><kbd className="font-mono">⌘K</kbd> menu</span><span><kbd className="font-mono">V</kbd> voice</span>
            <a href="https://github.com/pateldixit28603/prajna-ai-search" target="_blank" rel="noreferrer" className="hover:text-text">GitHub</a>
          </span>
        </footer>
      </div>
    </section>
  );
}
