"use client";

import { useCallback, useMemo } from "react";

import { ConjunctionTable } from "@/components/ConjunctionTable";
import { ErrorState } from "@/components/ErrorState";
import { LoadingState } from "@/components/LoadingState";
import { MetricCard } from "@/components/MetricCard";
import { getConjunctionEvents } from "@/lib/api";
import { fmtInt, fmtNumber } from "@/lib/format";
import type {
  ConjunctionEvent,
  RecordsPayload,
  ResultResponse,
} from "@/lib/types";
import { usePageData } from "@/lib/usePageData";
import { useScenario } from "@/lib/useScenario";

export default function ConjunctionsPage() {
  const [scenarioId] = useScenario();

  const fetcher = useCallback(
    (signal: AbortSignal) => getConjunctionEvents(scenarioId, signal),
    [scenarioId],
  );

  const { data, error, loading } = usePageData<
    ResultResponse<RecordsPayload<ConjunctionEvent>>
  >(fetcher, [scenarioId]);

  const events = useMemo<ConjunctionEvent[]>(
    () => data?.data?.records ?? [],
    [data],
  );

  const metrics = useMemo(() => {
    let minMiss: number | null = null;
    let maxRisk: number | null = null;
    const pairKeys = new Set<string>();
    for (const e of events) {
      const md = e.miss_distance_km;
      if (typeof md === "number" && Number.isFinite(md)) {
        minMiss = minMiss === null ? md : Math.min(minMiss, md);
      }
      const rp = e.risk_proxy;
      if (typeof rp === "number" && Number.isFinite(rp)) {
        maxRisk = maxRisk === null ? rp : Math.max(maxRisk, rp);
      }
      const o1 = typeof e.operator_1 === "string" ? e.operator_1 : "";
      const o2 = typeof e.operator_2 === "string" ? e.operator_2 : "";
      if (o1 && o2) {
        const a = o1.localeCompare(o2) <= 0 ? o1 : o2;
        const b = o1.localeCompare(o2) <= 0 ? o2 : o1;
        pairKeys.add(`${a}|${b}`);
      }
    }
    return {
      total: events.length,
      minMiss,
      maxRisk,
      pairCount: pairKeys.size,
    };
  }, [events]);

  return (
    <div className="flex flex-col gap-4">
      <section>
        <h2 className="text-lg font-semibold text-slate-100">
          Conjunction-screening candidates
        </h2>
        <p className="text-xs text-slate-400">
          Pairs flagged by the simulator&apos;s screening step. These are research
          proxies, not operational collision warnings or certified conjunction
          products.
        </p>
      </section>

      {loading ? <LoadingState label="Loading conjunction-screening candidates…" /> : null}
      {error ? <ErrorState error={error} /> : null}

      {!loading && !error ? (
        <>
          <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
            <MetricCard
              label="Conjunction-screening candidates"
              value={fmtInt(metrics.total)}
              subtitle="Rows in simulator export"
              accent="cyan"
            />
            <MetricCard
              label="Min miss distance"
              value={
                metrics.minMiss !== null ? `${fmtNumber(metrics.minMiss, 2)} km` : "—"
              }
              subtitle="Across listed candidates"
            />
            <MetricCard
              label="Max risk proxy"
              value={metrics.maxRisk !== null ? fmtNumber(metrics.maxRisk, 3) : "—"}
              subtitle="Research proxy only"
            />
            <MetricCard
              label="Operator pairs"
              value={fmtInt(metrics.pairCount)}
              subtitle="Distinct operator_1 / operator_2 pairs"
            />
          </div>
          <ConjunctionTable events={events} />
        </>
      ) : null}
    </div>
  );
}
