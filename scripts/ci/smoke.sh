#!/usr/bin/env bash
set -euo pipefail
mkdir -p reports
python scripts/smoke/health_check.py | tee reports/smoke.txt