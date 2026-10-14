from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models.repository import Repository
from app.models.setup_plan import SetupPlan
from app.models.launch import LaunchJob, LaunchLog, HealthCheckResult, StartupDiagnosis
from app.schemas.launch import LaunchRequest, LaunchJobResponse, LaunchLogResponse, HealthCheckResponse, StartupDiagnosisResponse
from app.services.execution_manager import ExecutionManager

router = APIRouter(tags=["Launch & Execution"])

@router.post("/repositories/{id}/launch", response_model=LaunchJobResponse, status_code=status.HTTP_201_CREATED)
def launch_repository(
    id: str,
    payload: LaunchRequest,
    db: Session = Depends(get_db)
):
    if not payload.approved:
        raise HTTPException(
            status_code=400,
            detail="Explicit user approval is required to execute repository commands on the machine."
        )

    repo = db.query(Repository).filter(Repository.id == id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    plan = db.query(SetupPlan).filter(SetupPlan.repository_id == id).order_by(SetupPlan.created_at.desc()).first()

    launch_job = LaunchJob(
        repository_id=id,
        setup_plan_id=plan.id if plan else None,
        execution_mode=payload.execution_mode,
        approved_by_user=True,
        status="PENDING",
        local_url=plan.expected_entrypoint if plan else "http://localhost:8000"
    )
    db.add(launch_job)
    db.commit()
    db.refresh(launch_job)

    # Start execution asynchronously
    ExecutionManager.start_launch_job(
        launch_job_id=launch_job.id,
        db_factory=SessionLocal,
        command_override=payload.override_command,
        custom_env=payload.env_vars
    )

    return get_launch_job(launch_job.id, db)

@router.get("/launches/{launch_id}", response_model=LaunchJobResponse)
def get_launch_job(launch_id: str, db: Session = Depends(get_db)):
    job = db.query(LaunchJob).filter(LaunchJob.id == launch_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Launch job not found.")

    logs = db.query(LaunchLog).filter(LaunchLog.launch_job_id == launch_id).order_by(LaunchLog.timestamp.asc()).all()
    health_checks = db.query(HealthCheckResult).filter(HealthCheckResult.launch_job_id == launch_id).order_by(HealthCheckResult.timestamp.desc()).all()
    diag = db.query(StartupDiagnosis).filter(StartupDiagnosis.launch_job_id == launch_id).first()

    res = LaunchJobResponse(
        id=job.id,
        repository_id=job.repository_id,
        setup_plan_id=job.setup_plan_id,
        execution_mode=job.execution_mode,
        status=job.status,
        pid=job.pid,
        container_id=job.container_id,
        port=job.port,
        local_url=job.local_url,
        exit_code=job.exit_code,
        approved_by_user=job.approved_by_user,
        started_at=job.started_at,
        ended_at=job.ended_at,
        logs=[LaunchLogResponse.model_validate(l) for l in logs],
        health_checks=[HealthCheckResponse.model_validate(h) for h in health_checks],
        diagnosis=StartupDiagnosisResponse.model_validate(diag) if diag else None,
    )
    return res

@router.post("/launches/{launch_id}/terminate")
def terminate_launch(launch_id: str, db: Session = Depends(get_db)):
    terminated = ExecutionManager.terminate_launch(launch_id, db)
    return {"terminated": terminated, "launch_id": launch_id}

@router.get("/launches", response_model=list[LaunchJobResponse])
def list_launches(db: Session = Depends(get_db)):
    jobs = db.query(LaunchJob).order_by(LaunchJob.started_at.desc()).all()
    return [get_launch_job(j.id, db) for j in jobs]
