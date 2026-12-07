import { Globe2, Layers, ShieldCheck, Sparkles } from "lucide-react";

const NODES = [
  { title: "Plan", text: "Nemotron Bolt turns your question into focused searches.", icon: Sparkles, model: "Bolt" },
  { title: "Search", text: "Wikipedia, OpenAlex, arXiv, Hacker News, MDN and Stack Overflow.", icon: Globe2, model: "Open data" },
  { title: "Rank", text: "Embed 1B and Rerank 8B pick the passages that actually answer it.", icon: Layers, model: "Embed 1B · Rerank 8B" },
  { title: "Write & check", text: "Nemotron Lightning writes a cited answer; code checks every citation.", icon: ShieldCheck, model: "Lightning" },
];
const PATH = "M 112 40 C 190 0, 260 80, 337 40 S 485 0, 562 40 S 710 80, 787 40";

/** "How Prajna answers": light travels along the pipeline from question to cited answer. */
export default function PipelineBeam() {
  return (
    <div className="relative">
      <svg viewBox="0 0 900 80" className="pointer-events-none absolute inset-x-0 top-3 hidden h-16 w-full lg:block" preserveAspectRatio="none" aria-hidden>
        <defs>
          <linearGradient id="beam" x1="0" x2="1">
            <stop offset="0" stopColor="var(--color-nv)" stopOpacity=".15" />
            <stop offset=".5" stopColor="var(--color-nv)" stopOpacity=".9" />
            <stop offset="1" stopColor="var(--color-nv)" stopOpacity=".15" />
          </linearGradient>
          <filter id="glow"><feGaussianBlur stdDeviation="3" /></filter>
        </defs>
        <path d={PATH} fill="none" stroke="var(--color-line)" strokeWidth="2" />
        <path d={PATH} fill="none" stroke="url(#beam)" strokeWidth="2.5" className="beam-path" />
        {[0, 1.07, 2.13].map((d) => (
          <circle key={d} r="6" fill="var(--color-nv)" filter="url(#glow)" className="beam-dot"
            style={{ offsetPath: `path("${PATH}")`, animationDelay: `${d}s` }} />
        ))}
        {[112, 337, 562, 787].map((x) => (
          <g key={x}><circle cx={x} cy="40" r="9" fill="var(--color-nv)" className="node-pulse" /><circle cx={x} cy="40" r="6" fill="var(--color-nv)" /></g>
        ))}
      </svg>
      <ol className="relative grid gap-3 sm:grid-cols-2 lg:grid-cols-4 lg:pt-24">
        {NODES.map(({ title, text, icon: Icon, model }, i) => (
          <li key={title} className="group rounded-2xl border border-line bg-panel p-4 transition hover:-translate-y-1 hover:border-nv/60 card-lift">
            <div className="flex items-center justify-between">
              <span className="font-mono text-xs text-muted">{String(i + 1).padStart(2, "0")}</span>
              <span className="grid h-8 w-8 place-items-center rounded-lg bg-nv-soft text-nv transition group-hover:bg-nv group-hover:text-ink"><Icon size={15} /></span>
            </div>
            <p className="mt-5 font-medium">{title}</p>
            <p className="mt-1 text-[13px] leading-snug text-muted">{text}</p>
            <p className="mt-3 font-mono text-[10.5px] text-nv">{model}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
