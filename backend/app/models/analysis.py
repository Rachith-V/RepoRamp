import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, Text, JSON, ForeignKey
from app.database import Base

class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id = Column(String(36), ForeignKey("repositories.id"), nullable=False, index=True)
    status = Column(String(32), default="PENDING")
    summary = Column(Text, nullable=True)
    architecture_description = Column(Text, nullable=True)
    primary_language = Column(String(64), nullable=True)
    app_type = Column(String(64), nullable=True)
    
    languages = Column(JSON, default=dict)
    frameworks = Column(JSON, default=list)
    entrypoints = Column(JSON, default=list)
    manifests = Column(JSON, default=list)
    env_vars = Column(JSON, default=list)
    services = Column(JSON, default=list)
    internal_modules = Column(JSON, default=list)
    
    has_docker = Column(Boolean, default=False)
    has_compose = Column(Boolean, default=False)
    has_tests = Column(Boolean, default=False)
    has_ci = Column(Boolean, default=False)
    
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
