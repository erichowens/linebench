#!/usr/bin/env bash
set -euo pipefail
mkdir -p reports
pytest -q --maxfail=1 --disable-warnings \
  --junitxml=reports/junit.xml \
  --cov=. --cov-report=xml:reports/coverage.xml --cov-report=html:reports/htmlcov