"use client";

import { useMemo } from "react";
import {
  CartesianGrid,
  Customized,
  Legend,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";

import { clampPoints, colorForOperator, fmtNumber } from "@/lib/format";
import type { OrbitProjection } from "@/components/OrbitControls";
import type { OrbitPoint } from "@/lib/types";

interface Props {
  records: OrbitPoint[];
  maxPoints?: number;
  height?: number;
  /** Orthographic plane for the 2D scatter (default XY). */
  projection?: OrbitProjection;
}

const EARTH_RADIUS_KM = 6371;

interface OrbitDatum {
  plot_h: number;
  plot_v: number;
  third_km: number;
  altitude_km: number;
  satellite_id: string;
  operator: string;
}

interface EarthCircleProps {
  xAxisMap?: Record<number, { scale: (v: number) => number }>;
  yAxisMap?: Record<number, { scale: (v: number) => number }>;
}

function EarthReferenceCircle(props: EarthCircleProps) {
  const xMap = props.xAxisMap ?? {};
  const yMap = props.yAxisMap ?? {};
  const xKey = Object.keys(xMap)[0];
  const yKey = Object.keys(yMap)[0];
  if (xKey === undefined || yKey === undefined) return null;
  const xScale = xMap[Number(xKey)]?.scale;
  const yScale = yMap[Number(yKey)]?.scale;
  if (!xScale || !yScale) return null;

  const cx = xScale(0);
  const cy = yScale(0);
  const rx = Math.abs(xScale(EARTH_RADIUS_KM) - xScale(0));
  const ry = Math.abs(yScale(0) - yScale(EARTH_RADIUS_KM));
  if (!Number.isFinite(cx) || !Number.isFinite(cy) || rx === 0 || ry === 0) {
    return null;
  }
  return (
    <ellipse
      cx={cx}
      cy={cy}
      rx={rx}
      ry={ry}
      fill="rgba(34, 211, 238, 0.05)"
      stroke="rgba(34, 211, 238, 0.35)"
      strokeDasharray="4 4"
      strokeWidth={1}
    />
  );
}

function axisLabels(projection: OrbitProjection): { h: string; v: string; third: string } {
  switch (projection) {
    case "xz":
      return { h: "x (km)", v: "z (km)", third: "y" };
    case "yz":
      return { h: "y (km)", v: "z (km)", third: "x" };
    default:
      return { h: "x (km)", v: "y (km)", third: "z" };
  }
}

interface TooltipPayload {
  payload?: OrbitDatum;
}

function ScatterTooltip({
  active,
  payload,
  hLabel,
  vLabel,
  thirdLabel,
}: {
  active?: boolean;
  payload?: TooltipPayload[];
  hLabel: string;
  vLabel: string;
  thirdLabel: string;
}) {
  if (!active || !payload || payload.length === 0) return null;
  const datum = payload[0]?.payload;
  if (!datum) return null;
  return (
    <div className="rounded-md border border-space-border bg-space-900/95 px-3 py-2 text-xs text-slate-100 shadow-lg">
      <div className="font-semibold text-slate-100">{datum.satellite_id}</div>
      <div className="text-slate-400">Operator: {datum.operator}</div>
      <div>
        {hLabel}: {fmtNumber(datum.plot_h, 1)} km
      </div>
      <div>
        {vLabel}: {fmtNumber(datum.plot_v, 1)} km
      </div>
      <div>
        {thirdLabel}: {fmtNumber(datum.third_km, 1)} km
      </div>
      <div>altitude: {fmtNumber(datum.altitude_km, 1)} km</div>
    </div>
  );
}

function toDatum(r: OrbitPoint, projection: OrbitProjection): OrbitDatum | null {
  const x = typeof r.x_km === "number" ? r.x_km : NaN;
  const y = typeof r.y_km === "number" ? r.y_km : NaN;
  const z = typeof r.z_km === "number" ? r.z_km : NaN;

  let plot_h: number;
  let plot_v: number;
  let third_km: number;

  switch (projection) {
    case "xz":
      plot_h = x;
      plot_v = z;
      third_km = y;
      if (!Number.isFinite(plot_h) || !Number.isFinite(plot_v)) return null;
      break;
    case "yz":
      plot_h = y;
      plot_v = z;
      third_km = x;
      if (!Number.isFinite(plot_h) || !Number.isFinite(plot_v)) return null;
      break;
    default:
      plot_h = x;
      plot_v = y;
      third_km = z;
      if (!Number.isFinite(plot_h) || !Number.isFinite(plot_v)) return null;
      break;
  }

  return {
    plot_h,
    plot_v,
    third_km: Number.isFinite(third_km) ? third_km : Number.NaN,
    altitude_km: typeof r.altitude_km === "number" ? r.altitude_km : Number.NaN,
    satellite_id: r.satellite_id ?? "—",
    operator: r.operator ?? "unknown",
  };
}

export function OrbitScatter({
  records,
  maxPoints = 3000,
  height = 520,
  projection = "xy",
}: Props) {
  const labels = axisLabels(projection);

  const cleaned = useMemo<OrbitDatum[]>(() => {
    const data: OrbitDatum[] = [];
    for (const r of records) {
      const d = toDatum(r, projection);
      if (d) data.push(d);
    }
    return clampPoints(data, maxPoints);
  }, [records, maxPoints, projection]);

  const grouped = useMemo(() => {
    const map = new Map<string, OrbitDatum[]>();
    for (const d of cleaned) {
      const arr = map.get(d.operator) ?? [];
      arr.push(d);
      map.set(d.operator, arr);
    }
    return Array.from(map.entries()).sort(([a], [b]) => a.localeCompare(b));
  }, [cleaned]);

  if (cleaned.length === 0) {
    return (
      <div className="panel px-4 py-6 text-sm text-slate-400">
        No orbit-sample points to plot for this projection. Run the visual demo to populate
        this view.
      </div>
    );
  }

  return (
    <div className="panel px-3 py-3" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 16, right: 24, bottom: 24, left: 24 }}>
          <CartesianGrid stroke="rgba(148, 163, 184, 0.15)" />
          <XAxis
            dataKey="plot_h"
            type="number"
            name={labels.h}
            stroke="#94a3b8"
            tickFormatter={(v) => fmtNumber(Number(v), 0)}
            label={{
              value: labels.h,
              position: "bottom",
              fill: "#94a3b8",
              fontSize: 11,
            }}
          />
          <YAxis
            dataKey="plot_v"
            type="number"
            name={labels.v}
            stroke="#94a3b8"
            tickFormatter={(v) => fmtNumber(Number(v), 0)}
            label={{
              value: labels.v,
              angle: -90,
              position: "insideLeft",
              fill: "#94a3b8",
              fontSize: 11,
            }}
          />
          <ZAxis range={[18, 18]} />
          <Tooltip
            content={
              <ScatterTooltip
                hLabel={labels.h.replace(" (km)", "")}
                vLabel={labels.v.replace(" (km)", "")}
                thirdLabel={labels.third}
              />
            }
            cursor={{ stroke: "#22d3ee", strokeDasharray: "3 3" }}
          />
          <Legend
            wrapperStyle={{ color: "#cbd5e1", fontSize: 12 }}
            iconType="circle"
          />
          <Customized component={EarthReferenceCircle} />
          {grouped.map(([operator, points]) => (
            <Scatter
              key={operator}
              name={operator}
              data={points}
              fill={colorForOperator(operator)}
              isAnimationActive={false}
            />
          ))}
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
