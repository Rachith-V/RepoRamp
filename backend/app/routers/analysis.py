from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.analysis import AnalysisJob
from app.models.security import SecurityAssessment
from app.schemas.analysis import AnalysisJobResponse
from app.schemas.security import SecurityAssessmentResponse

router = APIRouter(prefix="/repositories", tags=["Analysis"])

@router.get("/{id}/analysis", response_model=AnalysisJobResponse)
def get_repository_analysis(id: str, db: Session = Depends(get_db)):
    job = db.query(AnalysisJob).filter(AnalysisJob.repository_id == id).order_by(AnalysisJob.created_at.desc()).first()
    if not job:
        raise HTTPException(status_code=404, detail="Analysis results not found for this repository.")
    return job

@router.get("/{id}/security", response_model=SecurityAssessmentResponse)
def get_repository_security(id: str, db: Session = Depends(get_db)):
    sec = db.query(SecurityAssessment).filter(SecurityAssessment.repository_id == id).order_by(SecurityAssessment.created_at.desc()).first()
    if not sec:
        raise HTTPException(status_code=404, detail="Security assessment not found for this repository.")
    return sec
