#!/usr/bin/env bash
# Start (or detect) the NeuralGraph API on the contract base URL.
# All server output is appended to logs/api.log.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$ROOT/logs"
cd "$ROOT"
BASE_URL="${API_BASE_URL:-http://localhost:8080}"
if curl -fsS "$BASE_URL/api/graph" >/dev/null 2>&1; then
  echo "API already responding at $BASE_URL (log: $ROOT/logs/api.log)"
  exit 0
fi
export NEURALGRAPH_API_ADDR="${NEURALGRAPH_API_ADDR:-0.0.0.0:8080}"
echo "Starting NeuralGraph API for $BASE_URL; output -> $ROOT/logs/api.log" | tee -a logs/api.log
cargo run -p neuralgraph-api 2>&1 | tee -a logs/api.log
