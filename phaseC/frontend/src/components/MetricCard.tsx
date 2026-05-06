import type { ReactNode } from "react";

interface Props {
  label: string;
  value: ReactNode;
  subtitle?: ReactNode;
  hint?: string;
  accent?: "default" | "cyan" | "amber" | "emerald";
}

const ACCENT_BORDERS: Record<NonNullable<Props["accent"]>, string> = {
  default: "border-space-border",
  cyan: "border-accent-cyan/40",
  amber: "border-accent-amber/40",
  emerald: "border-emerald-400/40",
};

export function MetricCard({ label, value, subtitle, hint, accent = "default" }: Props) {
  return (
    <div
      title={hint}
      className={`panel flex flex-col gap-1 px-4 py-3 ${ACCENT_BORDERS[accent]}`}
    >
      <div className="metric-label">{label}</div>
      <div className="metric-value tabular-nums">{value}</div>
      {subtitle ? (
        <div className="text-xs text-slate-400">{subtitle}</div>
      ) : null}
    </div>
  );
}
