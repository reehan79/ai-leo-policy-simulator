"use client";

import { Loader2, Play } from "lucide-react";
import { useState } from "react";

import { ApiError, runVisualDemo } from "@/lib/api";
import type { RunResponse } from "@/lib/types";
import { emitRunCompleted } from "@/lib/useRefreshKey";

interface Props {
  scenarioId: string;
  onCompleted?: (response: RunResponse) => void;
  label?: string;
  force?: boolean;
}

export function RunScenarioButton({
  scenarioId,
  onCompleted,
  label,
  force = false,
}: Props) {
  const [loading, setLoading] = useState<boolean>(false);
  const [message, setMessage] = useState<string | null>(null);
  const [errored, setErrored] = useState<boolean>(false);

  async function handleClick() {
    setLoading(true);
    setMessage(null);
    setErrored(false);
    try {
      const res = await runVisualDemo({ scenario_id: scenarioId, force });
      const runtime =
        typeof res.runtime_seconds === "number"
          ? ` (${res.runtime_seconds.toFixed(2)}s)`
          : "";
      setMessage(`${res.status}: ${res.message}${runtime}`);
      emitRunCompleted();
      onCompleted?.(res);
    } catch (err) {
      setErrored(true);
      const detail =
        err instanceof ApiError
          ? err.detail || err.message
          : err instanceof Error
            ? err.message
            : "Run failed";
      setMessage(detail);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col items-end gap-1">
      <button
        type="button"
        onClick={handleClick}
        disabled={loading}
        className="inline-flex items-center gap-2 rounded-md border border-accent-cyan/40 bg-accent-cyan/10 px-3 py-2 text-sm font-medium text-accent-cyan transition-colors hover:bg-accent-cyan/20 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {loading ? (
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
        ) : (
          <Play className="h-4 w-4" aria-hidden="true" />
        )}
        <span>{label ?? "Run 100-sat demo"}</span>
      </button>
      {message ? (
        <span
          className={
            "max-w-md text-right text-[11px] " +
            (errored ? "text-rose-300" : "text-slate-400")
          }
        >
          {message}
        </span>
      ) : null}
    </div>
  );
}
