"use client";

import { useCallback } from "react";

import { ErrorState } from "@/components/ErrorState";
import { LoadingState } from "@/components/LoadingState";
import { MetricCard } from "@/components/MetricCard";
import { RunScenarioButton } from "@/components/RunScenarioButton";
import {
  getDashboardManifest,
  getScenarioSummary,
  getScenarios,
} from "@/lib/api";
import { fmtDateUtc, fmtInt, fmtPercent } from "@/lib/format";
import type {
  DashboardManifest,
  ResultResponse,
  ScenarioListResponse,
  ScenarioSummary,
} from "@/lib/types";
import { usePageData } from "@/lib/usePageData";
import { useScenario } from "@/lib/useScenario";

interface HomeData {
  scenarios: ScenarioListResponse | null;
  summary: ResultResponse<ScenarioSummary> | null;
  manifest: ResultResponse<DashboardManifest> | null;
  exportsMissing: boolean;
}

export default function HomePage() {
  const [scenarioId] = useScenario();

  const fetcher = useCallback(
    async (signal: AbortSignal): Promise<HomeData> => {
      const scenarios = await getScenarios(signal).catch(() => null);
      const result: HomeData = {
        scenarios,
        summary: null,
        manifest: null,
        exportsMissing: false,
      };
      try {
        result.summary = await getScenarioSummary(scenarioId, signal);
      } catch (err) {
        if ((err as { status?: number })?.status === 404) {
          result.exportsMissing = true;
        } else {
          throw err;
        }
      }
      try {
        result.manifest = await getDashboardManifest(scenarioId, signal);
      } catch (err) {
        if ((err as { status?: number })?.status === 404) {
          result.exportsMissing = true;
        } else {
          throw err;
        }
      }
      return result;
    },
    [scenarioId],
  );

  const { data, error, loading } = usePageData<HomeData>(fetcher, [scenarioId]);

  if (loading) {
    return <LoadingState label={`Loading scenario ${scenarioId}…`} />;
  }
  if (error) {
    return (
      <ErrorState
        error={error}
        hint="Verify the FastAPI backend is running on 127.0.0.1:8000."
      />
    );
  }

  const summary = data?.summary?.data;
  const manifest = data?.manifest?.data;

  return (
    <div className="flex flex-col gap-5">
      <section className="flex flex-col gap-2 rounded-xl border border-space-border bg-space-800/60 px-4 py-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="text-lg font-semibold text-slate-100">Scenario overview</h2>
          <p className="text-xs text-slate-400">
            Scenario:{" "}
            <span className="font-mono text-slate-200">{scenarioId}</span>
          </p>
          {manifest?.generated_at_utc ? (
            <p className="text-[11px] text-slate-500">
              Manifest generated: {fmtDateUtc(manifest.generated_at_utc)}
            </p>
          ) : null}
        </div>
        <RunScenarioButton scenarioId={scenarioId} label="Run 100-sat demo" />
      </section>

      {data?.exportsMissing ? (
        <div className="panel border-amber-400/40 bg-amber-500/10 px-4 py-3 text-sm text-amber-100">
          Dashboard exports are missing for{" "}
          <span className="font-mono">{scenarioId}</span>. Start the FastAPI
          backend and run the visual demo:
          <pre className="mt-2 overflow-x-auto rounded-md border border-amber-400/30 bg-amber-950/40 px-3 py-2 text-xs text-amber-100">
            {`uvicorn phaseC.backend.main:app --host 127.0.0.1 --port 8000\npython phaseC/scripts/make_visual_analytics.py --config phaseC/configs/visual_analytics_demo_100sat.yaml`}
          </pre>
        </div>
      ) : null}

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Satellites"
          value={fmtInt(summary?.n_satellites)}
          subtitle="Synthetic SGP4 population"
        />
        <MetricCard
          label="Candidate events"
          value={fmtInt(summary?.n_candidate_events)}
          subtitle="Conjunction-screening candidates"
        />
        <MetricCard
          label="Policy decisions"
          value={fmtInt(summary?.n_policy_decisions)}
          subtitle={
            summary?.regimes && summary.regimes.length > 0
              ? `Regimes: ${summary.regimes.join(", ")}`
              : "Across R0/R1/R2"
          }
        />
        <MetricCard
          label="AI dataset rows"
          value={fmtInt(summary?.n_ai_dataset_rows)}
          subtitle="Bounded triage examples"
        />
        <MetricCard
          label="Target positive rate"
          value={fmtPercent(summary?.target_positive_rate, 1)}
          subtitle="unresolved_required_action == 1"
          accent="amber"
        />
        <MetricCard
          label="Best strict model"
          value={summary?.best_strict_model?.model ?? "—"}
          subtitle={summary?.best_strict_model?.experiment ?? ""}
          accent="cyan"
        />
        <MetricCard
          label="Best overall model"
          value={summary?.best_overall_model?.model ?? "—"}
          subtitle={summary?.best_overall_model?.experiment ?? ""}
          accent="cyan"
        />
        <MetricCard
          label="Available scenarios"
          value={fmtInt(data?.scenarios?.scenarios?.length)}
          subtitle={`Default: ${data?.scenarios?.default_scenario ?? "—"}`}
        />
      </section>

      <section className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="panel px-4 py-4">
          <h3 className="text-sm font-semibold text-slate-100">Available data exports</h3>
          {manifest?.data_exports ? (
            <ul className="mt-2 space-y-1 text-xs text-slate-300">
              {Object.entries(manifest.data_exports).map(([k, v]) => (
                <li key={k} className="flex flex-col gap-0.5">
                  <span className="font-medium text-slate-200">{k}</span>
                  <span className="font-mono text-[11px] text-slate-400">{v}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-xs text-slate-500">
              No manifest entries available.
            </p>
          )}
        </div>
        <div className="panel px-4 py-4">
          <h3 className="text-sm font-semibold text-slate-100">Recommended pages</h3>
          {manifest?.recommended_frontend_pages?.length ? (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-slate-300">
              {manifest.recommended_frontend_pages.map((p) => (
                <li key={p}>{p}</li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-xs text-slate-500">
              Manifest does not list recommended pages.
            </p>
          )}
          <p className="mt-3 text-[11px] text-slate-500">
            Outputs here are policy-research proxies, not certified flight-safety
            products.
          </p>
        </div>
      </section>
    </div>
  );
}
