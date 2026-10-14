from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class PlanStep(BaseModel):
    order: int
    category: str # "PREREQUISITE", "ENVIRONMENT", "DEPENDENCY", "CONFIGURATION", "MIGRATION", "STARTUP", "TEST"
    command: str
    description: str
    source_type: str # "EXTRACTED_FROM_DOCS", "DERIVED_FROM_CONFIG", "INFERRED", "TESTED"
    required: bool = True
    is_destructive: bool = False

class SetupPlanResponse(BaseModel):
    id: str
    repository_id: str
    runtime_name: str
    steps: list[dict[str, Any]] = []
    env_template: dict[str, str] = {}
    expected_ports: list[int] = []
    expected_entrypoint: Optional[str] = None
    failure_scenarios: list[str] = []
    created_at: datetime

    class Config:
        from_attributes = True
