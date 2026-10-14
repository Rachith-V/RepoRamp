from app.services.compatibility_service import CompatibilityService

def test_host_environment_detection():
    env = CompatibilityService.get_host_environment()
    assert "os" in env
    assert "python" in env
    assert env["python"]["installed"] is True
    assert "git" in env

def test_repo_compatibility_matching():
    mock_analysis = {
        "primary_language": "Python",
        "languages": {"Python": 5},
        "has_docker": False,
        "has_compose": False,
        "runtime_requirements": {}
    }
    compat = CompatibilityService.check_repository_compatibility(mock_analysis)
    assert compat["overall_compatible"] is True
    tools = [r["tool"] for r in compat["requirements"]]
    assert "python" in tools
    assert "git" in tools
