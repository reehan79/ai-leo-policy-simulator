"use client";

import { useCallback, useMemo } from "react";

import { ErrorState } from "@/components/ErrorState";
import { FigureGallery } from "@/components/FigureGallery";
import { LoadingState } from "@/components/LoadingState";
import {
  getDashboardManifest,
  getFigures,
  getScenarioSummary,
} from "@/lib/api";
import { fmtDateUtc } from "@/lib/format";
import type {
  DashboardManifest,
  FigureManifestResponse,
  ResultResponse,
  ScenarioSummary,
} from "@/lib/types";
import { usePageData } from "@/lib/usePageData";
import { useScenario } from "@/lib/useScenario";

interface EvidenceData {
  figures: FigureManifestResponse | null;
  manifest: ResultResponse<DashboardManifest> | null;
  summary: ResultResponse<ScenarioSummary> | null;
}

export default function EvidencePage() {
  const [scenarioId] = useScenario();

  const fetcher = useCallback(
    async (signal: AbortSignal): Promise<EvidenceData> => {
      const figures = await getFigures(scenarioId, signal).catch(() => null);
      let manifest: ResultResponse<DashboardManifest> | null = null;
      let summary: ResultResponse<ScenarioSummary> | null = null;
      try {
        manifest = await getDashboardManifest(scenarioId, signal);
      } catch {
        manifest = null;
      }
      try {
        summary = await getScenarioSummary(scenarioId, signal);
      } catch {
        summary = null;
      }
      return { figures, manifest, summary };
    },
    [scenarioId],
  );

  const { data, error, loading } = usePageData<EvidenceData>(fetcher, [scenarioId]);

  const figures = useMemo(
    () => data?.figures?.figures ?? [],
    [data],
  );

  return (
    <div className="flex flex-col gap-4">
      <section>
        <h2 className="text-lg font-semibold text-slate-100">Evidence pack</h2>
        <p className="text-xs text-slate-400">
          Generated figure files, manifest entries, and reproduction commands.
          PDF rendering inside the browser is intentionally deferred to a later
          phase.
        </p>
      </section>

      {loading ? <LoadingState label="Loading evidence metadata…" /> : null}
      {error ? <ErrorState error={error} /> : null}

      {!loading && !error ? (
        <>
          <FigureGallery figures={figures} />

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <div className="panel px-4 py-4">
              <h3 className="text-sm font-semibold text-slate-100">Manifest files</h3>
              {data?.manifest?.data?.generated_at_utc ? (
                <p className="mt-1 text-[11px] text-slate-500">
                  Generated: {fmtDateUtc(data.manifest.data.generated_at_utc)}
                </p>
              ) : null}
              {data?.manifest?.data?.files ? (
                <ul className="mt-2 space-y-1 text-xs text-slate-300">
                  {Object.entries(data.manifest.data.files).map(([k, v]) => (
                    <li key={k}>
                      <span className="font-medium text-slate-200">{k}: </span>
                      <span className="font-mono text-[11px] text-slate-400">{v}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-2 text-xs text-slate-500">No manifest available.</p>
              )}
            </div>

            <div className="panel px-4 py-4">
              <h3 className="text-sm font-semibold text-slate-100">Scenario summary</h3>
              {data?.summary?.data ? (
                <ul className="mt-2 space-y-1 text-xs text-slate-300">
                  <li>
                    <span className="font-medium text-slate-200">Scenario: </span>
                    <span className="font-mono text-slate-400">
                      {data.summary.data.scenario_name ?? scenarioId}
                    </span>
                  </li>
                  <li>
                    <span className="font-medium text-slate-200">Source file: </span>
                    <span className="font-mono text-[11px] text-slate-400">
                      {data.summary.source_file ?? "—"}
                    </span>
                  </li>
                </ul>
              ) : (
                <p className="mt-2 text-xs text-slate-500">No scenario summary available.</p>
              )}
            </div>
          </div>

          <div className="panel px-4 py-4">
            <h3 className="text-sm font-semibold text-slate-100">Reproduction commands</h3>
            <p className="mt-1 text-[11px] text-slate-400">
              Run these from the repository root.
            </p>
            <div className="mt-2 grid grid-cols-1 gap-3 lg:grid-cols-3">
              <div>
                <div className="text-[11px] uppercase tracking-wider text-slate-500">
                  Backend
                </div>
                <pre className="mt-1 overflow-x-auto rounded-md border border-space-border bg-space-900/70 px-3 py-2 text-xs text-slate-100">
                  {`python -m uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000`}
                </pre>
              </div>
              <div>
                <div className="text-[11px] uppercase tracking-wider text-slate-500">
                  Frontend
                </div>
                <pre className="mt-1 overflow-x-auto rounded-md border border-space-border bg-space-900/70 px-3 py-2 text-xs text-slate-100">
                  {`cd phaseC/frontend\nnpm run dev`}
                </pre>
              </div>
              <div>
                <div className="text-[11px] uppercase tracking-wider text-slate-500">
                  Pipeline
                </div>
                <pre className="mt-1 overflow-x-auto rounded-md border border-space-border bg-space-900/70 px-3 py-2 text-xs text-slate-100">
                  {`python phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml`}
                </pre>
              </div>
            </div>
          </div>

          <div className="panel px-4 py-4">
            <h3 className="text-sm font-semibold text-slate-100">Citation</h3>
            <p className="mt-2 text-xs text-slate-400">
              AI-LEO Policy Simulator Phase C prototype, DOI pending.
            </p>
            <p className="mt-2 text-[11px] text-slate-500">
              Research-grade simulation only. Not operational SSA, collision
              warning, maneuver command, or flight-safety decision support.
            </p>
          </div>
        </>
      ) : null}
    </div>
  );
}
