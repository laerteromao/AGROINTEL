"""Smoke test headless da interface Streamlit em processo isolado."""
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORT = 8765
BASE_URL = f"http://127.0.0.1:{PORT}"


def request(path):
    with urllib.request.urlopen(BASE_URL + path, timeout=2) as response:
        return response.status, response.read(256)


def main():
    with tempfile.TemporaryDirectory(prefix="agrointel-streamlit-smoke-") as data_dir:
        env = os.environ.copy()
        env["AGROINTEL_DATA_DIR"] = data_dir
        process = subprocess.Popen(
            [
                sys.executable, "-m", "streamlit", "run", "app_novo.py",
                "--server.headless", "true",
                "--server.address", "127.0.0.1",
                "--server.port", str(PORT),
                "--browser.gatherUsageStats", "false",
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 35
            last_error = None
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError(
                        f"Streamlit encerrou prematuramente (código {process.returncode})."
                    )
                try:
                    health_status, _ = request("/_stcore/health")
                    root_status, body = request("/")
                    if health_status == 200 and root_status == 200 and body:
                        print("SMOKE OK: Streamlit iniciou e respondeu HTTP 200.")
                        return
                except (OSError, urllib.error.URLError) as exc:
                    last_error = exc
                time.sleep(0.5)
            raise RuntimeError(f"Streamlit não respondeu dentro de 35 s: {last_error}")
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


if __name__ == "__main__":
    main()
