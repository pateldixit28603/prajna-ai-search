import { AudioLines, Keyboard, Loader2, Mic, MicOff, Send, X } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { getSpoken, type Source } from "../lib/api";
import { canListen, canSpeak, getVoiceStyle, lastVoiceEngine, setVoiceStyle, speakAsync, speechLang, stopSpeaking, toSpeech, unlockAudio, useDictation, voiceLevel, type SpeakEngine, type VoiceStyle } from "../lib/voice";

export type VoiceAnswer = { answer: string; turnId?: number; threadId: string | null; lang?: string; sources: Source[] };
type Phase = "idle" | "listening" | "thinking" | "speaking";
type Line = { who: "you" | "prajna"; text: string; by?: string; sources?: Source[] };

// What a person says while they look something up. Spoken only with the neural voice.
const FILLERS: Record<string, string[]> = {
  en: ["Let me look that up.", "Okay, give me a second.", "Good question. Let me check.", "Hmm, let me find that for you.", "Sure, one moment."],
  hi: ["अच्छा सवाल है, एक पल।", "ज़रा एक सेकंड।", "ठीक है, अभी देखते हैं।"],
};
// Obvious small talk gets an instant friendly reply from the server, so no "let me look that up" first.
const SMALL_TALK = /^\s*(hi+|hello+|hey+|yo|namaste|good (morning|afternoon|evening|night)|how are (you|u)( doing)?( today)?|how'?s it going|what'?s up|sup|(aap |tum )?(kaise|kaisi|kese) (ho|hai|hain)|kya haal( hai)?|thanks?( you)?( so much)?|thank u|shukriya|dhanyavad|bye|good ?bye|who are you|what'?s your name|(tum|aap) kaun ho|what can you do|are you (there|a robot|human)|can you hear me|ok(ay)?|cool|nice|tell me a joke)( prajna| bhai| there)?[\s!?.,]*$/i;
const pick = <T,>(xs: T[]) => xs[Math.floor(Math.random() * xs.length)];
const VOICES: { id: VoiceStyle; name: string; label: string; hello: string }[] = [
  { id: "female", name: "Aria", label: "Female", hello: "Hi, I'm Aria. Ask me anything." },
  { id: "male", name: "Leo", label: "Male", hello: "Hey, I'm Leo. What would you like to know?" },
];

const LABEL: Record<Phase, string> = {
  idle: "Tap the orb and ask anything",
  listening: "Listening…",
  thinking: "Searching open sources…",
  speaking: "Speaking · tap the orb to interrupt",
};

/** ChatGPT-style voice conversation: speak a question, Prajna searches, then answers out loud and listens again. */
export default function VoiceMode({ open, onClose, ask, lang }: {
  open: boolean; onClose: () => void; lang: string;
  ask: (q: string) => Promise<VoiceAnswer | null>;
}) {
  const [phase, setPhase] = useState<Phase>("idle");
  const [lines, setLines] = useState<Line[]>([]);
  const [typed, setTyped] = useState("");
  const [typing, setTyping] = useState(!canListen());
  const [handsFree, setHandsFree] = useState(true);
  const stopRef = useRef<() => void>(() => {});
  const openRef = useRef(open);
  openRef.current = open;
  const recLang = speechLang(lang === "auto" ? null : lang);

  const [style, setStyle] = useState<VoiceStyle>(getVoiceStyle);
  const [engine, setEngine] = useState<SpeakEngine | null>(null);
  const token = useRef(0);                     // bumps on every interrupt, so a stopped reply never re-opens the mic
  const orbRef = useRef<HTMLButtonElement>(null);

  const handle = useCallback(async (q: string) => {
    if (!q.trim()) return;
    const my = ++token.current;
    setLines((ls) => [...ls.slice(-6), { who: "you", text: q }]);
    setPhase("thinking");
    const fl = recLang.toLowerCase().startsWith("hi") ? "hi" : "en";
    const filler = lastVoiceEngine() !== "browser" && !SMALL_TALK.test(q) ? speakAsync(pick(FILLERS[fl]), { lang: fl }) : null;
    if (filler) stopRef.current = filler.stop;
    const res = await ask(q);
    if (!openRef.current || my !== token.current) return;
    if (!res || !res.answer.trim()) {
      const sorry = "Sorry, I couldn't find a good answer to that. Could you ask it another way?";
      setLines((ls) => [...ls, { who: "prajna", text: sorry }]);
      if (filler) await filler.done;
      const s = speakAsync(sorry, { lang: "en", onStart: setEngine });
      stopRef.current = s.stop;
      await s.done;
      if (openRef.current && my === token.current) setPhase("idle");
      return;
    }
    let text = "", by = "Read from the answer";
    if (res.turnId != null && res.threadId) {
      try {
        const sp = await getSpoken({ turn_id: res.turnId, thread_id: res.threadId, lang: res.lang });
        text = sp.text;
        if (sp.mode === "nvidia") by = "Reply written by NVIDIA Nemotron Bolt";
        else if (sp.mode === "chat") by = sp.model ? "Reply by NVIDIA Nemotron" : "Reply by Prajna";
      } catch { /* fall back to the answer itself */ }
    }
    if (!text) text = toSpeech(res.answer).split(/(?<=[.!?।。؟])\s+/).slice(0, 3).join(" ");
    if (filler) await filler.done;               // let the "let me check" finish, like a person would
    if (!openRef.current || my !== token.current) return;
    setLines((ls) => [...ls, { who: "prajna", text, by, sources: res.sources.slice(0, 4) }]);
    setPhase("speaking");
    const s = speakAsync(text, { lang: res.lang, onStart: setEngine });
    stopRef.current = s.stop;
    await s.done;
    if (!openRef.current || my !== token.current) return;
    setPhase("idle");
    if (handsFreeRef.current && canListen()) setTimeout(() => openRef.current && my === token.current && listenRef.current(), 450);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ask, recLang]);

  const dict = useDictation((t) => handle(t));
  const handsFreeRef = useRef(handsFree);
  handsFreeRef.current = handsFree;
  const listenRef = useRef(() => {});
  listenRef.current = () => { setPhase("listening"); dict.start(recLang); };

  useEffect(() => { if (!dict.listening && phase === "listening") setPhase("idle"); }, [dict.listening, phase]);

  useEffect(() => {
    if (open) {
      setLines([]);
      if (canListen()) listenRef.current();
    } else {
      token.current++; stopRef.current(); stopSpeaking(); dict.stop(); setPhase("idle");
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  useEffect(() => {
    if (phase !== "speaking") { if (orbRef.current) orbRef.current.style.transform = ""; return; }
    let raf = 0;
    const tick = () => {
      const lv = voiceLevel();
      if (orbRef.current) orbRef.current.style.transform = `scale(${1 + lv * 0.22})`;
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [phase]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  if (!open) return null;

  const orb = () => {
    unlockAudio();
    if (phase === "speaking" || phase === "thinking") { token.current++; stopRef.current(); listenRef.current(); }
    else if (phase === "listening") dict.stop();
    else if (phase === "idle") { if (canListen()) listenRef.current(); else setTyping(true); }
  };

  const sendTyped = () => { const q = typed.trim(); if (q && phase !== "thinking") { unlockAudio(); setTyped(""); token.current++; stopRef.current(); handle(q); } };
  const chooseVoice = (v: (typeof VOICES)[number]) => {
    unlockAudio();
    setStyle(v.id); setVoiceStyle(v.id);
    if (phase === "idle" || phase === "listening") {
      dict.stop(); token.current++;
      const s = speakAsync(v.hello, { lang: "en", onStart: setEngine });
      stopRef.current = s.stop;
    }
  };
  const last = lines.slice(-4);

  return (
    <div role="dialog" aria-modal="true" aria-label="Voice mode"
      className="fixed inset-0 z-50 flex flex-col bg-ink/95 backdrop-blur-md fade-up">
      <header className="flex items-center justify-between px-4 py-3 md:px-6">
        <span className="flex items-center gap-2 text-sm font-medium"><AudioLines size={16} className="text-nv" /> Voice mode</span>
        <div className="flex items-center gap-2 sm:gap-3">
          <div className="flex items-center rounded-full border border-line bg-panel p-0.5 text-xs" role="radiogroup" aria-label="Voice">
            {VOICES.map((v) => (
              <button key={v.id} role="radio" aria-checked={style === v.id} onClick={() => chooseVoice(v)} title={`${v.name} (${v.label.toLowerCase()} voice)`}
                className={`rounded-full px-2.5 py-1 transition ${style === v.id ? "bg-nv text-ink" : "text-muted hover:text-text"}`}>
                {v.name}
              </button>
            ))}
          </div>
          <label className="flex cursor-pointer items-center gap-2 text-xs text-muted" title="Start listening again after each answer">
            <input type="checkbox" checked={handsFree} onChange={(e) => setHandsFree(e.target.checked)} className="accent-[var(--color-nv)]" />
            Hands-free
          </label>
          <button onClick={onClose} aria-label="Close voice mode" className="grid h-9 w-9 place-items-center rounded-full border border-line hover:bg-panel"><X size={17} /></button>
        </div>
      </header>

      <div className="flex flex-1 flex-col items-center justify-center px-4">
        <button ref={orbRef} onClick={orb} aria-label={phase === "listening" ? "Stop listening" : phase === "speaking" || phase === "thinking" ? "Interrupt and ask" : "Start listening"}
          className={`voice-orb grid h-36 w-36 place-items-center rounded-full md:h-44 md:w-44 ${phase === "listening" ? "listening" : phase === "thinking" ? "thinking" : ""}`}>
          {phase === "speaking" ? (
            <span className="flex h-12 items-end gap-1.5" aria-hidden>
              {[0, 1, 2, 3, 4].map((i) => <span key={i} className="speaking-bar w-2 rounded-full bg-white/90" style={{ height: "100%", animationDelay: `${i * 0.12}s` }} />)}
            </span>
          ) : phase === "thinking" ? null : phase === "listening" ? <Mic size={40} className="text-white" /> : <Mic size={40} className="text-white/90" />}
        </button>
        <p className="mt-7 text-center text-base font-medium" aria-live="polite">
          {phase === "thinking" ? <span className="inline-flex items-center gap-2"><Loader2 size={15} className="animate-spin text-nv" /> {LABEL.thinking}</span> : LABEL[phase]}
        </p>
        {dict.interim && <p dir="auto" className="mt-2 max-w-xl text-center font-display text-2xl leading-snug text-text/90">“{dict.interim}”</p>}
        {dict.error && <p className="mt-3 max-w-md text-center text-sm text-amber-300">{dict.error}</p>}
        {!canSpeak() && <p className="mt-3 max-w-md text-center text-sm text-amber-300">This browser can't speak aloud, so answers appear as text.</p>}

        <div className="mt-8 w-full max-w-xl space-y-3" aria-live="polite">
          {last.map((l, i) => (
            <div key={i} className={`fade-up ${l.who === "you" ? "text-right" : ""}`}>
              <p dir="auto" className={`inline-block max-w-[90%] rounded-2xl px-4 py-2.5 text-left text-[15px] leading-relaxed ${
                l.who === "you" ? "bg-panel-2 text-text" : "border border-line bg-panel card-lift"}`}>
                {l.text}
              </p>
              {l.who === "prajna" && (
                <p className="mt-1.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-[11px] text-muted">
                  {l.by}{engine === "neural" ? " · voice: NVIDIA Magpie" : engine === "browser" ? " · browser voice" : ""}
                  {l.sources?.map((s) => (
                    <a key={s.n} href={s.url} target="_blank" rel="noreferrer" className="rounded-full border border-line px-2 py-0.5 hover:border-nv/60 hover:text-text">
                      [{s.n}] {s.domain}
                    </a>
                  ))}
                  {!!l.sources?.length && <button onClick={onClose} className="underline underline-offset-2 hover:text-text">Full answer with sources</button>}
                </p>
              )}
            </div>
          ))}
        </div>
      </div>

      <footer className="px-4 pb-6 md:pb-8">
        {typing ? (
          <div className="mx-auto flex max-w-xl items-center gap-2 rounded-2xl border border-line bg-panel p-1.5 card-lift">
            <input value={typed} onChange={(e) => setTyped(e.target.value)} autoFocus
              onKeyDown={(e) => { if (e.key === "Enter") sendTyped(); }}
              placeholder="Type a question and hear the answer…" aria-label="Type a question"
              className="min-w-0 flex-1 bg-transparent px-3 py-2 text-[15px] outline-none placeholder:text-muted" />
            {canListen() && (
              <button onClick={() => setTyping(false)} aria-label="Use the microphone" className="grid h-9 w-9 place-items-center rounded-xl text-muted hover:bg-panel-2 hover:text-text"><Mic size={16} /></button>
            )}
            <button onClick={sendTyped} disabled={!typed.trim() || phase === "thinking"} aria-label="Ask"
              className="grid h-9 w-9 place-items-center rounded-xl bg-nv text-ink disabled:bg-panel-2 disabled:text-muted"><Send size={15} /></button>
          </div>
        ) : (
          <div className="flex items-center justify-center gap-3">
            <button onClick={() => setTyping(true)} aria-label="Type instead" title="Type instead"
              className="grid h-12 w-12 place-items-center rounded-full border border-line bg-panel hover:bg-panel-2"><Keyboard size={18} /></button>
            <button onClick={orb} disabled={phase === "thinking"} aria-label={phase === "listening" ? "Mute microphone" : "Speak"}
              className={`grid h-14 w-14 place-items-center rounded-full transition ${phase === "listening" ? "bg-nv text-ink" : "border border-line bg-panel hover:bg-panel-2"}`}>
              {phase === "listening" ? <Mic size={20} /> : <MicOff size={20} />}
            </button>
            <button onClick={onClose} aria-label="End voice mode" title="End"
              className="grid h-12 w-12 place-items-center rounded-full bg-red-500 text-white hover:bg-red-600"><X size={19} /></button>
          </div>
        )}
        <p className="mt-4 text-center text-[11px] text-muted">
          Your speech is turned into text by your browser · answers from open sources, spoken by an NVIDIA neural voice · Esc to close
        </p>
      </footer>
    </div>
  );
}
