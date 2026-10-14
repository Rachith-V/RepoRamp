from app.services.setup_plan_service import SetupPlanService
from app.services.analyzer_service import AnalyzerService

def test_setup_plan_generation(sample_python_repo):
    analysis = AnalyzerService.analyze_repository(sample_python_repo)
    plan = SetupPlanService.generate_setup_plan(sample_python_repo, analysis)
    
    assert plan["runtime_name"] == "python_host"
    categories = [s["category"] for s in plan["steps"]]
    assert "ENVIRONMENT" in categories
    assert "DEPENDENCY" in categories
    assert "STARTUP" in categories
    
    # Check source type labeling
    startup_step = next(s for s in plan["steps"] if s["category"] == "STARTUP")
    assert startup_step["source_type"] in ("EXTRACTED_FROM_DOCS", "DERIVED_FROM_CONFIG", "INFERRED")
    assert plan["expected_ports"] == [8000]
