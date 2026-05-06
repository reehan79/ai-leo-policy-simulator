"use client";

import { useMemo } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { colorForOperator, fmtPercent } from "@/lib/format";
import type { OperatorBurdenRow } from "@/lib/types";

interface Props {
  rows: OperatorBurdenRow[];
}

interface Pivoted {
  regime: string;
  [operator: string]: string | number;
}

export function OperatorBurdenChart({ rows }: Props) {
  const { data, operators } = useMemo<{ data: Pivoted[]; operators: string[] }>(() => {
    const ops = new Set<string>();
    const byRegime = new Map<string, Pivoted>();
    for (const r of rows) {
      const regime = typeof r.regime === "string" ? r.regime : "—";
      const op = typeof r.operator === "string" ? r.operator : "unknown";
      ops.add(op);
      const cur = byRegime.get(regime) ?? { regime };
      cur[op] = typeof r.burden_share === "number" ? r.burden_share : 0;
      byRegime.set(regime, cur);
    }
    const sortedOps = Array.from(ops).sort();
    const data = Array.from(byRegime.values()).sort((a, b) =>
      String(a.regime).localeCompare(String(b.regime)),
    );
    for (const d of data) {
      for (const op of sortedOps) {
        if (typeof d[op] !== "number") d[op] = 0;
      }
    }
    return { data, operators: sortedOps };
  }, [rows]);

  if (data.length === 0) {
    return (
      <div className="panel px-4 py-6 text-sm text-slate-400">
        Operator burden export is empty.
      </div>
    );
  }

  return (
    <div className="panel flex h-80 flex-col">
      <div className="border-b border-space-border px-4 py-2">
        <div className="text-sm font-semibold text-slate-100">
          Operator burden share by regime
        </div>
        <div className="text-[11px] text-slate-400">
          Stacked share of required actions per operator. Sum per regime is 1.0.
        </div>
      </div>
      <div className="flex-1 px-2 py-2">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 12, right: 12, bottom: 8, left: 4 }}>
            <CartesianGrid stroke="rgba(148, 163, 184, 0.15)" vertical={false} />
            <XAxis dataKey="regime" stroke="#94a3b8" tickLine={false} />
            <YAxis
              stroke="#94a3b8"
              tickLine={false}
              tickFormatter={(v) => fmtPercent(Number(v), 0)}
              domain={[0, 1]}
            />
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
                typeof value === "number" ? fmtPercent(value, 1) : String(value)
              }
            />
            <Legend wrapperStyle={{ color: "#cbd5e1", fontSize: 12 }} iconType="square" />
            {operators.map((op) => (
              <Bar
                key={op}
                dataKey={op}
                stackId="burden"
                fill={colorForOperator(op)}
                isAnimationActive={false}
              />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
