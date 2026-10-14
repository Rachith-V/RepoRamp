import os
import platform
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

class CompatibilityService:
    @classmethod
    def get_host_environment(cls) -> dict[str, Any]:
        """
        Detects operating system, CPU architecture, and available dev tools on the host.
        """
        env_info = {
            "os": platform.system(),
            "os_release": platform.release(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "python": cls._detect_tool_version("python", ["python", "--version"]),
            "node": cls._detect_tool_version("node", ["node", "--version"]),
            "npm": cls._detect_tool_version("npm", ["npm", "--version"]),
            "git": cls._detect_tool_version("git", ["git", "--version"]),
            "docker_cli": cls._detect_tool_version("docker", ["docker", "--version"]),
            "docker_daemon": cls._check_docker_daemon(),
        }
        return env_info

    @classmethod
    def check_repository_compatibility(cls, repo_analysis: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluates whether the host machine satisfies the specific requirements of the repository.
        """
        host_env = cls.get_host_environment()
        requirements = []
        missing_prereqs = []
        overall_compatible = True

        primary_lang = repo_analysis.get("primary_language")
        languages = repo_analysis.get("languages", {})
        has_docker = repo_analysis.get("has_docker", False)
        has_compose = repo_analysis.get("has_compose", False)
        runtime_reqs = repo_analysis.get("runtime_requirements", {})

        # Git is always required for local management
        git_info = host_env.get("git")
        if git_info.get("installed"):
            requirements.append({
                "tool": "git",
                "required_version": ">= 2.0",
                "detected_version": git_info.get("version"),
                "satisfied": True,
                "details": "Git CLI is available for repository operations."
            })
        else:
            overall_compatible = False
            requirements.append({
                "tool": "git",
                "required_version": ">= 2.0",
                "detected_version": None,
                "satisfied": False,
                "details": "Git CLI not detected in PATH."
            })
            missing_prereqs.append({
                "tool": "git",
                "instructions": "Install Git from https://git-scm.com/downloads and restart terminal/service."
            })

        # Python check if Python is primary or present
        if primary_lang == "Python" or "Python" in languages:
            py_info = host_env.get("python")
            if py_info.get("installed"):
                requirements.append({
                    "tool": "python",
                    "required_version": ">= 3.8",
                    "detected_version": py_info.get("version"),
                    "satisfied": True,
                    "details": f"Python runtime detected ({py_info.get('version')})."
                })
            else:
                overall_compatible = False
                requirements.append({
                    "tool": "python",
                    "required_version": ">= 3.8",
                    "detected_version": None,
                    "satisfied": False,
                    "details": "Python is required for this project but is not installed or not in PATH."
                })
                missing_prereqs.append({
                    "tool": "python",
                    "instructions": "Download and install Python 3.10+ from https://www.python.org/downloads/ and ensure 'Add to PATH' is checked."
                })

        # Node check if Node/JS/TS is primary or present
        if primary_lang in ("JavaScript", "TypeScript") or any(l in languages for l in ["JavaScript", "TypeScript"]):
            node_info = host_env.get("node")
            req_node_ver = runtime_reqs.get("node", ">= 18.0")
            if node_info.get("installed"):
                requirements.append({
                    "tool": "node",
                    "required_version": req_node_ver,
                    "detected_version": node_info.get("version"),
                    "satisfied": True,
                    "details": f"Node.js runtime detected ({node_info.get('version')})."
                })
            else:
                overall_compatible = False
                requirements.append({
                    "tool": "node",
                    "required_version": req_node_ver,
                    "detected_version": None,
                    "satisfied": False,
                    "details": "Node.js is required to install dependencies and run this project."
                })
                missing_prereqs.append({
                    "tool": "node",
                    "instructions": "Install Node.js (LTS recommended) from https://nodejs.org/"
                })

        # Docker check if repository provides Dockerfile or Docker Compose
        if has_docker or has_compose:
            docker_cli = host_env.get("docker_cli")
            daemon_active = host_env.get("docker_daemon", False)
            
            if docker_cli.get("installed") and daemon_active:
                requirements.append({
                    "tool": "docker",
                    "required_version": "Engine >= 20.10",
                    "detected_version": docker_cli.get("version"),
                    "satisfied": True,
                    "details": "Docker CLI is present and the Docker daemon is running."
                })
            elif docker_cli.get("installed") and not daemon_active:
                requirements.append({
                    "tool": "docker",
                    "required_version": "Engine >= 20.10",
                    "detected_version": f"{docker_cli.get('version')} (daemon stopped)",
                    "satisfied": False,
                    "details": "Docker CLI is installed, but the Docker daemon is not active. Containerized launch will be unavailable until Docker Desktop/Engine is started."
                })
                missing_prereqs.append({
                    "tool": "docker",
                    "instructions": "Start Docker Desktop or start the Docker daemon (`sudo systemctl start docker` on Linux) to enable container execution."
                })
            else:
                requirements.append({
                    "tool": "docker",
                    "required_version": "Engine >= 20.10",
                    "detected_version": None,
                    "satisfied": False,
                    "details": "Docker is optional or recommended for this repository, but not found in PATH."
                })
                missing_prereqs.append({
                    "tool": "docker",
                    "instructions": "Install Docker Desktop from https://www.docker.com/products/docker-desktop/ for isolated execution."
                })

        return {
            "overall_compatible": overall_compatible,
            "host_environment": host_env,
            "requirements": requirements,
            "missing_prerequisites": missing_prereqs,
        }

    @staticmethod
    def _detect_tool_version(tool_name: str, command: list[str]) -> dict[str, Any]:
        path = shutil.which(tool_name)
        if not path:
            return {"installed": False, "version": None, "path": None}
        try:
            res = subprocess.run(command, capture_output=True, text=True, timeout=5)
            output = res.stdout.strip() or res.stderr.strip()
            # extract version string
            m = re.search(r"(\d+\.\d+(?:\.\d+)?)", output)
            ver = m.group(1) if m else output.split("\n")[0][:40]
            return {"installed": True, "version": ver, "path": path}
        except Exception:
            return {"installed": True, "version": "unknown", "path": path}

    @staticmethod
    def _check_docker_daemon() -> bool:
        if not shutil.which("docker"):
            return False
        try:
            res = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=4)
            return res.returncode == 0
        except Exception:
            return False
