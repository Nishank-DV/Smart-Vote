import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path


def ensure_file(src: Path, dst: Path) -> None:
    if not dst.exists() and src.exists():
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"[run_all] created {dst} from {src}")


def resolve_backend_python(backend_dir: Path) -> str:
    if os.name == "nt":
        venv_python = backend_dir / ".venv" / "Scripts" / "python.exe"
    else:
        venv_python = backend_dir / ".venv" / "bin" / "python"

    if venv_python.exists():
        return str(venv_python)

    return sys.executable


def run_preflight(command: list[str], cwd: Path, name: str) -> None:
    print(f"[run_all] preflight {name}: {' '.join(command)}")
    completed = subprocess.run(command, cwd=str(cwd), check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"preflight step failed: {name}")


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def start_process(command: list[str], cwd: Path, name: str) -> subprocess.Popen:
    executable = shutil.which(command[0]) or command[0]
    final_command = [executable, *command[1:]]
    print(f"[run_all] starting {name}: {' '.join(final_command)}")
    return subprocess.Popen(final_command, cwd=str(cwd))


def terminate_process(process: subprocess.Popen, name: str) -> None:
    if process.poll() is not None:
        return

    print(f"[run_all] stopping {name}...")
    process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        print(f"[run_all] force-killing {name}")
        process.kill()


def main() -> int:
    project_root = Path(__file__).resolve().parents[1]
    backend_dir = project_root / "apps" / "backend"
    frontend_dir = project_root / "apps" / "frontend"

    if not backend_dir.exists() or not frontend_dir.exists():
        print("[run_all] project structure not found. Run this from the ChainVote repository.")
        return 1

    if shutil.which("npm") is None:
        print("[run_all] npm not found in PATH. Install Node.js and try again.")
        return 1

    if is_port_in_use(8000):
        print("[run_all] port 8000 is already in use. Stop the existing backend process and retry.")
        return 1

    if is_port_in_use(5173):
        print("[run_all] port 5173 is already in use. Stop the existing frontend process and retry.")
        return 1

    ensure_file(backend_dir / ".env.example", backend_dir / ".env")
    ensure_file(frontend_dir / ".env.example", frontend_dir / ".env")

    backend_python = resolve_backend_python(backend_dir)

    if (frontend_dir / "node_modules").exists() is False:
        print("[run_all] frontend node_modules missing. Running npm install...")
        install = subprocess.run(["npm", "install"], cwd=str(frontend_dir), check=False)
        if install.returncode != 0:
            print("[run_all] npm install failed. Please run setup_frontend script and retry.")
            return install.returncode

    try:
        run_preflight([backend_python, "-m", "scripts.prepare_db"], backend_dir, "database prepare")
        run_preflight([backend_python, "-m", "scripts.seed_demo"], backend_dir, "backend seed")
    except RuntimeError as exc:
        print(f"[run_all] {exc}")
        return 1

    backend_cmd = [backend_python, "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
    frontend_cmd = ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "5173"]

    backend = start_process(backend_cmd, backend_dir, "backend")
    frontend = start_process(frontend_cmd, frontend_dir, "frontend")

    def shutdown(*_: object) -> None:
        terminate_process(frontend, "frontend")
        terminate_process(backend, "backend")
        raise SystemExit(0)

    signal.signal(signal.SIGINT, shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, shutdown)

    print("[run_all] ChainVote started.")
    print("[run_all] Backend: http://localhost:8000/api/v1/health")
    print("[run_all] Frontend: http://localhost:5173")

    try:
        while True:
            if backend.poll() is not None:
                print("[run_all] backend exited unexpectedly.")
                terminate_process(frontend, "frontend")
                return backend.returncode or 1
            if frontend.poll() is not None:
                print("[run_all] frontend exited unexpectedly.")
                terminate_process(backend, "backend")
                return frontend.returncode or 1
            if os.name != "nt":
                signal.pause()
            else:
                time.sleep(1)
    except KeyboardInterrupt:
        shutdown()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
