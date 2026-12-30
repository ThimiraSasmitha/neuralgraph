#!/usr/bin/env bash
# Run unit and API tests, writing output to logs/check.log and logs/tests.log.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs"
cd "$ROOT"
echo "=== $(date -u +%Y-%m-%dT%H:%M:%SZ) pytest ===" | tee -a logs/check.log
python -m pytest tests -q 2>&1 | tee -a logs/check.log
