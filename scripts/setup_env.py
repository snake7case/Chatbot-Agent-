from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV_DIR = ROOT / "venv"
ENV_FILE = ROOT / ".env"
ENV_EXAMPLE_FILE = ROOT / ".env.example"


def run(command: list[str]) -> None:
    subprocess.run(command, cwd=ROOT, check=True)


def get_venv_python(venv_dir: Path) -> Path:
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def can_execute_python(python_path: Path) -> bool:
    try:
        subprocess.run(
            [str(python_path), "--version"],
            cwd=ROOT,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def ensure_venv() -> Path:
    if not VENV_DIR.exists():
        print("Creating virtual environment...")
        run([sys.executable, "-m", "venv", str(VENV_DIR)])

    venv_python = get_venv_python(VENV_DIR)

    if not venv_python.exists() or not can_execute_python(venv_python):
        print("Existing virtual environment is not runnable. Recreating...")
        if VENV_DIR.exists():
            shutil.rmtree(VENV_DIR)
        run([sys.executable, "-m", "venv", str(VENV_DIR)])
        venv_python = get_venv_python(VENV_DIR)

    if not venv_python.exists():
        raise FileNotFoundError(
            f"Virtual environment Python not found at {venv_python}"
        )

    return venv_python


def main() -> None:
    venv_python = ensure_venv()

    print("Installing dev dependencies...")
    run([str(venv_python), "-m", "pip", "install", "--upgrade", "pip"])
    run(
        [
            str(venv_python),
            "-m",
            "pip",
            "install",
            "-r",
            str(ROOT / "requirements-dev.txt"),
        ]
    )

    if not ENV_FILE.exists() and ENV_EXAMPLE_FILE.exists():
        ENV_FILE.write_text(
            ENV_EXAMPLE_FILE.read_text(encoding="utf-8"), encoding="utf-8"
        )
        print("Created .env from .env.example")

    print("Environment ready.")


if __name__ == "__main__":
    main()
