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

type Stage = "closed" | "open" | "boot" | "zoom" | "done";
const ROWS = [14, 14, 13, 12, 9];

/** Prajna opens like a laptop: the lid swings up, the screen boots, and the camera flies into the screen. */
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
    setTimeout(onDone, 380);
  };

  useEffect(() => {
    const t = [
      setTimeout(() => setStage("open"), 420),
      setTimeout(() => setStage("boot"), 1500),
      setTimeout(() => {
        // fly the camera into the screen: scale the laptop until its screen covers the viewport
        const s = screen.current?.getBoundingClientRect();
        if (s && rig.current) {
          const k = Math.max(window.innerWidth / s.width, window.innerHeight / s.height) * 1.06;
          const dx = window.innerWidth / 2 - (s.left + s.width / 2);
          const dy = window.innerHeight / 2 - (s.top + s.height / 2);
          rig.current.style.transform = `translate(${dx * k}px, ${dy * k}px) scale(${k})`;
        }
        setStage("zoom");
      }, 2600),
      setTimeout(finish, 3400),
    ];
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape" || e.key === "Enter" || e.key === " ") finish(); };
    window.addEventListener("keydown", onKey);
    return () => { t.forEach(clearTimeout); window.removeEventListener("keydown", onKey); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className={`lt-overlay ${stage === "done" ? "lt-gone" : ""}`} role="dialog" aria-label="Prajna is opening" onClick={finish}>
      <div className="lt-glow" aria-hidden />
      <div ref={rig} className={`lt-rig ${stage === "zoom" || stage === "done" ? "lt-flying" : ""}`}>
        <div className="lt-scene">
          <div className={`lt-laptop lt-${stage}`}>
            <div className="lt-lid">
              <div className="lt-cover" aria-hidden>
                <svg viewBox="0 0 32 32" width="44" height="44"><circle cx="16" cy="16" r="14" fill="#76b900" opacity=".9" /><circle cx="16" cy="16" r="6" fill="#0b0f0a" /><circle cx="16" cy="16" r="2.2" fill="#76b900" /></svg>
              </div>
              <div className="lt-bezel">
                <span className="lt-cam" aria-hidden />
                <div ref={screen} className="lt-screen">
                  <div className="lt-os">
                    <svg viewBox="0 0 32 32" className="lt-logo" aria-hidden>
                      <circle cx="16" cy="16" r="14" fill="#76b900" /><circle cx="16" cy="16" r="6" fill="#0b0f0a" /><circle cx="16" cy="16" r="2.2" fill="#76b900" />
                    </svg>
                    <p className="lt-word">Prajna</p>
                    <p className="lt-tag">Answers you can check.</p>
                    <div className="lt-bar"><span /></div>
                    <p className="lt-nv">Powered by NVIDIA NIM</p>
                  </div>
                  <div className="lt-ui" aria-hidden>
                    <div className="lt-ui-search"><span /><i /></div>
                    <div className="lt-ui-row"><b /><b /><b /></div>
                    <div className="lt-ui-lines"><em /><em /><em style={{ width: "62%" }} /></div>
                  </div>
                </div>
              </div>
            </div>
            <div className="lt-base" aria-hidden>
              <div className="lt-keys">
                {ROWS.map((n, r) => (
                  <div key={r} className="lt-row">{Array.from({ length: n }, (_, i) => <span key={i} className={r === 4 && i === 4 ? "lt-space" : ""} />)}</div>
                ))}
              </div>
              <div className="lt-pad" />
            </div>
            <div className="lt-shadow" aria-hidden />
          </div>
        </div>
      </div>
      <button className="lt-skip" onClick={(e) => { e.stopPropagation(); finish(); }}>Skip intro</button>
    </div>
  );
}
