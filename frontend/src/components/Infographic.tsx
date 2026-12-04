import { AlertTriangle, Download, ImageDown, Loader2, X } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { getInfographic, type InfographicResult } from "../lib/api";

const memo = new Map<number, InfographicResult>();
const W = 1080;
const PAD = 72;
const GREEN = "#76b900";
const FONT = "Inter, 'Segoe UI', 'Noto Sans', 'Noto Sans Devanagari', 'Noto Sans SC', Arial, sans-serif";

/** Rough text wrap: wide scripts (CJK) count double. */
function wrap(text: string, size: number, width: number, maxLines = 6): string[] {
  const unit = (ch: string) => (/[　-鿿가-힯]/.test(ch) ? 1 : /[A-Z0-9]/.test(ch) ? 0.62 : 0.53);
  const cap = width / size;
  const words = /[　-鿿]/.test(text) ? Array.from(text) : text.split(/\s+/);
  const sep = /[　-鿿]/.test(text) ? "" : " ";
  const lines: string[] = [];
  let cur = "";
  const len = (s: string) => Array.from(s).reduce((a, c) => a + unit(c), 0);
  for (const w of words) {
    const next = cur ? cur + sep + w : w;
    if (len(next) > cap && cur) {
      lines.push(cur);
      cur = w;
    } else cur = next;
  }
  if (cur) lines.push(cur);
  if (lines.length > maxLines) {
    const cut = lines.slice(0, maxLines);
    cut[maxLines - 1] = cut[maxLines - 1].replace(/\s*\S*$/, "") + "…";
    return cut;
  }
  return lines;
}

function layout(r: InfographicResult) {
  const els: JSX.Element[] = [];
  let y = PAD;
  let k = 0;
  const text = (x: number, yy: number, s: string, size: number, fill: string, weight = 400, anchor: "start" | "end" = "start") =>
    els.push(<text key={k++} x={x} y={yy} fontSize={size} fill={fill} fontWeight={weight} fontFamily={FONT} textAnchor={anchor} direction="ltr" unicodeBidi="plaintext">{s}</text>);

  text(PAD, y + 22, "PRAJNA · CITED INFOGRAPHIC", 22, GREEN, 700);
  y += 70;
  for (const line of wrap(r.title, 64, W - 2 * PAD, 3)) { text(PAD, y + 56, line, 64, "#f4f6f0", 700); y += 76; }
  if (r.subtitle) { y += 6; for (const line of wrap(r.subtitle, 30, W - 2 * PAD, 2)) { text(PAD, y + 28, line, 30, "#a3ab9c"); y += 40; } }
  y += 34;

  if (r.stats.length) {
    const cols = r.stats.length === 1 ? 1 : 2;
    const gap = 24;
    const bw = (W - 2 * PAD - gap * (cols - 1)) / cols;
    const bh = 190;
    r.stats.forEach((s, i) => {
      const cx = PAD + (i % cols) * (bw + gap);
      const cy = y + Math.floor(i / cols) * (bh + gap);
      els.push(<rect key={k++} x={cx} y={cy} width={bw} height={bh} rx={22} fill="#141a12" stroke="#2a3324" strokeWidth={2} />);
      text(cx + 30, cy + 92, s.value, s.value.length > 9 ? 52 : 68, GREEN, 800);
      wrap(s.label, 26, bw - 90, 2).forEach((l, j) => text(cx + 30, cy + 136 + j * 32, l, 26, "#d6dccf"));
      text(cx + bw - 26, cy + 40, `[${s.cite}]`, 22, "#7d8676", 600, "end");
    });
    y += Math.ceil(r.stats.length / cols) * (bh + gap) + 18;
  }

  r.points.forEach((p, i) => {
    const lines = wrap(p.text, 31, W - 2 * PAD - 70, 3);
    els.push(<circle key={k++} cx={PAD + 20} cy={y + 22} r={20} fill={GREEN} />);
    els.push(<text key={k++} x={PAD + 20} y={y + 31} fontSize={24} fill="#0b0f0a" fontWeight={800} fontFamily={FONT} textAnchor="middle">{i + 1}</text>);
    lines.forEach((l, j) => {
      const last = j === lines.length - 1 && p.cite;
      text(PAD + 64, y + 32 + j * 42, last ? `${l}  [${p.cite}]` : l, 31, "#eef1ea");
    });
    y += lines.length * 42 + 30;
  });

  if (r.takeaway) {
    const lines = wrap(r.takeaway, 30, W - 2 * PAD - 60, 3);
    const h = lines.length * 40 + 48;
    y += 8;
    els.push(<rect key={k++} x={PAD} y={y} width={W - 2 * PAD} height={h} rx={20} fill="#1b2614" stroke={GREEN} strokeWidth={2} />);
    lines.forEach((l, j) => text(PAD + 30, y + 52 + j * 40, l, 30, "#f4f6f0", 600));
    y += h + 30;
  }

  y += 10;
  els.push(<line key={k++} x1={PAD} x2={W - PAD} y1={y} y2={y} stroke="#2a3324" strokeWidth={2} />);
  y += 44;
  text(PAD, y, "SOURCES", 20, "#7d8676", 700);
  y += 12;
  r.sources.slice(0, 6).forEach((s) => {
    y += 34;
    const t = `[${s.n}] ${s.title}`;
    text(PAD, y, t.length > 62 ? t.slice(0, 60) + "…" : t, 22, "#c4cbbd");
    text(W - PAD, y, s.domain, 20, "#7d8676", 400, "end");
  });
  y += 56;
  text(PAD, y, "Made with Prajna · answers by NVIDIA Nemotron · figures checked against the sources", 19, "#7d8676");
  const H = Math.max(y + PAD - 20, 1080);
  return { els, H };
}

function Card({ r, svgRef }: { r: InfographicResult; svgRef?: (el: SVGSVGElement | null) => void }) {
  const { els, H } = useMemo(() => layout(r), [r]);
  return (
    <svg ref={svgRef} xmlns="http://www.w3.org/2000/svg" viewBox={`0 0 ${W} ${H}`} width={W} height={H}
      className="h-auto w-full rounded-xl" role="img" aria-label={r.title}>
      <defs>
        <radialGradient id="ig-glow" cx="85%" cy="0%" r="70%">
          <stop offset="0%" stopColor="#76b900" stopOpacity="0.22" />
          <stop offset="100%" stopColor="#76b900" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width={W} height={H} fill="#0b0f0a" />
      <rect width={W} height={H} fill="url(#ig-glow)" />
      {els}
    </svg>
  );
}

async function downloadPng(svg: SVGSVGElement, name: string) {
  const xml = new XMLSerializer().serializeToString(svg);
  const url = URL.createObjectURL(new Blob([xml], { type: "image/svg+xml;charset=utf-8" }));
  const img = new Image();
  await new Promise((ok, bad) => { img.onload = ok; img.onerror = bad; img.src = url; });
  const w = svg.viewBox.baseVal.width, h = svg.viewBox.baseVal.height;
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  c.getContext("2d")!.drawImage(img, 0, 0, w, h);
  URL.revokeObjectURL(url);
  const a = document.createElement("a");
  a.href = c.toDataURL("image/png");
  a.download = `${name.replace(/[^\p{L}\p{N}]+/gu, "-").slice(0, 50) || "prajna"}-infographic.png`;
  a.click();
}

/** Button + modal: turns a saved answer into a shareable, cited infographic. */
export default function InfographicButton({ turnId, threadId }: { turnId?: number; threadId: string | null }) {
  const [open, setOpen] = useState(false);
  const [res, setRes] = useState<InfographicResult | null>(turnId != null ? memo.get(turnId) ?? null : null);
  const [err, setErr] = useState("");
  const [svg, setSvg] = useState<SVGSVGElement | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!open || res || turnId == null || !threadId) return;
    setErr("");
    getInfographic({ turn_id: turnId, thread_id: threadId })
      .then((r) => { memo.set(turnId, r); setRes(r); })
      .catch((e) => setErr((e as Error).message));
  }, [open, res, turnId, threadId]);

  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [open]);

  if (turnId == null || !threadId) return null;
  return (
    <>
      <button onClick={() => setOpen(true)} className="flex items-center gap-1.5 rounded-lg px-2 py-1 hover:bg-panel hover:text-text"
        title="Turn this answer into a shareable, cited infographic">
        <ImageDown size={13} /> Infographic
      </button>
      {open && (
        <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-black/70 p-3 backdrop-blur-sm sm:p-6" onClick={() => setOpen(false)}
          role="dialog" aria-modal="true" aria-label="Infographic">
          <div className="w-full max-w-xl rounded-2xl border border-line bg-panel p-3 sm:p-4" onClick={(e) => e.stopPropagation()}>
            <div className="mb-3 flex items-center gap-2">
              <ImageDown size={16} className="text-nv" />
              <span className="text-sm font-semibold">Infographic</span>
              <button onClick={() => setOpen(false)} className="ms-auto rounded-lg p-1 text-muted hover:bg-panel-2 hover:text-text" aria-label="Close"><X size={16} /></button>
            </div>
            {err ? (
              <p className="flex items-center gap-2 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300"><AlertTriangle size={15} /> {err}</p>
            ) : !res ? (
              <div className="flex aspect-[4/5] items-center justify-center gap-2 rounded-xl bg-ink/50 text-sm text-muted">
                <Loader2 size={15} className="animate-spin text-nv" /> Designing with NVIDIA Nemotron…
              </div>
            ) : (
              <>
                <Card r={res} svgRef={setSvg} />
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <button disabled={!svg || saving} onClick={async () => { if (!svg) return; setSaving(true); try { await downloadPng(svg, res.title); } finally { setSaving(false); } }}
                    className="flex items-center gap-1.5 rounded-xl bg-nv px-4 py-2 text-sm font-semibold text-ink transition hover:brightness-110 disabled:opacity-50">
                    {saving ? <Loader2 size={14} className="animate-spin" /> : <Download size={14} />} Download PNG
                  </button>
                  <p className="min-w-0 flex-1 text-[11px] leading-snug text-muted">
                    {res.mode === "nvidia" ? "Laid out by NVIDIA Nemotron. " : res.note + " "}
                    Every number is checked against the source it cites{res.dropped > 0 ? `; ${res.dropped} that weren't found were left out` : ""}.
                  </p>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}
