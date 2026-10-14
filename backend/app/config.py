import os
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE_DIR = BASE_DIR.parent / "workspaces"

class Settings(BaseSettings):
    PROJECT_NAME: str = "RepoRamp"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api"
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'reporamp.db'}")
    WORKSPACE_DIR: Path = Path(os.getenv("WORKSPACE_DIR", str(DEFAULT_WORKSPACE_DIR)))
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173", "*"]
    
    # Safety and limits
    MAX_REPO_SIZE_MB: int = 250
    DEFAULT_TIMEOUT_SECONDS: int = 120
    GIT_CLONE_TIMEOUT_SECONDS: int = 90
    HEALTH_CHECK_TIMEOUT_SECONDS: int = 30
    
    # Feature flags
    ALLOW_HOST_EXECUTION: bool = True
    ALLOW_DOCKER_EXECUTION: bool = True
    OSV_API_URL: str = "https://api.osv.dev/v1/querybatch"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
settings.WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
