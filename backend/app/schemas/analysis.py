from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class InternalModuleInfo(BaseModel):
    file_path: str
    name: str
    imports: list[str] = []
    classes: list[str] = []
    functions: list[str] = []
    line_count: int = 0

class AnalysisJobResponse(BaseModel):
    id: str
    repository_id: str
    status: str
    summary: Optional[str]
    architecture_description: Optional[str]
    primary_language: Optional[str]
    app_type: Optional[str]
    
    languages: dict[str, int] = {}
    frameworks: list[str] = []
    entrypoints: list[str] = []
    manifests: list[str] = []
    env_vars: list[str] = []
    services: list[str] = []
    internal_modules: list[dict[str, Any]] = []
    
    has_docker: bool = False
    has_compose: bool = False
    has_tests: bool = False
    has_ci: bool = False
    
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True
