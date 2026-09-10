"""Start, stop, or inspect a project-local Jupyter server with IJava enabled."""

from __future__ import annotations

import argparse
import json
import os
import secrets
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
STATE_DIRECTORY = REPO_ROOT / ".jupyter-java-server"
STATE_FILE = STATE_DIRECTORY / "server.json"
LOG_FILE = STATE_DIRECTORY / "server.log"
DEFAULT_PORT = 8765


def run(command: list[str], *, capture_output: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=REPO_ROOT,
        check=True,
        capture_output=capture_output,
        text=True,
    )


def read_state() -> dict[str, object] | None:
    if not STATE_FILE.exists():
        return None
    try:
        return json.loads(STATE_FILE.read_text())
    except json.JSONDecodeError:
        raise SystemExit(f"Invalid server state: {STATE_FILE}. Delete it and retry.")


def write_state(state: dict[str, object]) -> None:
    STATE_DIRECTORY.mkdir(mode=0o700, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
    STATE_FILE.chmod(0o600)


def process_is_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def process_is_our_server(state: dict[str, object]) -> bool:
    pid = state.get("pid")
    if not isinstance(pid, int) or not process_is_running(pid):
        return False
    command_line_path = Path(f"/proc/{pid}/cmdline")
    if not command_line_path.exists():
        return False
    command_line = command_line_path.read_bytes().decode(errors="replace")
    return "jupyter" in command_line and "server" in command_line and str(REPO_ROOT) in command_line


def server_url(state: dict[str, object]) -> str:
    return f"http://localhost:{state['port']}/?token={state['token']}"


def java_kernel_is_installed() -> bool:
    result = run(["uv", "run", "jupyter", "kernelspec", "list", "--json"], capture_output=True)
    return "java" in json.loads(result.stdout)["kernelspecs"]


def wait_until_ready(state: dict[str, object], timeout: float = 10) -> bool:
    endpoint = server_url(state).replace("/?", "/api/kernelspecs?")
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(endpoint, timeout=1) as response:
                kernels = json.load(response)["kernelspecs"]
                if "java" in kernels:
                    return True
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            time.sleep(0.2)
    return False


def start(port: int) -> None:
    state = read_state()
    if state and process_is_our_server(state):
        print(f"Java Jupyter server is already running.\n{server_url(state)}")
        return
    if state:
        STATE_FILE.unlink()

    if not java_kernel_is_installed():
        raise SystemExit("Java kernel is missing. Run: uv run python scripts/bootstrap_java_kernel.py")

    token = secrets.token_urlsafe(32)
    state = {"pid": None, "port": port, "token": token}
    STATE_DIRECTORY.mkdir(mode=0o700, exist_ok=True)
    with LOG_FILE.open("w") as log_file:
        process = subprocess.Popen(
            [
                "uv",
                "run",
                "jupyter",
                "server",
                "--no-browser",
                f"--ServerApp.port={port}",
                f"--ServerApp.root_dir={REPO_ROOT}",
                f"--IdentityProvider.token={token}",
                "--PasswordIdentityProvider.hashed_password=",
            ],
            cwd=REPO_ROOT,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    state["pid"] = process.pid
    write_state(state)
    if wait_until_ready(state):
        print("Java Jupyter server is running. Connect VS Code using:\n" + server_url(state))
        return

    if process_is_running(process.pid):
        os.kill(process.pid, signal.SIGTERM)
    STATE_FILE.unlink(missing_ok=True)
    raise SystemExit(f"Java Jupyter server did not start. See {LOG_FILE}")


def stop() -> None:
    state = read_state()
    if state is None:
        print("Java Jupyter server is not running.")
        return
    if not process_is_our_server(state):
        STATE_FILE.unlink(missing_ok=True)
        print("Java Jupyter server is not running; removed stale state.")
        return

    pid = state["pid"]
    assert isinstance(pid, int)
    os.kill(pid, signal.SIGTERM)
    for _ in range(50):
        if not process_is_running(pid):
            STATE_FILE.unlink(missing_ok=True)
            print("Java Jupyter server stopped.")
            return
        time.sleep(0.2)
    raise SystemExit(f"Server process {pid} did not stop; see {LOG_FILE}.")


def status() -> None:
    state = read_state()
    if state and process_is_our_server(state):
        print(f"Java Jupyter server is running.\n{server_url(state)}")
        return
    print("Java Jupyter server is not running.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "stop", "status"))
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Port to use with start (default: 8765).")
    arguments = parser.parse_args()
    if not 1 <= arguments.port <= 65535:
        raise SystemExit("--port must be between 1 and 65535.")

    if arguments.action == "start":
        start(arguments.port)
    elif arguments.action == "stop":
        stop()
    else:
        status()


if __name__ == "__main__":
    main()
