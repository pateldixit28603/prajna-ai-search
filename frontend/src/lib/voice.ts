/** Voice for Prajna: speech-to-text (Web Speech API) and read-aloud (speechSynthesis), both in the browser.
 *  Nothing audio leaves the visitor's browser except through the browser's own speech service. */
import { useCallback, useEffect, useRef, useState } from "react";

const BCP47: Record<string, string> = { en: "en-US", hi: "hi-IN", zh: "zh-CN", es: "es-ES", ar: "ar-SA", ru: "ru-RU" };

export const speechLang = (code?: string | null) =>
  (code && BCP47[code]) || (typeof navigator !== "undefined" && navigator.language) || "en-US";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const Recognition = (): any => (typeof window === "undefined" ? null : (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition || null);

export const canListen = () => !!Recognition();
export const canSpeak = () => typeof window !== "undefined" && "speechSynthesis" in window && "SpeechSynthesisUtterance" in window;

/** Markdown answer -> text that sounds right when read aloud: no [n] chips, no code, no markup, no links. */
export function toSpeech(md: string): string {
  return (md || "")
    .replace(/```[\s\S]*?```/g, " (code example on screen) ")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, "")
    .replace(/\[([^\]]+)\]\((?:https?:)?[^)]*\)/g, "$1")
    .replace(/\s*\[\d{1,2}\](?:\s*\[\d{1,2}\])*/g, "")
    .replace(/^\s*\|.*\|\s*$/gm, "")
    .replace(/^\s{0,3}#{1,6}\s+(.+)$/gm, "$1.")
    .replace(/^\s*(?:[-*+]|\d+\.)\s+(.+?)[.;,]?\s*$/gm, "$1.")
    .replace(/(\*\*|__|\*|_|~~)(.+?)\1/g, "$2")
    .replace(/https?:\/\/\S+/g, "")
    .replace(/[ \t]+/g, " ")
    .replace(/\s*\n+\s*/g, (m) => (m.includes("\n\n") ? ". " : " "))
    .replace(/([.!?।。])\s*\./g, "$1")
    .replace(/\s+([,.;:!?])/g, "$1")
    .trim();
}

/** Split into sentence-sized pieces: Chrome stops long utterances after ~15 s, short ones also make Stop instant. */
export function chunks(text: string, max = 220): string[] {
  const parts = text.match(/[^.!?।。؟]+[.!?।。؟]*\s*/g) ?? [text];
  const out: string[] = [];
  let cur = "";
  for (const p of parts) {
    if ((cur + p).length > max && cur) { out.push(cur.trim()); cur = ""; }
    if (p.length > max) {
      for (let i = 0; i < p.length; i += max) out.push(p.slice(i, i + max).trim());
      continue;
    }
    cur += p;
  }
  if (cur.trim()) out.push(cur.trim());
  return out.filter(Boolean);
}

const NICE = /natural|neural|premium|enhanced|google|siri|samantha|aria|jenny|guy/i;
let voicesCache: SpeechSynthesisVoice[] = [];

function voices(): SpeechSynthesisVoice[] {
  if (!canSpeak()) return [];
  const v = window.speechSynthesis.getVoices();
  if (v.length) voicesCache = v;
  return voicesCache;
}
if (canSpeak()) window.speechSynthesis.addEventListener?.("voiceschanged", () => voices());

/** Best installed voice for a language: exact locale, then same language; nicer-sounding voices first. */
export function pickVoice(lang: string): SpeechSynthesisVoice | null {
  const all = voices();
  const base = lang.slice(0, 2).toLowerCase();
  const exact = all.filter((v) => v.lang.toLowerCase() === lang.toLowerCase());
  const same = all.filter((v) => v.lang.toLowerCase().startsWith(base));
  const pool = exact.length ? exact : same;
  return pool.find((v) => NICE.test(v.name)) ?? pool.find((v) => v.localService) ?? pool[0] ?? null;
}

export type SpeakState = "idle" | "speaking" | "paused";
type SpeakOpts = { lang: string; rate?: number; onEnd?: () => void; onProgress?: (i: number, n: number) => void };

let session = 0;

/** Read text aloud, chunk by chunk. Returns a stop function. Only one thing speaks at a time. */
export function speak(text: string, { lang, rate = 1, onEnd, onProgress }: SpeakOpts): () => void {
  if (!canSpeak()) { onEnd?.(); return () => {}; }
  const synth = window.speechSynthesis;
  synth.cancel();
  const my = ++session;
  const parts = chunks(text);
  const voice = pickVoice(lang);
  let i = 0;
  const next = () => {
    if (my !== session) return;
    if (i >= parts.length) { onEnd?.(); return; }
    const u = new SpeechSynthesisUtterance(parts[i]);
    u.lang = voice?.lang ?? lang;
    if (voice) u.voice = voice;
    u.rate = rate;
    u.onend = () => { i += 1; next(); };
    u.onerror = () => { i += 1; next(); };
    onProgress?.(i, parts.length);
    synth.speak(u);
  };
  next();
  return () => { if (my === session) { session++; synth.cancel(); } };
}

export function stopSpeaking() {
  session++;
  if (canSpeak()) window.speechSynthesis.cancel();
}

/** Speech-to-text. `final` fires once per finished phrase; `interim` shows the words as they are heard. */
export function useDictation(onFinal: (text: string) => void) {
  const [listening, setListening] = useState(false);
  const [interim, setInterim] = useState("");
  const [error, setError] = useState("");
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const rec = useRef<any>(null);
  const finalRef = useRef(onFinal);
  finalRef.current = onFinal;

  const stop = useCallback(() => {
    try { rec.current?.stop(); } catch { /* already stopped */ }
  }, []);

  const start = useCallback((lang: string) => {
    const R = Recognition();
    if (!R) { setError("Voice input isn't supported in this browser. Try Chrome, Edge or Safari."); return; }
    try { rec.current?.abort(); } catch { /* ignore */ }
    stopSpeaking();
    const r = new R();
    r.lang = lang;
    r.interimResults = true;
    r.continuous = false;
    r.maxAlternatives = 1;
    let heard = "";
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    r.onresult = (e: any) => {
      let fin = "", mid = "";
      for (let i = 0; i < e.results.length; i++) {
        const t = e.results[i][0].transcript;
        if (e.results[i].isFinal) fin += t; else mid += t;
      }
      heard = (fin || heard).trim();
      setInterim((fin + " " + mid).trim());
    };
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    r.onerror = (e: any) => {
      const code = e?.error;
      setError(code === "not-allowed" || code === "service-not-allowed"
        ? "Microphone access was blocked. Allow the microphone for this site and try again."
        : code === "no-speech" ? "I didn't hear anything. Tap the microphone and speak."
        : code === "aborted" ? "" : "Voice input stopped unexpectedly. Try again.");
    };
    r.onend = () => {
      setListening(false);
      const text = heard.trim();
      setInterim("");
      if (text) finalRef.current(text);
    };
    rec.current = r;
    setError("");
    setInterim("");
    setListening(true);
    try { r.start(); } catch { setListening(false); }
  }, []);

  useEffect(() => () => { try { rec.current?.abort(); } catch { /* ignore */ } }, []);
  return { listening, interim, error, start, stop, setError };
}
