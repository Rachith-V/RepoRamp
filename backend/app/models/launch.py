import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Boolean, Text, JSON, ForeignKey
from app.database import Base

class LaunchJob(Base):
    __tablename__ = "launch_jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id = Column(String(36), ForeignKey("repositories.id"), nullable=False, index=True)
    setup_plan_id = Column(String(36), ForeignKey("setup_plans.id"), nullable=True)
    execution_mode = Column(String(32), default="DOCKER") # DOCKER or HOST_PROCESS
    status = Column(String(32), default="PENDING") # PENDING, STARTING, RUNNING, HEALTHY, UNHEALTHY, FAILED, TERMINATED
    
    pid = Column(Integer, nullable=True)
    container_id = Column(String(128), nullable=True)
    port = Column(Integer, nullable=True)
    local_url = Column(String(256), nullable=True)
    exit_code = Column(Integer, nullable=True)
    approved_by_user = Column(Boolean, default=False)
    
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)

class LaunchLog(Base):
    __tablename__ = "launch_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    launch_job_id = Column(String(36), ForeignKey("launch_jobs.id"), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    stream = Column(String(16), default="stdout") # stdout, stderr, system
    message = Column(Text, nullable=False)

class HealthCheckResult(Base):
    __tablename__ = "health_check_results"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    launch_job_id = Column(String(36), ForeignKey("launch_jobs.id"), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String(32), default="SUCCESS") # SUCCESS, FAILED, TIMEOUT
    target_url = Column(String(256), nullable=False)
    http_status = Column(Integer, nullable=True)
    response_time_ms = Column(Integer, default=0)
    error_details = Column(Text, nullable=True)

class StartupDiagnosis(Base):
    __tablename__ = "startup_diagnoses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    launch_job_id = Column(String(36), ForeignKey("launch_jobs.id"), nullable=False, index=True)
    failing_command = Column(String(512), nullable=True)
    probable_cause = Column(String(128), nullable=False)
    explanation = Column(Text, nullable=False)
    cited_logs = Column(JSON, default=list) # lines from stdout/stderr
    remediation_steps = Column(JSON, default=list) # actionable solutions
    created_at = Column(DateTime, default=datetime.utcnow)
