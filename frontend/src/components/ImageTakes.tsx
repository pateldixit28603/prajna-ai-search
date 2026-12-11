import { Crown } from "lucide-react";
import type { ImageResult } from "../lib/api";

/** "nvidia/nemotron-3.5-super-vl-120b-a12b" -> "Nemotron 3.5 Super VL", "nvidia/nvclip" -> "NV-CLIP" */
export const rankerName = (m: string) => {
  const n = m.split("/").pop() ?? m;
  if (n === "nvclip") return "NV-CLIP";
  return n.split("-").filter((w) => !/^(\d+b|a\d+b)$/i.test(w))
    .map((w) => (/^(vl|it)$/i.test(w) ? w.toUpperCase() : w[0].toUpperCase() + w.slice(1))).join(" ");
};

/** The image to show: the take the person picked, else the one NV-CLIP ranked first. */
export function shownTake(img: ImageResult, pick: number): ImageResult {
  const t = img.takes?.[pick];
  return t && pick > 0 ? { ...img, image: t.image, prompt: t.prompt, model: t.model } : img;
}

/** Best-of-N strip: every take FLUX painted, best NV-CLIP match first. Click a take to show it. */
export default function ImageTakes({ img, pick, onPick, compact = false }: {
  img: ImageResult; pick: number; onPick: (i: number) => void; compact?: boolean;
}) {
  const takes = img.takes ?? [];
  if (takes.length < 2) return null;
  return (
    <div className={compact ? "space-y-1.5" : "mt-3 space-y-2"}>
      <div className="flex gap-1.5" role="group" aria-label="Other takes">
        {takes.map((t, i) => (
          <button key={i} onClick={() => onPick(i)} aria-pressed={pick === i}
            title={i === 0 ? "Best take for your idea" : `Take ${i + 1}${t.flaw ? ` · ${t.flaw}` : ""}`}
            className={`relative overflow-hidden rounded-lg border-2 transition ${compact ? "h-12 w-12" : "h-16 w-16"} ${
              pick === i ? "border-nv" : "border-transparent opacity-70 hover:opacity-100"
            }`}>
            <img src={t.image} alt={`Take ${i + 1}`} className="h-full w-full object-cover" />
            {i === 0 && (
              <span className="absolute inset-x-0 bottom-0 flex items-center justify-center gap-0.5 bg-black/65 py-px text-[9px] font-medium text-white">
                <Crown size={8} className="text-nv" /> Best
              </span>
            )}
          </button>
        ))}
      </div>
      <p className="text-[11px] leading-snug text-muted">
        {img.picked_by
          ? <>Best of {takes.length} takes · {img.picked_by.startsWith("google/") ? "" : "NVIDIA "}{rankerName(img.picked_by)} looked at each one and picked the best match</>
          : <>{takes.length} takes · tap one to see it</>}
      </p>
    </div>
  );
}
