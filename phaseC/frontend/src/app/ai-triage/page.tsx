"use client";

import { useCallback, useMemo } from "react";

import { AITriageTable } from "@/components/AITriageTable";
import { ErrorState } from "@/components/ErrorState";
import { LoadingState } from "@/components/LoadingState";
import { getAITriage } from "@/lib/api";
import type { AITriageRow, RecordsPayload, ResultResponse } from "@/lib/types";
import { usePageData } from "@/lib/usePageData";
import { useScenario } from "@/lib/useScenario";

export default function AITriagePage() {
  const [scenarioId] = useScenario();

  const fetcher = useCallback(
    (signal: AbortSignal) => getAITriage(scenarioId, signal),
    [scenarioId],
  );

  const { data, error, loading } = usePageData<
    ResultResponse<RecordsPayload<AITriageRow>>
  >(fetcher, [scenarioId]);

  const rows = useMemo<AITriageRow[]>(
    () => data?.data?.records ?? [],
    [data],
  );

  return (
    <div className="flex flex-col gap-4">
      <section>
        <h2 className="text-lg font-semibold text-slate-100">AI triage prioritization</h2>
        <p className="text-xs text-slate-400">
          AI triage ranks simulated policy events for analyst attention. It
          does not issue maneuver recommendations. Top events shown by predicted
          probability.
        </p>
      </section>

      <div className="panel px-4 py-3 text-xs text-slate-300">
        <p>
          <span className="font-medium text-slate-100">Analyst review only:</span> AI triage
          ranks <span className="text-slate-200">simulated</span> policy events from this
          codebase for review workflows. It does not replace human judgment, SSA tools, or
          operational processes.
        </p>
        <p className="mt-2 text-[11px] text-slate-500">
          Predicted probabilities below are shown as percentages where the model outputs a
          unit-interval score.
        </p>
      </div>

      {loading ? <LoadingState label="Loading AI triage sample…" /> : null}
      {error ? (
        <ErrorState
          error={error}
          hint="Triage requires C5/C6 outputs. If empty, run the visual demo."
        />
      ) : null}

      {!loading && !error ? <AITriageTable rows={rows} topN={50} /> : null}
    </div>
  );
}
