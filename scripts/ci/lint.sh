#!/usr/bin/env bash
set -euo pipefail
mkdir -p reports
ruff --version
black --version
ruff check . --output-format=github | tee reports/ruff.txt
black --check --diff . | tee reports/black.txt