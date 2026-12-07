import { ArrowRight } from "lucide-react";
import { useState, type ReactNode } from "react";
import { TOOLS, type ToolView } from "./Home";

/** Small drawn previews: one picture per tool, so the fan reads at a glance. */
const ART: Record<string, ReactNode> = {
  factcheck: (
    <svg viewBox="0 0 120 70"><path d="M18 58a42 42 0 0 1 84 0" fill="none" stroke="var(--color-line)" strokeWidth="9" strokeLinecap="round" />
      <path d="M18 58a42 42 0 0 1 66-34" fill="none" stroke="var(--color-nv)" strokeWidth="9" strokeLinecap="round" />
      <path d="M60 58 82 30" stroke="var(--color-text)" strokeWidth="3" strokeLinecap="round" /><circle cx="60" cy="58" r="5" fill="var(--color-text)" /></svg>),
  compare: (
    <svg viewBox="0 0 120 70">{[0, 1, 2, 3].map((r) => <g key={r}><rect x="8" y={8 + r * 15} width="30" height="9" rx="3" fill="var(--color-line)" />
      <rect x="44" y={8 + r * 15} width="32" height="9" rx="3" fill="var(--color-nv)" opacity={0.35 + r * 0.15} />
      <rect x="82" y={8 + r * 15} width="30" height="9" rx="3" fill="var(--color-nv)" opacity={0.85 - r * 0.15} /></g>)}</svg>),
  perspectives: (
    <svg viewBox="0 0 120 70"><circle cx="60" cy="35" r="27" fill="none" stroke="var(--color-nv)" strokeWidth="3" />
      <ellipse cx="60" cy="35" rx="12" ry="27" fill="none" stroke="var(--color-nv)" strokeWidth="2" /><path d="M33 35h54M37 22h46M37 48h46" stroke="var(--color-nv)" strokeWidth="2" />
      {[[16, 14], [104, 18], [14, 54], [106, 52]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r="5" fill="var(--color-text)" opacity=".7" />)}</svg>),
  debate: (
    <svg viewBox="0 0 120 70"><rect x="6" y="8" width="62" height="26" rx="10" fill="var(--color-nv)" /><rect x="52" y="38" width="62" height="26" rx="10" fill="var(--color-line)" />
      <path d="M16 18h40M16 25h28" stroke="#fff" strokeWidth="3" strokeLinecap="round" /><path d="M62 48h40M62 55h26" stroke="var(--color-muted)" strokeWidth="3" strokeLinecap="round" /></svg>),
  timeline: (
    <svg viewBox="0 0 120 70"><path d="M10 35h100" stroke="var(--color-line)" strokeWidth="3" />
      {[18, 42, 70, 100].map((x, i) => <g key={x}><circle cx={x} cy="35" r="6" fill="var(--color-nv)" opacity={0.5 + i * 0.16} />
        <rect x={x - 12} y={i % 2 ? 46 : 12} width="24" height="8" rx="3" fill="var(--color-line)" /></g>)}</svg>),
  build: (
    <svg viewBox="0 0 120 70"><rect x="8" y="6" width="104" height="58" rx="6" fill="var(--color-panel-2)" stroke="var(--color-line)" />
      <circle cx="16" cy="13" r="2" fill="#f87171" /><circle cx="23" cy="13" r="2" fill="#fbbf24" /><circle cx="30" cy="13" r="2" fill="var(--color-nv)" />
      <rect x="16" y="24" width="50" height="8" rx="2" fill="var(--color-nv)" /><rect x="16" y="37" width="88" height="5" rx="2" fill="var(--color-line)" />
      <rect x="16" y="46" width="70" height="5" rx="2" fill="var(--color-line)" /></svg>),
  code: (
    <svg viewBox="0 0 120 70"><path d="M40 20 22 35l18 15M80 20l18 15-18 15" fill="none" stroke="var(--color-nv)" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="m66 14-12 42" stroke="var(--color-text)" strokeWidth="4" strokeLinecap="round" opacity=".6" /></svg>),
  studio: (
    <svg viewBox="0 0 120 70"><rect x="10" y="6" width="100" height="58" rx="8" fill="var(--color-panel-2)" />
      <circle cx="84" cy="22" r="8" fill="var(--color-nv)" /><path d="M10 56 40 30l22 20 14-10 34 24H10z" fill="var(--color-nv)" opacity=".55" /></svg>),
};

/** xspin-style card fan: hover to fan out, click a card to bring it forward, click again (or the button) to open. */
export default function ToolFan({ onOpen }: { onOpen: (v: ToolView) => void }) {
  const [hover, setHover] = useState(false);
  const [front, setFront] = useState<number | null>(null);
  const n = TOOLS.length;

  return (
    <div className="fan mx-auto w-full max-w-4xl" onMouseEnter={() => setHover(true)} onMouseLeave={() => { setHover(false); setFront(null); }}>
      {TOOLS.map(({ view, title, text, models, icon: Icon }, i) => {
        const mid = (n - 1) / 2;
        const spread = hover ? 4.2 : 2.6;
        const isFront = front === i;
        const rot = isFront ? 0 : (i - mid) * spread;
        const lift = isFront ? -26 : 0;
        const shift = isFront ? 0 : (i - mid) * (hover ? 62 : 30);
        return (
          <button key={view}
            className={`fan-card flex flex-col rounded-2xl border bg-panel p-4 text-left card-lift ${isFront ? "border-nv shadow-2xl" : "border-line hover:border-nv/60"}`}
            style={{ transform: `translateX(${shift}px) translateY(${lift}px) rotate(${rot}deg) ${isFront ? "translateZ(60px) scale(1.06)" : ""}`, zIndex: isFront ? 50 : 10 + i }}
            onClick={() => (isFront ? onOpen(view) : setFront(i))}
            onFocus={() => setHover(true)}
            aria-label={`${title}: ${text}`}>
            <span className="flex items-center justify-between">
              <span className="grid h-9 w-9 place-items-center rounded-xl bg-nv-soft text-nv"><Icon size={17} /></span>
              <span className="font-mono text-[10px] text-muted">{String(i + 1).padStart(2, "0")}</span>
            </span>
            <span className="mt-4 block h-[86px] rounded-xl bg-panel-2/70 p-2 [&>svg]:h-full [&>svg]:w-full">{ART[view]}</span>
            <span className="mt-4 font-medium">{title}</span>
            <span className="mt-1 text-[12.5px] leading-snug text-muted">{text}</span>
            <span className="mt-auto flex items-center justify-between pt-3 font-mono text-[10px] text-muted/80">
              {models}
              {isFront && <span className="flex items-center gap-1 rounded-full bg-nv px-2 py-0.5 font-sans text-[11px] font-medium text-ink">Open <ArrowRight size={11} /></span>}
            </span>
          </button>
        );
      })}
    </div>
  );
}
