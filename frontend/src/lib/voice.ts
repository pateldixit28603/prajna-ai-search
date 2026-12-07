/** Voice for Prajna. Listening: the browser's speech recognition (Web Speech API).
 *  Speaking: NVIDIA Magpie TTS (human-sounding neural voice, via /api/tts), with the browser's own voice as backup. */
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

export type VoiceStyle = "female" | "male";
export type SpeakEngine = "neural" | "browser";
type SpeakOpts = {
  lang?: string | null;              // answer language code (en, hi, zh, es, ar, ru)
  rate?: number;
  onEnd?: () => void;
  onProgress?: (i: number, n: number) => void;
  onStart?: (engine: SpeakEngine) => void;
};

const BASE = import.meta.env.VITE_API_URL ?? "";
const STYLE_KEY = "prajna-voice";
export function getVoiceStyle(): VoiceStyle {
  try { return localStorage.getItem(STYLE_KEY) === "male" ? "male" : "female"; } catch { return "female"; }
}
export function setVoiceStyle(v: VoiceStyle) { try { localStorage.setItem(STYLE_KEY, v); } catch { /* ignore */ } }

// ---- NVIDIA neural voice (Magpie TTS via /api/tts), played through Web Audio so it is gapless and measurable
let ctx: AudioContext | null = null;
let analyser: AnalyserNode | null = null;
let neuralDownUntil = 0;
const noNeural = new Set<string>();          // languages the neural voice doesn't speak (e.g. Russian)
let lastEngine: SpeakEngine | null = null;

function audio(): AudioContext | null {
  if (typeof window === "undefined") return null;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const AC = window.AudioContext || (window as any).webkitAudioContext;
  if (!AC) return null;
  if (!ctx) {
    ctx = new AC();
    analyser = ctx.createAnalyser();
    analyser.fftSize = 512;
    analyser.connect(ctx.destination);
  }
  return ctx;
}

/** Call from a click/tap: browsers only allow sound after a user gesture (iPhone especially). */
export function unlockAudio() {
  const c = audio();
  if (c && c.state === "suspended") c.resume().catch(() => {});
  if (c) {                                    // a 1-sample silent buffer fully unlocks iOS
    const b = c.createBuffer(1, 1, 22050);
    const src = c.createBufferSource();
    src.buffer = b; src.connect(c.destination); src.start(0);
  }
}

/** 0..1 loudness of the neural voice right now (for the speaking orb). */
export function voiceLevel(): number {
  if (!analyser) return 0;
  const data = new Uint8Array(analyser.fftSize);
  analyser.getByteTimeDomainData(data);
  let sum = 0;
  for (const v of data) { const x = (v - 128) / 128; sum += x * x; }
  return Math.min(1, Math.sqrt(sum / data.length) * 3.2);
}

export const lastVoiceEngine = () => lastEngine;
const neuralOk = (lang: string) => Date.now() > neuralDownUntil && !noNeural.has(lang) && !!audio();

async function fetchClip(text: string, lang: string, style: VoiceStyle, signal: AbortSignal): Promise<AudioBuffer | null> {
  try {
    const r = await fetch(`${BASE}/api/tts`, {
      method: "POST", headers: { "Content-Type": "application/json" }, signal,
      body: JSON.stringify({ text: text.slice(0, 600), lang, voice: style }),
    });
    if (r.status === 422) { noNeural.add(lang); return null; }
    if (!r.ok) { neuralDownUntil = Date.now() + 60_000; return null; }
    const buf = await r.arrayBuffer();
    return await audio()!.decodeAudioData(buf);
  } catch (e) {
    if ((e as Error).name !== "AbortError") neuralDownUntil = Date.now() + 60_000;
    return null;
  }
}

let session = 0;
let stopCurrent: () => void = () => {};

/** Read text aloud with the NVIDIA neural voice (sentence by sentence, the next one fetched while the current
 *  one plays), or the browser's voice when the neural voice is unavailable. Returns a stop function. */
export function speak(text: string, opts: SpeakOpts = {}): () => void {
  stopCurrent();
  const my = ++session;
  const lang = opts.lang && /^[a-z]{2}$/.test(opts.lang) ? opts.lang : "en";
  const parts = chunks(text, 160);       // short pieces: the first sentence starts playing sooner
  const ctrl = new AbortController();
  let source: AudioBufferSourceNode | null = null;
  let browserStop: (() => void) | null = null;
  const alive = () => my === session;
  const stop = () => {
    if (!alive()) return;
    session++;
    ctrl.abort();
    try { source?.stop(); } catch { /* ended */ }
    browserStop?.();
    if (canSpeak()) window.speechSynthesis.cancel();
  };
  stopCurrent = stop;
  if (!parts.length) { opts.onEnd?.(); return stop; }

  if (!neuralOk(lang)) {
    lastEngine = "browser";
    opts.onStart?.("browser");
    browserStop = speakBrowser(parts, lang, opts, alive);
    return stop;
  }

  const style = getVoiceStyle();
  const clips: Promise<AudioBuffer | null>[] = [];
  const want = (i: number) => { if (i < parts.length && !clips[i]) clips[i] = fetchClip(parts[i], lang, style, ctrl.signal); };
  want(0); want(1);
  let started = false;
  const play = async (i: number) => {
    if (!alive()) return;
    if (i >= parts.length) { opts.onEnd?.(); return; }
    want(i + 1); want(i + 2);
    const buf = await clips[i];
    if (!alive()) return;
    if (!buf) {                                   // neural voice failed: finish with the browser voice
      lastEngine = "browser";
      if (!started) opts.onStart?.("browser");
      browserStop = speakBrowser(parts.slice(i), lang, { ...opts, onProgress: (k, n) => opts.onProgress?.(i + k, i + n) }, alive);
      return;
    }
    const c = audio()!;
    if (c.state === "suspended") await c.resume().catch(() => {});
    if (!started) { started = true; lastEngine = "neural"; opts.onStart?.("neural"); }
    opts.onProgress?.(i, parts.length);
    source = c.createBufferSource();
    source.buffer = buf;
    source.playbackRate.value = opts.rate ?? 1;
    source.connect(analyser!);
    source.onended = () => { if (alive()) setTimeout(() => play(i + 1), 90); };   // a breath between sentences
    source.start();
  };
  play(0);
  return stop;
}

/** Promise version: resolves when the text has been spoken (or was stopped). */
export function speakAsync(text: string, opts: Omit<SpeakOpts, "onEnd"> = {}): { done: Promise<void>; stop: () => void } {
  let stop = () => {};
  const done = new Promise<void>((resolve) => {
    let resolved = false;
    const fin = () => { if (!resolved) { resolved = true; resolve(); } };
    const s = speak(text, { ...opts, onEnd: fin });
    stop = () => { s(); fin(); };
  });
  return { done, stop };
}

function speakBrowser(parts: string[], lang: string, { rate = 1, onEnd, onProgress }: SpeakOpts, alive: () => boolean): () => void {
  if (!canSpeak()) { onEnd?.(); return () => {}; }
  const synth = window.speechSynthesis;
  synth.cancel();
  const tag = speechLang(lang);
  let i = 0;
  let cancelled = false;
  const next = () => {
    if (cancelled || !alive()) return;
    if (i >= parts.length) { onEnd?.(); return; }
    const voice = pickVoice(tag);
    const u = new SpeechSynthesisUtterance(parts[i]);
    u.lang = voice?.lang ?? tag;
    if (voice) u.voice = voice;
    u.rate = rate;
    u.onend = () => { i += 1; next(); };
    u.onerror = () => { i += 1; next(); };
    onProgress?.(i, parts.length);
    synth.speak(u);
  };
  // voices load asynchronously in Chrome: wait briefly so a good voice is picked, not the robotic default
  if (voices().length) next(); else setTimeout(next, 400);
  return () => { cancelled = true; synth.cancel(); };
}

export function stopSpeaking() {
  stopCurrent();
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
    r.continuous = true;               // keep listening through short pauses, like a person would
    r.maxAlternatives = 1;
    let heard = "";
    let quiet: ReturnType<typeof setTimeout> | undefined;
    const hush = (ms: number) => { clearTimeout(quiet); quiet = setTimeout(() => { try { r.stop(); } catch { /* done */ } }, ms); };
    hush(8000);                        // nothing said at all: give up after 8 s
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    r.onresult = (e: any) => {
      let fin = "", mid = "";
      for (let i = 0; i < e.results.length; i++) {
        const t = e.results[i][0].transcript;
        if (e.results[i].isFinal) fin += t; else mid += t;
      }
      heard = (fin + " " + mid).trim() || heard;
      setInterim((fin + " " + mid).trim());
      hush(mid ? 1600 : 1100);           // you've stopped talking: answer after a short, natural pause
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
      clearTimeout(quiet);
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
