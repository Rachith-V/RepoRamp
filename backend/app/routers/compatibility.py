from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.compatibility import CompatibilityReport
from app.models.setup_plan import SetupPlan
from app.schemas.compatibility import CompatibilityReportResponse
from app.schemas.setup_plan import SetupPlanResponse
from app.services.compatibility_service import CompatibilityService

router = APIRouter(tags=["Compatibility & Setup"])

@router.get("/preflight")
def get_host_preflight():
    return CompatibilityService.get_host_environment()

@router.get("/repositories/{id}/compatibility", response_model=CompatibilityReportResponse)
def get_repository_compatibility(id: str, db: Session = Depends(get_db)):
    report = db.query(CompatibilityReport).filter(CompatibilityReport.repository_id == id).order_by(CompatibilityReport.created_at.desc()).first()
    if not report:
        raise HTTPException(status_code=404, detail="Compatibility report not found.")
    return report

@router.get("/repositories/{id}/setup-plan", response_model=SetupPlanResponse)
def get_repository_setup_plan(id: str, db: Session = Depends(get_db)):
    plan = db.query(SetupPlan).filter(SetupPlan.repository_id == id).order_by(SetupPlan.created_at.desc()).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Setup plan not found.")
    return plan
