/**
 * Typed client for the Phase C7 FastAPI backend.
 *
 * The base URL is read from `NEXT_PUBLIC_API_BASE_URL` so it can be configured
 * per environment without code changes. All helpers throw an `ApiError` on
 * non-2xx responses, exposing both the HTTP status and the parsed `detail`
 * field so error UIs can show useful messages.
 */

import type {
  AITriageRow,
  ConjunctionEvent,
  DashboardManifest,
  FigureManifestResponse,
  HealthResponse,
  OperatorBurdenRow,
  OrbitPoint,
  PolicySummaryRow,
  RecordsPayload,
  ResultResponse,
  RunRequest,
  RunResponse,
  ScenarioListResponse,
  ScenarioSummary,
} from "./types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export const DEFAULT_SCENARIO_ID = "visual_analytics_demo_100sat";

export class ApiError extends Error {
  status: number;
  detail: string;
  url: string;

  constructor(message: string, status: number, detail: string, url: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
    this.url = url;
  }
}

interface RequestOptions {
  signal?: AbortSignal;
  method?: "GET" | "POST";
  body?: unknown;
  headers?: Record<string, string>;
  cache?: RequestCache;
}

async function apiFetch<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const url = `${API_BASE_URL}${path}`;
  const init: RequestInit = {
    method: options.method ?? "GET",
    cache: options.cache ?? "no-store",
    signal: options.signal,
    headers: {
      Accept: "application/json",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...(options.headers ?? {}),
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  };

  let response: Response;
  try {
    response = await fetch(url, init);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Network error";
    throw new ApiError(
      `Could not reach the backend at ${API_BASE_URL}. ${message}`,
      0,
      "Backend is unreachable. Is uvicorn running on 127.0.0.1:8000?",
      url,
    );
  }

  if (!response.ok) {
    let detail = response.statusText || "Request failed";
    try {
      const data = (await response.json()) as { detail?: unknown };
      if (typeof data?.detail === "string") {
        detail = data.detail;
      } else if (data?.detail !== undefined) {
        detail = JSON.stringify(data.detail);
      }
    } catch {
      // Body was not JSON; keep statusText.
    }
    throw new ApiError(
      `Request to ${path} failed (${response.status})`,
      response.status,
      detail,
      url,
    );
  }

  return (await response.json()) as T;
}

// --- Health and scenarios ---------------------------------------------------

export function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  return apiFetch<HealthResponse>("/health", { signal });
}

export function getScenarios(signal?: AbortSignal): Promise<ScenarioListResponse> {
  return apiFetch<ScenarioListResponse>("/scenarios", { signal });
}

// --- Pipeline run -----------------------------------------------------------

export function runVisualDemo(
  body: RunRequest,
  signal?: AbortSignal,
): Promise<RunResponse> {
  return apiFetch<RunResponse>("/run/visual-demo", {
    method: "POST",
    body,
    signal,
  });
}

// --- Result endpoints -------------------------------------------------------

function resultPath(scenarioId: string, slug: string): string {
  return `/results/${encodeURIComponent(scenarioId)}/${slug}`;
}

export function getScenarioSummary(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<ScenarioSummary>> {
  return apiFetch<ResultResponse<ScenarioSummary>>(
    resultPath(scenarioId, "scenario-summary"),
    { signal },
  );
}

export function getOrbitSample(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<RecordsPayload<OrbitPoint>>> {
  return apiFetch<ResultResponse<RecordsPayload<OrbitPoint>>>(
    resultPath(scenarioId, "orbit-sample"),
    { signal },
  );
}

export function getConjunctionEvents(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<RecordsPayload<ConjunctionEvent>>> {
  return apiFetch<ResultResponse<RecordsPayload<ConjunctionEvent>>>(
    resultPath(scenarioId, "conjunction-events"),
    { signal },
  );
}

export function getPolicySummary(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<RecordsPayload<PolicySummaryRow>>> {
  return apiFetch<ResultResponse<RecordsPayload<PolicySummaryRow>>>(
    resultPath(scenarioId, "policy-summary"),
    { signal },
  );
}

export function getOperatorBurden(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<RecordsPayload<OperatorBurdenRow>>> {
  return apiFetch<ResultResponse<RecordsPayload<OperatorBurdenRow>>>(
    resultPath(scenarioId, "operator-burden"),
    { signal },
  );
}

export function getAITriage(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<RecordsPayload<AITriageRow>>> {
  return apiFetch<ResultResponse<RecordsPayload<AITriageRow>>>(
    resultPath(scenarioId, "ai-triage"),
    { signal },
  );
}

export function getDashboardManifest(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<ResultResponse<DashboardManifest>> {
  return apiFetch<ResultResponse<DashboardManifest>>(
    resultPath(scenarioId, "dashboard-manifest"),
    { signal },
  );
}

export function getFigures(
  scenarioId: string,
  signal?: AbortSignal,
): Promise<FigureManifestResponse> {
  return apiFetch<FigureManifestResponse>(
    resultPath(scenarioId, "figures"),
    { signal },
  );
}
