"use client";

import { useMemo, useState } from "react";

import { fmtNumber, fmtPercent } from "@/lib/format";
import type { AITriageRow } from "@/lib/types";

interface Props {
  rows: AITriageRow[];
  topN?: number;
}

function regimeFromRow(row: AITriageRow): string {
  if (typeof row.regime === "string") return row.regime;
  if (typeof row.row_id === "string") {
    const parts = row.row_id.split("|");
    if (parts.length >= 2) return parts[1] ?? "—";
  }
  return "—";
}

export function AITriageTable({ rows, topN = 25 }: Props) {
  const [filter, setFilter] = useState<string>("");

  const sorted = useMemo(() => {
    const q = filter.trim().toLowerCase();
    let filtered = rows;
    if (q.length > 0) {
      filtered = rows.filter((r) => {
        const fields = [
          r.event_id,
          r.row_id,
          r.model,
          r.experiment,
          r.operator_pair,
        ]
          .filter((v): v is string => typeof v === "string")
          .map((s) => s.toLowerCase());
        return fields.some((f) => f.includes(q));
      });
    }
    return [...filtered].sort((a, b) => {
      const av = typeof a.y_proba === "number" ? a.y_proba : -Infinity;
      const bv = typeof b.y_proba === "number" ? b.y_proba : -Infinity;
      return bv - av;
    });
  }, [rows, filter]);

  const visible = sorted.slice(0, topN);

  if (rows.length === 0) {
    return (
      <div className="panel px-4 py-6 text-sm text-slate-400">
        AI triage export is empty. Run the visual demo after C5/C6 outputs are
        available, or check that <code className="font-mono text-slate-300">ai_triage_sample.json</code> exists in
        <code className="font-mono text-slate-300"> phaseC/results/dashboard_exports/</code>.
      </div>
    );
  }

  return (
    <div className="panel overflow-hidden">
      <div className="flex flex-col gap-2 border-b border-space-border px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="text-sm text-slate-300">
          Showing top <span className="font-semibold">{visible.length}</span> of{" "}
          <span>{rows.length}</span> AI triage rows by predicted probability
        </div>
        <input
          type="text"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Filter by event, model, regime"
          className="w-full max-w-xs rounded-md border border-space-border bg-space-800 px-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:border-accent-cyan focus:outline-none sm:w-72"
        />
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-xs">
          <thead className="bg-space-850/70 text-left uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-3 py-2">Event ID</th>
              <th className="px-3 py-2">Regime</th>
              <th className="px-3 py-2">Experiment</th>
              <th className="px-3 py-2">Model</th>
              <th className="px-3 py-2 text-right">y_proba (%)</th>
              <th className="px-3 py-2 text-right">y_pred</th>
              <th className="px-3 py-2 text-right">y_true</th>
              <th className="px-3 py-2 text-right">threshold</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-space-border">
            {visible.map((r, idx) => (
              <tr
                key={`${r.row_id ?? r.event_id ?? idx}-${r.model ?? "model"}`}
                className="table-row-hover text-slate-200"
              >
                <td className="max-w-[18rem] truncate px-3 py-2 font-mono text-[11px] text-slate-300">
                  {r.event_id ?? "—"}
                </td>
                <td className="px-3 py-2">{regimeFromRow(r)}</td>
                <td className="px-3 py-2 text-slate-300">{r.experiment ?? "—"}</td>
                <td className="px-3 py-2 text-slate-100">{r.model ?? "—"}</td>
                <td className="px-3 py-2 text-right tabular-nums text-accent-cyan">
                  {typeof r.y_proba === "number" && Number.isFinite(r.y_proba)
                    ? fmtPercent(r.y_proba, 1)
                    : "—"}
                </td>
                <td className="px-3 py-2 text-right tabular-nums">{r.y_pred ?? "—"}</td>
                <td className="px-3 py-2 text-right tabular-nums">{r.y_true ?? "—"}</td>
                <td className="px-3 py-2 text-right tabular-nums text-slate-400">
                  {fmtNumber(r.threshold, 2)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="border-t border-space-border px-4 py-2 text-[11px] text-slate-500">
        AI triage ranks simulated policy events for analyst attention. It does
        not issue maneuver recommendations.
      </div>
    </div>
  );
}
