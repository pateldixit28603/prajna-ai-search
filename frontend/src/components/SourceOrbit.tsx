import { useEffect, useRef } from "react";
import { calmMotion } from "../lib/motion";

type Item = { label: string; badge: string; kind: "source" | "model" };
const RINGS: { rx: number; ry: number; tilt: number; speed: number; items: Item[] }[] = [
  { rx: 0.30, ry: 0.10, tilt: -14, speed: 0.32, items: [
    { label: "Nemotron Bolt", badge: "B", kind: "model" }, { label: "Rerank 8B", badge: "R", kind: "model" },
    { label: "Lightning", badge: "L", kind: "model" }] },
  { rx: 0.44, ry: 0.15, tilt: 10, speed: -0.22, items: [
    { label: "Wikipedia", badge: "W", kind: "source" }, { label: "arXiv", badge: "aX", kind: "source" },
    { label: "OpenAlex", badge: "OA", kind: "source" }, { label: "Embed 1B", badge: "E", kind: "model" }] },
  { rx: 0.48, ry: 0.22, tilt: -4, speed: 0.15, items: [
    { label: "Hacker News", badge: "Y", kind: "source" }, { label: "Wikidata", badge: "WD", kind: "source" },
    { label: "Stack Overflow", badge: "SO", kind: "source" }, { label: "MDN", badge: "M", kind: "source" },
    { label: "Magpie voice", badge: "♪", kind: "model" }] },
];

/** The hero graphic: open sources and NVIDIA models orbiting the NIM core, in 3D. Move to tilt, drag to spin. */
export default function SourceOrbit() {
  const box = useRef<HTMLDivElement>(null);
  const chips = useRef<(HTMLDivElement | null)[]>([]);
  const state = useRef({ t: 0, boost: 0, tiltX: 0, tiltY: 0, px: 0, py: 0, drag: null as null | number, w: 0, h: 0 });

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const s = state.current;
    const size = () => { const r = el.getBoundingClientRect(); s.w = r.width; s.h = r.height; };
    size();
    const ro = new ResizeObserver(size);
    ro.observe(el);
    let raf = 0, last = performance.now(), visible = true;
    const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; });
    io.observe(el);
    const calm = calmMotion();

    const frame = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      if (visible) {
        s.t += calm ? 0 : dt * (1 + s.boost);
        s.boost *= 0.94;
        s.px += (s.tiltX - s.px) * 0.08; s.py += (s.tiltY - s.py) * 0.08;      // smooth pointer parallax
        el.style.transform = `perspective(900px) rotateX(${(-s.px * 9).toFixed(2)}deg) rotateY(${(s.py * 12).toFixed(2)}deg)`;
        let k = 0;
        RINGS.forEach((ring, ri) => {
          ring.items.forEach((_, i) => {
            const c = chips.current[k++];
            if (!c) return;
            const a = s.t * ring.speed + (i / ring.items.length) * Math.PI * 2 + ri;
            const x0 = Math.cos(a) * ring.rx * s.w;
            const y0 = Math.sin(a) * ring.ry * s.w;
            const tr = ring.tilt * Math.PI / 180;
            const x = x0 * Math.cos(tr) - y0 * Math.sin(tr);
            const y = x0 * Math.sin(tr) + y0 * Math.cos(tr);
            const depth = Math.sin(a);                       // -1 behind the core, +1 in front
            const sc = 0.74 + 0.26 * (depth + 1) / 2;
            c.style.transform = `translate(-50%, -50%) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scale(${sc.toFixed(3)})`;
            c.style.zIndex = depth > 0 ? "4" : "1";
            c.style.opacity = (0.45 + 0.55 * (depth + 1) / 2).toFixed(2);
            c.style.filter = depth < -0.3 ? `blur(${((-depth - 0.3) * 1.6).toFixed(2)}px)` : "none";
          });
        });
      }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);

    const move = (e: PointerEvent) => {
      const r = el.getBoundingClientRect();
      s.tiltX = ((e.clientY - r.top) / r.height - 0.5) * 2;
      s.tiltY = ((e.clientX - r.left) / r.width - 0.5) * 2;
      if (s.drag != null) { s.boost = Math.max(-6, Math.min(12, (e.clientX - s.drag) / 12)); }
    };
    const down = (e: PointerEvent) => { s.drag = e.clientX; el.setPointerCapture?.(e.pointerId); };
    const up = () => { s.drag = null; };
    const leave = () => { s.tiltX = 0; s.tiltY = 0; };
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerdown", down);
    el.addEventListener("pointerup", up);
    el.addEventListener("pointerleave", leave);
    return () => {
      cancelAnimationFrame(raf); ro.disconnect(); io.disconnect();
      el.removeEventListener("pointermove", move); el.removeEventListener("pointerdown", down);
      el.removeEventListener("pointerup", up); el.removeEventListener("pointerleave", leave);
    };
  }, []);

  let k = 0;
  return (
    <div ref={box} className="orbit relative aspect-[4/3] w-full touch-pan-y select-none" aria-label="Open sources and NVIDIA models that Prajna uses" role="img">
      <svg className="pointer-events-none absolute inset-0 h-full w-full" viewBox="-50 -50 100 100" aria-hidden>
        <defs>
          <linearGradient id="ring" x1="0" x2="1">
            <stop offset="0" stopColor="var(--color-nv)" stopOpacity=".05" />
            <stop offset=".5" stopColor="var(--color-nv)" stopOpacity=".55" />
            <stop offset="1" stopColor="var(--color-nv)" stopOpacity=".05" />
          </linearGradient>
        </defs>
        {RINGS.map((r, i) => (
          <ellipse key={i} cx="0" cy="0" rx={r.rx * 100} ry={r.ry * 100} transform={`rotate(${r.tilt})`}
            fill="none" stroke="url(#ring)" strokeWidth=".35" strokeDasharray={i === 1 ? "1.2 1.6" : undefined} className="orbit-ring" />
        ))}
      </svg>
      <div className="orbit-core absolute top-1/2 left-1/2 z-[2] grid -translate-x-1/2 -translate-y-1/2 place-items-center">
        <span className="orbit-halo" aria-hidden />
        <span className="orbit-sphere grid place-items-center">
          <span className="text-center leading-tight">
            <span className="block font-mono text-[9px] tracking-[0.2em] text-white/80 uppercase">NVIDIA</span>
            <span className="block font-display text-lg font-semibold text-white">NIM</span>
          </span>
        </span>
      </div>
      {RINGS.flatMap((r) => r.items).map((it) => {
        const i = k++;
        return (
          <div key={it.label} ref={(el) => { chips.current[i] = el; }}
            className={`orbit-chip absolute top-1/2 left-1/2 flex items-center gap-1.5 rounded-full border px-2 py-1 text-[11px] font-medium whitespace-nowrap shadow-sm ${
              it.kind === "model" ? "border-nv/50 bg-panel text-nv" : "border-line bg-panel text-text/85"}`}>
            <span className={`grid h-4 min-w-4 place-items-center rounded-full px-0.5 font-mono text-[8.5px] font-semibold ${it.kind === "model" ? "bg-nv text-ink" : "bg-panel-2 text-nv"}`}>{it.badge}</span>
            {it.label}
          </div>
        );
      })}
      <p className="pointer-events-none absolute inset-x-0 bottom-1 text-center text-[10.5px] text-muted">Move to tilt · drag to spin</p>
    </div>
  );
}
