"use client";

import { Activity } from "lucide-react";
import { useEffect, useState } from "react";

import { ApiError, getHealth } from "@/lib/api";
import type { HealthResponse } from "@/lib/types";

import { RunScenarioButton } from "./RunScenarioButton";
import { ScenarioSelector } from "./ScenarioSelector";
import { StatusBadge, type StatusKind } from "./StatusBadge";

interface Props {
  scenarioId: string;
  onScenarioChange: (id: string) => void;
  onRunCompleted: () => void;
}

export function Header({ scenarioId, onScenarioChange, onRunCompleted }: Props) {
  const [status, setStatus] = useState<StatusKind>("unknown");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [hint, setHint] = useState<string | undefined>(undefined);

  useEffect(() => {
    const ctrl = new AbortController();
    let cancelled = false;
    async function loadHealth() {
      try {
        const res = await getHealth(ctrl.signal);
        if (cancelled) return;
        setHealth(res);
        setStatus(res.status === "ok" ? "online" : "warning");
        setHint(`${res.service ?? "backend"} ${res.version ?? ""}`.trim());
      } catch (err) {
        if (cancelled) return;
        setStatus("offline");
        setHealth(null);
        if (err instanceof ApiError) {
          setHint(err.detail || err.message);
        } else if (err instanceof Error) {
          setHint(err.message);
        }
      }
    }
    void loadHealth();
    const id = setInterval(loadHealth, 30_000);
    return () => {
      cancelled = true;
      ctrl.abort();
      clearInterval(id);
    };
  }, []);

  return (
    <header className="border-b border-space-border bg-space-900/80 backdrop-blur">
      <div className="flex flex-col gap-3 px-4 py-3 lg:flex-row lg:items-center lg:justify-between lg:px-6">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 text-slate-100 lg:hidden">
            <Activity className="h-4 w-4 text-accent-cyan" aria-hidden="true" />
            <span className="text-sm font-semibold">AI-LEO Policy Simulator</span>
          </div>
          <div className="hidden lg:block">
            <h1 className="text-base font-semibold text-slate-100">
              AI-LEO Policy Simulator — Phase C8 Dashboard
            </h1>
            <p className="text-xs text-slate-400">
              SGP4 propagation · conjunction screening · policy regimes · AI triage
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-end gap-3 lg:items-center lg:justify-end">
          <ScenarioSelector scenarioId={scenarioId} onChange={onScenarioChange} />
          <div className="flex flex-col items-start gap-1 text-xs text-slate-400 lg:items-end">
            <span className="uppercase tracking-wider">Backend</span>
            <StatusBadge status={status} label={status} hint={hint} />
            {health?.version ? (
              <span className="text-[11px] text-slate-500">v{health.version}</span>
            ) : null}
          </div>
          <RunScenarioButton scenarioId={scenarioId} onCompleted={onRunCompleted} />
        </div>
      </div>
    </header>
  );
}
