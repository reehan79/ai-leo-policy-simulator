"use client";

import { useMemo } from "react";

import { computeOrbitSampleStats } from "@/lib/orbitStats";
import { fmtDateUtc, fmtInt, fmtNumber } from "@/lib/format";
import type { OrbitPoint } from "@/lib/types";

import { MetricCard } from "./MetricCard";

interface Props {
  records: OrbitPoint[];
  sourceFile?: string | null;
}

export function ScenarioSummaryPanel({ records, sourceFile }: Props) {
  const stats = useMemo(() => computeOrbitSampleStats(records), [records]);

  const timeRange =
    stats.timeMinMs !== null && stats.timeMaxMs !== null
      ? `${fmtDateUtc(new Date(stats.timeMinMs).toISOString())} → ${fmtDateUtc(new Date(stats.timeMaxMs).toISOString())}`
      : null;

  return (
    <div className="space-y-2">
      <h3 className="text-sm font-semibold text-slate-200">Sample summary</h3>
      <p className="text-[11px] text-slate-500">
        Counts and ranges refer to the orbit sample loaded for visualization (simulated
        states only).
      </p>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <MetricCard
          label="Plotted points"
          value={fmtInt(stats.plottedCount)}
          accent="cyan"
          hint="Number of orbit-sample records in the current view (may be subsampled)."
        />
        <MetricCard
          label="Operators"
          value={fmtInt(stats.operatorCount)}
          subtitle="Distinct operator labels in sample"
        />
        <MetricCard
          label="Altitude range"
          value={
            stats.altMinKm !== null && stats.altMaxKm !== null
              ? `${fmtNumber(stats.altMinKm, 0)}–${fmtNumber(stats.altMaxKm, 0)} km`
              : "—"
          }
          subtitle={
            stats.altMedianKm !== null
              ? `Median ${fmtNumber(stats.altMedianKm, 0)} km (shell summary)`
              : undefined
          }
        />
        <MetricCard
          label="Timestamp range"
          value={timeRange ?? "—"}
          subtitle={
            timeRange
              ? "From orbit-sample timestamp_utc fields where present"
              : "No parseable timestamp_utc in this export"
          }
        />
      </div>
      {sourceFile ? (
        <p className="text-[11px] text-slate-500">
          Source: <span className="font-mono text-slate-400">{sourceFile}</span>
        </p>
      ) : null}
    </div>
  );
}
