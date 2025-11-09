# LineBench

Wireframes
- Evaluation (all-in-one): docs/wireframe/evaluation.md
- Gallery: docs/wireframe/gallery.md
- Image detail: docs/wireframe/image_detail.md
- Compare: docs/wireframe/compare.md
- Gallery: docs/wireframe/gallery.md
- Image detail: docs/wireframe/image_detail.md
- Compare: docs/wireframe/compare.md

[![CI](https://github.com/erichowens/linebench/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/erichowens/linebench/actions/workflows/ci.yml)

A reproducible, Apple Silicon–friendly benchmarking and visualization suite to compare line and junction detectors (SOLD2, ScaleLSD, LINEA, LSDNet, Deep Hough, classical LSD, etc.) across benchmarks (Wireframe, YUD) and real-world photo sets (wedding photos, Pexels categories).

Highlights
- Unified inference + metrics (sAP, sF, junction AP/F1) with reproducible pins
- Apple Silicon/MPS support by default (PyTorch MPS), CPU fallback when needed
- Magic UI–styled glassmorphic web viewer (Next.js + shadcn/ui) for interactive comparisons
- Visual evidence: Playwright background screenshot tests and automated checks
- **VLM "aesthetics" judge** for per-image model rankings and explanations (Claude 3.5 Sonnet or GPT-4 Vision)

VLM Judge
The VLM (Vision Language Model) judge evaluates detector results using AI vision models to provide qualitative assessments:
- Analyzes overlay images showing detected lines and junctions
- Provides rankings and detailed explanations for each detector
- Supports Anthropic Claude 3.5 Sonnet (default) and OpenAI GPT-4 Vision
- Integrates seamlessly into the evaluation pipeline

Usage:
```bash
# Run smoke test with VLM judgment
make run-smoke-vlm  # requires ANTHROPIC_API_KEY or OPENAI_API_KEY in .env

# Or manually judge specific results
python -m linebench.cli_vlm_judge --results results/run_smoke/wedding --provider anthropic
```

See `.env.sample` for API key configuration.

End-vision (12–18 months)
- A one-command pipeline that downloads datasets, runs multiple detectors on Apple Silicon, computes standardized metrics, and publishes an interactive web gallery for visual + quantitative comparison.
- Web viewer supports side-by-side overlays, threshold sliders, and per-image model rankings with VLM explanations.
- Public CI runs nightly smoke + weekly benchmarks; artifacts and dashboards are retained for regression tracking.
- Clear, educational docs on how detectors and shaders work, with guided examples and code comments.

Roadmap (prioritized)
- Must do
  - ✅ Solid CI: lint (ruff), format (black), unit tests, health smoke; merges require green CI
  - ✅ Dataset ingestion (Wireframe, YUD, Pexels, wedding) with consistent index.json schema
  - ✅ Baseline detectors (LSD and one learning-based) with a shared Detector contract
  - ✅ Results manifest + simple gallery; upgrade path to Next.js viewer
  - ✅ VLM "aesthetics" judge with per-image explanations
- Nice to do
  - Coverage and docs dashboards; CHANGELOG automation
  - Dockerized reproducible runner
  - Additional detectors (ScaleLSD, LINEA, LSDNet, Deep Hough)
- Can't do
  - Bundle licensed datasets in the repo; we only provide ingestors and local paths
- Shouldn't do
  - Hardcode secrets in code or YAML; always use .env and CI secrets
- Won't do
  - Proprietary eval without clear licenses and attribution plans

ASCII wireframes
- Gallery (simple HTML now, Next.js later)
```
+--------------------------------------------------+
| Header: LineBench | Dataset: wireframe | Filters |
|--------------------------------------------------|
| [thumb]  [thumb]  [thumb]  [thumb]  [thumb]      |
|                                                  |
| Pagination: < 1 2 3 ... >                        |
+--------------------------------------------------+
```
- Image detail overlay
```
+-----------------------------------------------+
| Back | Model: LSD | Threshold: [====----]     |
|-----------------------------------------------|
|  [ Base image ]   [ Overlay: lines/junctions ] |
|  Toggle: [ ] lines  [ ] junctions               |
|  Metrics: sAP=..  sF=..  jAP=..                |
+-----------------------------------------------+
```

Quick start (once the scaffold is complete)
1) Add secrets to a root .env (not committed):
   - PEXELS_API_KEY={{your_key}}
   - Optional: OPENAI_API_KEY or ANTHROPIC_API_KEY
2) Run bootstrap:
   - scripts/bootstrap.sh
3) Ingest datasets and run a smoke test:
   - make smoke  # will run SOLD2 + LSD on a tiny set and build the viewer

Structure (planned)
- apps/viewer: Next.js viewer (Magic UI + shadcn/ui)
- services/api: FastAPI orchestration & results API
- python/linebench: detectors, datasets, metrics, runner, VLM judge
- datasets: managed data (wireframe, yud, wedding, pexels)
- results: artifacts, overlays, metrics, judge outputs
- tools: CLIs and helpers
- docs: living documentation (CLAUDE.md, WARP.md, AGENTS.md, RATIONALE.md, CHANGELOG.md)

License and attributions
- MIT (see LICENSE). Respect detector and dataset licenses; track attributions in DETECTORS.md and DATASETS.md.

A reproducible, Apple Silicon–friendly benchmarking and visualization suite to compare line and junction detectors (SOLD2, ScaleLSD, LINEA, LSDNet, Deep Hough, classical LSD, etc.) across benchmarks (Wireframe, YUD) and real-world photo sets (wedding photos, Pexels categories).

Highlights
- Unified inference + metrics (sAP, sF, junction AP/F1) with reproducible pins
- Apple Silicon/MPS support by default (PyTorch MPS), CPU fallback when needed
- Magic UI–styled glassmorphic web viewer (Next.js + shadcn/ui) for interactive comparisons
- Visual evidence: Playwright background screenshot tests and automated checks
- Optional VLM "aesthetics" judge for per-image model rankings and explanations

Quick start (once the scaffold is complete)
1) Add secrets to a root .env (not committed):
   - PEXELS_API_KEY={{your_key}}
   - Optional: OPENAI_API_KEY or ANTHROPIC_API_KEY
2) Run bootstrap:
   - scripts/bootstrap.sh
3) Ingest datasets and run a smoke test:
   - make smoke  # will run SOLD2 + LSD on a tiny set and build the viewer

Structure (planned)
- apps/viewer: Next.js viewer (Magic UI + shadcn/ui)
- services/api: FastAPI orchestration & results API
- python/linebench: detectors, datasets, metrics, runner, VLM judge
- datasets: managed data (wireframe, yud, wedding, pexels)
- results: artifacts, overlays, metrics, judge outputs
- tools: CLIs and helpers
- docs: living documentation (CLAUDE.md, WARP.md, AGENTS.md, RATIONALE.md, CHANGELOG.md)

License and attributions
- Respect detector and dataset licenses; attributions tracked in DETECTORS.md and DATASETS.md.
