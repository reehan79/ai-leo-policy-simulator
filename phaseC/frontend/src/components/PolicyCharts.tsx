"use client";

import { useMemo } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { colorForRegime, fmtNumber, fmtPercent } from "@/lib/format";
import type { PolicySummaryRow } from "@/lib/types";

interface Props {
  rows: PolicySummaryRow[];
}

interface ChartDatum {
  regime: string;
  unresolved_action_rate: number;
  mean_residual_risk_proxy: number;
  mean_mitigation_effectiveness: number;
  mean_coordination_load_proxy: number;
  total_residual_risk_proxy: number;
  total_coordination_load_proxy: number;
}

function buildData(rows: PolicySummaryRow[]): ChartDatum[] {
  return rows
    .filter((r) => typeof r.regime === "string")
    .map((r) => ({
      regime: r.regime as string,
      unresolved_action_rate: typeof r.unresolved_action_rate === "number" ? r.unresolved_action_rate : 0,
      mean_residual_risk_proxy:
        typeof r.mean_residual_risk_proxy === "number" ? r.mean_residual_risk_proxy : 0,
      mean_mitigation_effectiveness:
        typeof r.mean_mitigation_effectiveness === "number"
          ? r.mean_mitigation_effectiveness
          : 0,
      mean_coordination_load_proxy:
        typeof r.mean_coordination_load_proxy === "number"
          ? r.mean_coordination_load_proxy
          : 0,
      total_residual_risk_proxy:
        typeof r.total_residual_risk_proxy === "number"
          ? r.total_residual_risk_proxy
          : 0,
      total_coordination_load_proxy:
        typeof r.total_coordination_load_proxy === "number"
          ? r.total_coordination_load_proxy
          : 0,
    }));
}

interface ChartCardProps {
  title: string;
  description: string;
  dataKey: keyof ChartDatum;
  format: (v: number) => string;
  data: ChartDatum[];
}

function ChartCard({ title, description, dataKey, format, data }: ChartCardProps) {
  return (
    <div className="panel flex h-72 flex-col">
      <div className="border-b border-space-border px-4 py-2">
        <div className="text-sm font-semibold text-slate-100">{title}</div>
        <div className="text-[11px] text-slate-400">{description}</div>
      </div>
      <div className="flex-1 px-2 py-2">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 12, right: 12, bottom: 8, left: 4 }}>
            <CartesianGrid stroke="rgba(148, 163, 184, 0.15)" vertical={false} />
            <XAxis dataKey="regime" stroke="#94a3b8" tickLine={false} />
            <YAxis stroke="#94a3b8" tickLine={false} tickFormatter={(v) => format(Number(v))} />
            <Tooltip
              contentStyle={{
                backgroundColor: "#0b1220",
                border: "1px solid #1f2a44",
                borderRadius: 6,
                color: "#e2e8f0",
                fontSize: 12,
              }}
              labelStyle={{ color: "#94a3b8" }}
              formatter={(value: number | string) =>
                typeof value === "number" ? format(value) : String(value)
              }
            />
            <Bar dataKey={dataKey} isAnimationActive={false}>
              {data.map((d) => (
                <Cell key={d.regime} fill={colorForRegime(d.regime)} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function PolicyCharts({ rows }: Props) {
  const data = useMemo(() => buildData(rows), [rows]);

  if (data.length === 0) {
    return (
      <div className="panel px-4 py-6 text-sm text-slate-400">
        Policy summary is empty.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
      <ChartCard
        title="Unresolved action rate"
        description="Share of required actions that remain unresolved per regime."
        dataKey="unresolved_action_rate"
        format={(v) => fmtPercent(v, 1)}
        data={data}
      />
      <ChartCard
        title="Mean residual risk proxy"
        description="Lower is better. Bounded simulation proxy, not a probability."
        dataKey="mean_residual_risk_proxy"
        format={(v) => fmtNumber(v, 4)}
        data={data}
      />
      <ChartCard
        title="Mean mitigation effectiveness"
        description="Higher is better. Reduction of pre-event risk under each regime."
        dataKey="mean_mitigation_effectiveness"
        format={(v) => fmtNumber(v, 3)}
        data={data}
      />
      <ChartCard
        title="Mean coordination load proxy"
        description="Higher means more inter-operator coordination effort modeled."
        dataKey="mean_coordination_load_proxy"
        format={(v) => fmtNumber(v, 3)}
        data={data}
      />
      <div className="panel md:col-span-2">
        <div className="border-b border-space-border px-4 py-2 text-sm font-semibold text-slate-100">
          Regime totals
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full text-xs">
            <thead className="bg-space-850/70 text-left uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-3 py-2">Regime</th>
                <th className="px-3 py-2 text-right">Events</th>
                <th className="px-3 py-2 text-right">Unresolved</th>
                <th className="px-3 py-2 text-right">Total residual risk</th>
                <th className="px-3 py-2 text-right">Total coordination load</th>
                <th className="px-3 py-2 text-right">Burden share top-1</th>
                <th className="px-3 py-2 text-right">Burden mismatch</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-space-border">
              {rows.map((r, i) => (
                <tr key={`${r.regime ?? i}`} className="table-row-hover text-slate-200">
                  <td className="px-3 py-2 font-medium" style={{ color: colorForRegime(r.regime) }}>
                    {r.regime ?? "—"}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">{r.n_events ?? "—"}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{r.n_unresolved_actions ?? "—"}</td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {fmtNumber(r.total_residual_risk_proxy, 3)}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {fmtNumber(r.total_coordination_load_proxy, 2)}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {fmtPercent(r.burden_share_top1, 1)}
                  </td>
                  <td className="px-3 py-2 text-right tabular-nums">
                    {fmtNumber(r.burden_mismatch_index, 3)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      <p className="md:col-span-2 text-xs text-slate-500">
        Policy metrics are proxy governance outputs, not operational maneuver outcomes.
      </p>
    </div>
  );
}
