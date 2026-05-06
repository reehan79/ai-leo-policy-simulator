"use client";

import type { ReactNode } from "react";

import { useScenario } from "@/lib/useScenario";

import { Header } from "./Header";
import { NonOperationalNotice } from "./NonOperationalNotice";
import { Sidebar } from "./Sidebar";

interface Props {
  children: ReactNode;
}

export function AppShell({ children }: Props) {
  const [scenarioId, setScenarioId] = useScenario();

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex flex-1 flex-col">
        <Header
          scenarioId={scenarioId}
          onScenarioChange={setScenarioId}
          onRunCompleted={() => {
            /* Refresh propagation handled by `useRefreshKey()` events. */
          }}
        />
        <main className="flex-1 px-4 py-6 lg:px-8">
          <div className="mx-auto flex w-full max-w-7xl flex-col gap-5">
            <NonOperationalNotice />
            {children}
          </div>
        </main>
        <footer className="border-t border-space-border bg-space-950 px-4 py-3 text-xs text-slate-500 lg:px-8">
          AI-LEO Policy Simulator · Phase C8 research prototype · DOI pending ·
          Local dashboard, not for operational use.
        </footer>
      </div>
    </div>
  );
}
