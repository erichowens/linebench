# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Common commands (from repo root)

- Bootstrap local dev environment (Apple Silicon friendly):
  - bash scripts/bootstrap.sh
  - What it does: ensures Homebrew, installs uv (Python), installs pnpm if missing, creates .venv, scaffolds directories.

- Activate virtualenv and install Python deps from pyproject:
  - source .venv/bin/activate && pip install -e .
  - Note: Uses pyproject.toml for dependencies; editable install exposes the linebench package.

- Start the FastAPI dev server (hot reload):
  - source .venv/bin/activate && python -m uvicorn services.api.main:app --host 127.0.0.1 --port 8000 --reload
  - Health check: curl http://127.0.0.1:8000/api/health

- Quick smoke run (baseline LSD on tiny sample) and viewer artifacts:
  - make smoke
  - Or, in steps:
    - source .venv/bin/activate && python python/linebench/runner_smoke.py --limit 5 --out results/run_smoke
    - source .venv/bin/activate && python python/linebench/build_gallery_manifest.py
    - Then open results/run_smoke/index.html in your browser.

- Ingest datasets (writes under LINEBENCH_DATA_DIR or ~/datasets):
  - Wedding (personal repo path required):
    - make wedding  # defaults to --src /Users/erichowens/coding/our-wedding-photos
  - Wireframe (must provide URL to archive):
    - source .venv/bin/activate && python python/linebench/data/ingest_wireframe.py --url <DIRECT_ARCHIVE_URL> --name wireframe
  - YUD (must provide URL to zip):
    - source .venv/bin/activate && python python/linebench/data/ingest_yud.py --url <DIRECT_ZIP_URL> --name yud
  - Pexels categories (requires PEXELS_API_KEY):
    - make pexels  # downloads and normalizes a small set per category

- One-off detection on a single image (prints JSON or saves to file):
  - source .venv/bin/activate && python python/linebench/cli_detect.py /absolute/path/to/image.jpg --out results/sample/detections.json

- Lint and format (optional, if not installed: pip install ruff black):
  - Ruff check: source .venv/bin/activate && python -m ruff .
  - Black check: source .venv/bin/activate && python -m black --check .
  - Format with Black: source .venv/bin/activate && python -m black .

Notes on tests: a formal test suite is not yet present; use make smoke and the overlay gallery as the current verification path. When pytest is added, prefer: source .venv/bin/activate && pytest -q and for a single test file: pytest -q path/to/test_file.py::TestClass::test_case

## Secrets and environment

- Required/optional environment variables
  - PEXELS_API_KEY  Required for Pexels ingestion (used in python/linebench/data/pexels.py via python-dotenv)
  - LINEBENCH_DATA_DIR  Optional root directory for datasets; defaults to ~/datasets if unset (see python/linebench/data/paths.py)

- Where to store locally
  - Create a .env file at the repository root (not committed) with entries like:
    - PEXELS_API_KEY={{your_key}}
  - The code loads environment from .env automatically (load_dotenv in pexels.py).

- Where to retrieve keys
  - PEXELS_API_KEY: generate from your Pexels account. If you already have an org secret store (e.g., 1Password, Doppler, AWS SSM), add an entry there and reference it during local setup.

- CI/CD
  - No CI pipeline is present in this repo yet. When CI is added, replicate the same environment variables in the CI secret store and never commit secrets.

Fixit items for production hygiene
- Add .env to .gitignore to prevent accidental commits.
- Add a minimal CI that validates smoke pipeline and the API health endpoint.

## Project architecture (high level)

- Python package: python/linebench
  - detectors/  Detector interface and implementations
    - base.py  Abstract Detector with load/detect/metadata contract
    - lsd.py  Classical line segment detector via OpenCV (ximgproc FastLineDetector if available; Hough fallback)
  - data/  Dataset ingestion and location helpers
    - paths.py  Resolves LINEBENCH_DATA_DIR or falls back to ~/datasets
    - ingest_wedding.py  Crawls personal wedding photos, normalizes to PNG, writes index.json
    - ingest_wireframe.py  Downloads/extracts Wireframe
    - ingest_yud.py  Downloads/extracts York Urban Database
    - pexels.py  Pexels API download + normalization with dedup and index.json (requires PEXELS_API_KEY)
  - schemas.py  Dataclasses for Line, Junction, ImageSize, ModelMeta, Detections
  - visualize.py  Renders overlays of detections on images (writes PNG)
  - runner_smoke.py  End-to-end small run over sample indices with LSD; emits JSON + overlay images
  - cli_detect.py  Single-image CLI producing Detections JSON
  - build_gallery_manifest.py  Generates manifest.json and a simple HTML gallery for smoke outputs

- API service: services/api/main.py
  - FastAPI app exposing /api/health for basic liveness. Extend here to serve results, metrics, or trigger runs.

- Web viewer: apps/viewer (placeholder)
  - Planned Next.js + Magic UI + shadcn/ui viewer to browse artifacts and interactive comparisons.

- Makefile targets
  - smoke, run-smoke, pexels, wireframe, yud, wedding encapsulate common workflows. Targets expect the virtualenv to be present and, for networked ingestions, valid URLs/keys.

## Data flow and artifacts

- Inputs
  - Datasets under LINEBENCH_DATA_DIR (or ~/datasets):
    - wedding/  normalized PNGs + index.json
    - pexels/<category>/  normalized PNGs + index.json
    - wireframe/, yud/  extracted archives

- Processing
  - runner_smoke.py iterates index.json entries, runs LSDDetector, writes per-image Detections JSON and overlay PNGs.

- Outputs
  - results/run_smoke/<dataset>/  per-image detections (*.json) and overlays (*_overlay.png)
  - results/run_smoke/manifest.json and index.html via build_gallery_manifest.py for quick visual inspection.

## References

- README.md highlights: unified metrics (planned), Apple Silicon defaults, Magic UI viewer, background screenshot tests (planned). Quick start describes secrets in .env, bootstrap, and smoke path.
- Key entry points and files:
  - Makefile
  - scripts/bootstrap.sh
  - services/api/main.py
  - python/linebench/* (detectors, data ingestion, schemas, visualize, runners)