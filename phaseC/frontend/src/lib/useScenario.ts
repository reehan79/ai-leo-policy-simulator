"use client";

import { useCallback, useEffect, useState } from "react";

import { DEFAULT_SCENARIO_ID } from "./api";

const STORAGE_KEY = "phaseC.frontend.scenarioId";

/**
 * Lightweight scenario-state hook. Stores the selected scenario id in
 * localStorage so navigating between pages keeps the user's choice without a
 * global state library.
 */
export function useScenario(): [string, (id: string) => void] {
  const [scenarioId, setScenarioId] = useState<string>(DEFAULT_SCENARIO_ID);

  useEffect(() => {
    if (typeof window === "undefined") return;
    try {
      const stored = window.localStorage.getItem(STORAGE_KEY);
      if (stored && stored.length > 0) {
        setScenarioId(stored);
      }
    } catch {
      // localStorage unavailable; keep default.
    }
  }, []);

  const setAndPersist = useCallback((id: string) => {
    setScenarioId(id);
    if (typeof window === "undefined") return;
    try {
      window.localStorage.setItem(STORAGE_KEY, id);
      window.dispatchEvent(new CustomEvent("phaseC:scenario-change", { detail: id }));
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    if (typeof window === "undefined") return;
    function handler(event: Event) {
      const detail = (event as CustomEvent<string>).detail;
      if (typeof detail === "string" && detail.length > 0) {
        setScenarioId(detail);
      }
    }
    window.addEventListener("phaseC:scenario-change", handler);
    return () => window.removeEventListener("phaseC:scenario-change", handler);
  }, []);

  return [scenarioId, setAndPersist];
}
