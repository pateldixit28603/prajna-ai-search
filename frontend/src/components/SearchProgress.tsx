import { Globe2, Layers, PenLine, Sparkles } from "lucide-react";
import type { Turn } from "../lib/api";

const STEPS = [
  { id: "planning", label: "Planning", model: "Nemotron Bolt", icon: Sparkles },
  { id: "reading", label: "Searching & ranking", model: "Embed 1B · Rerank 8B", icon: Layers },
  { id: "writing", label: "Writing", model: "Nemotron Lightning", icon: PenLine },
] as const;
const SOURCES = ["Wikipedia", "OpenAlex", "arXiv", "Hacker News", "Wikidata", "MDN"];

/** What Prajna is doing right now, drawn live while the answer is on its way. */
export default function SearchProgress({ turn }: { turn: Turn }) {
  const idx = Math.max(0, STEPS.findIndex((s) => s.id === turn.stage));
  const found = turn.sources.length;
  return (
    <div className="overflow-hidden rounded-2xl border border-line bg-panel card-lift" aria-live="polite">
      <div className="relative h-[3px] bg-panel-2"><span className="scan-line absolute inset-y-0 left-0 w-1/3" /></div>
      <div className="grid grid-cols-3">
        {STEPS.map(({ id, label, model, icon: Icon }, i) => (
          <div key={id} className={`relative px-3 py-3 sm:px-4 ${i > 0 ? "border-s border-line" : ""}`}>
            <div className="flex items-center gap-2">
              <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-lg transition ${
                i < idx ? "bg-nv text-ink" : i === idx ? "bg-nv-soft text-nv ring-2 ring-nv/40" : "bg-panel-2 text-muted"}`}>
                <Icon size={14} className={i === idx ? "animate-pulse" : ""} />
              </span>
              <span className="min-w-0">
                <span className={`block truncate text-[12.5px] font-medium ${i <= idx ? "text-text" : "text-muted"}`}>{label}</span>
                <span className="block truncate font-mono text-[10px] text-muted">{model}</span>
              </span>
            </div>
          </div>
        ))}
      </div>
      <div className="flex flex-wrap items-center gap-1.5 border-t border-line px-4 py-3 text-[11.5px]">
        <Globe2 size={13} className="text-muted" />
        {idx === 0 && turn.queries.length === 0 && SOURCES.slice(0, 4).map((s, i) => (
          <span key={s} className="chip-ping rounded-full border px-2 py-0.5" style={{ animationDelay: `${i * 0.3}s` }}>{s}</span>
        ))}
        {turn.queries.map((q, i) => (
          <span key={q} className={`rounded-full border px-2 py-0.5 font-mono ${found ? "border-nv/40 text-text" : "chip-ping"}`} style={{ animationDelay: `${i * 0.3}s` }}>{q}</span>
        ))}
        {found > 0 && <span className="ms-auto text-muted"><b className="font-semibold text-nv">{found}</b> sources ranked</span>}
      </div>
    </div>
  );
}
