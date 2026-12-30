"""Shared paths, configuration and logging helpers for scripts in `scripts/`.

All log output is written under `logs/` using scripts/logging.ini.
"""

from __future__ import annotations

import json
import logging
import logging.config
import os
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = ROOT / "logs"
MIGRATIONS_DIR = ROOT / "migrations"
DATA_DIR = ROOT / "data"
TESTS_DIR = ROOT / "tests"
SCRIPTS_DIR = ROOT / "scripts"
LOGGING_CONFIG = SCRIPTS_DIR / "logging.ini"

DEFAULT_BASE_URL = "http://localhost:8080"
DEFAULT_DATABASE_URL = "postgresql://localhost:5432/neuralgraph"


def get_base_url() -> str:
    """Return the API base URL from the environment or the shared contract default."""
    return os.environ.get("API_BASE_URL", DEFAULT_BASE_URL).rstrip("/")


def get_database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)


def log_path(filename: str) -> Path:
    """Resolve a log filename so it always lives inside `logs/`."""
    return LOGS_DIR / Path(filename).name


def configure_logging(filename: str = "scripts.log", name: str = "neuralgraph") -> logging.Logger:
    """Configure file logging into `logs/<filename>` plus console output."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logging.config.fileConfig(
        LOGGING_CONFIG,
        defaults={"logs_dir": LOGS_DIR.as_posix(), "log_file": Path(filename).name},
        disable_existing_loggers=False,
    )
    return logging.getLogger(name)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def iter_migrations() -> Iterator[Path]:
    """Yield forward migration SQL files in lexicographic order."""
    return iter(sorted(p for p in MIGRATIONS_DIR.glob("*.sql") if not p.name.endswith(".down.sql")))


def iter_rollbacks() -> Iterator[Path]:
    """Yield rollback migration SQL files in reverse lexicographic order."""
    return iter(sorted((p for p in MIGRATIONS_DIR.glob("*.down.sql")), reverse=True))
