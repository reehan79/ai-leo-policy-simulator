import type { OrbitPoint } from "./types";

export interface OrbitSampleStats {
  plottedCount: number;
  operatorCount: number;
  altMinKm: number | null;
  altMaxKm: number | null;
  altMedianKm: number | null;
  timeMinMs: number | null;
  timeMaxMs: number | null;
}

function medianSorted(sorted: number[]): number | null {
  if (sorted.length === 0) return null;
  const mid = Math.floor(sorted.length / 2);
  if (sorted.length % 2 === 0) {
    return (sorted[mid - 1]! + sorted[mid]!) / 2;
  }
  return sorted[mid]!;
}

export function computeOrbitSampleStats(records: OrbitPoint[]): OrbitSampleStats {
  const ops = new Set<string>();
  const alts: number[] = [];
  const timesMs: number[] = [];

  for (const r of records) {
    if (typeof r.operator === "string" && r.operator.length > 0) {
      ops.add(r.operator);
    } else {
      ops.add("unknown");
    }
    if (typeof r.altitude_km === "number" && Number.isFinite(r.altitude_km)) {
      alts.push(r.altitude_km);
    }
    if (typeof r.timestamp_utc === "string" && r.timestamp_utc.length > 0) {
      const t = Date.parse(r.timestamp_utc);
      if (Number.isFinite(t)) timesMs.push(t);
    }
  }

  alts.sort((a, b) => a - b);
  timesMs.sort((a, b) => a - b);

  return {
    plottedCount: records.length,
    operatorCount: ops.size,
    altMinKm: alts.length ? alts[0]! : null,
    altMaxKm: alts.length ? alts[alts.length - 1]! : null,
    altMedianKm: medianSorted(alts),
    timeMinMs: timesMs.length ? timesMs[0]! : null,
    timeMaxMs: timesMs.length ? timesMs[timesMs.length - 1]! : null,
  };
}
