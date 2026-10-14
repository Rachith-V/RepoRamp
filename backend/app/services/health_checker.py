import socket
import time
from typing import Any
import requests

class HealthChecker:
    @classmethod
    def check_http_health(cls, url: str, timeout_seconds: int = 25, poll_interval: float = 1.0) -> dict[str, Any]:
        """
        Polls target HTTP endpoint until 200/300/404 response or timeout.
        """
        start_time = time.time()
        last_error = None
        status_code = None

        while (time.time() - start_time) < timeout_seconds:
            iter_start = time.time()
            try:
                resp = requests.get(url, timeout=2.0)
                elapsed_ms = int((time.time() - iter_start) * 1000)
                status_code = resp.status_code
                
                # Any valid HTTP response indicates the server process is alive and responding
                if status_code < 500:
                    return {
                        "status": "SUCCESS",
                        "target_url": url,
                        "http_status": status_code,
                        "response_time_ms": elapsed_ms,
                        "error_details": None,
                    }
                else:
                    last_error = f"HTTP {status_code}: Server returned internal server error."
            except requests.ConnectionError:
                last_error = "Connection refused (service still booting or not listening)."
            except requests.Timeout:
                last_error = "Request timed out."
            except Exception as e:
                last_error = str(e)

            time.sleep(poll_interval)

        elapsed_ms = int((time.time() - start_time) * 1000)
        return {
            "status": "TIMEOUT",
            "target_url": url,
            "http_status": status_code,
            "response_time_ms": elapsed_ms,
            "error_details": f"Health check timed out after {timeout_seconds}s. Last state: {last_error}",
        }

    @classmethod
    def check_port_open(cls, host: str, port: int, timeout_seconds: int = 5) -> bool:
        start_time = time.time()
        while (time.time() - start_time) < timeout_seconds:
            try:
                with socket.create_connection((host, port), timeout=1.0):
                    return True
            except (socket.timeout, ConnectionRefusedError, OSError):
                time.sleep(0.5)
        return False
