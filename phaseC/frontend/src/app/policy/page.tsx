"use client";

import { useCallback, useMemo } from "react";

import { ErrorState } from "@/components/ErrorState";
import { LoadingState } from "@/components/LoadingState";
import { OperatorBurdenChart } from "@/components/OperatorBurdenChart";
import { PolicyCharts } from "@/components/PolicyCharts";
import { getOperatorBurden, getPolicySummary } from "@/lib/api";
import type {
  OperatorBurdenRow,
  PolicySummaryRow,
  RecordsPayload,
  ResultResponse,
} from "@/lib/types";
import { usePageData } from "@/lib/usePageData";
import { useScenario } from "@/lib/useScenario";

interface PolicyData {
  summary: ResultResponse<RecordsPayload<PolicySummaryRow>>;
  burden: ResultResponse<RecordsPayload<OperatorBurdenRow>>;
}

export default function PolicyPage() {
  const [scenarioId] = useScenario();

  const fetcher = useCallback(
    async (signal: AbortSignal): Promise<PolicyData> => {
      const [summary, burden] = await Promise.all([
        getPolicySummary(scenarioId, signal),
        getOperatorBurden(scenarioId, signal),
      ]);
      return { summary, burden };
    },
    [scenarioId],
  );

  const { data, error, loading } = usePageData<PolicyData>(fetcher, [scenarioId]);

  const summaryRows = useMemo<PolicySummaryRow[]>(
    () => data?.summary.data?.records ?? [],
    [data],
  );
  const burdenRows = useMemo<OperatorBurdenRow[]>(
    () => data?.burden.data?.records ?? [],
    [data],
  );

  return (
    <div className="flex flex-col gap-4">
      <section>
        <h2 className="text-lg font-semibold text-slate-100">
          Policy regime comparison
        </h2>
        <p className="text-xs text-slate-400">
          R0 / R1 / R2 unresolved actions, residual risk proxy, mitigation
          effectiveness, coordination load proxy, and operator burden. Proxy
          governance outputs only.
        </p>
      </section>

      {loading ? <LoadingState label="Loading policy summary…" /> : null}
      {error ? <ErrorState error={error} /> : null}

      {!loading && !error ? (
        <>
          <div className="panel px-4 py-4 text-xs text-slate-300">
            <h3 className="text-sm font-semibold text-slate-100">Regime interpretation</h3>
            <ul className="mt-2 list-inside list-disc space-y-1 text-slate-400">
              <li>
                <span className="font-medium text-slate-200">R0</span> — uncoordinated
                baseline (no cross-operator coordination).
              </li>
              <li>
                <span className="font-medium text-slate-200">R1</span> — soft coordination
                (lighter governance assumptions than R2).
              </li>
              <li>
                <span className="font-medium text-slate-200">R2</span> — fairness-aware
                enforcement (burden-aware penalties in the simulator proxy).
              </li>
            </ul>
            <p className="mt-2 text-[11px] text-slate-500">
              Charts summarize governance proxies from the policy engine, not operational
              directives.
            </p>
          </div>
          <PolicyCharts rows={summaryRows} />
          <OperatorBurdenChart rows={burdenRows} />
        </>
      ) : null}
    </div>
  );
}
