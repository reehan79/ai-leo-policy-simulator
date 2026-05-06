/**
 * Small formatting and color helpers used across pages. Kept dependency-free
 * so they work in both Server and Client Components.
 */

export function fmtNumber(
  value: number | null | undefined,
  digits = 2,
): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  if (!Number.isFinite(value)) return "—";
  return value.toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

export function fmtInt(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  return Math.round(value).toLocaleString("en-US");
}

export function fmtPercent(
  value: number | null | undefined,
  digits = 1,
): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  return `${(value * 100).toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  })}%`;
}

export function fmtDateUtc(value: string | null | undefined): string {
  if (!value) return "—";
  try {
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return value;
    return `${d.toISOString().replace("T", " ").replace("Z", " UTC")}`;
  } catch {
    return value;
  }
}

const OPERATOR_PALETTE: string[] = [
  "#22d3ee", // cyan
  "#38bdf8", // sky
  "#34d399", // emerald
  "#f59e0b", // amber
  "#a78bfa", // violet
  "#f472b6", // pink
  "#fb923c", // orange
  "#94a3b8", // slate
];

export function colorForOperator(operator: string | undefined | null): string {
  if (!operator) return "#94a3b8";
  let hash = 0;
  for (let i = 0; i < operator.length; i += 1) {
    hash = (hash * 31 + operator.charCodeAt(i)) >>> 0;
  }
  return OPERATOR_PALETTE[hash % OPERATOR_PALETTE.length];
}

const REGIME_COLORS: Record<string, string> = {
  R0: "#94a3b8",
  R1: "#22d3ee",
  R2: "#34d399",
};

export function colorForRegime(regime: string | undefined | null): string {
  if (!regime) return "#94a3b8";
  return REGIME_COLORS[regime] ?? "#38bdf8";
}

export function clampPoints<T>(items: T[], max: number): T[] {
  if (items.length <= max) return items;
  const stride = Math.ceil(items.length / max);
  const out: T[] = [];
  for (let i = 0; i < items.length; i += stride) {
    out.push(items[i]);
  }
  return out;
}
