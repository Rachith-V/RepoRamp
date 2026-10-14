from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime

class LaunchRequest(BaseModel):
    repository_id: str
    setup_plan_id: Optional[str] = None
    execution_mode: str = Field("DOCKER", description="'DOCKER' or 'HOST_PROCESS'")
    approved: bool = Field(..., description="Explicit user approval required to run commands")
    env_vars: dict[str, str] = Field(default_factory=dict, description="User provided or approved env values")
    override_command: Optional[str] = None

class LaunchLogResponse(BaseModel):
    id: str
    launch_job_id: str
    timestamp: datetime
    stream: str
    message: str

    class Config:
        from_attributes = True

class HealthCheckResponse(BaseModel):
    id: str
    launch_job_id: str
    timestamp: datetime
    status: str
    target_url: str
    http_status: Optional[int]
    response_time_ms: int
    error_details: Optional[str]

    class Config:
        from_attributes = True

class StartupDiagnosisResponse(BaseModel):
    id: str
    launch_job_id: str
    failing_command: Optional[str]
    probable_cause: str
    explanation: str
    cited_logs: list[str] = []
    remediation_steps: list[str] = []
    created_at: datetime

    class Config:
        from_attributes = True

class LaunchJobResponse(BaseModel):
    id: str
    repository_id: str
    setup_plan_id: Optional[str]
    execution_mode: str
    status: str
    pid: Optional[int]
    container_id: Optional[str]
    port: Optional[int]
    local_url: Optional[str]
    exit_code: Optional[int]
    approved_by_user: bool
    started_at: datetime
    ended_at: Optional[datetime]
    logs: list[LaunchLogResponse] = []
    health_checks: list[HealthCheckResponse] = []
    diagnosis: Optional[StartupDiagnosisResponse] = None

    class Config:
        from_attributes = True
