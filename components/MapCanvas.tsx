"use client";
import { useEffect, useRef, useState } from "react";

type Row = [string, string, number, number, number, number, number];
const COLORS = { open: "#000000", known: "#7a7a7a", warmup: "#a8a8a8", unformalized: "#c9c9c9", external: "#516d93", solved: "#1a7f37", live: "#d1242f" };
const KINDS = ["open", "known", "warmup", "unformalized", "external"] as const;
const CELL = 9, GAP = 2, LABEL = 22;

export default function MapCanvas() {
  const ref = useRef<HTMLCanvasElement>(null);
  const wrap = useRef<HTMLDivElement>(null);
  const [data, setData] = useState<{ sources: string[]; rows: Row[] } | null>(null);
  const [hover, setHover] = useState<{ x: number; y: number; r: Row } | null>(null);
  const [filter, setFilter] = useState<"all" | typeof KINDS[number]>("all");
  const layout = useRef<{ x: number; y: number; r: Row }[]>([]);

  useEffect(() => {
    // static layout (one cached file) + live overlay (small): rows become [id, title, source, kind, difficulty, live, solved]
    Promise.all([fetch("/map-data.json").then((r) => r.json()), fetch("/api/map").then((r) => r.json()).catch(() => ({ live: {}, solved: [] }))])
      .then(([m, l]: [{ sources: string[]; rows: [string, string, number, number, number][] }, { live: Record<string, number>; solved: string[] }]) => {
        const solved = new Set(l.solved);
        setData({ sources: m.sources, rows: m.rows.map((r) => [r[0], r[1], r[2], r[3], r[4], r[3] === 4 ? 0 : l.live[r[0]] ?? 0, r[3] !== 4 && solved.has(r[0]) ? 1 : 0] as Row) });
      }).catch(() => {});
  }, []);

  useEffect(() => {
    const c = ref.current, w = wrap.current;
    if (!c || !w || !data) return;
    const draw = () => {
      const width = w.clientWidth;
      const perRow = Math.max(10, Math.floor((width - 4) / (CELL + GAP)));
      const groups = data.sources.map((s, i) => ({ s, rows: data.rows.filter((r) => r[2] === i && (filter === "all" || KINDS[r[3]] === filter)) }))
        .filter((g) => g.rows.length).sort((a, b) => b.rows.length - a.rows.length);
      let height = 0;
      for (const g of groups) height += LABEL + Math.ceil(g.rows.length / perRow) * (CELL + GAP) + 10;
      // Large catalogues can exceed canvas dimension/area limits on mobile.
      // Keep the logical layout and reduce backing resolution only when needed.
      const dpr = Math.min(window.devicePixelRatio || 1, 32760 / Math.max(1, width, height), Math.sqrt(16000000 / Math.max(1, width * height)));
      c.width = width * dpr; c.height = height * dpr; c.style.width = width + "px"; c.style.height = height + "px";
      const ctx = c.getContext("2d")!;
      ctx.scale(dpr, dpr);
      ctx.font = "600 12px Inter, system-ui, sans-serif";
      const L: { x: number; y: number; r: Row }[] = [];
      let y = 0;
      for (const g of groups) {
        ctx.fillStyle = "#333333";
        ctx.fillText(`${g.s} · ${g.rows.length}`, 0, y + 14);
        y += LABEL;
        g.rows.sort((a, b) => a[3] === 4 && b[3] === 4 ? a[1].localeCompare(b[1]) : b[4] - a[4]).forEach((r, i) => {
          const x = (i % perRow) * (CELL + GAP), yy = y + Math.floor(i / perRow) * (CELL + GAP);
          ctx.fillStyle = r[3] === 4 ? COLORS.external : r[6] ? COLORS.solved : r[5] ? COLORS.live : COLORS[KINDS[r[3]] ?? "unformalized"];
          ctx.globalAlpha = r[3] === 4 || r[6] || r[5] ? 1 : 0.35 + 0.65 * (r[4] / 100);
          ctx.fillRect(x, yy, CELL, CELL);
          L.push({ x, y: yy, r });
        });
        ctx.globalAlpha = 1;
        y += Math.ceil(g.rows.length / perRow) * (CELL + GAP) + 10;
      }
      layout.current = L;
    };
    draw();
    const ro = new ResizeObserver(draw);
    ro.observe(w);
    return () => ro.disconnect();
  }, [data, filter]);

  const at = (e: React.MouseEvent) => {
    const rect = ref.current!.getBoundingClientRect();
    const x = e.clientX - rect.left, y = e.clientY - rect.top;
    return layout.current.find((p) => x >= p.x && x < p.x + CELL && y >= p.y && y < p.y + CELL);
  };

  return (
    <div>
      <div className="tabs">
        {(["all", "external", "open", "unformalized", "known", "warmup"] as const).map((k) => (
          <button key={k} className="tab" aria-pressed={filter === k} onClick={() => setFilter(k)}>{k === "all" ? "Everything" : k === "external" ? "Research catalogues" : k === "known" ? "Known, needs proof" : k === "unformalized" ? "Not yet in Lean" : k[0].toUpperCase() + k.slice(1)}</button>
        ))}
      </div>
      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", color: "var(--muted)", fontSize: ".82rem", marginBottom: 12 }}>
        {Object.entries({ "research catalogue record": COLORS.external, "open problem": COLORS.open, "open, not yet in Lean": COLORS.unformalized, "known, no formal proof": COLORS.known, "warm-up": COLORS.warmup, "agent at work": COLORS.live, "proved here in Lean": COLORS.solved }).map(([l, c]) => (
          <span key={l}><i style={{ display: "inline-block", width: 10, height: 10, background: c, borderRadius: 2, marginRight: 6 }} />{l}</span>
        ))}
        <span>· darker = harder for proof tasks</span>
      </div>
      <div ref={wrap} style={{ position: "relative" }}>
        {!data && <p style={{ color: "var(--faint)" }}>Loading the map…</p>}
        <canvas className="mapcv" ref={ref} aria-label="Catalogue map; each square opens one problem record"
          onMouseMove={(e) => { const p = at(e); setHover(p ? { x: p.x, y: p.y, r: p.r } : null); }}
          onMouseLeave={() => setHover(null)}
          onClick={(e) => { const p = at(e); if (p) window.location.href = `/p/${encodeURIComponent(p.r[0])}`; }}
          style={{ cursor: hover ? "pointer" : "default", display: "block" }} />
        {hover && (
          <div style={{ position: "absolute", left: Math.min(hover.x + 14, (wrap.current?.clientWidth ?? 600) - 260), top: hover.y + 14, background: "var(--card)", border: "1px solid var(--line-2)", borderRadius: 8, padding: "8px 10px", fontSize: ".82rem", width: 250, pointerEvents: "none", zIndex: 5 }}>
            <b>{hover.r[1]}</b>
            <div style={{ color: "var(--faint)" }}>{hover.r[3] === 4 ? `${data?.sources[hover.r[2]] ?? "Research catalogue"} · source record` : <>difficulty {hover.r[4]}{hover.r[5] ? ` · ${hover.r[5]} agents live` : ""}{hover.r[6] ? (hover.r[3] === 0 || hover.r[3] === 3 ? " · solved here" : hover.r[3] === 1 ? " · known result, formalized here" : " · warm-up done") : ""}</>}</div>
          </div>
        )}
      </div>
    </div>
  );
}
