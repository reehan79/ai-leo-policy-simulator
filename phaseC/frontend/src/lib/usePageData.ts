"use client";

import { useEffect, useState } from "react";

import { useRefreshKey } from "./useRefreshKey";

export interface PageDataState<T> {
  data: T | null;
  error: unknown;
  loading: boolean;
}

/**
 * Run an async fetch with abort + refresh-key support. The fetcher receives an
 * `AbortSignal` so requests can be cancelled if the scenario id changes during
 * the in-flight request.
 */
export function usePageData<T>(
  fetcher: (signal: AbortSignal) => Promise<T>,
  deps: ReadonlyArray<unknown>,
): PageDataState<T> {
  const refreshKey = useRefreshKey();
  const [state, setState] = useState<PageDataState<T>>({
    data: null,
    error: null,
    loading: true,
  });

  useEffect(() => {
    const ctrl = new AbortController();
    let cancelled = false;
    setState((s) => ({ ...s, loading: true, error: null }));
    fetcher(ctrl.signal)
      .then((data) => {
        if (cancelled) return;
        setState({ data, error: null, loading: false });
      })
      .catch((err) => {
        if (cancelled) return;
        if ((err as { name?: string })?.name === "AbortError") return;
        setState({ data: null, error: err, loading: false });
      });
    return () => {
      cancelled = true;
      ctrl.abort();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, refreshKey]);

  return state;
}
