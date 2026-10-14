import pytest
from app.services.execution_manager import ExecutionManager, ExecutionPolicyViolation

def test_reject_dangerous_command():
    with pytest.raises(ExecutionPolicyViolation):
        ExecutionManager.validate_command_safety("rm -rf /")

def test_reject_destructive_disk_format():
    with pytest.raises(ExecutionPolicyViolation):
        ExecutionManager.validate_command_safety("format c:")

def test_allow_safe_startup_command():
    # Should not raise
    ExecutionManager.validate_command_safety("uvicorn main:app --port 8000")
    ExecutionManager.validate_command_safety("npm run dev")
