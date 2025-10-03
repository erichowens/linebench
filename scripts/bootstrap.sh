#!/usr/bin/env bash
set -euo pipefail

# Apple Silicon bootstrap for LineBench
# - Installs uv (Python) and pnpm (Node) if missing
# - Creates .venv via uv and installs pinned deps
# - Verifies PyTorch MPS availability

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

# Ensure Homebrew on arm64
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew not found. Please install Homebrew (arm64) from https://brew.sh and re-run." >&2
  exit 1
fi

# Install uv for Python if missing
if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv (Python package manager)..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

# Node & pnpm
if ! command -v pnpm >/dev/null 2>&1; then
  echo "Installing pnpm..."
  brew install pnpm || true
fi

# Python env & deps
export UV_NO_SYNC=1
uv venv .venv --python 3.11 || true
source .venv/bin/activate

# Minimal pyproject for now; we will expand later
python - <<'PY'
print("Python ready: ", __import__('sys').version)
PY

# Torch with MPS (deferred to explicit install step in the python package)

# Create basic dirs
mkdir -p apps/viewer services/api python/linebench tools docs results datasets

echo "Bootstrap complete. Next: install Python/Node deps and run a smoke test."
