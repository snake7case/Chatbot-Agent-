from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / ".env"
_ENV_LOADED = False


@dataclass(frozen=True)
class Settings:
    tester_name: str


def _load_env_file() -> None:
    global _ENV_LOADED
    if _ENV_LOADED:
        return

    if not ENV_FILE.exists():
        _ENV_LOADED = True
        return

    for raw_line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        clean_key = key.strip()
        clean_value = value.strip().strip("'").strip('"')
        if clean_key:
            os.environ.setdefault(clean_key, clean_value)

    _ENV_LOADED = True


_load_env_file()


def get_settings() -> Settings:
    tester_name = os.getenv("AGENT_USER_NAME", "").strip() or "Tester"
    return Settings(tester_name=tester_name)
