import json
import re
from pathlib import Path
from typing import Any

class SetupPlanService:
    @classmethod
    def generate_setup_plan(cls, repo_dir: Path, analysis: dict[str, Any]) -> dict[str, Any]:
        """
        Synthesizes a transparent, verified setup plan with labeled commands.
        """
        primary_lang = analysis.get("primary_language")
        has_docker = analysis.get("has_docker", False)
        has_compose = analysis.get("has_compose", False)
        frameworks = analysis.get("frameworks", [])
        entrypoints = analysis.get("entrypoints", [])
        env_vars = analysis.get("env_vars", [])

        steps = []
        expected_ports = []
        expected_entrypoint = None
        failure_scenarios = []
        env_template = {var: "" for var in env_vars}
        order = 1

        # Prefer Docker if Compose or Dockerfile present
        runtime_name = "docker" if has_compose or has_docker else (
            "python_host" if primary_lang == "Python" else (
                "node_host" if primary_lang in ("JavaScript", "TypeScript") else "generic_host"
            )
        )

        # 1. Environment file preparation
        if env_vars or (repo_dir / ".env.example").exists() or (repo_dir / ".env.sample").exists():
            ex_file = ".env.example" if (repo_dir / ".env.example").exists() else ".env.sample"
            steps.append({
                "order": order,
                "category": "CONFIGURATION",
                "command": f"copy {ex_file} .env" if (repo_dir / ex_file).exists() else "touch .env",
                "description": f"Create local environment configuration file from template without overriding existing secrets.",
                "source_type": "DERIVED_FROM_CONFIG" if (repo_dir / ex_file).exists() else "INFERRED",
                "required": True,
                "is_destructive": False,
            })
            order += 1
            failure_scenarios.append("Application may crash on boot if required environment variables are left empty.")

        # 2. Python-specific steps
        if primary_lang == "Python" or (not has_compose and (repo_dir / "requirements.txt").exists()):
            # Virtualenv
            steps.append({
                "order": order,
                "category": "ENVIRONMENT",
                "command": "python -m venv .venv",
                "description": "Create an isolated Python virtual environment.",
                "source_type": "INFERRED",
                "required": True,
                "is_destructive": False,
            })
            order += 1

            # Dependency installation
            if (repo_dir / "requirements.txt").exists():
                steps.append({
                    "order": order,
                    "category": "DEPENDENCY",
                    "command": ".venv/Scripts/pip install -r requirements.txt",
                    "description": "Install Python dependencies from pinned requirements file.",
                    "source_type": "DERIVED_FROM_CONFIG",
                    "required": True,
                    "is_destructive": False,
                })
                order += 1
            elif (repo_dir / "pyproject.toml").exists():
                steps.append({
                    "order": order,
                    "category": "DEPENDENCY",
                    "command": ".venv/Scripts/pip install .",
                    "description": "Install package and dependencies defined in pyproject.toml.",
                    "source_type": "DERIVED_FROM_CONFIG",
                    "required": True,
                    "is_destructive": False,
                })
                order += 1

            # Migrations (if Django)
            if "Django" in frameworks and (repo_dir / "manage.py").exists():
                steps.append({
                    "order": order,
                    "category": "MIGRATION",
                    "command": ".venv/Scripts/python manage.py migrate",
                    "description": "Execute database migrations.",
                    "source_type": "DERIVED_FROM_CONFIG",
                    "required": True,
                    "is_destructive": False,
                })
                order += 1

            # Test command
            if analysis.get("has_tests"):
                steps.append({
                    "order": order,
                    "category": "TEST",
                    "command": ".venv/Scripts/pytest",
                    "description": "Run test suite to verify module integrity before boot.",
                    "source_type": "DERIVED_FROM_CONFIG",
                    "required": False,
                    "is_destructive": False,
                })
                order += 1

            # Startup command
            start_cmd, port = cls._derive_python_startup(repo_dir, frameworks, entrypoints)
            if start_cmd:
                steps.append({
                    "order": order,
                    "category": "STARTUP",
                    "command": start_cmd,
                    "description": f"Start the application service on port {port}.",
                    "source_type": "DERIVED_FROM_CONFIG" if entrypoints else "INFERRED",
                    "required": True,
                    "is_destructive": False,
                })
                order += 1
                expected_ports.append(port)
                expected_entrypoint = f"http://localhost:{port}"

            failure_scenarios.append(f"Port {port} may already be occupied by another local service.")

        # 3. Node.js specific steps
        elif primary_lang in ("JavaScript", "TypeScript") or (repo_dir / "package.json").exists():
            pkg_path = repo_dir / "package.json"
            scripts = {}
            if pkg_path.exists():
                try:
                    data = json.loads(pkg_path.read_text(encoding="utf-8", errors="ignore"))
                    scripts = data.get("scripts", {})
                except Exception:
                    pass

            # Dependency installation
            install_cmd = "npm install"
            if (repo_dir / "pnpm-lock.yaml").exists():
                install_cmd = "pnpm install"
            elif (repo_dir / "yarn.lock").exists():
                install_cmd = "yarn install"

            steps.append({
                "order": order,
                "category": "DEPENDENCY",
                "command": install_cmd,
                "description": "Install packages via Node package manager.",
                "source_type": "DERIVED_FROM_CONFIG",
                "required": True,
                "is_destructive": False,
            })
            order += 1

            # Tests
            if "test" in scripts:
                steps.append({
                    "order": order,
                    "category": "TEST",
                    "command": "npm test",
                    "description": "Run automated test script.",
                    "source_type": "DERIVED_FROM_CONFIG",
                    "required": False,
                    "is_destructive": False,
                })
                order += 1

            # Startup
            port = 3000
            if "Vite" in frameworks or "dev" in scripts:
                port = 5173 if "Vite" in frameworks else 3000
                steps.append({
                    "order": order,
                    "category": "STARTUP",
                    "command": "npm run dev",
                    "description": f"Launch development server on port {port}.",
                    "source_type": "EXTRACTED_FROM_DOCS" if "dev" in scripts else "DERIVED_FROM_CONFIG",
                    "required": True,
                    "is_destructive": False,
                })
            elif "start" in scripts:
                steps.append({
                    "order": order,
                    "category": "STARTUP",
                    "command": "npm start",
                    "description": f"Start production service on port {port}.",
                    "source_type": "EXTRACTED_FROM_DOCS",
                    "required": True,
                    "is_destructive": False,
                })
            order += 1
            expected_ports.append(port)
            expected_entrypoint = f"http://localhost:{port}"

            failure_scenarios.append("Node modules installation may fail if system build tools (node-gyp, python) are missing for native bindings.")

        # 4. Docker / Compose alternative
        if has_compose:
            failure_scenarios.append("Docker daemon connection error if Docker Desktop engine is not running.")
        elif has_docker:
            failure_scenarios.append("Container build error if base image cannot be pulled.")

        return {
            "runtime_name": runtime_name,
            "steps": steps,
            "env_template": env_template,
            "expected_ports": expected_ports,
            "expected_entrypoint": expected_entrypoint,
            "failure_scenarios": failure_scenarios,
        }

    @staticmethod
    def _derive_python_startup(repo_dir: Path, frameworks: list[str], entrypoints: list[str]) -> tuple[str, int]:
        port = 8000
        if "FastAPI" in frameworks:
            for candidate in ["app.main:app", "main:app", "app:app"]:
                parts = candidate.split(":")
                py_candidate = repo_dir / (parts[0].replace(".", "/") + ".py")
                if py_candidate.exists():
                    return f"uvicorn {candidate} --host 127.0.0.1 --port {port}", port
            return f"uvicorn main:app --host 127.0.0.1 --port {port}", port
        elif "Flask" in frameworks:
            port = 5000
            for candidate in ["app.py", "main.py", "run.py"]:
                if (repo_dir / candidate).exists():
                    return f"python {candidate}", port
            return "flask run --port 5000", port
        elif "Django" in frameworks and (repo_dir / "manage.py").exists():
            return "python manage.py runserver 127.0.0.1:8000", 8000
        
        # Generic python entrypoint
        if entrypoints:
            ep = entrypoints[0]
            return f"python {ep}", port
        
        return "python main.py", port
