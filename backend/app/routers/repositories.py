import shutil
import threading
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models.repository import Repository, RepoStatus
from app.models.analysis import AnalysisJob
from app.models.security import SecurityAssessment
from app.models.compatibility import CompatibilityReport
from app.models.setup_plan import SetupPlan
from app.schemas.repository import RepositoryCreateRequest, RepositoryResponse
from app.services.git_service import GitService, GitServiceError
from app.services.analyzer_service import AnalyzerService
from app.services.security_service import SecurityService
from app.services.compatibility_service import CompatibilityService
from app.services.setup_plan_service import SetupPlanService

router = APIRouter(prefix="/repositories", tags=["Repositories"])

def run_full_pipeline(repo_id: str):
    db = SessionLocal()
    try:
        repo = db.query(Repository).filter(Repository.id == repo_id).first()
        if not repo:
            return

        repo.status = RepoStatus.CLONING.value
        db.commit()

        # 1. Clone repository
        try:
            GitService.clone_or_update(repo, branch=repo.default_branch)
            repo.status = RepoStatus.ANALYZING.value
            db.commit()
        except GitServiceError as e:
            repo.status = RepoStatus.FAILED.value
            repo.error_message = str(e)
            db.commit()
            return

        repo_dir = Path(repo.local_path)

        # 2. Static Analysis
        analysis_data = AnalyzerService.analyze_repository(repo_dir)
        analysis_job = AnalysisJob(
            repository_id=repo.id,
            status="COMPLETED",
            summary=analysis_data["summary"],
            architecture_description=analysis_data["architecture_description"],
            primary_language=analysis_data["primary_language"],
            app_type=analysis_data["app_type"],
            languages=analysis_data["languages"],
            frameworks=analysis_data["frameworks"],
            entrypoints=analysis_data["entrypoints"],
            manifests=analysis_data["manifests"],
            env_vars=analysis_data["env_vars"],
            services=analysis_data["services"],
            internal_modules=analysis_data["internal_modules"],
            has_docker=analysis_data["has_docker"],
            has_compose=analysis_data["has_compose"],
            has_tests=analysis_data["has_tests"],
            has_ci=analysis_data["has_ci"],
        )
        db.add(analysis_job)

        # 3. Security Assessment
        security_data = SecurityService.evaluate_repository(repo_dir)
        sec_assessment = SecurityAssessment(
            repository_id=repo.id,
            recommendation=security_data["recommendation"],
            license_type=security_data["license_type"],
            license_status=security_data["license_status"],
            documentation_score=security_data["documentation_score"],
            findings=security_data["findings"],
            scanner_status=security_data["scanner_status"],
        )
        db.add(sec_assessment)

        # 4. Compatibility Report
        compat_data = CompatibilityService.check_repository_compatibility(analysis_data)
        compat_report = CompatibilityReport(
            repository_id=repo.id,
            overall_compatible=compat_data["overall_compatible"],
            host_environment=compat_data["host_environment"],
            requirements=compat_data["requirements"],
            missing_prerequisites=compat_data["missing_prerequisites"],
        )
        db.add(compat_report)

        # 5. Setup Plan
        plan_data = SetupPlanService.generate_setup_plan(repo_dir, analysis_data)
        setup_plan = SetupPlan(
            repository_id=repo.id,
            runtime_name=plan_data["runtime_name"],
            steps=plan_data["steps"],
            env_template=plan_data["env_template"],
            expected_ports=plan_data["expected_ports"],
            expected_entrypoint=plan_data["expected_entrypoint"],
            failure_scenarios=plan_data["failure_scenarios"],
        )
        db.add(setup_plan)

        repo.status = RepoStatus.ANALYZED.value
        db.commit()

    except Exception as e:
        repo = db.query(Repository).filter(Repository.id == repo_id).first()
        if repo:
            repo.status = RepoStatus.FAILED.value
            repo.error_message = f"Pipeline analysis error: {str(e)}"
            db.commit()
    finally:
        db.close()

@router.post("", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
def submit_repository(
    payload: RepositoryCreateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        norm_url, owner, name = GitService.validate_and_parse_url(payload.url)
    except GitServiceError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Check if exists
    existing = db.query(Repository).filter(Repository.url == norm_url).first()
    if existing and not payload.force_fresh:
        if existing.status == RepoStatus.ANALYZED.value:
            return existing

    repo = existing or Repository(
        url=norm_url,
        owner=owner,
        name=name,
        default_branch=payload.branch or "main",
    )
    if payload.force_fresh:
        repo.status = RepoStatus.PENDING.value
        repo.error_message = None

    db.add(repo)
    db.commit()
    db.refresh(repo)

    background_tasks.add_task(run_full_pipeline, repo.id)
    return repo

@router.get("", response_model=list[RepositoryResponse])
def list_repositories(db: Session = Depends(get_db)):
    return db.query(Repository).order_by(Repository.created_at.desc()).all()

@router.get("/{id}", response_model=RepositoryResponse)
def get_repository(id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")
    return repo

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_repository(id: str, db: Session = Depends(get_db)):
    repo = db.query(Repository).filter(Repository.id == id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found.")

    if repo.local_path and Path(repo.local_path).exists():
        shutil.rmtree(repo.local_path, ignore_errors=True)

    db.delete(repo)
    db.commit()
    return None
