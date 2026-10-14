# RepoRamp — Implementation Plan & Verification Matrix

RepoRamp transforms unfamiliar GitHub repositories into understandable, evaluated, and safely runnable local applications.

## Core User Journey
**Paste GitHub URL → Analyze → Evaluate → Check Compatibility → Review Setup Plan → Approve Execution → Launch → Verify**

---

## Phase Checklist & Status

### Phase 1 — Application Foundation (STATUS: COMPLETED & VERIFIED)
- [x] Workspace and tooling verification (Python 3.12, Node 22, Git 2.53, Docker CLI)
- [x] Backend FastAPI foundation:
  - [x] App entrypoint, CORS, exception handlers, structured logging (`backend/app/main.py`)
  - [x] SQLite database via SQLAlchemy (`backend/app/database.py`)
  - [x] Health-check endpoint (`/api/health`)
  - [x] Repository models (Repository, AnalysisJob, Finding, CompatibilityReport, SetupPlan, LaunchJob, LaunchLog, HealthCheckResult, StartupDiagnosis)
  - [x] Typed Pydantic schemas and response contracts (`backend/app/schemas/`)
  - [x] Automated backend test suite setup with pytest (24 passing automated tests)
- [x] Frontend React + TypeScript foundation:
  - [x] Modern, restrained developer UI layout (Sidebar, Header, Main views)
  - [x] API client with typed fetch methods and error propagation (`frontend/src/services/api.ts`)
  - [x] Navigation tabs: Overview, Analyze Repository, My Repositories, Launch History, Settings, Repository Dossier

### Phase 2 — GitHub Repository Ingestion (STATUS: COMPLETED & VERIFIED)
- [x] URL validation, normalization, and sanitization (`GitService.validate_and_parse_url`)
  - Rejects non-HTTPS schemes, non-GitHub domains, and shell injection tokens
- [x] Managed workspace directory isolation (`workspaces/<owner>_<name>_<branch>`)
- [x] Git clone service with shallow depth (`--depth 1`), timeout management, and size checking (`GitService.clone_or_update`)
- [x] Asynchronous analysis job queue via FastAPI BackgroundTasks
- [x] Repository metadata persistence in SQLite

### Phase 3 — Deterministic Repository Intelligence Engine (STATUS: COMPLETED & VERIFIED)
- [x] Primary language detection and distribution counts (`AnalyzerService.analyze_repository`)
- [x] Framework and application type detection (FastAPI, Flask, Django, Express, React, Vite, NestJS, etc.)
- [x] Real manifest inspection (`package.json`, `requirements.txt`, `pyproject.toml`, Dockerfiles, CI workflows)
- [x] Entrypoint and startup command extraction
- [x] Scanned environment variable keys without exposing values
- [x] Python AST parsing for imports, internal module relationships, and top-level functions/classes
- [x] Clear separation between confirmed findings and heuristic inferences

### Phase 4 — Suitability and Security Assessment (STATUS: COMPLETED & VERIFIED)
- [x] License detection and classification (MIT, Apache-2.0, BSD, AGPL, GPL, Proprietary, Missing)
- [x] Dependency vulnerability scanner integration:
  - OSV-Scanner CLI check
  - Fallback to official OSV.dev REST API batch endpoint
  - Visible distinction between scanner limitations and clean results
- [x] Dangerous script heuristic audit (remote pipe to shell, obfuscated powershell, lifecycle preinstall hooks)
- [x] Setup documentation quality score (0-100 gauge checking install instructions, quickstart, prereqs, env)
- [x] 3-tier recommendation categorizer:
  1. *Suitable to try*
  2. *Review issues before launching*
  3. *Not recommended for automatic launch*

### Phase 5 — Environment Compatibility & Setup Guide (STATUS: COMPLETED & VERIFIED)
- [x] Transparent host preflight checks (OS, CPU arch, Python version, Node.js version, Git, Docker daemon status)
- [x] Target repository requirement matching against detected host runtimes
- [x] Setup plan generator with explicit command categorizations:
  - `EXTRACTED_FROM_DOCS`
  - `DERIVED_FROM_CONFIG`
  - `INFERRED`
  - `TESTED`
- [x] Expected ports, entrypoint URLs, and potential failure scenarios

### Phase 6 — Controlled Local Launch & Execution Manager (STATUS: COMPLETED & VERIFIED)
- [x] Explicit user approval gate with permission verification and directory authorization
- [x] Execution Manager:
  - Subprocess execution within designated workspace directory
  - Strict policy check against destructive commands (`rm -rf /`, formatting, forkbombs)
  - Process cancellation, termination, and orphan cleanup
- [x] Real-time log capture and streaming (stdout, stderr, system streams recorded in SQLite)
- [x] Automatic post-launch health check (HTTP status, port polling, response latency)
- [x] Launch history and metrics persistence

### Phase 7 — Startup Diagnosis Engine (STATUS: COMPLETED & VERIFIED)
- [x] Failed command identification and stderr/stdout parser
- [x] Probable cause classifier:
  - `PORT_ALREADY_IN_USE`
  - `MISSING_DEPENDENCY`
  - `MISSING_ENVIRONMENT_VARIABLE`
  - `EXTERNAL_SERVICE_UNAVAILABLE`
  - `DOCKER_DAEMON_OFFLINE`
  - `CODE_SYNTAX_OR_COMPATIBILITY_ERROR`
- [x] Supporting log line citations with error highlighting
- [x] Specific actionable remediation suggestions linked to configuration or logs

### Phase 8 — Codebase Explorer (STATUS: COMPLETED & VERIFIED)
- [x] Interactive hierarchical project directory tree
- [x] Safe source code viewer with line numbers and path traversal protection
- [x] AST symbol navigation for Python (classes, methods, functions, docstrings, line numbers)
- [x] Module dependency map highlighting internal project connections
