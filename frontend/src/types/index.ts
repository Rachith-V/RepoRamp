export type RepoStatus = 'PENDING' | 'CLONING' | 'CLONED' | 'ANALYZING' | 'ANALYZED' | 'FAILED';

export interface Repository {
  id: string;
  url: string;
  owner: string;
  name: string;
  default_branch: string;
  current_revision: string | null;
  local_path: string | null;
  status: RepoStatus;
  error_message: string | null;
  size_bytes: number;
  created_at: string;
  updated_at: string;
}

export interface InternalModule {
  file_path: string;
  name: string;
  imports: string[];
  classes: string[];
  functions: string[];
  line_count: number;
}

export interface AnalysisJob {
  id: string;
  repository_id: string;
  status: string;
  summary: string | null;
  architecture_description: string | null;
  primary_language: string | null;
  app_type: string | null;
  languages: Record<string, number>;
  frameworks: string[];
  entrypoints: string[];
  manifests: string[];
  env_vars: string[];
  services: string[];
  internal_modules: InternalModule[];
  has_docker: boolean;
  has_compose: boolean;
  has_tests: boolean;
  has_ci: boolean;
  error_message: string | null;
  created_at: string;
  completed_at: string | null;
}

export interface SecurityFinding {
  category: 'VULNERABILITY' | 'DANGEROUS_SCRIPT' | 'LICENSE' | 'DOCUMENTATION' | 'CONFIGURATION';
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO';
  title: string;
  evidence: string;
  file_path: string | null;
  line_number: number | null;
  limitation: string | null;
  recommendation: string;
}

export interface SecurityAssessment {
  id: string;
  repository_id: string;
  recommendation: 'SUITABLE' | 'REVIEW_BEFORE_LAUNCH' | 'NOT_RECOMMENDED';
  license_type: string | null;
  license_status: string;
  documentation_score: number;
  findings: SecurityFinding[];
  scanner_status: Record<string, string>;
  created_at: string;
}

export interface ToolRequirement {
  tool: string;
  required_version: string | null;
  detected_version: string | null;
  satisfied: boolean;
  details: string;
}

export interface MissingPrereq {
  tool: string;
  instructions: string;
}

export interface CompatibilityReport {
  id: string;
  repository_id: string;
  overall_compatible: boolean;
  host_environment: {
    os: string;
    os_release: string;
    architecture: string;
    python: { installed: boolean; version: string | null; path: string | null };
    node: { installed: boolean; version: string | null; path: string | null };
    git: { installed: boolean; version: string | null; path: string | null };
    docker_cli: { installed: boolean; version: string | null; path: string | null };
    docker_daemon: boolean;
  };
  requirements: ToolRequirement[];
  missing_prerequisites: MissingPrereq[];
  created_at: string;
}

export interface PlanStep {
  order: number;
  category: 'PREREQUISITE' | 'ENVIRONMENT' | 'DEPENDENCY' | 'CONFIGURATION' | 'MIGRATION' | 'STARTUP' | 'TEST';
  command: string;
  description: string;
  source_type: 'EXTRACTED_FROM_DOCS' | 'DERIVED_FROM_CONFIG' | 'INFERRED' | 'TESTED';
  required: boolean;
  is_destructive: boolean;
}

export interface SetupPlan {
  id: string;
  repository_id: string;
  runtime_name: string;
  steps: PlanStep[];
  env_template: Record<string, string>;
  expected_ports: number[];
  expected_entrypoint: string | null;
  failure_scenarios: string[];
  created_at: string;
}

export interface LaunchLog {
  id: string;
  launch_job_id: string;
  timestamp: string;
  stream: 'stdout' | 'stderr' | 'system';
  message: string;
}

export interface HealthCheckResult {
  id: string;
  launch_job_id: string;
  timestamp: string;
  status: 'SUCCESS' | 'FAILED' | 'TIMEOUT';
  target_url: string;
  http_status: number | null;
  response_time_ms: number;
  error_details: string | null;
}

export interface StartupDiagnosis {
  id: string;
  launch_job_id: string;
  failing_command: string | null;
  probable_cause: string;
  explanation: string;
  cited_logs: string[];
  remediation_steps: string[];
  created_at: string;
}

export interface LaunchJob {
  id: string;
  repository_id: string;
  setup_plan_id: string | null;
  execution_mode: 'DOCKER' | 'HOST_PROCESS';
  status: 'PENDING' | 'STARTING' | 'RUNNING' | 'HEALTHY' | 'UNHEALTHY' | 'FAILED' | 'TERMINATED';
  pid: number | null;
  container_id: string | null;
  port: number | null;
  local_url: string | null;
  exit_code: number | null;
  approved_by_user: boolean;
  started_at: string;
  ended_at: string | null;
  logs: LaunchLog[];
  health_checks: HealthCheckResult[];
  diagnosis: StartupDiagnosis | null;
}

export interface FileTreeNode {
  name: string;
  path: string;
  type: 'file' | 'directory';
  size?: number;
  extension?: string;
  children?: FileTreeNode[];
}

export interface FileContent {
  path: string;
  size: number;
  truncated: boolean;
  content: string;
  lines_count: number;
}

export interface ASTSymbolItem {
  name: string;
  type: 'class' | 'function';
  line: number;
  methods?: string[];
  docstring?: string | null;
}

export interface ASTFileSymbols {
  path: string;
  language: string;
  symbols: ASTSymbolItem[];
  imports: { name: string; line: number }[];
}

export interface ModuleGraph {
  nodes: { id: string; label: string; module: string }[];
  edges: { source: string; target: string }[];
}
