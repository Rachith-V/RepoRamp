import pytest
from app.services.git_service import GitService, GitServiceError

def test_validate_and_parse_valid_url():
    url = "https://github.com/tiangolo/fastapi"
    norm, owner, repo = GitService.validate_and_parse_url(url)
    assert norm == "https://github.com/tiangolo/fastapi"
    assert owner == "tiangolo"
    assert repo == "fastapi"

def test_validate_and_parse_with_dot_git():
    url = "https://github.com/facebook/react.git"
    norm, owner, repo = GitService.validate_and_parse_url(url)
    assert norm == "https://github.com/facebook/react"
    assert owner == "facebook"
    assert repo == "react"

def test_reject_non_https():
    with pytest.raises(GitServiceError, match="Only HTTPS"):
        GitService.validate_and_parse_url("http://github.com/owner/repo")

def test_reject_non_github():
    with pytest.raises(GitServiceError, match="Unsupported host"):
        GitService.validate_and_parse_url("https://gitlab.com/owner/repo")

def test_reject_shell_injection():
    with pytest.raises(GitServiceError, match="contains forbidden characters"):
        GitService.validate_and_parse_url("https://github.com/owner/repo;rm -rf /")

def test_reject_malformed_url():
    with pytest.raises(GitServiceError, match="Malformed GitHub URL"):
        GitService.validate_and_parse_url("https://github.com/justonepart")
