import ast
import json
import os
import re
from pathlib import Path
from typing import Any

COMMON_EXTENSIONS = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".jsx": "JavaScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".cpp": "C++",
    ".c": "C",
    ".html": "HTML",
    ".css": "CSS",
    ".sh": "Shell",
}

IGNORED_DIRS = {
    ".git", ".svn", ".hg", "__pycache__", "node_modules", "venv", ".venv",
    "env", ".env", "dist", "build", "target", ".next", ".nuxt", "coverage",
    ".pytest_cache", ".ruff_cache", ".mypy_cache"
}

class AnalyzerService:
    @classmethod
    def analyze_repository(cls, repo_dir: Path) -> dict[str, Any]:
        """
        Deterministically analyzes repository directory and returns structured findings.
        """
        if not repo_dir.exists() or not repo_dir.is_dir():
            raise ValueError(f"Path does not exist: {repo_dir}")

        language_counts = {}
        all_relative_files = []
        manifest_files = []
        config_files = []
        ci_workflows = []
        
        has_docker = False
        has_compose = False
        compose_files = []
        
        # Traverse directory
        for root, dirs, files in os.walk(repo_dir):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            rel_root = Path(root).relative_to(repo_dir)

            for file in files:
                rel_path = (rel_root / file).as_posix()
                all_relative_files.append(rel_path)
                ext = Path(file).suffix.lower()

                if ext in COMMON_EXTENSIONS:
                    lang = COMMON_EXTENSIONS[ext]
                    language_counts[lang] = language_counts.get(lang, 0) + 1

                lower_file = file.lower()
                # Manifest detection
                if lower_file in (
                    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
                    "requirements.txt", "pyproject.toml", "setup.py", "pipfile", "pipfile.lock",
                    "cargo.toml", "go.mod", "gemfile", "composer.json"
                ):
                    manifest_files.append(rel_path)

                # Config files
                if lower_file.startswith(".env") or lower_file in (
                    "tsconfig.json", "vite.config.ts", "vite.config.js", "webpack.config.js",
                    "pytest.ini", "tox.ini", "setup.cfg", "ruff.toml", ".eslintrc.json"
                ):
                    config_files.append(rel_path)

                # CI detection
                if ".github/workflows" in rel_path and (lower_file.endswith(".yml") or lower_file.endswith(".yaml")):
                    ci_workflows.append(rel_path)

                # Docker detection
                if lower_file == "dockerfile" or lower_file.startswith("dockerfile."):
                    has_docker = True
                if "docker-compose" in lower_file or lower_file in ("compose.yaml", "compose.yml"):
                    has_compose = True
                    compose_files.append(rel_path)

        # Primary language
        primary_language = None
        if language_counts:
            primary_language = max(language_counts.items(), key=lambda x: x[1])[0]

        # Detailed manifest parsing
        frameworks = set()
        env_vars = set()
        services = set()
        entrypoints = []
        runtime_requirements = {}
        has_tests = False

        # Check Python manifests
        requirements_txt = repo_dir / "requirements.txt"
        if requirements_txt.exists():
            try:
                content = requirements_txt.read_text(encoding="utf-8", errors="ignore")
                for line in content.splitlines():
                    line = line.strip().lower()
                    if not line or line.startswith("#"):
                        continue
                    pkg = re.split(r"[><=~;]", line)[0].strip()
                    FRAMEWORK_MAP = {
                        "fastapi": "FastAPI", "flask": "Flask", "django": "Django",
                        "tornado": "Tornado", "aiohttp": "aiohttp", "starlette": "Starlette", "sanic": "Sanic"
                    }
                    if pkg in FRAMEWORK_MAP:
                        frameworks.add(FRAMEWORK_MAP[pkg])
                    if pkg in ("pytest", "unittest", "nose", "coverage"):
                        has_tests = True
                    if pkg in ("celery", "redis", "psycopg2", "asyncpg", "sqlalchemy", "pymongo", "mysqlclient"):
                        if "redis" in pkg:
                            services.add("Redis")
                        if "pg" in pkg or "postgres" in pkg:
                            services.add("PostgreSQL")
                        if "mongo" in pkg:
                            services.add("MongoDB")
                        if "mysql" in pkg:
                            services.add("MySQL")
            except Exception:
                pass

        pyproject_toml = repo_dir / "pyproject.toml"
        if pyproject_toml.exists():
            try:
                content = pyproject_toml.read_text(encoding="utf-8", errors="ignore")
                for fw, canonical in [("fastapi", "FastAPI"), ("flask", "Flask"), ("django", "Django"), ("starlette", "Starlette")]:
                    if fw in content.lower():
                        frameworks.add(canonical)
                if "pytest" in content.lower():
                    has_tests = True
            except Exception:
                pass

        # Check Node.js manifests
        package_json = repo_dir / "package.json"
        if package_json.exists():
            try:
                data = json.loads(package_json.read_text(encoding="utf-8", errors="ignore"))
                deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
                scripts = data.get("scripts", {})

                for fw_key, fw_name in [
                    ("react", "React"), ("vue", "Vue"), ("next", "Next.js"), ("nuxt", "Nuxt"),
                    ("express", "Express"), ("@nestjs/core", "NestJS"), ("vite", "Vite"),
                    ("fastify", "Fastify"), ("svelte", "Svelte"), ("electron", "Electron")
                ]:
                    if fw_key in deps:
                        frameworks.add(fw_name)

                if any(k in deps or k in scripts for k in ("jest", "vitest", "mocha", "cypress", "playwright")):
                    has_tests = True

                if "start" in scripts:
                    entrypoints.append(f"npm start ({scripts['start']})")
                elif "dev" in scripts:
                    entrypoints.append(f"npm run dev ({scripts['dev']})")

                if "engines" in data and isinstance(data["engines"], dict):
                    runtime_requirements["node"] = data["engines"].get("node")
            except Exception:
                pass

        # Scan for environment variables in .env.example / .env.sample / docker-compose
        for env_file_name in [".env.example", ".env.sample", ".env.template", ".env.dist", ".env"]:
            env_file = repo_dir / env_file_name
            if env_file.exists():
                try:
                    for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            var_name = line.split("=", 1)[0].strip()
                            if var_name:
                                env_vars.add(var_name)
                except Exception:
                    pass

        # Search for compose services
        for cf in compose_files:
            try:
                content = (repo_dir / cf).read_text(encoding="utf-8", errors="ignore")
                for svc in ["postgres", "redis", "mysql", "mongodb", "rabbitmq", "elasticsearch"]:
                    if svc in content.lower():
                        services.add(svc.capitalize())
            except Exception:
                pass

        # Scan Python entrypoints if Python is primary or present
        if primary_language == "Python" or "Python" in language_counts:
            for candidate in ["main.py", "app.py", "wsgi.py", "run.py", "manage.py", "server.py", "app/main.py", "src/main.py"]:
                if (repo_dir / candidate).exists():
                    entrypoints.append(candidate)

        # Internal modules analysis via Python AST
        internal_modules = cls._analyze_python_ast(repo_dir)

        # App type determination
        app_type = "Library / Module"
        if has_docker or has_compose or entrypoints:
            if any(f in frameworks for f in ["React", "Vue", "Next.js", "Vite"]):
                app_type = "Frontend Web Application"
            elif any(f in frameworks for f in ["FastAPI", "Flask", "Django", "Express", "NestJS", "Fastify"]):
                app_type = "Backend API / Web Service"
            elif "Electron" in frameworks:
                app_type = "Desktop Application"
            else:
                app_type = "Executable Application / Service"

        # Check for test directories
        if not has_tests:
            for test_dir in ["tests", "test", "__tests__", "spec"]:
                if (repo_dir / test_dir).is_dir():
                    has_tests = True
                    break

        # Architecture & Summary generation
        summary = cls._generate_summary(primary_language, app_type, list(frameworks), list(services), entrypoints)
        architecture = cls._generate_architecture_description(app_type, primary_language, list(frameworks), list(services), internal_modules)

        return {
            "summary": summary,
            "architecture_description": architecture,
            "primary_language": primary_language,
            "app_type": app_type,
            "languages": language_counts,
            "frameworks": sorted(list(frameworks)),
            "entrypoints": entrypoints,
            "manifests": manifest_files,
            "env_vars": sorted(list(env_vars)),
            "services": sorted(list(services)),
            "internal_modules": internal_modules,
            "has_docker": has_docker,
            "has_compose": has_compose,
            "has_tests": has_tests,
            "has_ci": len(ci_workflows) > 0,
            "runtime_requirements": runtime_requirements,
        }

    @classmethod
    def _analyze_python_ast(cls, repo_dir: Path, max_files: int = 50) -> list[dict[str, Any]]:
        """
        Parses Python files with AST to discover module names, imports, classes, functions.
        """
        modules = []
        parsed_count = 0

        for root, dirs, files in os.walk(repo_dir):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            for file in files:
                if file.endswith(".py"):
                    if parsed_count >= max_files:
                        break
                    full_path = Path(root) / file
                    rel_path = full_path.relative_to(repo_dir).as_posix()
                    
                    try:
                        code = full_path.read_text(encoding="utf-8", errors="ignore")
                        tree = ast.parse(code, filename=file)
                        
                        imports = []
                        classes = []
                        functions = []

                        for node in ast.iter_child_nodes(tree):
                            if isinstance(node, ast.Import):
                                for alias in node.names:
                                    imports.append(alias.name)
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    imports.append(node.module)
                            elif isinstance(node, ast.ClassDef):
                                classes.append(node.name)
                            elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                                functions.append(node.name)

                        line_count = len(code.splitlines())
                        modules.append({
                            "file_path": rel_path,
                            "name": Path(rel_path).stem,
                            "imports": sorted(list(set(imports)))[:15],
                            "classes": classes[:10],
                            "functions": functions[:15],
                            "line_count": line_count
                        })
                        parsed_count += 1
                    except Exception:
                        continue

        return modules

    @staticmethod
    def _generate_summary(primary_lang: str | None, app_type: str, frameworks: list[str], services: list[str], entrypoints: list[str]) -> str:
        parts = []
        if primary_lang:
            parts.append(f"A {primary_lang}-based {app_type.lower()}")
        else:
            parts.append(f"A {app_type.lower()}")

        if frameworks:
            parts.append(f"utilizing {', '.join(frameworks)}")
        
        if services:
            parts.append(f"with backing services ({', '.join(services)})")

        if entrypoints:
            parts.append(f"and primary entry point '{entrypoints[0]}'")

        return ". ".join([p.capitalize() for p in parts]) + "."

    @staticmethod
    def _generate_architecture_description(app_type: str, primary_lang: str | None, frameworks: list[str], services: list[str], modules: list[dict[str, Any]]) -> str:
        desc = [f"Application Category: {app_type}."]
        if primary_lang:
            desc.append(f"Core Technology: {primary_lang}.")
        if frameworks:
            desc.append(f"Framework Ecosystem: {', '.join(frameworks)}.")
        if services:
            desc.append(f"Required External Infrastructure: {', '.join(services)}.")
        if modules:
            top_modules = [m["file_path"] for m in modules[:6]]
            desc.append(f"Key Internal Modules: {', '.join(top_modules)}.")
        return " ".join(desc)
