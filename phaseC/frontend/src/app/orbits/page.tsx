"use client";

import { useCallback, useMemo, useState } from "react";

import { ErrorState } from "@/components/ErrorState";
import { LoadingState } from "@/components/LoadingState";
import {
  OrbitControls,
  type OrbitProjection,
  type OrbitViewerKind,
} from "@/components/OrbitControls";
import { OrbitScatter } from "@/components/OrbitScatter";
import { OrbitViewer3D } from "@/components/OrbitViewer3D";
import { ScenarioSummaryPanel } from "@/components/ScenarioSummaryPanel";
import { getOrbitSample } from "@/lib/api";
import type { OrbitPoint, RecordsPayload, ResultResponse } from "@/lib/types";
import { usePageData } from "@/lib/usePageData";
import { useScenario } from "@/lib/useScenario";

const DEMO_CMD =
  "python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml";

export default function OrbitsPage() {
  const [scenarioId] = useScenario();
  const [viewerKind, setViewerKind] = useState<OrbitViewerKind>("2d");
  const [projection, setProjection] = useState<OrbitProjection>("xy");

  const fetcher = useCallback(
    (signal: AbortSignal) => getOrbitSample(scenarioId, signal),
    [scenarioId],
  );

  const { data, error, loading } = usePageData<
    ResultResponse<RecordsPayload<OrbitPoint>>
  >(fetcher, [scenarioId]);

  const records = useMemo<OrbitPoint[]>(
    () => data?.data?.records ?? [],
    [data],
  );

  const hasPoints = records.length > 0;

  return (
    <div className="flex flex-col gap-4">
      <section>
        <h2 className="text-lg font-semibold text-slate-100">Orbit Visualization</h2>
        <p className="text-xs text-slate-400">
          Simulated SGP4 states for visualization and thesis figures only. Use the scenario
          selector and <span className="font-medium text-slate-300">Run visual demo</span>{" "}
          in the header to refresh exports after changing scenario.
        </p>
        <p className="mt-1 text-[11px] text-slate-500">
          Non-operational: not real-time SSA, not certified ephemeris, not maneuver or
          conjunction decision support.
        </p>
      </section>

      {loading ? <LoadingState label="Loading orbit sample…" /> : null}
      {error ? (
        <ErrorState
          error={error}
          hint="If the run completed, the orbit sample JSON should appear under phaseC/results/dashboard_exports/. If the backend is running but exports are missing, generate them with the command below."
        />
      ) : null}

      {!loading && !error ? (
        <>
          <div className="panel px-4 py-4">
            <ScenarioSummaryPanel records={records} sourceFile={data?.source_file} />
          </div>

          {!hasPoints ? (
            <div className="panel border-amber-500/30 bg-amber-500/5 px-4 py-4 text-sm text-amber-100/90">
              <p className="font-medium text-amber-100">No orbit data for this scenario</p>
              <p className="mt-1 text-xs text-amber-100/80">
                The dashboard did not receive any orbit-sample records. Run the visual
                analytics pipeline (or the header run button) so JSON exports exist for
                this scenario.
              </p>
              <pre className="mt-3 overflow-x-auto rounded-md border border-amber-500/25 bg-space-950/80 px-3 py-2 text-xs text-slate-100">
                {DEMO_CMD}
              </pre>
            </div>
          ) : (
            <>
              <div className="panel px-4 py-3">
                <OrbitControls
                  viewerKind={viewerKind}
                  onViewerKindChange={setViewerKind}
                  projection={projection}
                  onProjectionChange={setProjection}
                />
              </div>

              {viewerKind === "2d" ? (
                <OrbitScatter
                  records={records}
                  maxPoints={3000}
                  height={560}
                  projection={projection}
                />
              ) : (
                <OrbitViewer3D records={records} maxPoints={3000} height={560} />
              )}

              <p className="text-[11px] text-slate-500">
                This view is a non-operational visualization of simulated SGP4 states. It
                is not a real-time SSA display.
              </p>
            </>
          )}
        </>
      ) : null}
    </div>
  );
}
