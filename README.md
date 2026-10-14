# RepoRamp 🚀

**RepoRamp** is a developer tool that transforms any unfamiliar GitHub repository into an understandable, evaluated, and locally runnable application.

RepoRamp answers five essential questions about any public GitHub repository:
1. **What does this project actually do?** — Categorization, architecture summary, detected frameworks, entrypoints, and internal module relationships.
2. **Is it maintained, suitable for my use case, and reasonably trustworthy?** — 3-tier recommendation (*Suitable to try*, *Review issues before launching*, *Not recommended for automatic launch*), license compliance audit, documentation rating, and OSV dependency vulnerability checks.
3. **Will it work on my computer?** — Host runtime preflight matrix checking Python, Node.js, Git, and Docker against repository requirements.
4. **How do I configure, install, and run it?** — Verified, step-by-step setup plan labeling every command by derivation source (*Extracted from docs*, *Derived from config*, *Inferred*, *Tested*).
5. **Can RepoRamp launch it and verify that it actually works?** — Sandboxed local launch with explicit permission gating, real-time log terminal, HTTP health checking, and startup diagnosis engine.

---

## Architecture & Technology Stack

- **Backend**: Python 3.12+, FastAPI, SQLAlchemy, SQLite, Pydantic v2, Pytest.
- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, Lucide Icons.
- **Static Intelligence Engine**: Deterministic Python AST analysis, manifest inspection (`package.json`, `requirements.txt`, `pyproject.toml`, Dockerfiles, Compose specs), and regex heuristic audit.
- **Security Scanner**: License pattern classifier, dangerous script detector (remote pipe executions, obfuscated PowerShell, lifecycle hooks), and OSV.dev REST API batch query integration.
- **Controlled Execution Manager**: Isolated workspace execution, policy enforcement against destructive commands, subprocess lifecycle management, and HTTP health check polling.
- **Startup Diagnosis**: Log classification identifying port conflicts, missing dependencies, missing environment variables, or database outages with cited line references.

---

## Project Structure

```
RepoRamp/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI application entrypoint & routing
│   │   ├── config.py                # Configuration & environment variables
│   │   ├── database.py              # SQLite & SQLAlchemy engine
│   │   ├── models/                  # Database models (Repository, Analysis, Security, Launch)
│   │   ├── schemas/                 # Pydantic request and response schemas
│   │   ├── services/
│   │   │   ├── git_service.py       # Safe URL validation, shallow clone, workspace isolation
│   │   │   ├── analyzer_service.py  # Language, manifest, framework, and Python AST analysis
│   │   │   ├── security_service.py  # License, script heuristic audit, OSV vulnerability scan
│   │   │   ├── compatibility_service.py # Host preflight & repo requirement matching
│   │   │   ├── setup_plan_service.py # Step-by-step plan synthesis with labeled sources
│   │   │   ├── execution_manager.py # Subprocess management, policy validation, log streaming
│   │   │   ├── health_checker.py   # HTTP status and port liveness verification
│   │   │   ├── diagnostic_service.py # Root-cause diagnosis & log citations
│   │   │   └── explorer_service.py  # Directory tree, code viewer, AST symbol extraction
│   │   └── routers/                 # API endpoints (/health, /repositories, /launches, /explorer)
│   ├── tests/                       # Pytest test suite (24 automated tests)
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── components/layout/       # Sidebar & Header with live runtime indicators
│   │   ├── pages/                   # Overview, Analyze, RepositoryDetail (6 tabs), MyRepos, Launches, Settings
│   │   ├── services/api.ts          # Typed API client
│   │   └── types/index.ts           # Frontend TypeScript interfaces
│   ├── package.json
│   └── vite.config.ts
├── workspaces/                      # Managed sandboxed repository directories
├── IMPLEMENTATION_PLAN.md
└── README.md
```

---

## Quick Start Instructions

### 1. Start the Backend API (FastAPI)

```bash
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The interactive OpenAPI documentation is available at:
`http://127.0.0.1:8000/docs`

Health check endpoint:
`http://127.0.0.1:8000/api/health`

### 2. Start the Frontend Application (Vite + React)

```bash
cd frontend
npm run dev
```

Open your browser to:
`http://localhost:5173`

### 3. Run Automated Tests

To run the complete automated test suite (24 tests covering unit, security, execution safety, and end-to-end integration):

```bash
cd backend
python -m pytest tests/ -v
```
