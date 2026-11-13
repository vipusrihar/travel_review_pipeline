#!/usr/bin/env bash
set -euo pipefail

# Determine script and project directories
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$REPO_ROOT/travel-review-pipeline"

if [ ! -d "$PROJECT_DIR/pipeline" ]; then
  # Fallback if run from inside travel-review-pipeline directly
  if [ -d "$REPO_ROOT/pipeline" ]; then
    PROJECT_DIR="$REPO_ROOT"
  else
    echo "Pipeline directory not found!" >&2
    exit 1
  fi
fi

# Default to local[*] if SPARK_MASTER is not explicitly provided by the user
if [ -z "${SPARK_MASTER:-}" ]; then
  export SPARK_MASTER="local[*]"
fi

# Detect Python interpreter (supports local virtual environment or container environment)
if [ -x "$PROJECT_DIR/.venv/bin/python" ]; then
  PYTHON_BIN="$PROJECT_DIR/.venv/bin/python"
elif [ -x "$REPO_ROOT/.venv/bin/python" ]; then
  PYTHON_BIN="$REPO_ROOT/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
else
  PYTHON_BIN="python"
fi

export PROJECT_ROOT="$PROJECT_DIR"
cd "$PROJECT_DIR"

# Run all pipeline steps sequentially
for step in 01_ingest.py 02_clean_flatten.py 03_features.py 04_analytics.py 05_dashboard.py; do
  echo "==> Running $step with SPARK_MASTER=$SPARK_MASTER"
  "$PYTHON_BIN" "pipeline/$step"
done

echo "All pipeline steps completed successfully."