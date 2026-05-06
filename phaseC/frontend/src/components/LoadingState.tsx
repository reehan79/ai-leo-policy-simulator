import { Loader2 } from "lucide-react";

interface Props {
  label?: string;
}

export function LoadingState({ label = "Loading…" }: Props) {
  return (
    <div className="panel flex items-center gap-3 px-4 py-6 text-sm text-slate-300">
      <Loader2 className="h-4 w-4 animate-spin text-accent-cyan" aria-hidden="true" />
      <span>{label}</span>
    </div>
  );
}
