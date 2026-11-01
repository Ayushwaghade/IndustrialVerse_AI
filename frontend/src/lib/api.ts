import axios from "axios";

// ─── Axios instance ─────────────────────────────────────────────────────────────
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const api = axios.create({ baseURL: API_BASE, timeout: 120000 });

// Attach JWT Bearer token to all outgoing requests
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("industrialverse_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// ─── Authentication Types ───────────────────────────────────────────────────────
export interface UserProfile {
  id: number;
  username: string;
  email?: string;
  full_name?: string;
  created_at?: string;
}

export interface AuthResponse {
  message: string;
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface RegisterPayload {
  username: string;
  password: string;
  email?: string;
  full_name?: string;
}

// ─── Types ──────────────────────────────────────────────────────────────────────
export interface ParameterSpec {
  unit: string;
  rated: number;
  max: number;
  min: number;
}

export interface Machine {
  id?: number;
  machine_id: string;
  machine_name: string;
  machine_type: string;
  manufacturer?: string;
  model_number?: string;
  installation_date?: string;
  location?: string;
  notes?: string;
  rated_parameters: Record<string, ParameterSpec>;
  status?: string;
  created_at?: string;
}

export interface RegisterMachinePayload {
  machine_name: string;
  machine_type: string;
  machine_id?: string;
  manufacturer?: string;
  model_number?: string;
  installation_date?: string;
  location?: string;
  notes?: string;
  rated_parameters: Record<string, ParameterSpec>;
}

export interface AnnotatedReading {
  value: number;
  unit: string;
  rated: number;
  max: number;
  min: number;
  status: "NORMAL" | "WARNING" | "CRITICAL";
  deviation?: string;
  summary?: string;
  deviation_pct?: number;
}

export interface UploadLogResponse {
  message: string;
  session_id: string;
  machine_id: string;
  machine_name: string;
  filename: string;
  calculated_health_score: number;
  annotated_readings: Record<string, AnnotatedReading>;
  ready_for_diagnosis: boolean;
}

export interface DiagnosisResult {
  machine_id: string;
  machine_name: string;
  machine_type: string;
  health_score?: number;
  timestamp?: string;
  llm_provider?: "gemini" | "nvidia" | string;
  model_name?: string;
  failure_prediction: {
    failure_probability: number;
    failure_risk_level: string;
    estimated_days_to_failure: number;
    primary_failure_mode: string;
    secondary_failure_modes?: string[];
    confidence_score: number;
    health_score?: number;
    model_used?: string;
    recommendation_summary?: string;
    component_risks: Array<{
      component: string;
      risk_score: number;
      primary_issue?: string;
      reason?: string;
    }>;
    sensor_anomalies: Array<{
      sensor: string;
      current_value: string | number;
      rated_value?: string | number;
      status: string;
      deviation?: string;
    }>;
    failure_indicators?: string[];
    ai_explanation: string;
  };
  root_cause_analysis: {
    primary_root_cause: string;
    cause_category: string;
    model_used?: string;
    contributing_factors: Array<{
      factor: string;
      impact: string;
      description: string;
    }>;
    causal_chain: Array<{
      step: number;
      event?: string;
      description?: string;
      consequence?: string;
    }>;
    fault_tree?: {
      top_event: string;
      branches: Array<{
        cause?: string;
        event?: string;
        sub_causes?: string[];
      }>;
    };
    corrective_actions?: Array<{
      action: string;
      priority: string;
      timeline: string;
    }>;
    preventive_measures?: string[];
    remediation_recommendations?: string[];
    rca_narrative?: string;
  };
  maintenance_plan: {
    maintenance_urgency: string;
    recommended_maintenance_date?: string;
    maintenance_type: string;
    model_used?: string;
    shutdown_required?: boolean;
    estimated_downtime_hours: number;
    maintenance_window: string;
    tasks: Array<{
      task_id: string;
      description: string;
      priority: string;
      duration_hours: number;
      duration?: number;
      skill_required: string;
      parts_needed?: string[];
      procedure?: string | string[];
    }>;
    inspection_checklist: string[];
    safety_precautions: string[];
    tools_required?: string[];
    post_maintenance_tests?: string[];
    maintenance_narrative?: string;
    plan_narrative?: string;
  };
  cost_analysis: {
    immediate_repair_cost: number;
    preventive_maintenance_cost?: number;
    failure_replacement_cost: number;
    downtime_cost_per_hour: number;
    estimated_downtime_hours?: number;
    total_downtime_cost?: number;
    production_loss_estimate?: number;
    roi_of_preventive_maintenance: string;
    model_used?: string;
    cost_comparison: {
      fix_now: number;
      fix_later: number;
      savings_by_acting_now: number;
    };
    cost_breakdown: Array<{
      category: string;
      amount: number;
      percentage?: number;
    }>;
    financial_risk_level?: string;
    cost_narrative: string;
  };
}

// ─── Machine Registry Endpoints ────────────────────────────────────────────────
export const getMachines = () => api.get<Machine[]>("/api/machines");

export const registerMachine = (payload: RegisterMachinePayload) =>
  api.post<{ message: string; machine_id: string; machine_name: string }>("/api/machines", payload);

export const getMachine = (machineId: string) =>
  api.get<Machine>(`/api/machines/${encodeURIComponent(machineId)}`);

export const updateMachine = (machineId: string, data: Partial<RegisterMachinePayload>) =>
  api.put(`/api/machines/${encodeURIComponent(machineId)}`, data);

export const deleteMachine = (machineId: string) =>
  api.delete(`/api/machines/${encodeURIComponent(machineId)}`);

// ─── Log Upload & Spec Evaluation ─────────────────────────────────────────────
export const uploadMachineLog = (machineId: string, file: File) => {
  const fd = new FormData();
  fd.append("file", file);
  return api.post<UploadLogResponse>(
    `/api/machines/${encodeURIComponent(machineId)}/logs`,
    fd,
    { headers: { "Content-Type": "multipart/form-data" } }
  );
};

export const listMachineLogs = (machineId: string) =>
  api.get(`/api/machines/${encodeURIComponent(machineId)}/logs`);

export const getLogSession = (machineId: string, sessionId: string) =>
  api.get(`/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}`);

// ─── Sequential AI Diagnostic Pipeline ─────────────────────────────────────────
export const diagnoseLogSession = (
  machineId: string,
  sessionId: string,
  provider: "gemini" | "nvidia" = "gemini"
) =>
  api.post<DiagnosisResult>(
    `/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}/diagnose?provider=${encodeURIComponent(provider)}`
  );

export const getSavedDiagnosis = (machineId: string, sessionId: string) =>
  api.get<DiagnosisResult>(
    `/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}/diagnosis`
  );

// ─── Persistent Human-in-the-Loop (HITL) ───────────────────────────────────────
export const submitHITLCorrection = (
  machineId: string,
  sessionId: string,
  correction: string,
  agentStage = "failure_prediction"
) =>
  api.post<{ message: string; refined_diagnosis: DiagnosisResult }>(
    `/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}/hitl`,
    { correction, agent_stage: agentStage }
  );

// ─── Standalone Agents (Digital Twin, 3D Kinematics, Chat) ─────────────────────
export const runDigitalTwin = (machineId: string, sessionId: string, days = 30, healthScore?: number) => {
  const hsParam = healthScore !== undefined ? `&health_score=${healthScore}` : "";
  return api.post(
    `/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}/digital-twin?days=${days}${hsParam}`
  );
};

export const run3DSimulation = (machineId: string, sessionId: string) =>
  api.post(
    `/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}/simulation`
  );

export const chatWithMachine = (
  machineId: string,
  sessionId: string,
  message: string,
  history: Array<{ role: string; content: string }> = [],
  provider: "gemini" | "nvidia" = "gemini"
) =>
  api.post<{ response: string; machine_context?: string; sources_used?: number; pipeline_context_loaded?: boolean }>(
    `/api/machines/${encodeURIComponent(machineId)}/logs/${encodeURIComponent(sessionId)}/chat`,
    { message, history, provider }
  );

// ─── Authentication API Endpoints ───────────────────────────────────────────
export const loginUser = (payload: LoginPayload) =>
  api.post<AuthResponse>("/api/auth/login", payload);

export const registerUser = (payload: RegisterPayload) =>
  api.post<AuthResponse>("/api/auth/register", payload);

export const demoLoginUser = () =>
  api.post<AuthResponse>("/api/auth/demo-login");

export const getMe = () =>
  api.get<UserProfile>("/api/auth/me");

// ─── Backwards Compatibility Shims (for legacy components if invoked) ─────────
export const uploadPDF = (file: File) => {
  const fd = new FormData();
  fd.append("file", file);
  return api.post("/api/upload", fd, { headers: { "Content-Type": "multipart/form-data" } });
};

const agentPost = (
  endpoint: string,
  session_id: string,
  machine_id: string,
  extra: Record<string, any> = {}
) => api.post(endpoint, { session_id, machine_id, ...extra });

export const predictFailure = (s: string, m: string) => agentPost("/api/predict-failure", s, m);
export const getRootCause = (s: string, m: string) => agentPost("/api/root-cause", s, m);
export const getMaintenance = (s: string, m: string) => agentPost("/api/maintenance-plan", s, m);
export const getCostAnalysis = (s: string, m: string) => agentPost("/api/cost-analysis", s, m);
export const getDigitalTwin = (s: string, m: string, days = 30, healthScore?: number) =>
  runDigitalTwin(m, s, days, healthScore);
export const getSimulation3D = (s: string, m: string) =>
  run3DSimulation(m, s);
export const sendChat = (
  s: string,
  m: string,
  message: string,
  history: any[],
  provider: "gemini" | "nvidia" = "gemini"
) => chatWithMachine(m, s, message, history, provider);
export const refineWithHITL = (
  session_id: string,
  machine_id: string,
  agent_type: string,
  previous_response: Record<string, any>,
  correction: string
) =>
  submitHITLCorrection(machine_id, session_id, correction, agent_type);

export default api;
