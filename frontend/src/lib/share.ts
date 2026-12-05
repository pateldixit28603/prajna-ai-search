import type { Source } from "./api";

const BASE = import.meta.env.VITE_API_URL ?? "";

/** A signed, self-contained snapshot of one answer (built by the server, see backend/app/share.py). */
export type ShareSnapshot = {
  v: number; q: string; a: string; lang: string; orig?: string; at: string; focus: string; nvidia: boolean; secs?: number;
  src: { n: number; t: string; u: string; site: string; kind: string; d?: string; x?: string }[];
  models: { step: string; model: string; backup?: boolean }[];
  checks: {
    cited: number; sentences: number; sources_used: number; evidence: number;
    agreement?: { claims: number; disputed: number; score: number | null };
    facts?: { entity: string; match: number; differs: number };
  };
  sig?: string;
};

export type VerifyStatus = "verified" | "modified" | "unsigned" | "unknown";

async function post<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(`${BASE}${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) {
    let msg = `Server error (${r.status})`;
    try { const j = await r.json(); if (j?.detail) msg = String(j.detail); } catch { /* not json */ }
    throw new Error(msg);
  }
  return r.json();
}

export const createShare = (turn_id: number, thread_id: string, lang?: string) =>
  post<{ snapshot: ShareSnapshot; signed: boolean; markdown: string }>("/api/share", {
    turn_id, thread_id, lang, link_base: window.location.origin + "/",
  });

export const verifyShare = (snapshot: ShareSnapshot) =>
  post<{ status: VerifyStatus; markdown: string }>("/api/share/verify", { snapshot });

const b64url = (bytes: Uint8Array) => {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
};
const unb64url = (s: string) => {
  const bin = atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4));
  return Uint8Array.from(bin, (c) => c.charCodeAt(0));
};

async function pipe(bytes: Uint8Array, stream: CompressionStream | DecompressionStream) {
  const out = new Response(new Blob([bytes as BlobPart]).stream().pipeThrough(stream));
  return new Uint8Array(await out.arrayBuffer());
}

/** Snapshot -> URL-safe text. "z" = deflate-compressed, "j" = plain (browsers without CompressionStream). */
export async function encodeSnapshot(snap: ShareSnapshot): Promise<string> {
  const raw = new TextEncoder().encode(JSON.stringify(snap));
  if (typeof CompressionStream !== "undefined") {
    try { return "z" + b64url(await pipe(raw, new CompressionStream("deflate-raw"))); } catch { /* fall through */ }
  }
  return "j" + b64url(raw);
}

export async function decodeSnapshot(data: string): Promise<ShareSnapshot> {
  const kind = data[0];
  let bytes = unb64url(data.slice(1));
  if (kind === "z") bytes = await pipe(bytes, new DecompressionStream("deflate-raw"));
  else if (kind !== "j") throw new Error("unknown format");
  const snap = JSON.parse(new TextDecoder().decode(bytes));
  if (!snap || snap.v !== 1 || typeof snap.q !== "string" || typeof snap.a !== "string" || !Array.isArray(snap.src))
    throw new Error("unsupported");
  return snap as ShareSnapshot;
}

export const shareLink = (data: string) => `${window.location.origin}/#s=${data}`;

/** Only http(s) links from a shared snapshot are ever rendered as links. */
export const safeUrl = (u: string) => (/^https?:\/\//i.test(u || "") ? u : "");

export const snapshotSources = (snap: ShareSnapshot): Source[] =>
  snap.src.map((s) => ({
    id: `share-${s.n}`, n: s.n, title: s.t || s.site || "Source", url: safeUrl(s.u), domain: s.site,
    snippet: s.x ?? "", source: s.kind, published: s.d ?? null, authors: [], extra: {},
  }));

export function downloadText(name: string, text: string, type = "text/markdown") {
  const url = URL.createObjectURL(new Blob([text], { type: `${type};charset=utf-8` }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export const fileName = (q: string, ext: string) =>
  (q.toLowerCase().normalize("NFKD").replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-+|-+$/g, "").slice(0, 60) || "prajna-answer") + ext;

export function asOf(at: string) {
  const d = new Date(at.replace(/Z$/, ":00Z"));
  if (isNaN(d.getTime())) return at;
  return d.toLocaleString("en-US", { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", timeZone: "UTC", timeZoneName: "short" });
}
