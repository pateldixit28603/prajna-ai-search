import { useEffect, useRef, useState } from "react";
import { calmMotion } from "../lib/motion";

const KEY = "prajna-intro-seen";

/** Should the opening animation play? Once per browser session, never for shared links or calm/reduced motion.
 *  `?intro=1` forces it (handy for demos). */
export function wantIntro(): boolean {
  if (typeof window === "undefined") return false;
  if (new URLSearchParams(window.location.search).get("intro") === "1") return true;
  if (window.location.hash.startsWith("#s=") || calmMotion()) return false;
  try { return !sessionStorage.getItem(KEY); } catch { return false; }
}

type Stage = "closed" | "open" | "boot" | "align" | "zoom" | "done";

// keyboard: function row, number row, three letter rows, bottom row (wide keys as [flex])
const MAIN: (number | [number])[][] = [
  Array(15).fill(1),
  [...Array(13).fill(1), [2]],
  [[1.5], ...Array(12).fill(1), [1.5]],
  [[1.8], ...Array(11).fill(1), [2.2]],
  [[2.3], ...Array(10).fill(1), [2.7]],
  [1, 1, 1, [1.3], [6], [1.3], 1, 1, 1],
];

function Keys({ rows }: { rows: (number | [number])[][] }) {
  return (
    <>
      {rows.map((row, r) => (
        <div key={r} className={`lx-row ${r === 0 ? "lx-fn" : ""}`}>
          {row.map((k, i) => <span key={i} style={{ flex: Array.isArray(k) ? k[0] : 1 }} />)}
        </div>
      ))}
    </>
  );
}

/** Prajna opens like a real laptop: a graphite workstation seen at three-quarter view. The lid swings up, the
 *  screen boots, the camera swings round to face it and flies into the screen. Pure CSS 3D (real thickness:
 *  every part is a box with front, back and edge faces). */
export default function LaptopIntro({ onDone }: { onDone: () => void }) {
  const [stage, setStage] = useState<Stage>("closed");
  const rig = useRef<HTMLDivElement>(null);
  const screen = useRef<HTMLDivElement>(null);
  const finished = useRef(false);

  const finish = () => {
    if (finished.current) return;
    finished.current = true;
    try { sessionStorage.setItem(KEY, "1"); } catch { /* ignore */ }
    setStage("done");
    setTimeout(onDone, 420);
  };

  useEffect(() => {
    const t = [
      setTimeout(() => setStage("open"), 450),
      setTimeout(() => setStage("boot"), 1650),
      setTimeout(() => setStage("align"), 2650),
      setTimeout(() => {
        // fly the camera into the screen: scale until the (now front-facing) screen covers the viewport
        const s = screen.current?.getBoundingClientRect();
        if (s && rig.current) {
          const k = Math.max(window.innerWidth / s.width, window.innerHeight / s.height) * 1.12;
          const dx = window.innerWidth / 2 - (s.left + s.width / 2);
          const dy = window.innerHeight / 2 - (s.top + s.height / 2);
          rig.current.style.transform = `translate(${dx * k}px, ${dy * k}px) scale(${k})`;
        }
        setStage("zoom");
      }, 3350),
      setTimeout(finish, 4150),
    ];
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape" || e.key === "Enter" || e.key === " ") finish(); };
    window.addEventListener("keydown", onKey);
    return () => { t.forEach(clearTimeout); window.removeEventListener("keydown", onKey); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const on = stage !== "closed" && stage !== "open";
  return (
    <div className={`lx-overlay ${stage === "done" ? "lx-gone" : ""}`} role="dialog" aria-label="Prajna is opening" onClick={finish}>
      <div className={`lx-glow ${on ? "lx-lit" : ""}`} aria-hidden />
      <div ref={rig} className="lx-rig">
        <div className="lx-scene">
          <div className={`lx-laptop lx-${stage}`}>
            {/* ---------- base: deck, front edge, sides with ports, bottom, contact shadow ---------- */}
            <div className="lx-base">
              <div className="lx-shadow" aria-hidden />
              <div className="lx-face lx-bottom" />
              <div className="lx-face lx-deck">
                <div className="lx-kbdwrap">
                  <span className="lx-spk" />
                  <div className="lx-kbd"><div className="lx-main"><Keys rows={MAIN} /></div></div>
                  <span className="lx-spk" />
                </div>
                <div className="lx-pad" />
                <span className="lx-power" />
              </div>
              <div className="lx-face lx-front"><span className="lx-lip" /></div>
              <div className="lx-face lx-side lx-left"><i /><i /></div>
              <div className="lx-face lx-side lx-right"><i /><i className="lx-usb" /><i className="lx-usb" /></div>
              <div className="lx-face lx-backedge" />
            </div>
            {/* ---------- lid: screen + bezel, aluminium cover, edges ---------- */}
            <div className="lx-lid">
              <div className="lx-face lx-screenface">
                <div ref={screen} className="lx-screen">
                  <div className="lx-wall" aria-hidden><i /><i /><i /><i /></div>
                  <div className="lx-os">
                    <svg viewBox="0 0 32 32" className="lx-logo" aria-hidden>
                      <circle cx="16" cy="16" r="14" fill="#76b900" /><circle cx="16" cy="16" r="6" fill="#0b0f0a" /><circle cx="16" cy="16" r="2.2" fill="#76b900" />
                    </svg>
                    <p className="lx-word">Prajna</p>
                    <p className="lx-tag">Answers you can check.</p>
                    <div className="lx-bar"><span /></div>
                    <p className="lx-nv">Powered by NVIDIA NIM</p>
                  </div>
                  <div className="lx-ui" aria-hidden>
                    <div className="lx-ui-search"><i /></div>
                    <div className="lx-ui-row"><b /><b /><b /></div>
                    <div className="lx-ui-lines"><em /><em /><em style={{ width: "62%" }} /></div>
                  </div>
                  <div className="lx-glass" aria-hidden />
                </div>
              </div>
              <div className="lx-face lx-cover"><span className="lx-badge">
                <svg viewBox="0 0 32 32" width="100%" height="100%"><circle cx="16" cy="16" r="14" fill="none" stroke="#9aa0a6" strokeWidth="2" /><circle cx="16" cy="16" r="5" fill="#9aa0a6" /></svg>
              </span></div>
              <div className="lx-face lx-ledge lx-ltop" />
              <div className="lx-face lx-ledge lx-lleft" />
              <div className="lx-face lx-ledge lx-lright" />
            </div>
            <div className="lx-hinge" aria-hidden />
          </div>
        </div>
      </div>
      <button className="lx-skip" onClick={(e) => { e.stopPropagation(); finish(); }}>Skip intro</button>
    </div>
  );
}
