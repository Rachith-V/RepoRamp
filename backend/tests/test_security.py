from app.services.security_service import SecurityService

def test_security_clean_repo(sample_python_repo):
    sec = SecurityService.evaluate_repository(sample_python_repo)
    
    assert sec["license_type"] == "MIT"
    assert sec["license_status"] == "PERMISSIVE"
    assert sec["documentation_score"] >= 60.0
    assert sec["recommendation"] in ("SUITABLE", "REVIEW_BEFORE_LAUNCH")
    assert "osv_cli" in sec["scanner_status"]

def test_security_flag_suspicious_scripts(suspicious_repo):
    sec = SecurityService.evaluate_repository(suspicious_repo)
    assert sec["recommendation"] == "NOT_RECOMMENDED"
    critical_findings = [f for f in sec["findings"] if f["severity"] == "CRITICAL"]
    assert len(critical_findings) >= 1
    titles = [f["title"] for f in critical_findings]
    assert any("curl | sh" in t or "Remote Script" in t or "Destructive" in t for t in titles)
