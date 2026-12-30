#!/usr/bin/env bash
# Convenience wrapper for scripts/migrate.py (logs to logs/migrations.log).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs"
exec python "$ROOT/scripts/migrate.py" "$@"
