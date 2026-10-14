import {
  Repository,
  AnalysisJob,
  SecurityAssessment,
  CompatibilityReport,
  SetupPlan,
  LaunchJob,
  FileTreeNode,
  FileContent,
  ASTFileSymbols,
  ModuleGraph,
} from '../types';

const API_BASE = '/api';

async function request<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    let errorDetail = `Request failed: ${response.status} ${response.statusText}`;
    try {
      const errJson = await response.json();
      if (errJson.detail) {
        errorDetail = typeof errJson.detail === 'string' ? errJson.detail : JSON.stringify(errJson.detail);
      }
    } catch {
      // ignore json parse error
    }
    throw new Error(errorDetail);
  }

  if (response.status === 204) {
    return null as unknown as T;
  }

  return response.json();
}

export const api = {
  // Health
  getHealth: () => request<{ status: string; app: string; version: string }>('/health'),
  getHostPreflight: () => request<CompatibilityReport['host_environment']>('/preflight'),

  // Repositories
  listRepositories: () => request<Repository[]>('/repositories'),
  getRepository: (id: string) => request<Repository>(`/repositories/${id}`),
  submitRepository: (url: string, branch?: string, forceFresh: boolean = false) =>
    request<Repository>('/repositories', {
      method: 'POST',
      body: JSON.stringify({ url, branch, force_fresh: forceFresh }),
    }),
  deleteRepository: (id: string) => request<void>(`/repositories/${id}`, { method: 'DELETE' }),

  // Intelligence & Security
  getRepositoryAnalysis: (id: string) => request<AnalysisJob>(`/repositories/${id}/analysis`),
  getRepositorySecurity: (id: string) => request<SecurityAssessment>(`/repositories/${id}/security`),

  // Compatibility & Setup
  getRepositoryCompatibility: (id: string) => request<CompatibilityReport>(`/repositories/${id}/compatibility`),
  getRepositorySetupPlan: (id: string) => request<SetupPlan>(`/repositories/${id}/setup-plan`),

  // Launch & Execution
  launchRepository: (
    id: string,
    params: {
      execution_mode: 'DOCKER' | 'HOST_PROCESS';
      approved: boolean;
      env_vars?: Record<string, string>;
      override_command?: string;
    }
  ) =>
    request<LaunchJob>(`/repositories/${id}/launch`, {
      method: 'POST',
      body: JSON.stringify({
        repository_id: id,
        ...params,
      }),
    }),
  getLaunch: (launchId: string) => request<LaunchJob>(`/launches/${launchId}`),
  terminateLaunch: (launchId: string) => request<{ terminated: boolean; launch_id: string }>(`/launches/${launchId}/terminate`, { method: 'POST' }),
  listLaunches: () => request<LaunchJob[]>('/launches'),

  // Explorer
  getFileTree: (id: string) => request<FileTreeNode>(`/repositories/${id}/explorer/tree`),
  getFileContent: (id: string, path: string) =>
    request<FileContent>(`/repositories/${id}/explorer/file?path=${encodeURIComponent(path)}`),
  getFileSymbols: (id: string, path: string) =>
    request<ASTFileSymbols>(`/repositories/${id}/explorer/symbols?path=${encodeURIComponent(path)}`),
  getModuleGraph: (id: string) => request<ModuleGraph>(`/repositories/${id}/explorer/graph`),
};
