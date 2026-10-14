import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, JSON, ForeignKey
from app.database import Base

class CompatibilityReport(Base):
    __tablename__ = "compatibility_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id = Column(String(36), ForeignKey("repositories.id"), nullable=False, index=True)
    overall_compatible = Column(Boolean, default=False)
    
    host_environment = Column(JSON, default=dict) # {os, arch, python, node, docker_cli, docker_daemon, git}
    requirements = Column(JSON, default=list) # [{tool, required_version, detected_version, satisfied, details}]
    missing_prerequisites = Column(JSON, default=list) # [{tool, instructions}]
    
    created_at = Column(DateTime, default=datetime.utcnow)
