import os
import re
import shlex
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any
from sqlalchemy.orm import Session

from app.config import settings
from app.models.launch import LaunchJob, LaunchLog, HealthCheckResult, StartupDiagnosis
from app.models.repository import Repository
from app.models.setup_plan import SetupPlan
from app.services.health_checker import HealthChecker
from app.services.diagnostic_service import DiagnosticService

FORBIDDEN_COMMAND_PATTERNS = [
    r"rm\s+-rf\s+/",
    r"mkfs",
    r":\(\)\s*\{",  # forkbomb
    r"format\s+[a-z]:",
    r"dd\s+if=",
    r"chmod\s+-R\s+777\s+/",
]

class ExecutionPolicyViolation(Exception):
    pass

class ExecutionManager:
    # Active process registry: launch_job_id -> subprocess.Popen
    _active_processes: dict[str, subprocess.Popen] = {}
    _lock = threading.Lock()

    @classmethod
    def validate_command_safety(cls, command: str):
        """
        Validates command against prohibited destructive patterns.
        """
        for pattern in FORBIDDEN_COMMAND_PATTERNS:
            if re.search(pattern, command, re.IGNORECASE):
                raise ExecutionPolicyViolation(
                    f"Command '{command}' was rejected by security policy (matched destructive pattern: {pattern})."
                )

    @classmethod
    def terminate_launch(cls, launch_id: str, db: Session) -> bool:
        """
        Safely stops and terminates an active launch job.
        """
        with cls._lock:
            proc = cls._active_processes.get(launch_id)
            if proc:
                try:
                    proc.terminate()
                    time.sleep(1)
                    if proc.poll() is None:
                        proc.kill()
                except Exception:
                    pass
                del cls._active_processes[launch_id]

        job = db.query(LaunchJob).filter(LaunchJob.id == launch_id).first()
        if job and job.status in ("RUNNING", "STARTING", "PENDING"):
            job.status = "TERMINATED"
            job.ended_at = datetime.utcnow()
            
            # Log termination event
            log_entry = LaunchLog(
                launch_job_id=launch_id,
                stream="system",
                message="Application process terminated by user."
            )
            db.add(log_entry)
            db.commit()
            return True
        return False

    @classmethod
    def start_launch_job(
        cls,
        launch_job_id: str,
        db_factory,
        command_override: str | None = None,
        custom_env: dict[str, str] | None = None
    ):
        """
        Starts launch asynchronously in a background thread to prevent blocking API requests.
        """
        thread = threading.Thread(
            target=cls._run_launch_lifecycle,
            args=(launch_job_id, db_factory, command_override, custom_env or {}),
            daemon=True
        )
        thread.start()

    @classmethod
    def _run_launch_lifecycle(
        cls,
        launch_job_id: str,
        db_factory,
        command_override: str | None,
        custom_env: dict[str, str]
    ):
        db = db_factory()
        job = db.query(LaunchJob).filter(LaunchJob.id == launch_job_id).first()
        if not job:
            db.close()
            return

        repo = db.query(Repository).filter(Repository.id == job.repository_id).first()
        plan = db.query(SetupPlan).filter(SetupPlan.id == job.setup_plan_id).first() if job.setup_plan_id else None

        if not repo or not repo.local_path or not Path(repo.local_path).exists():
            job.status = "FAILED"
            job.ended_at = datetime.utcnow()
            db.add(LaunchLog(launch_job_id=job.id, stream="system", message="Repository local path not found or missing."))
            db.commit()
            db.close()
            return

        workspace_dir = Path(repo.local_path)
        job.status = "STARTING"
        db.commit()

        # Determine startup command
        target_command = command_override
        if not target_command and plan:
            # Find the STARTUP step
            for step in plan.steps:
                if step.get("category") == "STARTUP":
                    target_command = step.get("command")
                    break

        if not target_command:
            target_command = "python main.py" if (workspace_dir / "main.py").exists() else "npm start"

        try:
            cls.validate_command_safety(target_command)
        except ExecutionPolicyViolation as e:
            job.status = "FAILED"
            job.ended_at = datetime.utcnow()
            db.add(LaunchLog(launch_job_id=job.id, stream="system", message=str(e)))
            db.commit()
            db.close()
            return

        cls._record_log(db, job.id, "system", f"Starting application in managed workspace: {workspace_dir}")
        cls._record_log(db, job.id, "system", f"Executing approved command: {target_command}")

        # Prepare isolated environment
        proc_env = os.environ.copy()
        proc_env.update(custom_env)

        # Launch subprocess
        collected_logs = []
        try:
            # We use shell=True on Windows for command dispatching, but arguments are validated
            proc = subprocess.Popen(
                target_command,
                cwd=str(workspace_dir),
                shell=True,
                env=proc_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            with cls._lock:
                cls._active_processes[job.id] = proc

            job.pid = proc.pid
            job.status = "RUNNING"
            db.commit()

            # Stream logs in reader threads
            def stream_pipe(pipe, stream_name):
                try:
                    for line in iter(pipe.readline, ''):
                        if not line:
                            break
                        clean_line = line.rstrip()
                        collected_logs.append(clean_line)
                        with db_factory() as thread_db:
                            cls._record_log(thread_db, job.id, stream_name, clean_line)
                except Exception:
                    pass
                finally:
                    pipe.close()

            t_stdout = threading.Thread(target=stream_pipe, args=(proc.stdout, "stdout"), daemon=True)
            t_stderr = threading.Thread(target=stream_pipe, args=(proc.stderr, "stderr"), daemon=True)
            t_stdout.start()
            t_stderr.start()

            # Perform health check if local_url or port configured
            time.sleep(3) # Initial warmup period
            check_url = job.local_url or (plan.expected_entrypoint if plan else None) or "http://localhost:8000"
            job.local_url = check_url

            if proc.poll() is None:
                # Process is still running, check HTTP health
                cls._record_log(db, job.id, "system", f"Initiating health check on {check_url}...")
                health_result = HealthChecker.check_http_health(check_url, timeout_seconds=15)
                
                # Record HealthCheckResult
                db_health = HealthCheckResult(
                    launch_job_id=job.id,
                    status=health_result["status"],
                    target_url=health_result["target_url"],
                    http_status=health_result["http_status"],
                    response_time_ms=health_result["response_time_ms"],
                    error_details=health_result["error_details"]
                )
                db.add(db_health)

                if health_result["status"] == "SUCCESS":
                    job.status = "HEALTHY"
                    cls._record_log(db, job.id, "system", f"Health check PASSED: Server returned HTTP {health_result['http_status']}.")
                else:
                    # Healthy process might be listening on another port or console app
                    cls._record_log(db, job.id, "system", f"Health check warning: {health_result['error_details']}. Process is running.")
                db.commit()
            else:
                # Process already terminated
                exit_code = proc.poll()
                job.exit_code = exit_code
                job.status = "FAILED"
                job.ended_at = datetime.utcnow()
                cls._record_log(db, job.id, "system", f"Process exited prematurely with returncode {exit_code}.")
                
                # Perform Startup Diagnosis
                diag_data = DiagnosticService.diagnose_failure(collected_logs, target_command)
                diag = StartupDiagnosis(
                    launch_job_id=job.id,
                    failing_command=target_command,
                    probable_cause=diag_data["probable_cause"],
                    explanation=diag_data["explanation"],
                    cited_logs=diag_data["cited_logs"],
                    remediation_steps=diag_data["remediation_steps"]
                )
                db.add(diag)
                db.commit()

        except Exception as e:
            job.status = "FAILED"
            job.ended_at = datetime.utcnow()
            cls._record_log(db, job.id, "system", f"Execution error: {str(e)}")
            db.commit()
        finally:
            db.close()

    @staticmethod
    def _record_log(db: Session, job_id: str, stream: str, msg: str):
        try:
            entry = LaunchLog(
                launch_job_id=job_id,
                stream=stream,
                message=msg
            )
            db.add(entry)
            db.commit()
        except Exception:
            pass
