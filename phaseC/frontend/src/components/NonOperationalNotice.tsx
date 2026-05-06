import { AlertTriangle } from "lucide-react";

interface Props {
  variant?: "default" | "compact";
  className?: string;
}

const NOTICE =
  "Research-grade simulation only. Not operational SSA, collision warning, maneuver command, or flight-safety decision support.";

export function NonOperationalNotice({ variant = "default", className }: Props) {
  if (variant === "compact") {
    return (
      <div
        role="note"
        className={
          "flex items-start gap-2 rounded-md border border-accent-amber/40 bg-accent-amber/10 px-3 py-2 text-xs text-amber-200 " +
          (className ?? "")
        }
      >
        <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
        <span>{NOTICE}</span>
      </div>
    );
  }
  return (
    <div
      role="note"
      className={
        "flex items-start gap-3 rounded-lg border border-accent-amber/40 bg-accent-amber/10 px-4 py-3 text-sm text-amber-100 " +
        (className ?? "")
      }
    >
      <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-accent-amber" aria-hidden="true" />
      <div>
        <div className="font-semibold text-amber-200">Non-operational notice</div>
        <p className="mt-1 leading-relaxed">{NOTICE}</p>
      </div>
    </div>
  );
}
