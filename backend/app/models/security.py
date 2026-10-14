import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Float, JSON, ForeignKey
from app.database import Base

class SecurityAssessment(Base):
    __tablename__ = "security_assessments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id = Column(String(36), ForeignKey("repositories.id"), nullable=False, index=True)
    recommendation = Column(String(64), default="SUITABLE") # SUITABLE, REVIEW_BEFORE_LAUNCH, NOT_RECOMMENDED
    license_type = Column(String(64), nullable=True)
    license_status = Column(String(64), default="PRESENT")
    documentation_score = Column(Float, default=0.0)
    
    findings = Column(JSON, default=list) # [{category, severity, title, evidence, file_path, line_number, limitation, recommendation}]
    scanner_status = Column(JSON, default=dict) # {"osv": "available" | "unavailable" | "offline", ...}
    
    created_at = Column(DateTime, default=datetime.utcnow)
