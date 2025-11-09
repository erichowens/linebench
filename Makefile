# Commands

smoke:
	bash scripts/smoke.sh

pexels:
	. .venv/bin/activate && \
	python python/linebench/cli_pexels.py --max-items 50

# Seed a minimal set for smoke (architecture only via default categories)
pexels-seed:
	. .venv/bin/activate && \
	python python/linebench/cli_pexels.py --max-items 8 --per-page 20

wireframe:
	. .venv/bin/activate && \
	python python/linebench/data/ingest_wireframe.py --url $(URL) --name wireframe

yud:
	. .venv/bin/activate && \
	python python/linebench/data/ingest_yud.py --url $(URL) --name yud

wedding:
	. .venv/bin/activate && \
	python python/linebench/data/ingest_wedding.py --src /Users/erichowens/coding/our-wedding-photos

run-smoke:
	. .venv/bin/activate && \
	python python/linebench/runner_smoke.py --limit 5 --out results/run_smoke && \
	python python/linebench/build_evaluation_manifest.py --results results/run_smoke --out apps/viewer-lite/sample.json && \
	python python/linebench/build_dataset_manifest.py --results results/run_smoke --out apps/viewer/public && \
	python python/linebench/clip_index.py --public apps/viewer/public

# Run smoke test with VLM judgment (requires ANTHROPIC_API_KEY or OPENAI_API_KEY)
run-smoke-vlm:
	. .venv/bin/activate && \
	python python/linebench/runner_smoke.py --limit 5 --out results/run_smoke && \
	python python/linebench/build_evaluation_manifest.py --results results/run_smoke --out apps/viewer-lite/sample.json --vlm && \
	python python/linebench/build_dataset_manifest.py --results results/run_smoke --out apps/viewer/public && \
	python python/linebench/clip_index.py --public apps/viewer/public

# Run comparison between LSD and SOLD2
compare:
	. .venv/bin/activate && \
	python python/linebench/runner_compare.py \
		--detectors lsd,sold2 \
		--images ~/datasets/wedding/index.json \
		--limit 3 \
		--out results/compare

# Serve comparison results
serve-compare:
	cd results/compare && python -m http.server 8889
