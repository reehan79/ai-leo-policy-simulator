"use client";

import { useEffect, useState } from "react";

const EVENT_NAME = "phaseC:run-completed";

/**
 * Returns a counter that increments whenever a `RunScenarioButton` reports a
 * successful run. Pages can include this value in their data-fetching effect's
 * dependency array to refetch results after the visual pipeline runs.
 */
export function useRefreshKey(): number {
  const [key, setKey] = useState<number>(0);

  useEffect(() => {
    if (typeof window === "undefined") return;
    function handler() {
      setKey((k) => k + 1);
    }
    window.addEventListener(EVENT_NAME, handler);
    return () => window.removeEventListener(EVENT_NAME, handler);
  }, []);

  return key;
}

export function emitRunCompleted(): void {
  if (typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent(EVENT_NAME));
}
