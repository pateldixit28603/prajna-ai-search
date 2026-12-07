/** "Calm motion": turns off the intro, orbits and other decorative animation. Follows the system setting
 *  (prefers-reduced-motion) unless the visitor chose otherwise in the ⌘K menu. */
const KEY = "prajna-motion";

export function calmMotion(): boolean {
  try {
    const v = localStorage.getItem(KEY);
    if (v === "calm") return true;
    if (v === "full") return false;
  } catch { /* ignore */ }
  return typeof window !== "undefined" && !!window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
}

export function applyMotion() {
  document.documentElement.setAttribute("data-motion", calmMotion() ? "calm" : "full");
}

export function setCalmMotion(calm: boolean) {
  try { localStorage.setItem(KEY, calm ? "calm" : "full"); } catch { /* ignore */ }
  applyMotion();
}
