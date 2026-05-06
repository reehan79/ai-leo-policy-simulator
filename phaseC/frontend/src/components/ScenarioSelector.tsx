"use client";

import { useEffect, useState } from "react";

import { ApiError, getScenarios, DEFAULT_SCENARIO_ID } from "@/lib/api";
import type { ScenarioInfo } from "@/lib/types";

interface Props {
  scenarioId: string;
  onChange: (scenarioId: string) => void;
}

export function ScenarioSelector({ scenarioId, onChange }: Props) {
  const [scenarios, setScenarios] = useState<ScenarioInfo[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loaded, setLoaded] = useState<boolean>(false);

  useEffect(() => {
    const ctrl = new AbortController();
    getScenarios(ctrl.signal)
      .then((res) => {
        setScenarios(res.scenarios ?? []);
        setError(null);
      })
      .catch((err) => {
        const message =
          err instanceof ApiError
            ? `Backend ${err.status || "unreachable"}`
            : err instanceof Error
              ? err.message
              : "Could not list scenarios";
        setError(message);
      })
      .finally(() => setLoaded(true));
    return () => ctrl.abort();
  }, []);

  const fallback: ScenarioInfo[] =
    scenarios.length > 0
      ? scenarios
      : [
          {
            scenario_id: DEFAULT_SCENARIO_ID,
            config_path: "phaseC/configs/visual_analytics_demo_100sat.yaml",
            description: "Small 100-satellite visual analytics demo",
            recommended_for: "quick smoke tests",
          },
        ];

  return (
    <label className="flex flex-col gap-1 text-xs text-slate-400">
      <span className="uppercase tracking-wider">Scenario</span>
      <select
        value={scenarioId}
        onChange={(e) => onChange(e.target.value)}
        className="min-w-[16rem] rounded-md border border-space-border bg-space-800 px-3 py-2 text-sm text-slate-100 focus:border-accent-cyan focus:outline-none"
      >
        {fallback.map((s) => (
          <option key={s.scenario_id} value={s.scenario_id}>
            {s.scenario_id}
          </option>
        ))}
      </select>
      {error && loaded ? (
        <span className="text-[11px] text-amber-300">
          {error} — using local default list.
        </span>
      ) : null}
    </label>
  );
}
