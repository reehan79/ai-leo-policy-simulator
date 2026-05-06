import { CheckCircle2, FileWarning } from "lucide-react";

import type { FigureEntry } from "@/lib/types";

interface Props {
  figures: FigureEntry[];
}

export function FigureGallery({ figures }: Props) {
  if (figures.length === 0) {
    return (
      <div className="panel px-4 py-6 text-sm text-slate-400">
        No figure metadata reported for this scenario.
      </div>
    );
  }

  return (
    <div className="panel overflow-hidden">
      <div className="border-b border-space-border px-4 py-3">
        <div className="text-sm font-semibold text-slate-100">Generated figure files</div>
        <div className="text-[11px] text-slate-400">
          The dashboard does not embed PDFs in C8. Files are listed by name with
          their on-disk path and existence flag.
        </div>
      </div>
      <ul className="divide-y divide-space-border text-sm">
        {figures.map((fig) => {
          const Icon = fig.exists ? CheckCircle2 : FileWarning;
          const tone = fig.exists ? "text-emerald-300" : "text-amber-300";
          return (
            <li
              key={fig.figure_id}
              className="flex flex-col gap-1 px-4 py-3 sm:flex-row sm:items-center sm:justify-between"
            >
              <div className="flex items-start gap-2">
                <Icon className={`mt-0.5 h-4 w-4 shrink-0 ${tone}`} aria-hidden="true" />
                <div>
                  <div className="font-medium text-slate-100">{fig.figure_id}</div>
                  <div className="font-mono text-[11px] text-slate-400">
                    {fig.relative_path}
                  </div>
                </div>
              </div>
              <div className="text-[11px]">
                <span className={tone}>
                  {fig.exists ? "exists" : "missing — run the visual pipeline"}
                </span>
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
