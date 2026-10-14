from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class ToolRequirement(BaseModel):
    tool: str # python, node, docker, git
    required_version: Optional[str] = None
    detected_version: Optional[str] = None
    satisfied: bool = False
    details: str

class MissingPrereq(BaseModel):
    tool: str
    instructions: str

class CompatibilityReportResponse(BaseModel):
    id: str
    repository_id: str
    overall_compatible: bool
    host_environment: dict[str, Any] = {}
    requirements: list[dict[str, Any]] = []
    missing_prerequisites: list[dict[str, Any]] = []
    created_at: datetime

    class Config:
        from_attributes = True
