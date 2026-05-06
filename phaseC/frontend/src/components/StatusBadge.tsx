import { CircleAlert, CircleCheck, CircleDashed } from "lucide-react";

export type StatusKind = "online" | "offline" | "warning" | "unknown";

interface Props {
  status: StatusKind;
  label?: string;
  hint?: string;
}

const STYLES: Record<StatusKind, { bg: string; text: string; ring: string; Icon: typeof CircleCheck }> = {
  online: {
    bg: "bg-emerald-500/15",
    text: "text-emerald-300",
    ring: "ring-emerald-400/40",
    Icon: CircleCheck,
  },
  offline: {
    bg: "bg-rose-500/15",
    text: "text-rose-300",
    ring: "ring-rose-400/40",
    Icon: CircleAlert,
  },
  warning: {
    bg: "bg-amber-500/15",
    text: "text-amber-200",
    ring: "ring-amber-400/40",
    Icon: CircleAlert,
  },
  unknown: {
    bg: "bg-slate-500/15",
    text: "text-slate-300",
    ring: "ring-slate-400/40",
    Icon: CircleDashed,
  },
};

export function StatusBadge({ status, label, hint }: Props) {
  const cfg = STYLES[status];
  const Icon = cfg.Icon;
  const text = label ?? status;
  return (
    <span
      title={hint}
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium ring-1 ${cfg.bg} ${cfg.text} ${cfg.ring}`}
    >
      <Icon className="h-3.5 w-3.5" aria-hidden="true" />
      <span className="capitalize">{text}</span>
    </span>
  );
}
