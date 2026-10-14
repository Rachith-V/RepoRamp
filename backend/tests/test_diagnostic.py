from app.services.diagnostic_service import DiagnosticService

def test_diagnose_port_in_use():
    logs = [
        "Starting server...",
        "ERROR: [Errno 10048] error while attempting to bind on address ('127.0.0.1', 8000): address already in use",
        "Server failed to start."
    ]
    diag = DiagnosticService.diagnose_failure(logs, "uvicorn main:app --port 8000")
    assert diag["probable_cause"] == "PORT_ALREADY_IN_USE"
    assert len(diag["cited_logs"]) > 0
    assert any("port" in r.lower() for r in diag["remediation_steps"])

def test_diagnose_missing_dependency():
    logs = [
        "Traceback (most recent call last):",
        "  File 'main.py', line 1, in <module>",
        "    import redis",
        "ModuleNotFoundError: No module named 'redis'"
    ]
    diag = DiagnosticService.diagnose_failure(logs, "python main.py")
    assert diag["probable_cause"] == "MISSING_DEPENDENCY"
    assert "redis" in diag["explanation"]

def test_diagnose_missing_environment_variable():
    logs = [
        "Loading settings...",
        "Traceback (most recent call last):",
        "KeyError: 'DATABASE_URL'"
    ]
    diag = DiagnosticService.diagnose_failure(logs, "python main.py")
    assert diag["probable_cause"] == "MISSING_ENVIRONMENT_VARIABLE"
    assert "DATABASE_URL" in diag["explanation"]
