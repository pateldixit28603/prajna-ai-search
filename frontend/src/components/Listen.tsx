import { Loader2, Pause, Volume2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { canSpeak, speak, stopSpeaking, toSpeech, unlockAudio, type SpeakEngine } from "../lib/voice";

const RATES = [1, 1.25, 1.5, 0.85];

/** Read an answer aloud, like ChatGPT's "Read aloud". Speed cycles 1× → 1.25× → 1.5× → 0.85×. */
export default function ListenButton({ text, lang }: { text: string; lang?: string }) {
  const [state, setState] = useState<"idle" | "starting" | "speaking">("idle");
  const [rate, setRate] = useState(1);
  const [progress, setProgress] = useState<[number, number]>([0, 0]);
  const [engine, setEngine] = useState<SpeakEngine | null>(null);
  const stopRef = useRef<() => void>(() => {});

  useEffect(() => () => stopRef.current(), []);
  if ((!canSpeak() && !("AudioContext" in window)) || !text.trim()) return null;

  const start = (r = rate) => {
    setState("starting");
    unlockAudio();
    stopRef.current = speak(toSpeech(text), {
      lang, rate: r, onStart: setEngine,
      onProgress: (i, n) => { setState("speaking"); setProgress([i, n]); },
      onEnd: () => { setState("idle"); setProgress([0, 0]); },
    });
  };
  const stop = () => { stopRef.current(); stopSpeaking(); setState("idle"); setProgress([0, 0]); };

  const cycle = () => {
    const r = RATES[(RATES.indexOf(rate) + 1) % RATES.length];
    setRate(r);
    if (state !== "idle") { stopRef.current(); start(r); }
  };

  const active = state !== "idle";
  return (
    <span className="inline-flex items-center gap-0.5">
      <button onClick={active ? stop : () => start()} aria-pressed={active}
        title={active ? "Stop reading" : "Read this answer aloud with a natural NVIDIA voice"}
        className={`flex items-center gap-1.5 rounded-lg px-2 py-1 transition hover:bg-panel hover:text-text ${active ? "text-nv" : ""}`}>
        {state === "starting" ? <Loader2 size={13} className="animate-spin" />
          : active ? <Pause size={13} /> : <Volume2 size={13} />}
        {active ? (
          <span className="flex items-center gap-1.5">
            Stop
            <span className="flex h-3 items-end gap-[2px]" aria-hidden>
              {[0, 1, 2, 3].map((i) => (
                <span key={i} className="speaking-bar w-[2px] rounded-full bg-nv" style={{ height: "100%", animationDelay: `${i * 0.15}s` }} />
              ))}
            </span>
            {progress[1] > 1 && <span className="font-mono text-[10.5px] text-muted">{progress[0] + 1}/{progress[1]}</span>}
            {engine === "neural" && <span className="hidden text-[10.5px] text-muted sm:inline">· NVIDIA voice</span>}
          </span>
        ) : "Listen"}
      </button>
      <button onClick={cycle} title="Reading speed" aria-label={`Reading speed ${rate}x`}
        className="rounded-md px-1.5 py-1 font-mono text-[10.5px] text-muted transition hover:bg-panel hover:text-text">
        {rate}×
      </button>
    </span>
  );
}
