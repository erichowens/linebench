#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

echo "[SMOKE] Creating venv and verifying Python..."
# Make bootstrap non-interactive
export UV_VENV_CLEAR=1
bash scripts/bootstrap.sh

# Activate venv and ensure editable install
source .venv/bin/activate
# Ensure pip exists in uv venv and install package deps
python -m ensurepip --upgrade || true
python -m pip install --upgrade pip wheel setuptools
python -m pip install -e .

# Start API in background (capture PID)
echo "[SMOKE] Starting API (background) ..."
nohup python -m uvicorn services.api.main:app --host 127.0.0.1 --port 8000 --reload >/tmp/linebench_api.log 2>&1 &
API_PID=$!
echo $API_PID > /tmp/linebench_api.pid

# Run smoke pipeline and build viewer manifest
echo "[SMOKE] Running smoke pipeline..."
python python/linebench/runner_smoke.py --limit 5 --out results/run_smoke || {
  echo "[SMOKE] runner_smoke.py failed; tailing API log for context:" >&2
  tail -n 100 /tmp/linebench_api.log || true
  kill ${API_PID} || true
  exit 1
}

echo "[SMOKE] Building viewer manifest..."
python python/linebench/build_gallery_manifest.py

echo "[SMOKE] Done. Open results/run_smoke/index.html"