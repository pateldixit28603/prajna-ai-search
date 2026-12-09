import { AlertTriangle, ExternalLink, Loader2, MapPinned, Maximize2, Minus, Plus, RefreshCw, Ruler } from "lucide-react";
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { getPlaces, type Place, type PlacesResult, type Turn } from "../lib/api";

// maps survive tab switches within the session (the server also caches the map on the answer)
const memo = new Map<number, PlacesResult>();

/** "nvidia/nemotron-3.5-bolt-e4b" -> "Nemotron 3.5 Bolt" */
const short = (m: string | null) =>
  m ? m.split("/").pop()!.replace(/-\d+b(-a\d+b)?$|-e\d+b$/i, "").split("-").map((w) => w[0].toUpperCase() + w.slice(1)).join(" ") : "";

const TILE = 256;
const MIN_Z = 1;
const MAX_Z = 17;

/** Web Mercator: lat/lon -> world pixel at zoom z. */
export function project(lat: number, lon: number, z: number): [number, number] {
  const size = TILE * 2 ** z;
  const r = (Math.max(-85.05, Math.min(85.05, lat)) * Math.PI) / 180;
  return [((lon + 180) / 360) * size, ((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * size];
}

type View = { z: number; cx: number; cy: number };

/** The highest zoom at which every place fits inside w x h (with room for the pins), centred on them. */
export function fitView(places: { lat: number; lon: number }[], w: number, h: number): View {
  if (!places.length) return { z: 2, ...center(project(20, 0, 2)) };
  for (let z = places.length === 1 ? 11 : 15; z >= MIN_Z; z--) {
    const pts = places.map((p) => project(p.lat, p.lon, z));
    const xs = pts.map((p) => p[0]);
    const ys = pts.map((p) => p[1]);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    if (x1 - x0 <= w - 72 && y1 - y0 <= h - 88 || z === MIN_Z) {
      return { z, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 - 14 };
    }
  }
  return { z: MIN_Z, cx: TILE, cy: TILE };
}
const center = ([cx, cy]: [number, number]) => ({ cx, cy });

const km = (n: number) => (n >= 100 ? `${Math.round(n).toLocaleString("en-US")} km` : `${n} km`);

function MapView({ places, active, setActive, height }: {
  places: Place[]; active: number | null; setActive: (n: number | null) => void; height: number;
}) {
  const box = useRef<HTMLDivElement>(null);
  const [w, setW] = useState(0);
  const [view, setView] = useState<View | null>(null);
  const drag = useRef<{ x: number; y: number; moved: boolean } | null>(null);

  useLayoutEffect(() => {
    const el = box.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setW(el.clientWidth));
    ro.observe(el);
    setW(el.clientWidth);
    return () => ro.disconnect();
  }, []);
  const fitted = useMemo(() => (w ? fitView(places, w, height) : null), [places, w, height]);
  useEffect(() => { if (fitted) setView(fitted); }, [fitted]);

  const v = view ?? fitted;
  const zoom = (d: number, at?: [number, number]) => setView((cur) => {
    const c = cur ?? fitted;
    if (!c) return cur;
    const z = Math.max(MIN_Z, Math.min(MAX_Z, c.z + d));
    const f = 2 ** (z - c.z);
    // keep the point under the cursor (double-click) in place
    const [px, py] = at ?? [w / 2, height / 2];
    const wx = c.cx - w / 2 + px;
    const wy = c.cy - height / 2 + py;
    return { z, cx: wx * f - px + w / 2, cy: wy * f - py + height / 2 };
  });
  // centre on the selected place (without zooming out)
  useEffect(() => {
    if (active == null || !fitted) return;
    const p = places.find((x) => x.n === active);
    if (!p) return;
    setView((cur) => {
      const z = Math.max(cur?.z ?? fitted.z, fitted.z);
      const [cx, cy] = project(p.lat, p.lon, z);
      const c = cur ?? fitted;
      const [ax, ay] = project(p.lat, p.lon, c.z);
      const inside = c.z === z && Math.abs(ax - c.cx) < w / 2 - 40 && Math.abs(ay - c.cy) < height / 2 - 50;
      return inside ? c : { z, cx, cy: cy - 20 };
    });
  }, [active]); // eslint-disable-line react-hooks/exhaustive-deps

  const tiles: { key: string; src: string; left: number; top: number }[] = [];
  let left = 0, top = 0;
  if (v && w) {
    left = v.cx - w / 2;
    top = v.cy - height / 2;
    const n = 2 ** v.z;
    for (let ty = Math.floor(top / TILE); ty <= Math.floor((top + height) / TILE); ty++) {
      if (ty < 0 || ty >= n) continue;
      for (let tx = Math.floor(left / TILE); tx <= Math.floor((left + w) / TILE); tx++) {
        const x = ((tx % n) + n) % n;
        tiles.push({ key: `${v.z}/${tx}/${ty}`, src: `https://tile.openstreetmap.org/${v.z}/${x}/${ty}.png`,
                     left: tx * TILE - left, top: ty * TILE - top });
      }
    }
  }
  const pos = (p: Place): [number, number] => {
    if (!v) return [0, 0];
    const [x, y] = project(p.lat, p.lon, v.z);
    return [x - left, y - top];
  };
  const first = places[0];
  const act = places.find((p) => p.n === active);

  return (
    <div ref={box} style={{ height }}
      className="relative select-none overflow-hidden rounded-2xl border border-line bg-[#aad3df]/40"
      role="application" aria-label="Map of the places in this answer. Drag to move, use the buttons to zoom."
      onPointerDown={(e) => {
        if ((e.target as HTMLElement).closest("button,a")) return;
        drag.current = { x: e.clientX, y: e.clientY, moved: false };
        (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
      }}
      onPointerMove={(e) => {
        const d = drag.current;
        if (!d) return;
        const dx = e.clientX - d.x, dy = e.clientY - d.y;
        if (!d.moved && Math.hypot(dx, dy) < 3) return;
        d.moved = true;
        d.x = e.clientX;
        d.y = e.clientY;
        setView((c) => (c ? { ...c, cx: c.cx - dx, cy: c.cy - dy } : c));
      }}
      onPointerUp={() => { drag.current = null; }}
      onPointerCancel={() => { drag.current = null; }}
      onDoubleClick={(e) => {
        const r = box.current!.getBoundingClientRect();
        zoom(1, [e.clientX - r.left, e.clientY - r.top]);
      }}
    >
      <div className="map-tiles absolute inset-0 cursor-grab active:cursor-grabbing" style={{ touchAction: "pan-y" }}>
        {tiles.map((t) => (
          <img key={t.key} src={t.src} alt="" draggable={false} loading="lazy" style={{ left: t.left, top: t.top }} />
        ))}
      </div>

      {v && first && act && act.n !== first.n && (() => {
        const [x0, y0] = pos(first);
        const [x1, y1] = pos(act);
        return (
          <svg className="pointer-events-none absolute inset-0 h-full w-full" aria-hidden>
            <line x1={x0} y1={y0 - 4} x2={x1} y2={y1 - 4} stroke="var(--color-nv)" strokeWidth={2.5} strokeDasharray="6 5" strokeLinecap="round" />
          </svg>
        );
      })()}

      {v && (() => {
        // pins that land on top of each other (e.g. a monument and its city) are fanned out sideways
        const placed: [number, number][] = [];
        const pins = places.map((p) => {
          const [x, y] = pos(p);
          const near = placed.filter(([a, b]) => Math.abs(a - x) < 24 && Math.abs(b - y) < 24).length;
          placed.push([x, y]);
          return { p, x: x + near * 22, y, shifted: near > 0 };
        });
        return pins.sort((a, b) => (a.p.n === active ? 1 : b.p.n === active ? -1 : b.p.n - a.p.n)).map(({ p, x, y, shifted }) => {
          if (x < -40 || y < -40 || x > w + 40 || y > height + 60) return null;
          const on = p.n === active;
          const dist = first && p.n !== first.n ? ` · ${km(p.km_from_first)}` : "";
          return (
            <button key={p.n} onClick={() => setActive(on ? null : p.n)} data-active={on}
              aria-label={`${p.n}. ${p.title}`} title={`${p.title}${dist}`}
              className="map-pin absolute flex flex-col items-center" style={{ left: x, top: y }}>
              {on && (
                <span style={{ transform: `translateX(${Math.min(0, w - 8 - (x + 110)) + Math.max(0, 8 - (x - 110))}px)` }}
                  className="mb-1 max-w-[220px] truncate whitespace-nowrap rounded-md bg-panel px-2 py-0.5 text-[11px] font-semibold text-text shadow-lg ring-1 ring-line">
                  {p.title}{dist && <span className="font-normal text-muted">{dist}</span>}
                </span>
              )}
              <span className={`grid h-7 w-7 place-items-center rounded-full rounded-br-none rotate-45 shadow-md ring-2 ring-white ${on ? "bg-nv" : "map-pin-dot bg-[#1f2a1a]"} ${shifted ? "opacity-95" : ""}`}>
                <span className="-rotate-45 font-mono text-[11px] font-bold text-white">{p.n}</span>
              </span>
            </button>
          );
        });
      })()}

      <div className="absolute end-2 top-2 flex flex-col overflow-hidden rounded-lg border border-line bg-panel/95 shadow">
        <button onClick={() => zoom(1)} aria-label="Zoom in" className="grid h-8 w-8 place-items-center text-text hover:bg-panel-2"><Plus size={15} /></button>
        <button onClick={() => zoom(-1)} aria-label="Zoom out" className="grid h-8 w-8 place-items-center border-t border-line text-text hover:bg-panel-2"><Minus size={15} /></button>
        <button onClick={() => { setActive(null); if (fitted) setView(fitted); }} aria-label="Show all places" title="Show all places"
          className="grid h-8 w-8 place-items-center border-t border-line text-text hover:bg-panel-2"><Maximize2 size={13} /></button>
      </div>
      <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer"
        className="absolute bottom-0 end-0 rounded-tl-md bg-white/80 px-1.5 py-0.5 text-[10px] text-neutral-700 hover:underline">
        © OpenStreetMap contributors
      </a>
    </div>
  );
}

function PlaceCard({ p, first, active, onSelect, sources }: {
  p: Place; first?: Place; active: boolean; onSelect: () => void; sources: PlacesResult["sources"];
}) {
  const ref = useRef<HTMLLIElement>(null);
  useEffect(() => { if (active) ref.current?.scrollIntoView({ behavior: "smooth", block: "nearest" }); }, [active]);
  return (
    <li ref={ref} className={`rounded-2xl border p-3.5 transition ${active ? "border-nv/70 bg-nv-soft" : "border-line bg-panel/60 hover:border-nv/40"}`}>
      <div className="flex items-start gap-3">
        <button onClick={onSelect} aria-label={`Show ${p.title} on the map`}
          className={`mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-full font-mono text-[12px] font-bold text-white ${active ? "bg-nv" : "bg-[#1f2a1a]"}`}>
          {p.n}
        </button>
        {p.thumb && <img src={p.thumb} alt="" loading="lazy" className="order-last h-12 w-12 shrink-0 rounded-lg object-cover" />}
        <div className="min-w-0 flex-1">
          <button onClick={onSelect} className="text-start font-medium leading-snug text-text hover:text-nv">{p.title}</button>
          {p.description && <p className="text-xs text-muted">{p.description}</p>}
          {p.why && <span className="mt-1.5 inline-block rounded-full bg-panel-2 px-2 py-0.5 text-[11px] text-muted">{p.why}</span>}
        </div>
      </div>
      {p.mentions.length > 0 && (
        <div className="mt-2.5 space-y-1.5">
          {p.mentions.map((m, i) => (
            <p key={i} dir="auto" className="border-s-2 border-nv/50 ps-2.5 text-[13px] leading-snug text-text/80">
              {m.text}
              {m.cites.map((n) => {
                const s = sources.find((x) => x.n === n);
                return s ? <a key={n} href={s.url} target="_blank" rel="noreferrer" title={s.title} className="cite">{n}</a>
                  : <span key={n} className="cite">{n}</span>;
              })}
            </p>
          ))}
        </div>
      )}
      <div className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-muted">
        {first && p.n !== first.n && <span className="flex items-center gap-1"><Ruler size={11} /> {km(p.km_from_first)} from {first.title}</span>}
        <span className="font-mono">{Math.abs(p.lat).toFixed(3)}°{p.lat >= 0 ? "N" : "S"}, {Math.abs(p.lon).toFixed(3)}°{p.lon >= 0 ? "E" : "W"}</span>
        <a href={p.url} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">Wikipedia <ExternalLink size={10} /></a>
        <a href={p.osm} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">OpenStreetMap <ExternalLink size={10} /></a>
        {p.wikidata && <a href={p.wikidata} target="_blank" rel="noreferrer" className="flex items-center gap-0.5 hover:text-nv">Wikidata <ExternalLink size={10} /></a>}
      </div>
    </li>
  );
}

export default function Places({ turn, threadId }: { turn: Turn; threadId: string | null }) {
  const id = turn.turnId;
  const [res, setRes] = useState<PlacesResult | null>(id != null ? memo.get(id) ?? null : null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [active, setActive] = useState<number | null>(null);
  const [height, setHeight] = useState(() => (typeof window !== "undefined" && window.innerWidth < 640 ? 280 : 380));

  useEffect(() => {
    const on = () => setHeight(window.innerWidth < 640 ? 280 : 380);
    window.addEventListener("resize", on);
    return () => window.removeEventListener("resize", on);
  }, []);

  const load = async (refresh = false) => {
    if (id == null || !threadId) return;
    setLoading(true);
    setError("");
    try {
      const r = await getPlaces({ turn_id: id, thread_id: threadId, refresh });
      memo.set(id, r);
      setRes(r);
      setActive(null);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!res && turn.stage === "done") load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, threadId, turn.stage]);

  if (turn.stage !== "done" || id == null || !threadId) {
    return <p className="mt-6 text-sm text-muted">{turn.stage === "error" ? "This answer did not finish, so there is nothing to map." : "The map is ready when the answer is finished."}</p>;
  }
  if (loading && !res) {
    return (
      <div className="mt-6 space-y-3" aria-busy="true">
        <p className="flex items-center gap-2 text-sm text-muted"><Loader2 size={14} className="animate-spin text-nv" /> Nemotron is finding the places in this answer, and Prajna is looking up where they are…</p>
        <div className="shimmer h-72 rounded-2xl" />
      </div>
    );
  }
  if (error && !res) {
    return (
      <div className="mt-6 flex flex-wrap items-center gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-3 text-sm text-red-300">
        <AlertTriangle size={16} /> {error}
        <button onClick={() => load()} className="ms-auto rounded-lg border border-red-800 px-2.5 py-1 text-xs hover:bg-red-900/40">Try again</button>
      </div>
    );
  }
  if (!res) return null;

  const k = res.places.length;
  const first = res.places[0];
  return (
    <div className="mt-6">
      <section className="rounded-2xl border border-line bg-panel/60 p-4">
        <div className="flex flex-wrap items-start gap-3">
          <MapPinned size={22} className="mt-0.5 shrink-0 text-nv" />
          <div className="min-w-0 flex-1">
            <h3 className="font-display text-lg font-semibold leading-tight">
              {k ? `${k} place${k === 1 ? "" : "s"} in this answer` : "No places to map"}
            </h3>
            <p className="mt-1 text-xs text-muted">
              {k > 1 && res.span_km > 0 && <>Spread over {km(res.span_km)} · </>}
              {res.mode === "nvidia" ? <>found by <span className="text-nv">{short(res.model)}</span></> : "found with text rules"}
              {res.rerank && <> · ambiguous names settled by <span className="text-nv">{short(res.rerank)}</span></>}
              {" "}· coordinates from Wikipedia
              {res.dropped > 0 && <> · {res.dropped} place{res.dropped === 1 ? "" : "s"} not named in the answer removed</>}
            </p>
          </div>
          <button onClick={() => load(true)} disabled={loading}
            className="flex shrink-0 items-center gap-1.5 rounded-lg border border-line px-2.5 py-1 text-xs text-muted hover:border-nv/50 hover:text-text disabled:opacity-60">
            <RefreshCw size={12} className={loading ? "animate-spin" : ""} /> {res.mode === "nvidia" ? "Map again" : "Retry with NVIDIA"}
          </button>
        </div>
        {res.note && <p className="mt-3 text-xs text-amber-300/90">{res.note}</p>}
        {res.warnings.length > 0 && <p className="mt-2 text-xs text-muted">Some lookups failed: {res.warnings.join(", ")}. Try again in a moment.</p>}
        {error && <p className="mt-2 text-xs text-red-400">{error}</p>}
      </section>

      {k > 0 && (
        <>
          <div className="mt-4">
            <MapView places={res.places} active={active} setActive={setActive} height={height} />
            <p className="mt-1.5 text-[11px] text-muted">Drag to move, double-click or use + to zoom. Tap a pin to see how far it is from {first.title}.</p>
          </div>
          <ol className="mt-4 grid gap-3 md:grid-cols-2">
            {res.places.map((p) => (
              <PlaceCard key={p.n} p={p} first={first} active={p.n === active} sources={res.sources}
                onSelect={() => setActive(p.n === active ? null : p.n)} />
            ))}
          </ol>
        </>
      )}
      <p className="mt-4 text-[11px] text-muted">
        A place is shown only if the answer really names it; each pin links to the sentence that names it and that sentence's sources.
        Distances are straight-line. {res.attribution}
      </p>
    </div>
  );
}
