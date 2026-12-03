import { Check, Copy, Loader2, Play, Square, TerminalSquare } from "lucide-react";
import { useEffect, useRef, useState } from "react";

/** Same rule as the backend's codeblocks.py: fenced blocks (closed or still streaming) and inline code spans. */
const CODE = /(^|\n)[ \t]*(```|~~~)[^\n]*\n[\s\S]*?(?:\n[ \t]*\2[ \t]*(?=\n|$)|$)|`[^`\n]+`/g;

/** Apply fn to the prose only; code is left untouched (so `arr[1]` never becomes a citation). */
export function mapProse(text: string, fn: (prose: string) => string): string {
  let out = "", pos = 0;
  for (const m of text.matchAll(CODE)) {
    const start = m.index! + (m[1]?.length ?? 0);
    out += fn(text.slice(pos, start)) + text.slice(start, m.index! + m[0].length);
    pos = m.index! + m[0].length;
  }
  return out + fn(text.slice(pos));
}

const RUNNABLE: Record<string, "js" | "html"> = { js: "js", javascript: "js", jsx: "js", mjs: "js", html: "html", htm: "html" };
const LABEL: Record<string, string> = { js: "JavaScript", javascript: "JavaScript", ts: "TypeScript", typescript: "TypeScript", py: "Python", python: "Python",
  html: "HTML", css: "CSS", sql: "SQL", bash: "Shell", sh: "Shell", shell: "Shell", java: "Java", go: "Go", rust: "Rust", cpp: "C++", c: "C", json: "JSON", jsx: "JSX", tsx: "TSX" };

/** Sandboxed page for "Run": no same-origin, no network, console output posted back to Prajna. */
function sandboxDoc(code: string, kind: "js" | "html", id: string): string {
  const hook = `<script>(function(){var id=${JSON.stringify(id)};function fmt(a){try{return typeof a==="string"?a:(a===undefined?"undefined":JSON.stringify(a))}catch(e){return String(a)}}
function send(level,args){parent.postMessage({prajnaRun:id,level:level,text:Array.prototype.map.call(args,fmt).join(" ")},"*")}
["log","info","warn","error"].forEach(function(k){var o=console[k];console[k]=function(){send(k,arguments);o.apply(console,arguments)}});
window.onerror=function(m,s,l){send("error",[m+(l?" (line "+l+")":"")])};window.addEventListener("unhandledrejection",function(e){send("error",["Unhandled promise rejection: "+(e.reason&&e.reason.message||e.reason)])});
window.addEventListener("load",function(){setTimeout(function(){send("done",[])},50)})})()</script>`;
  const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:">`;
  if (kind === "html") return /<head[^>]*>/i.test(code) ? code.replace(/<head[^>]*>/i, (h) => h + csp + hook) : csp + hook + code;
  return `<!doctype html><html><head>${csp}${hook}</head><body><script>${code.replace(/<\/script/gi, "<\\/script")}</script></body></html>`;
}

type Line = { level: string; text: string };

export default function CodeBlock({ lang, code, streaming }: { lang: string; code: string; streaming?: boolean }) {
  const [copied, setCopied] = useState(false);
  const [run, setRun] = useState<{ id: string; doc: string } | null>(null);
  const [out, setOut] = useState<Line[]>([]);
  const [done, setDone] = useState(false);
  const runRef = useRef<string | null>(null);
  const kind = RUNNABLE[lang.toLowerCase()];

  useEffect(() => {
    const on = (e: MessageEvent) => {
      const d = e.data;
      if (!d || d.prajnaRun !== runRef.current) return;
      if (d.level === "done") { setDone(true); return; }
      setOut((o) => (o.length > 200 ? o : [...o, { level: d.level, text: String(d.text).slice(0, 2000) }]));
    };
    window.addEventListener("message", on);
    return () => window.removeEventListener("message", on);
  }, []);

  const start = () => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2)}`;
    runRef.current = id;
    setOut([]); setDone(false);
    setRun({ id, doc: sandboxDoc(code, kind!, id) });
  };
  const stop = () => { runRef.current = null; setRun(null); };

  return (
    <div className="not-prose my-4 overflow-hidden rounded-xl border border-line bg-[#070a08]">
      <div className="flex items-center gap-2 border-b border-line bg-panel/60 px-3 py-1.5">
        <span className="font-mono text-[11px] text-muted">{LABEL[lang.toLowerCase()] ?? (lang || "Code")}</span>
        <span className="ms-auto flex items-center gap-1.5">
          {kind && !streaming && (run ? (
            <button onClick={stop} className="flex items-center gap-1 rounded-md px-2 py-1 text-[11px] text-muted hover:text-text"><Square size={11} /> Close</button>
          ) : (
            <button onClick={start} title={kind === "html" ? "Preview this page in a sandbox" : "Run this code in a sandbox in your browser"}
              className="flex items-center gap-1 rounded-md bg-nv px-2 py-1 text-[11px] font-semibold text-ink hover:brightness-110">
              <Play size={11} /> {kind === "html" ? "Preview" : "Run"}
            </button>
          ))}
          <button onClick={async () => { try { await navigator.clipboard.writeText(code); setCopied(true); setTimeout(() => setCopied(false), 1500); } catch { /* blocked */ } }}
            className="flex items-center gap-1 rounded-md px-2 py-1 text-[11px] text-muted hover:text-text">
            {copied ? <Check size={11} className="text-nv" /> : <Copy size={11} />} {copied ? "Copied" : "Copy"}
          </button>
        </span>
      </div>
      <pre className="scroll-thin !m-0 overflow-x-auto !rounded-none !border-0 !bg-transparent px-4 py-3 font-mono text-[12.5px] leading-relaxed [tab-size:4]"><code>{code}</code></pre>
      {run && (
        <div className="border-t border-line">
          <iframe title="Sandboxed code run" sandbox="allow-scripts" srcDoc={run.doc} key={run.id}
            className={kind === "html" ? "h-72 w-full bg-white" : "hidden"} />
          {kind === "js" && (
            <div className="px-3 py-2 font-mono text-[12px]">
              <p className="mb-1 flex items-center gap-1.5 text-[10px] tracking-wider text-muted uppercase"><TerminalSquare size={11} /> Output · sandboxed, no network</p>
              {out.length === 0 && (done ? <p className="text-muted">(no output; add console.log to see values)</p>
                : <p className="flex items-center gap-1.5 text-muted"><Loader2 size={11} className="animate-spin" /> Running…</p>)}
              {out.map((l, i) => (
                <p key={i} className={`whitespace-pre-wrap ${l.level === "error" ? "text-red-300" : l.level === "warn" ? "text-amber-300" : "text-text/85"}`}>{l.text}</p>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
