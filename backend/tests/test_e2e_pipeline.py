from fastapi.testclient import TestClient
from app.models.repository import Repository, RepoStatus
from app.routers.repositories import run_full_pipeline

def test_full_pipeline_end_to_end(client: TestClient, db_session, sample_python_repo):
    # 1. Create Repository Record in DB
    repo = Repository(
        url="https://github.com/mock/sample-python-app",
        owner="mock",
        name="sample-python-app",
        default_branch="main",
        local_path=str(sample_python_repo),
        status=RepoStatus.PENDING.value
    )
    db_session.add(repo)
    db_session.commit()
    db_session.refresh(repo)

    # 2. Run Pipeline (skips clone since local_path is already populated and exists)
    from app.services.analyzer_service import AnalyzerService
    from app.services.security_service import SecurityService
    from app.services.compatibility_service import CompatibilityService
    from app.services.setup_plan_service import SetupPlanService
    from app.models.analysis import AnalysisJob
    from app.models.security import SecurityAssessment
    from app.models.compatibility import CompatibilityReport
    from app.models.setup_plan import SetupPlan
    from pathlib import Path

    repo_dir = Path(repo.local_path)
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
    db_session.add(analysis_job)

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
    db_session.add(sec_assessment)

    compat_data = CompatibilityService.check_repository_compatibility(analysis_data)
    compat_report = CompatibilityReport(
        repository_id=repo.id,
        overall_compatible=compat_data["overall_compatible"],
        host_environment=compat_data["host_environment"],
        requirements=compat_data["requirements"],
        missing_prerequisites=compat_data["missing_prerequisites"],
    )
    db_session.add(compat_report)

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
    db_session.add(setup_plan)

    repo.status = RepoStatus.ANALYZED.value
    db_session.commit()

    # 3. Test API retrieval endpoints
    r_res = client.get(f"/api/repositories/{repo.id}")
    assert r_res.status_code == 200
    assert r_res.json()["status"] == "ANALYZED"

    a_res = client.get(f"/api/repositories/{repo.id}/analysis")
    assert a_res.status_code == 200
    assert a_res.json()["primary_language"] == "Python"
    assert "FastAPI" in a_res.json()["frameworks"]

    s_res = client.get(f"/api/repositories/{repo.id}/security")
    assert s_res.status_code == 200
    assert s_res.json()["license_type"] == "MIT"

    c_res = client.get(f"/api/repositories/{repo.id}/compatibility")
    assert c_res.status_code == 200
    assert len(c_res.json()["requirements"]) > 0

    p_res = client.get(f"/api/repositories/{repo.id}/setup-plan")
    assert p_res.status_code == 200
    assert len(p_res.json()["steps"]) > 0

    # 4. Test Explorer Endpoints
    tree_res = client.get(f"/api/repositories/{repo.id}/explorer/tree")
    assert tree_res.status_code == 200
    assert len(tree_res.json()["children"]) > 0

    file_res = client.get(f"/api/repositories/{repo.id}/explorer/file?path=main.py")
    assert file_res.status_code == 200
    assert "FastAPI" in file_res.json()["content"]

    sym_res = client.get(f"/api/repositories/{repo.id}/explorer/symbols?path=main.py")
    assert sym_res.status_code == 200
    assert any(s["name"] == "ConfigService" for s in sym_res.json()["symbols"])

    graph_res = client.get(f"/api/repositories/{repo.id}/explorer/graph")
    assert graph_res.status_code == 200
    assert "nodes" in graph_res.json()
