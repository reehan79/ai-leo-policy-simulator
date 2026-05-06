import { AlertTriangle, ServerCrash } from "lucide-react";

import { ApiError, API_BASE_URL } from "@/lib/api";

interface Props {
  error: unknown;
  title?: string;
  hint?: string;
}

export function ErrorState({ error, title, hint }: Props) {
  const apiErr = error instanceof ApiError ? error : null;
  const message =
    apiErr?.message ??
    (error instanceof Error ? error.message : String(error ?? "Unknown error"));
  const detail = apiErr?.detail;
  const status = apiErr?.status;
  const headline =
    title ??
    (status === 0
      ? "Backend unreachable"
      : status === 404
        ? "Dashboard exports not found"
        : "Request failed");

  const isMissingExports = status === 404;
  const isUnreachable = status === 0;

  return (
    <div className="panel border-rose-400/40 bg-rose-500/10 px-4 py-4 text-sm text-rose-100">
      <div className="flex items-start gap-3">
        {isUnreachable ? (
          <ServerCrash className="mt-0.5 h-5 w-5 shrink-0 text-rose-300" aria-hidden="true" />
        ) : (
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-rose-300" aria-hidden="true" />
        )}
        <div className="space-y-1">
          <div className="font-semibold text-rose-200">{headline}</div>
          <p className="text-rose-100/90">{message}</p>
          {detail ? (
            <p className="text-xs text-rose-200/80">Detail: {detail}</p>
          ) : null}
          {hint ? <p className="text-xs text-rose-200/70">{hint}</p> : null}
          {isUnreachable ? (
            <pre className="mt-2 overflow-x-auto rounded-md border border-rose-400/30 bg-rose-950/40 px-3 py-2 text-xs text-rose-100">
              {`python -m uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000\nNEXT_PUBLIC_API_BASE_URL=${API_BASE_URL}`}
            </pre>
          ) : null}
          {isMissingExports ? (
            <pre className="mt-2 overflow-x-auto rounded-md border border-rose-400/30 bg-rose-950/40 px-3 py-2 text-xs text-rose-100">
              {`python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml`}
            </pre>
          ) : null}
        </div>
      </div>
    </div>
  );
}
