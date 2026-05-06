/**
 * Shared TypeScript types mirroring the Phase C7 FastAPI payloads. Records use
 * `[key: string]: unknown` so additional fields exported from C6/C7 do not
 * break the dashboard if the simulator emits new columns.
 */

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  non_operational_notice?: string;
}

export interface ScenarioInfo {
  scenario_id: string;
  config_path: string;
  description: string;
  recommended_for: string;
}

export interface ScenarioListResponse {
  scenarios: ScenarioInfo[];
  default_scenario: string;
  non_operational_notice?: string;
}

export interface RunRequest {
  scenario_id: string;
  force?: boolean;
}

export interface RunResponse {
  status: string;
  scenario_id: string;
  message: string;
  runtime_seconds?: number | null;
  generated_files?: Record<string, string>;
  non_operational_notice?: string;
}

export interface ResultResponse<T> {
  scenario_id: string;
  result_type: string;
  data: T;
  source_file?: string | null;
  non_operational_notice?: string;
}

export interface FigureEntry {
  figure_id: string;
  filename: string;
  relative_path: string;
  exists: boolean;
}

export interface FigureManifestResponse {
  scenario_id: string;
  figures: FigureEntry[];
  non_operational_notice?: string;
}

export interface ScenarioSummary {
  scenario_name?: string;
  n_satellites?: number;
  n_candidate_events?: number;
  n_policy_decisions?: number;
  n_ai_dataset_rows?: number;
  target_positive_rate?: number;
  regimes?: string[];
  models?: string[];
  best_strict_model?: { experiment?: string; model?: string } | null;
  best_overall_model?: { experiment?: string; model?: string } | null;
  non_operational_notice?: string;
  [key: string]: unknown;
}

export interface OrbitPoint {
  satellite_id?: string;
  timestamp_utc?: string;
  x_km?: number;
  y_km?: number;
  z_km?: number;
  altitude_km?: number;
  operator?: string;
  [key: string]: unknown;
}

export interface ConjunctionEvent {
  event_id?: string;
  scenario_name?: string;
  timestamp_utc?: string;
  step_index?: number;
  sat_1?: string;
  sat_2?: string;
  satellite_name_1?: string;
  satellite_name_2?: string;
  operator_1?: string;
  operator_2?: string;
  miss_distance_km?: number;
  relative_velocity_km_s?: number;
  altitude_mean_km?: number;
  risk_proxy?: number;
  screening_method?: string;
  distance_threshold_km?: number;
  [key: string]: unknown;
}

export interface PolicySummaryRow {
  scenario_name?: string;
  regime?: string;
  n_events?: number;
  n_required_actions?: number;
  n_completed_actions?: number;
  n_unresolved_actions?: number;
  unresolved_action_rate?: number;
  mean_risk_proxy?: number;
  mean_residual_risk_proxy?: number;
  total_residual_risk_proxy?: number;
  mean_mitigation_effectiveness?: number;
  total_coordination_load_proxy?: number;
  mean_coordination_load_proxy?: number;
  total_penalty?: number;
  burden_share_top1?: number;
  burden_mismatch_index?: number;
  [key: string]: unknown;
}

export interface OperatorBurdenRow {
  scenario_name?: string;
  regime?: string;
  operator?: string;
  event_exposure_count?: number;
  assigned_required_actions?: number;
  completed_actions?: number;
  unresolved_actions?: number;
  burden_share?: number;
  event_exposure_share?: number;
  penalty_total?: number;
  [key: string]: unknown;
}

export interface AITriageRow {
  experiment?: string;
  model?: string;
  y_true?: number;
  y_proba?: number;
  y_pred?: number;
  threshold?: number;
  row_id?: string;
  event_id?: string;
  regime?: string;
  operator_pair?: string;
  [key: string]: unknown;
}

export interface DashboardManifest {
  generated_at_utc?: string;
  scenario_name?: string;
  files?: Record<string, string>;
  figures?: Record<string, string>;
  data_exports?: Record<string, string>;
  recommended_frontend_pages?: string[];
  non_operational_notice?: string;
  [key: string]: unknown;
}

export interface RecordsPayload<T> {
  records?: T[];
  [key: string]: unknown;
}
