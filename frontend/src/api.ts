const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export type Application = {
  id: number;
  name: string;
  owner: string;
  description?: string;
  status: string;
  created_at: string;
};

export type Version = {
  id: number;
  app_id: number;
  version: string;
  release_notes?: string;
  artifact_url: string;
  status: string;
};

export type Environment = {
  id: number;
  name: string;
  region?: string;
  status: string;
};

export type Deployment = {
  id: number;
  app_id: number;
  version_id: number;
  environment_id: number;
  strategy: string;
  status: string;
  attempt_number: number;
  requested_by?: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
};

export type Step = {
  id: number;
  step_name: string;
  step_order: number;
  status: string;
  error_message?: string;
};

export type Health = {
  deployment_id: number;
  environment: string;
  status: string;
  checks: Array<{ name: string; value: number; threshold: number; status: string }>;
};

export type DeploymentLog = {
  id: number;
  level: string;
  message: string;
  created_at: string;
};

export type Metrics = {
  total_deployments: number;
  successful_deployments: number;
  failed_deployments: number;
  rolled_back_deployments: number;
  average_deployment_time_seconds: number;
  failure_rate: number;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed with ${response.status}`);
  }
  return response.json();
}

export const api = {
  apps: () => request<Application[]>("/apps"),
  createApp: (body: Pick<Application, "name" | "owner" | "description">) =>
    request<Application>("/apps", { method: "POST", body: JSON.stringify(body) }),
  versions: (appId: number) => request<Version[]>(`/apps/${appId}/versions`),
  createVersion: (appId: number, body: { version: string; release_notes: string; artifact_url: string }) =>
    request<Version>(`/apps/${appId}/versions`, { method: "POST", body: JSON.stringify(body) }),
  environments: () => request<Environment[]>("/environments"),
  deployments: () => request<Deployment[]>("/deployments"),
  deployment: (id: number) => request<Deployment>(`/deployments/${id}`),
  steps: (id: number) => request<Step[]>(`/deployments/${id}/steps`),
  logs: (id: number) => request<DeploymentLog[]>(`/deployments/${id}/logs`),
  health: (id: number) => request<Health>(`/deployments/${id}/health`),
  metrics: () => request<Metrics>("/metrics/deployments"),
  deploy: (body: {
    app_id: number;
    version_id: number;
    environment: string;
    strategy: string;
    requested_by: string;
    force_health_status?: string;
  }) => request<{ deployment_id: number; status: string; message: string }>("/deployments", {
    method: "POST",
    body: JSON.stringify(body),
  }),
  retry: (id: number) => request(`/deployments/${id}/retry`, { method: "POST" }),
  rollback: (id: number, rollback_to_version_id: number, reason: string) =>
    request(`/deployments/${id}/rollback`, {
      method: "POST",
      body: JSON.stringify({ rollback_to_version_id, reason, requested_by: "vibhav" }),
    }),
};
