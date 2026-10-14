import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text, Enum as SQLEnum
import enum
from app.database import Base

class RepoStatus(str, enum.Enum):
    PENDING = "PENDING"
    CLONING = "CLONING"
    CLONED = "CLONED"
    ANALYZING = "ANALYZING"
    ANALYZED = "ANALYZED"
    FAILED = "FAILED"

class Repository(Base):
    __tablename__ = "repositories"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    url = Column(String(512), nullable=False, index=True)
    owner = Column(String(128), nullable=False)
    name = Column(String(128), nullable=False)
    default_branch = Column(String(128), default="main")
    current_revision = Column(String(64), nullable=True)
    local_path = Column(String(1024), nullable=True)
    status = Column(String(32), default=RepoStatus.PENDING.value)
    error_message = Column(Text, nullable=True)
    size_bytes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
