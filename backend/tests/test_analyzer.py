from app.services.analyzer_service import AnalyzerService

def test_analyze_python_repository(sample_python_repo):
    res = AnalyzerService.analyze_repository(sample_python_repo)
    
    assert res["primary_language"] == "Python"
    assert "FastAPI" in res["frameworks"]
    assert res["has_tests"] is True
    assert "DATABASE_URL" in res["env_vars"]
    assert "PORT" in res["env_vars"]
    assert any("main.py" in ep for ep in res["entrypoints"])
    assert "requirements.txt" in [m.replace("\\", "/") for m in res["manifests"]]
    
    # Internal module AST check
    module_names = [m["name"] for m in res["internal_modules"]]
    assert "main" in module_names
    assert "helpers" in module_names
    
    # Check classes and functions extracted
    main_mod = next(m for m in res["internal_modules"] if m["name"] == "main")
    assert "ConfigService" in main_mod["classes"]
    assert "status" in main_mod["functions"]

def test_analyze_node_repository(sample_node_repo):
    res = AnalyzerService.analyze_repository(sample_node_repo)
    
    assert "React" in res["frameworks"]
    assert "Express" in res["frameworks"]
    assert res["has_tests"] is True
    assert len(res["entrypoints"]) > 0
