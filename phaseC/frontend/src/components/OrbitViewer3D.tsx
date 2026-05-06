"use client";

import { useMemo, useState } from "react";

import { clampPoints, colorForOperator, fmtNumber } from "@/lib/format";
import type { OrbitPoint } from "@/lib/types";

/** Weak oblique projection (visual only, not photorealistic). */
const ALPHA = 0.38;
const BETA = -0.28;

const EARTH_R_KM = 6371;
const VB = 1000;
const PAD = 40;

interface Props {
  records: OrbitPoint[];
  maxPoints?: number;
  height?: number;
}

interface PlotPoint {
  u: number;
  v: number;
  x: number;
  y: number;
  z: number;
  altitude_km: number;
  satellite_id: string;
  operator: string;
}

function project(x: number, y: number, z: number): { u: number; v: number } {
  return { u: x + ALPHA * z, v: y + BETA * z };
}

function sphereRimSamples(): { x: number; y: number; z: number }[] {
  const out: { x: number; y: number; z: number }[] = [];
  const n = 48;
  for (let i = 0; i < n; i += 1) {
    const t = (i / n) * Math.PI * 2;
    out.push({
      x: EARTH_R_KM * Math.cos(t),
      y: EARTH_R_KM * Math.sin(t),
      z: 0,
    });
    out.push({
      x: EARTH_R_KM * Math.cos(t),
      y: 0,
      z: EARTH_R_KM * Math.sin(t),
    });
    out.push({
      x: 0,
      y: EARTH_R_KM * Math.cos(t),
      z: EARTH_R_KM * Math.sin(t),
    });
  }
  return out;
}

export function OrbitViewer3D({ records, maxPoints = 3000, height = 560 }: Props) {
  const [hover, setHover] = useState<PlotPoint | null>(null);

  const { points, earthPath, legend, viewBox } = useMemo(() => {
    const raw: PlotPoint[] = [];
    for (const r of records) {
      const x = typeof r.x_km === "number" ? r.x_km : NaN;
      const y = typeof r.y_km === "number" ? r.y_km : NaN;
      const z = typeof r.z_km === "number" ? r.z_km : NaN;
      if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isFinite(z)) continue;
      const { u, v } = project(x, y, z);
      raw.push({
        u,
        v,
        x,
        y,
        z,
        altitude_km: typeof r.altitude_km === "number" ? r.altitude_km : NaN,
        satellite_id: r.satellite_id ?? "—",
        operator: r.operator ?? "unknown",
      });
    }

    const sampled = clampPoints(raw, maxPoints);

    let uMin = Infinity;
    let uMax = -Infinity;
    let vMin = Infinity;
    let vMax = -Infinity;
    for (const p of sampled) {
      uMin = Math.min(uMin, p.u);
      uMax = Math.max(uMax, p.u);
      vMin = Math.min(vMin, p.v);
      vMax = Math.max(vMax, p.v);
    }

    let earthRu = 0;
    for (const s of sphereRimSamples()) {
      const { u, v } = project(s.x, s.y, s.z);
      earthRu = Math.max(earthRu, Math.hypot(u, v));
    }
    if (earthRu <= 0) earthRu = EARTH_R_KM;

    const ring: { u: number; v: number }[] = [];
    const ringN = 72;
    for (let i = 0; i <= ringN; i += 1) {
      const t = (i / ringN) * Math.PI * 2;
      const sx = EARTH_R_KM * Math.cos(t);
      const sy = EARTH_R_KM * Math.sin(t);
      const sz = 0;
      ring.push(project(sx, sy, sz));
    }

    for (const p of sampled) {
      uMin = Math.min(uMin, p.u - 1, -earthRu);
      uMax = Math.max(uMax, p.u + 1, earthRu);
      vMin = Math.min(vMin, p.v - 1, -earthRu);
      vMax = Math.max(vMax, p.v + 1, earthRu);
    }
    for (const r of ring) {
      uMin = Math.min(uMin, r.u);
      uMax = Math.max(uMax, r.u);
      vMin = Math.min(vMin, r.v);
      vMax = Math.max(vMax, r.v);
    }

    if (!Number.isFinite(uMin) || !Number.isFinite(uMax) || uMin === uMax) {
      uMin = -EARTH_R_KM * 1.2;
      uMax = EARTH_R_KM * 1.2;
    }
    if (!Number.isFinite(vMin) || !Number.isFinite(vMax) || vMin === vMax) {
      vMin = -EARTH_R_KM * 1.2;
      vMax = EARTH_R_KM * 1.2;
    }

    const du = uMax - uMin;
    const dv = vMax - vMin;
    const padU = du * 0.06 + PAD;
    const padV = dv * 0.06 + PAD;
    const u0 = uMin - padU;
    const u1 = uMax + padU;
    const v0 = vMin - padV;
    const v1 = vMax + padV;
    const w = u1 - u0;
    const hgt = v1 - v0;
    const scale = VB / Math.max(w, hgt);
    const ox = (VB - w * scale) / 2;
    const oy = (VB - hgt * scale) / 2;

    const T = (u: number, v: number) => ({
      x: ox + (u - u0) * scale,
      y: oy + (v1 - v) * scale,
    });

    const earthPts = ring.map((r) => T(r.u, r.v));
    const fmt = (n: number) => n.toFixed(2);
    const earthD = earthPts
      .map((pt, i) => `${i === 0 ? "M" : "L"} ${fmt(pt.x)} ${fmt(pt.y)}`)
      .join(" ");

    const pts = sampled.map((p) => {
      const t = T(p.u, p.v);
      return { ...p, sx: t.x, sy: t.y };
    }) as (PlotPoint & { sx: number; sy: number })[];

    const opMap = new Map<string, PlotPoint[]>();
    for (const p of sampled) {
      const arr = opMap.get(p.operator) ?? [];
      arr.push(p);
      opMap.set(p.operator, arr);
    }
    const legendOps = Array.from(opMap.entries()).sort(([a], [b]) => a.localeCompare(b));

    return {
      points: pts,
      earthPath: earthD,
      legend: legendOps,
      viewBox: `0 0 ${VB} ${VB}`,
    };
  }, [records, maxPoints]);

  if (points.length === 0) {
    return (
      <div className="panel px-4 py-6 text-sm text-slate-400" style={{ minHeight: height }}>
        No orbit-sample points with valid x, y, and z to plot in pseudo-3D. Run the visual
        demo to populate this view.
      </div>
    );
  }

  return (
    <div className="panel relative px-3 py-3" style={{ height }}>
      <svg
        className="h-full w-full text-slate-200"
        viewBox={viewBox}
        preserveAspectRatio="xMidYMid meet"
        role="img"
        aria-label="Pseudo-3D orbit sample"
      >
        <rect
          x={0}
          y={0}
          width={VB}
          height={VB}
          fill="rgba(15, 23, 42, 0.35)"
          stroke="rgba(148, 163, 184, 0.2)"
          strokeWidth={1}
          rx={4}
        />
        <path
          d={earthPath}
          fill="rgba(34, 211, 238, 0.06)"
          stroke="rgba(34, 211, 238, 0.45)"
          strokeWidth={1.5}
          strokeDasharray="5 4"
        />
        {points.map((p, i) => (
          <circle
            key={`${p.satellite_id}-${i}`}
            cx={p.sx}
            cy={p.sy}
            r={3}
            fill={colorForOperator(p.operator)}
            fillOpacity={0.85}
            stroke="rgba(15,23,42,0.5)"
            strokeWidth={0.5}
            onMouseEnter={() => setHover(p)}
            onMouseLeave={() => setHover(null)}
          />
        ))}
      </svg>

      {hover ? (
        <div className="pointer-events-none absolute left-3 top-3 max-w-xs rounded-md border border-space-border bg-space-900/95 px-3 py-2 text-xs text-slate-100 shadow-lg">
          <div className="font-semibold">{hover.satellite_id}</div>
          <div className="text-slate-400">Operator: {hover.operator}</div>
          <div>x: {fmtNumber(hover.x, 1)} km</div>
          <div>y: {fmtNumber(hover.y, 1)} km</div>
          <div>z: {fmtNumber(hover.z, 1)} km</div>
          <div>altitude: {fmtNumber(hover.altitude_km, 1)} km</div>
        </div>
      ) : null}

      <div className="absolute bottom-2 right-2 flex max-w-[14rem] flex-col gap-1 rounded-md border border-space-border/80 bg-space-950/90 px-2 py-2 text-[10px] text-slate-400">
        <span className="font-medium text-slate-300">Operators</span>
        {legend.slice(0, 8).map(([op]) => (
          <div key={op} className="flex items-center gap-2">
            <span
              className="inline-block h-2 w-2 shrink-0 rounded-full"
              style={{ backgroundColor: colorForOperator(op) }}
            />
            <span className="truncate">{op}</span>
          </div>
        ))}
        {legend.length > 8 ? (
          <span className="text-slate-500">+{legend.length - 8} more</span>
        ) : null}
      </div>
    </div>
  );
}
