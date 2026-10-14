from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.repository import Repository
from app.services.explorer_service import ExplorerService

router = APIRouter(prefix="/repositories", tags=["Explorer"])

def get_valid_repo_dir(id: str, db: Session) -> Path:
    repo = db.query(Repository).filter(Repository.id == id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    if not repo.local_path or not Path(repo.local_path).exists():
        raise HTTPException(status_code=400, detail="Repository has not been cloned or local path is missing.")
    return Path(repo.local_path)

@router.get("/{id}/explorer/tree")
def get_file_tree(id: str, db: Session = Depends(get_db)):
    repo_dir = get_valid_repo_dir(id, db)
    return ExplorerService.get_file_tree(repo_dir)

@router.get("/{id}/explorer/file")
def get_file_content(id: str, path: str = Query(..., description="Relative path in repo"), db: Session = Depends(get_db)):
    repo_dir = get_valid_repo_dir(id, db)
    try:
        return ExplorerService.read_file_content(repo_dir, path)
    except ValueError as ve:
        raise HTTPException(status_code=403, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=404, detail=str(fnf))

@router.get("/{id}/explorer/symbols")
def get_file_symbols(id: str, path: str = Query(..., description="Relative path to Python file"), db: Session = Depends(get_db)):
    repo_dir = get_valid_repo_dir(id, db)
    try:
        return ExplorerService.extract_symbols(repo_dir, path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{id}/explorer/graph")
def get_module_graph(id: str, db: Session = Depends(get_db)):
    repo_dir = get_valid_repo_dir(id, db)
    return ExplorerService.get_module_graph(repo_dir)
