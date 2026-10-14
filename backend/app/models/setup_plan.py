import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, JSON, ForeignKey, Text
from app.database import Base

class SetupPlan(Base):
    __tablename__ = "setup_plans"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    repository_id = Column(String(36), ForeignKey("repositories.id"), nullable=False, index=True)
    runtime_name = Column(String(64), default="docker") # docker, python_host, node_host
    
    # steps: [{order: int, category: str, command: str, description: str, source_type: str, required: bool, is_destructive: bool}]
    steps = Column(JSON, default=list)
    env_template = Column(JSON, default=dict) # key-value pairs needed by the app
    expected_ports = Column(JSON, default=list) # e.g. [8000, 3000]
    expected_entrypoint = Column(String(256), nullable=True)
    failure_scenarios = Column(JSON, default=list) # common pitfalls to watch out for
    
    created_at = Column(DateTime, default=datetime.utcnow)
