from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from typing import Optional

class RepositoryCreateRequest(BaseModel):
    url: str = Field(..., description="Public GitHub repository URL", example="https://github.com/fastapi/fastapi")
    branch: Optional[str] = Field(None, description="Specific branch or tag to clone")
    force_fresh: bool = Field(False, description="Whether to clone fresh or reuse existing clone")

class RepositoryResponse(BaseModel):
    id: str
    url: str
    owner: str
    name: str
    default_branch: str
    current_revision: Optional[str]
    local_path: Optional[str]
    status: str
    error_message: Optional[str]
    size_bytes: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
