import { CornerDownLeft, Search, type LucideIcon } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";

export type Command = { id: string; label: string; hint?: string; group: string; icon: LucideIcon; run: () => void };

/** ⌘K / Ctrl+K: jump anywhere, or type a question and press Enter to search it. */
export default function CommandPalette({ open, onClose, commands, onSearch }: {
  open: boolean; onClose: () => void; commands: Command[]; onSearch: (q: string) => void;
}) {
  const [q, setQ] = useState("");
  const [sel, setSel] = useState(0);
  const input = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLUListElement>(null);

  useEffect(() => { if (open) { setQ(""); setSel(0); setTimeout(() => input.current?.focus(), 0); } }, [open]);

  const items = useMemo(() => {
    const t = q.trim().toLowerCase();
    const hit = t ? commands.filter((c) => `${c.label} ${c.hint ?? ""} ${c.group}`.toLowerCase().includes(t)) : commands;
    const ask: Command[] = t ? [{ id: "ask", label: `Search “${q.trim()}”`, group: "Ask", icon: Search, run: () => onSearch(q.trim()) }] : [];
    return [...ask, ...hit].slice(0, 40);
  }, [q, commands, onSearch]);

  useEffect(() => { setSel(0); }, [q]);
  useEffect(() => { list.current?.querySelector(`[data-i="${sel}"]`)?.scrollIntoView({ block: "nearest" }); }, [sel]);

  if (!open) return null;
  const run = (c?: Command) => { if (!c) return; onClose(); c.run(); };

  let lastGroup = "";
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/30 px-3 pt-[12vh] backdrop-blur-[2px]" onClick={onClose}>
      <div role="dialog" aria-modal="true" aria-label="Command menu" onClick={(e) => e.stopPropagation()}
        className="fade-up w-full max-w-xl overflow-hidden rounded-2xl border border-line bg-panel card-lift shadow-2xl">
        <div className="flex items-center gap-2.5 border-b border-line px-4">
          <Search size={17} className="text-muted" />
          <input ref={input} value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search or jump to"
            placeholder="Ask a question or jump to a tool…"
            onKeyDown={(e) => {
              if (e.key === "ArrowDown") { e.preventDefault(); setSel((s) => Math.min(s + 1, items.length - 1)); }
              else if (e.key === "ArrowUp") { e.preventDefault(); setSel((s) => Math.max(s - 1, 0)); }
              else if (e.key === "Enter") { e.preventDefault(); run(items[sel]); }
              else if (e.key === "Escape") onClose();
            }}
            className="h-14 min-w-0 flex-1 bg-transparent text-[15px] outline-none placeholder:text-muted" />
          <kbd className="rounded border border-line px-1.5 py-0.5 font-mono text-[10px] text-muted">Esc</kbd>
        </div>
        <ul ref={list} className="scroll-thin max-h-[52vh] overflow-y-auto p-1.5" role="listbox">
          {items.length === 0 && <li className="px-3 py-6 text-center text-sm text-muted">Nothing matches. Press Enter to search it.</li>}
          {items.map((c, i) => {
            const head = c.group !== lastGroup ? (lastGroup = c.group) : null;
            const Icon = c.icon;
            return (
              <li key={c.id} role="option" aria-selected={i === sel}>
                {head && <p className="px-3 pt-2.5 pb-1 text-[10.5px] font-medium tracking-wider text-muted uppercase">{head}</p>}
                <button data-i={i} onMouseMove={() => setSel(i)} onClick={() => run(c)}
                  className={`flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm transition ${i === sel ? "bg-nv-soft text-text" : "text-text/85"}`}>
                  <Icon size={16} className={i === sel ? "text-nv" : "text-muted"} />
                  <span className="min-w-0 flex-1 truncate" dir="auto">{c.label}</span>
                  {c.hint && <span className="hidden shrink-0 text-xs text-muted sm:inline">{c.hint}</span>}
                  {i === sel && <CornerDownLeft size={13} className="shrink-0 text-muted" />}
                </button>
              </li>
            );
          })}
        </ul>
        <div className="flex items-center gap-4 border-t border-line px-4 py-2 text-[11px] text-muted">
          <span><kbd className="font-mono">↑↓</kbd> move</span><span><kbd className="font-mono">Enter</kbd> open</span>
          <span className="ms-auto"><kbd className="font-mono">/</kbd> focus search · <kbd className="font-mono">V</kbd> voice mode</span>
        </div>
      </div>
    </div>
  );
}
