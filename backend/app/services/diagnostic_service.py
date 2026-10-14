import re
from typing import Any

class DiagnosticService:
    @classmethod
    def diagnose_failure(cls, logs: list[str], failing_command: str | None = None) -> dict[str, Any]:
        """
        Parses logs and command context to diagnose root causes and recommend actionable remediation.
        """
        all_text = "\n".join(logs)
        cited_lines = []
        probable_cause = "UNKNOWN_STARTUP_FAILURE"
        explanation = "The application process exited prematurely or failed health checks."
        remediation_steps = ["Review standard error logs for stack traces or unhandled exceptions."]

        # 1. Port conflict
        if re.search(r"(Address already in use|errno 10048|errno 98|EADDRINUSE|already in use)", all_text, re.IGNORECASE):
            probable_cause = "PORT_ALREADY_IN_USE"
            explanation = "Another process on your computer is already listening on the requested port."
            remediation_steps = [
                "Stop the conflicting process or container using this port.",
                "Or configure a different PORT environment variable or flag in Launch settings.",
                "On Windows, check occupied ports using `netstat -ano | findstr :<port>`."
            ]
            cls._extract_matching_lines(logs, [r"already in use", r"10048", r"98", r"EADDRINUSE"], cited_lines)

        # 2. Missing dependency / module
        elif re.search(r"(ModuleNotFoundError|No module named|Cannot find module|ImportError)", all_text, re.IGNORECASE):
            probable_cause = "MISSING_DEPENDENCY"
            m = re.search(r"No module named ['\"]?([a-zA-Z0-9_.-]+)['\"]?", all_text)
            missing_mod = m.group(1) if m else "a required module"
            explanation = f"The application could not find {missing_mod}. Required dependencies were either not installed or installed into an inactive environment."
            remediation_steps = [
                f"Run the dependency installation step again: `pip install {missing_mod}` or `npm install`.",
                "Verify whether virtual environment packages are correctly linked to the runtime.",
            ]
            cls._extract_matching_lines(logs, [r"ModuleNotFoundError", r"Cannot find module", r"ImportError"], cited_lines)

        # 3. Missing environment variable / secrets
        elif re.search(r"(KeyError|pydantic_core\._pydantic_core\.ValidationError|Missing required environment|is not set)", all_text, re.IGNORECASE):
            probable_cause = "MISSING_ENVIRONMENT_VARIABLE"
            m = re.search(r"KeyError:\s*['\"]?([A-Z0-9_]+)['\"]?", all_text)
            var_name = m.group(1) if m else "a required environment variable"
            explanation = f"Application startup crashed because {var_name} was expected in `os.environ` but was not provided."
            remediation_steps = [
                f"Define {var_name} in the Launch Environment Variables configuration modal.",
                "Check `.env.example` in the repository for expected format and default values."
            ]
            cls._extract_matching_lines(logs, [r"KeyError", r"ValidationError", r"Missing required"], cited_lines)

        # 4. Database / service connection failure
        elif re.search(r"(could not connect to server|Connection refused|ECONNREFUSED|OperationalError|Is the server running)", all_text, re.IGNORECASE):
            probable_cause = "EXTERNAL_SERVICE_UNAVAILABLE"
            explanation = "The application attempted to connect to a required database (PostgreSQL/MySQL/Redis/MongoDB) that is not running or unreachable."
            remediation_steps = [
                "Ensure local database services or Docker backing containers are started.",
                "Verify host, port, and credentials in the environment variables (e.g. `DATABASE_URL` or `REDIS_URL`)."
            ]
            cls._extract_matching_lines(logs, [r"Connection refused", r"could not connect", r"ECONNREFUSED", r"OperationalError"], cited_lines)

        # 5. Docker daemon stopped
        elif re.search(r"(Cannot connect to the Docker daemon|dockerDesktopLinuxEngine|docker daemon is not running)", all_text, re.IGNORECASE):
            probable_cause = "DOCKER_DAEMON_OFFLINE"
            explanation = "Docker command failed because Docker Desktop or the Docker daemon engine is not active."
            remediation_steps = [
                "Start Docker Desktop on Windows or run `sudo systemctl start docker` on Linux.",
                "Alternatively, select 'Host Process' mode to run using your machine's installed Python/Node.js runtime."
            ]
            cls._extract_matching_lines(logs, [r"Docker daemon", r"dockerDesktopLinuxEngine"], cited_lines)

        # 6. Syntax / Code error
        elif re.search(r"(SyntaxError|IndentationError|TypeError|AttributeError)", all_text):
            probable_cause = "CODE_SYNTAX_OR_COMPATIBILITY_ERROR"
            explanation = "A fatal code exception or syntax incompatibility occurred during script loading."
            remediation_steps = [
                "Inspect the cited stack trace and verify if this repository requires a specific Python/Node version.",
                "Review open issues on the upstream repository for known compatibility bugs."
            ]
            cls._extract_matching_lines(logs, [r"SyntaxError", r"IndentationError", r"TypeError", r"AttributeError"], cited_lines)

        # Default fallback citation
        if not cited_lines:
            cited_lines = logs[-5:] if logs else ["Process exited without log output."]

        return {
            "failing_command": failing_command,
            "probable_cause": probable_cause,
            "explanation": explanation,
            "cited_logs": cited_lines[:8],
            "remediation_steps": remediation_steps,
        }

    @staticmethod
    def _extract_matching_lines(logs: list[str], patterns: list[str], target: list[str]):
        for line in logs:
            for p in patterns:
                if re.search(p, line, re.IGNORECASE) and line not in target:
                    target.append(line)
                    break
