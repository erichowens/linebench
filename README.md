# LineBench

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
