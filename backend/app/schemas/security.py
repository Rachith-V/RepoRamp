from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class SecurityFinding(BaseModel):
    category: str # "VULNERABILITY", "DANGEROUS_SCRIPT", "LICENSE", "DOCUMENTATION", "CONFIGURATION"
    severity: str # "CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"
    title: str
    evidence: str
    file_path: Optional[str] = None
    line_number: Optional[int] = None
    limitation: Optional[str] = None # Honest disclosure if check had partial coverage
    recommendation: str

class SecurityAssessmentResponse(BaseModel):
    id: str
    repository_id: str
    recommendation: str # "SUITABLE", "REVIEW_BEFORE_LAUNCH", "NOT_RECOMMENDED"
    license_type: Optional[str]
    license_status: str
    documentation_score: float
    findings: list[dict[str, Any]] = []
    scanner_status: dict[str, str] = {}
    created_at: datetime

    class Config:
        from_attributes = True
