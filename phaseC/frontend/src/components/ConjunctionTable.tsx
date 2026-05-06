"use client";

import { ArrowDown, ArrowUp, ArrowUpDown } from "lucide-react";
import { useMemo, useState } from "react";

import { fmtDateUtc, fmtNumber } from "@/lib/format";
import type { ConjunctionEvent } from "@/lib/types";

interface Props {
  events: ConjunctionEvent[];
}

type SortKey = "risk_proxy" | "miss_distance_km" | "timestamp_utc";

interface SortState {
  key: SortKey;
  dir: "asc" | "desc";
}

function compare(
  a: ConjunctionEvent,
  b: ConjunctionEvent,
  state: SortState,
): number {
  const av = a[state.key];
  const bv = b[state.key];
  if (typeof av === "number" && typeof bv === "number") {
    return state.dir === "asc" ? av - bv : bv - av;
  }
  const as = String(av ?? "");
  const bs = String(bv ?? "");
  return state.dir === "asc" ? as.localeCompare(bs) : bs.localeCompare(as);
}

function SortHeader({
  label,
  k,
  state,
  onClick,
}: {
  label: string;
  k: SortKey;
  state: SortState;
  onClick: (k: SortKey) => void;
}) {
  const active = state.key === k;
  const Icon = active ? (state.dir === "asc" ? ArrowUp : ArrowDown) : ArrowUpDown;
  return (
    <button
      type="button"
      onClick={() => onClick(k)}
      className={
        "inline-flex items-center gap-1 text-left transition-colors " +
        (active ? "text-accent-cyan" : "text-slate-400 hover:text-slate-200")
      }
    >
      <span>{label}</span>
      <Icon className="h-3 w-3" aria-hidden="true" />
    </button>
  );
}

export function ConjunctionTable({ events }: Props) {
  const [filter, setFilter] = useState<string>("");
  const [sort, setSort] = useState<SortState>({ key: "risk_proxy", dir: "desc" });

  const filtered = useMemo(() => {
    const q = filter.trim().toLowerCase();
    let rows = events;
    if (q.length > 0) {
      rows = rows.filter((e) => {
        const fields = [
          e.operator_1,
          e.operator_2,
          e.event_id,
          e.sat_1,
          e.sat_2,
          e.satellite_name_1,
          e.satellite_name_2,
        ]
          .filter((v): v is string => typeof v === "string")
          .map((s) => s.toLowerCase());
        return fields.some((f) => f.includes(q));
      });
    }
    return [...rows].sort((a, b) => compare(a, b, sort));
  }, [events, filter, sort]);

  function handleSort(k: SortKey) {
    setSort((cur) => {
      if (cur.key === k) {
        return { key: k, dir: cur.dir === "asc" ? "desc" : "asc" };
      }
      return { key: k, dir: k === "miss_distance_km" ? "asc" : "desc" };
    });
  }

  return (
    <div className="panel overflow-hidden">
      <div className="flex flex-col gap-2 border-b border-space-border px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="text-sm text-slate-300">
          <span className="font-semibold">{filtered.length}</span>
          <span className="text-slate-500"> of </span>
          <span>{events.length}</span>
          <span className="text-slate-500"> conjunction-screening candidates</span>
        </div>
        <input
          type="text"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Filter by operator, sat, or event id"
          className="w-full max-w-xs rounded-md border border-space-border bg-space-800 px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:border-accent-cyan focus:outline-none sm:w-72"
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-xs">
          <thead className="bg-space-850/70 text-left uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-3 py-2">Event ID</th>
              <th className="px-3 py-2">
                <SortHeader label="Time UTC" k="timestamp_utc" state={sort} onClick={handleSort} />
              </th>
              <th className="px-3 py-2">Op 1</th>
              <th className="px-3 py-2">Op 2</th>
              <th className="px-3 py-2 text-right">
                <SortHeader
                  label="Miss dist (km)"
                  k="miss_distance_km"
                  state={sort}
                  onClick={handleSort}
                />
              </th>
              <th className="px-3 py-2 text-right">Rel vel (km/s)</th>
              <th className="px-3 py-2 text-right">
                <SortHeader label="Risk proxy" k="risk_proxy" state={sort} onClick={handleSort} />
              </th>
              <th className="px-3 py-2">Method</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-space-border">
            {filtered.length === 0 ? (
              <tr>
                <td colSpan={8} className="px-3 py-6 text-center text-slate-500">
                  No conjunction-screening candidates match the current filter.
                </td>
              </tr>
            ) : (
              filtered.map((e) => (
                <tr key={e.event_id ?? `${e.sat_1}-${e.sat_2}-${e.timestamp_utc}`} className="table-row-hover text-slate-200">
                  <td className="max-w-[20rem] truncate px-3 py-2 font-mono text-[11px] text-slate-300">
                    {e.event_id ?? "—"}
                  </td>
                  <td className="px-3 py-2 text-slate-300">{fmtDateUtc(e.timestamp_utc)}</td>
                  <td className="px-3 py-2">{e.operator_1 ?? "—"}</td>
                  <td className="px-3 py-2">{e.operator_2 ?? "—"}</td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {fmtNumber(e.miss_distance_km, 2)}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {fmtNumber(e.relative_velocity_km_s, 2)}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums text-accent-cyan">
                    {fmtNumber(e.risk_proxy, 4)}
                  </td>
                  <td className="px-3 py-2 text-slate-400">{e.screening_method ?? "—"}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
