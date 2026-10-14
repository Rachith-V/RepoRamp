import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlparse
from app.config import settings
from app.models.repository import Repository, RepoStatus

SAFE_URL_PATTERN = re.compile(r"^https://github\.com/([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+?)(?:\.git)?(?:/)?$")

class GitServiceError(Exception):
    pass

class GitService:
    @staticmethod
    def validate_and_parse_url(url: str) -> tuple[str, str, str]:
        """
        Validates GitHub repository URL, rejecting unsafe characters, invalid schemes, and non-GitHub hosts.
        Returns: (normalized_url, owner, repo_name)
        """
        clean_url = url.strip()
        parsed = urlparse(clean_url)
        if parsed.scheme != "https":
            raise GitServiceError("Only HTTPS GitHub URLs are supported (e.g., https://github.com/owner/repo).")
        
        if parsed.netloc.lower() not in ("github.com", "www.github.com"):
            raise GitServiceError(f"Unsupported host '{parsed.netloc}'. RepoRamp only ingests GitHub repositories.")
        
        # Check for dangerous shell characters
        for char in [";", "&", "|", "`", "$", "(", ")", "<", ">", "\n", "\r", " "]:
            if char in clean_url:
                raise GitServiceError("Invalid repository URL: contains forbidden characters.")
        
        match = SAFE_URL_PATTERN.match(clean_url)
        if not match:
            raise GitServiceError("Malformed GitHub URL. Expected format: https://github.com/owner/repository")
        
        owner, repo_name = match.group(1), match.group(2)
        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]
            
        normalized_url = f"https://github.com/{owner}/{repo_name}"
        return normalized_url, owner, repo_name

    @staticmethod
    def get_workspace_path(owner: str, name: str, branch: str = "main") -> Path:
        safe_branch = re.sub(r"[^a-zA-Z0-9_.-]", "_", branch)
        dir_name = f"{owner}_{name}_{safe_branch}"
        return settings.WORKSPACE_DIR / dir_name

    @staticmethod
    def calculate_directory_size(path: Path) -> int:
        total = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file(follow_symlinks=False):
                    total += entry.stat().st_size
                elif entry.is_dir(follow_symlinks=False):
                    total += GitService.calculate_directory_size(Path(entry.path))
        except Exception:
            pass
        return total

    @classmethod
    def clone_or_update(cls, repo: Repository, branch: str = None, force_fresh: bool = False) -> str:
        """
        Clones the repository at depth 1. Returns current revision hash.
        """
        target_branch = branch or repo.default_branch or "main"
        workspace_path = cls.get_workspace_path(repo.owner, repo.name, target_branch)
        
        if force_fresh and workspace_path.exists():
            shutil.rmtree(workspace_path, ignore_errors=True)
            
        if not workspace_path.exists():
            cmd = [
                "git", "clone",
                "--depth", "1",
                "--single-branch",
                "--branch", target_branch,
                repo.url,
                str(workspace_path)
            ]
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=settings.GIT_CLONE_TIMEOUT_SECONDS
                )
            except subprocess.TimeoutExpired:
                raise GitServiceError(f"Clone timed out after {settings.GIT_CLONE_TIMEOUT_SECONDS}s.")
            except Exception as e:
                raise GitServiceError(f"Failed to execute git clone: {str(e)}")
            
            if result.returncode != 0:
                # If target_branch failed, try default clone without --branch
                cmd_fallback = [
                    "git", "clone",
                    "--depth", "1",
                    repo.url,
                    str(workspace_path)
                ]
                res_fallback = subprocess.run(
                    cmd_fallback,
                    capture_output=True,
                    text=True,
                    timeout=settings.GIT_CLONE_TIMEOUT_SECONDS
                )
                if res_fallback.returncode != 0:
                    err = res_fallback.stderr.strip() or result.stderr.strip() or "Unknown clone error"
                    raise GitServiceError(f"Git clone failed: {err}")

        # Check repository size limit
        total_size = cls.calculate_directory_size(workspace_path)
        max_bytes = settings.MAX_REPO_SIZE_MB * 1024 * 1024
        if total_size > max_bytes:
            shutil.rmtree(workspace_path, ignore_errors=True)
            raise GitServiceError(
                f"Repository size ({total_size // (1024*1024)} MB) exceeds limit ({settings.MAX_REPO_SIZE_MB} MB)."
            )

        # Get HEAD commit hash
        try:
            rev_res = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=str(workspace_path),
                capture_output=True,
                text=True,
                check=True
            )
            revision = rev_res.stdout.strip()
        except Exception:
            revision = "unknown"

        repo.local_path = str(workspace_path)
        repo.current_revision = revision
        repo.size_bytes = total_size
        return revision
