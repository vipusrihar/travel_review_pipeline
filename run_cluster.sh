#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$REPO_ROOT/travel-review-pipeline"

if [ ! -d "$PROJECT_DIR/pipeline" ]; then
  echo "Pipeline directory not found: $PROJECT_DIR/pipeline" >&2
  exit 1
fi

if [ -z "${SPARK_MASTER:-}" ]; then
  if command -v docker >/dev/null 2>&1 && [ -f "$REPO_ROOT/docker-compose.yml" ]; then
    echo "Starting Spark cluster..."
    docker compose -f "$REPO_ROOT/docker-compose.yml" up -d >/dev/null 2>&1 || true
    export SPARK_MASTER="spark://spark-master:7077"
  else
    export SPARK_MASTER="local[*]"
  fi
fi

if [ -x "$REPO_ROOT/.venv/bin/python" ]; then
  PYTHON_BIN="$REPO_ROOT/.venv/bin/python"
elif [ -x "$REPO_ROOT/.venv/Scripts/python.exe" ]; then
  PYTHON_BIN="$REPO_ROOT/.venv/Scripts/python.exe"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
else
  PYTHON_BIN="python"
fi

export PROJECT_ROOT="$PROJECT_DIR"

cd "$PROJECT_DIR"

for step in 01_ingest.py 02_clean_flatten.py 03_features.py 04_analytics.py 05_dashboard.py; do
  echo "==> Running $step"
  "$PYTHON_BIN" "pipeline/$step"
done

echo "All pipeline steps completed successfully."
