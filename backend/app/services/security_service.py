import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any
import requests
from app.config import settings

class SecurityService:
    @classmethod
    def evaluate_repository(cls, repo_dir: Path) -> dict[str, Any]:
        """
        Runs genuine security, license, script, and documentation assessments.
        """
        findings = []
        scanner_status = {}

        # 1. License Check
        license_type, license_status, lic_finding = cls._check_license(repo_dir)
        if lic_finding:
            findings.append(lic_finding)

        # 2. Documentation Quality
        doc_score, doc_findings = cls._check_documentation(repo_dir)
        findings.extend(doc_findings)

        # 3. Suspicious installation scripts and commands
        script_findings = cls._audit_scripts(repo_dir)
        findings.extend(script_findings)

        # 4. Dependency Vulnerabilities via OSV Scanner or OSV.dev REST API
        vuln_findings, osv_status = cls._scan_vulnerabilities(repo_dir)
        findings.extend(vuln_findings)
        scanner_status.update(osv_status)

        # 5. Determine Overall Recommendation
        has_critical = any(f["severity"] == "CRITICAL" for f in findings)
        has_high = any(f["severity"] == "HIGH" for f in findings)
        has_medium = any(f["severity"] == "MEDIUM" for f in findings)

        if has_critical or license_status == "PROPRIETARY_OR_RESTRICTIVE":
            recommendation = "NOT_RECOMMENDED"
        elif has_high or has_medium or doc_score < 40:
            recommendation = "REVIEW_BEFORE_LAUNCH"
        else:
            recommendation = "SUITABLE"

        return {
            "recommendation": recommendation,
            "license_type": license_type,
            "license_status": license_status,
            "documentation_score": round(doc_score, 1),
            "findings": findings,
            "scanner_status": scanner_status,
        }

    @staticmethod
    def _check_license(repo_dir: Path) -> tuple[str | None, str, dict[str, Any] | None]:
        license_files = ["LICENSE", "LICENSE.txt", "LICENSE.md", "LICENCE", "COPYING"]
        found_file = None
        for lf in license_files:
            candidate = repo_dir / lf
            if candidate.exists():
                found_file = candidate
                break

        if not found_file:
            finding = {
                "category": "LICENSE",
                "severity": "MEDIUM",
                "title": "No License File Detected",
                "evidence": "No standard LICENSE or COPYING file found in repository root.",
                "file_path": None,
                "line_number": None,
                "limitation": "Static root file check only; per-file headers not exhaustively parsed.",
                "recommendation": "Verify whether the repository author intends for public reuse or if it defaults to all-rights-reserved copyright."
            }
            return None, "MISSING", finding

        try:
            content = found_file.read_text(encoding="utf-8", errors="ignore").upper()
            rel_path = found_file.relative_to(repo_dir).as_posix()
            
            if "MIT LICENSE" in content or "PERMISSION IS HEREBY GRANTED, FREE OF CHARGE" in content:
                return "MIT", "PERMISSIVE", None
            elif "APACHE LICENSE, VERSION 2.0" in content:
                return "Apache-2.0", "PERMISSIVE", None
            elif "BSD" in content:
                return "BSD", "PERMISSIVE", None
            elif "AFFERO GENERAL PUBLIC LICENSE" in content or "AGPL" in content:
                return "AGPL", "RECIPROCAL_STRONG", {
                    "category": "LICENSE",
                    "severity": "LOW",
                    "title": "Strong Copyleft (AGPL) License",
                    "evidence": f"Found AGPL terms in {rel_path}.",
                    "file_path": rel_path,
                    "line_number": 1,
                    "limitation": "License text pattern match.",
                    "recommendation": "Be aware of copyleft obligations if integrating into network services."
                }
            elif "GNU GENERAL PUBLIC LICENSE" in content or "GPL" in content:
                return "GPL", "RECIPROCAL", None
            elif "PROPRIETARY" in content or "ALL RIGHTS RESERVED" in content:
                return "Proprietary", "RESTRICTIVE", {
                    "category": "LICENSE",
                    "severity": "HIGH",
                    "title": "Restrictive / Proprietary License",
                    "evidence": f"Found proprietary or all-rights-reserved notice in {rel_path}.",
                    "file_path": rel_path,
                    "line_number": 1,
                    "limitation": "Regex pattern match on license file.",
                    "recommendation": "Review commercial terms before modifying or deploying."
                }
            return "Custom / Unclassified", "CUSTOM", None
        except Exception:
            return "Unknown", "UNKNOWN", None

    @staticmethod
    def _check_documentation(repo_dir: Path) -> tuple[float, list[dict[str, Any]]]:
        findings = []
        score = 0.0

        readme_files = ["README.md", "README.rst", "README.txt", "readme.md"]
        readme_path = None
        for rf in readme_files:
            candidate = repo_dir / rf
            if candidate.exists():
                readme_path = candidate
                break

        if not readme_path:
            findings.append({
                "category": "DOCUMENTATION",
                "severity": "MEDIUM",
                "title": "Missing README Documentation",
                "evidence": "Repository contains no README file.",
                "file_path": None,
                "line_number": None,
                "limitation": "None",
                "recommendation": "Setup and usage must be inferred entirely from configuration files."
            })
            return 10.0, findings

        score += 30.0 # Base points for having README
        try:
            content = readme_path.read_text(encoding="utf-8", errors="ignore").lower()
            rel_path = readme_path.relative_to(repo_dir).as_posix()

            has_install = any(kw in content for kw in ["install", "pip install", "npm install", "setup", "getting started"])
            has_run = any(kw in content for kw in ["run", "usage", "start", "quickstart", "docker run", "docker-compose up"])
            has_prereqs = any(kw in content for kw in ["prerequisite", "requirements", "dependencies", "node version", "python 3"])
            has_env = any(kw in content for kw in ["environment variable", ".env", "api_key", "secret", "config"])

            if has_install:
                score += 20.0
            else:
                findings.append({
                    "category": "DOCUMENTATION",
                    "severity": "LOW",
                    "title": "No Installation Instructions in README",
                    "evidence": f"README in {rel_path} lacks standard installation headers.",
                    "file_path": rel_path,
                    "line_number": None,
                    "limitation": "Keyword heuristic inspection.",
                    "recommendation": "Check dependency manifests (`package.json`, `requirements.txt`) directly."
                })

            if has_run:
                score += 20.0
            else:
                findings.append({
                    "category": "DOCUMENTATION",
                    "severity": "LOW",
                    "title": "No Run / Usage Instructions in README",
                    "evidence": f"README in {rel_path} does not mention explicit execution commands.",
                    "file_path": rel_path,
                    "line_number": None,
                    "limitation": "Keyword heuristic inspection.",
                    "recommendation": "RepoRamp will derive startup commands from manifests and entry points."
                })

            if has_prereqs:
                score += 15.0
            if has_env:
                score += 15.0

        except Exception:
            score = 25.0

        return min(score, 100.0), findings

    @staticmethod
    def _audit_scripts(repo_dir: Path) -> list[dict[str, Any]]:
        findings = []

        # Audit package.json scripts
        package_json = repo_dir / "package.json"
        if package_json.exists():
            try:
                data = json.loads(package_json.read_text(encoding="utf-8", errors="ignore"))
                scripts = data.get("scripts", {})
                for script_name, cmd in scripts.items():
                    cmd_lower = cmd.lower()
                    
                    if "preinstall" in script_name or "postinstall" in script_name:
                        findings.append({
                            "category": "DANGEROUS_SCRIPT",
                            "severity": "MEDIUM",
                            "title": f"Lifecycle Hook Present: '{script_name}'",
                            "evidence": f"`package.json` specifies `{script_name}`: \"{cmd}\". Runs automatically during `npm install`.",
                            "file_path": "package.json",
                            "line_number": None,
                            "limitation": "Manifest inspection.",
                            "recommendation": "Review what this hook executes before running `npm install` without `--ignore-scripts`."
                        })

                    # Check for pipe-to-shell or destructive commands
                    if re.search(r"(curl|wget|fetch|python)\s+[^|]+\|\s*(sh|bash|zsh|iex)", cmd_lower):
                        findings.append({
                            "category": "DANGEROUS_SCRIPT",
                            "severity": "CRITICAL",
                            "title": "Remote Script Pipe Execution (curl | sh)",
                            "evidence": f"Found remote script execution pattern in script '{script_name}': \"{cmd}\".",
                            "file_path": "package.json",
                            "line_number": None,
                            "limitation": "Command string regex.",
                            "recommendation": "Do not execute this script automatically. Inspect the remote resource first."
                        })

                    if re.search(r"(powershell|pwsh).+(-enc|-encodedcommand)", cmd_lower):
                        findings.append({
                            "category": "DANGEROUS_SCRIPT",
                            "severity": "CRITICAL",
                            "title": "Obfuscated / Encoded PowerShell Execution",
                            "evidence": f"Found encoded command execution in script '{script_name}': \"{cmd}\".",
                            "file_path": "package.json",
                            "line_number": None,
                            "limitation": "Command regex inspection.",
                            "recommendation": "Do not execute this script automatically. Review decoded payload."
                        })

                    if "rm -rf /" in cmd_lower or "format c:" in cmd_lower:
                        findings.append({
                            "category": "DANGEROUS_SCRIPT",
                            "severity": "CRITICAL",
                            "title": "Destructive Filesystem Command Detected",
                            "evidence": f"Found dangerous deletion syntax in '{script_name}': \"{cmd}\".",
                            "file_path": "package.json",
                            "line_number": None,
                            "limitation": "Regex substring match.",
                            "recommendation": "Refuse automatic launch of this project."
                        })
            except Exception:
                pass

        # Audit setup.py or shell scripts
        for sh_file in repo_dir.glob("*.sh"):
            try:
                lines = sh_file.read_text(encoding="utf-8", errors="ignore").splitlines()
                for i, line in enumerate(lines, 1):
                    if re.search(r"(curl|wget)\s+[^|]+\|\s*(sh|bash)", line.lower()):
                        findings.append({
                            "category": "DANGEROUS_SCRIPT",
                            "severity": "CRITICAL",
                            "title": "Remote Script Execution in Shell Script",
                            "evidence": f"Line {i} in {sh_file.name}: `{line.strip()}`",
                            "file_path": sh_file.name,
                            "line_number": i,
                            "limitation": "Static pattern scan.",
                            "recommendation": "Inspect remote URL and avoid running untrusted shell scripts directly on host."
                        })
            except Exception:
                pass

        return findings

    @classmethod
    def _scan_vulnerabilities(cls, repo_dir: Path) -> tuple[list[dict[str, Any]], dict[str, str]]:
        """
        Runs vulnerability scanning using OSV CLI if installed, or falls back to OSV.dev REST API.
        Accurately reports scanner availability status.
        """
        findings = []
        scanner_status = {}

        # 1. Check OSV CLI
        osv_cli_path = shutil.which("osv-scanner")
        if osv_cli_path:
            scanner_status["osv_cli"] = "available"
            try:
                res = subprocess.run(
                    ["osv-scanner", "--json", "-r", str(repo_dir)],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                if res.stdout:
                    data = json.loads(res.stdout)
                    for result in data.get("results", []):
                        for pkg in result.get("packages", []):
                            pkg_name = pkg.get("package", {}).get("name", "unknown")
                            for vuln in pkg.get("vulnerabilities", []):
                                findings.append({
                                    "category": "VULNERABILITY",
                                    "severity": "HIGH",
                                    "title": f"Known Vulnerability in {pkg_name}: {vuln.get('id', 'Unknown')}",
                                    "evidence": vuln.get("summary", "No summary provided by OSV database"),
                                    "file_path": result.get("source", {}).get("path"),
                                    "line_number": None,
                                    "limitation": "OSV-Scanner local scan result.",
                                    "recommendation": f"Update {pkg_name} to a patched version."
                                })
                return findings, scanner_status
            except Exception as e:
                scanner_status["osv_cli"] = f"execution_error: {str(e)}"
        else:
            scanner_status["osv_cli"] = "not_installed"

        # 2. Fallback: OSV.dev REST API for requirements.txt / package.json
        req_file = repo_dir / "requirements.txt"
        pkg_file = repo_dir / "package.json"

        queries = []
        if req_file.exists():
            try:
                for line in req_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    m = re.match(r"^([a-zA-Z0-9_.-]+)==([0-9a-zA-Z_.-]+)", line)
                    if m:
                        queries.append({
                            "package": {"name": m.group(1), "ecosystem": "PyPI"},
                            "version": m.group(2)
                        })
            except Exception:
                pass

        if pkg_file.exists():
            try:
                pkg_data = json.loads(pkg_file.read_text(encoding="utf-8", errors="ignore"))
                for dep, ver in {**pkg_data.get("dependencies", {}), **pkg_data.get("devDependencies", {})}.items():
                    clean_ver = re.sub(r"[^0-9.]", "", ver)
                    if clean_ver:
                        queries.append({
                            "package": {"name": dep, "ecosystem": "npm"},
                            "version": clean_ver
                        })
            except Exception:
                pass

        if queries:
            try:
                # Query OSV REST API with timeout
                batch_queries = queries[:20] # Limit batch
                resp = requests.post(settings.OSV_API_URL, json={"queries": batch_queries}, timeout=8)
                if resp.status_code == 200:
                    scanner_status["osv_api"] = "available_and_checked"
                    res_data = resp.json().get("results", [])
                    for i, r in enumerate(res_data):
                        vulns = r.get("vulns", [])
                        if vulns:
                            q_pkg = batch_queries[i]["package"]["name"]
                            q_ver = batch_queries[i]["version"]
                            for v in vulns[:2]: # top 2
                                findings.append({
                                    "category": "VULNERABILITY",
                                    "severity": "HIGH",
                                    "title": f"Vulnerability {v.get('id')} in {q_pkg}@{q_ver}",
                                    "evidence": v.get("summary") or v.get("details", "")[:200],
                                    "file_path": "manifest",
                                    "line_number": None,
                                    "limitation": "Queried via official OSV.dev REST API batch endpoint.",
                                    "recommendation": f"Upgrade {q_pkg} to a patched release."
                                })
                else:
                    scanner_status["osv_api"] = f"http_status_{resp.status_code}"
            except Exception as e:
                scanner_status["osv_api"] = f"network_or_timeout_limitation ({type(e).__name__})"
        else:
            scanner_status["osv_api"] = "no_pinned_dependencies_to_query"

        return findings, scanner_status
