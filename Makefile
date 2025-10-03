# Commands

smoke:
	bash scripts/smoke.sh

pexels:
	. .venv/bin/activate && \
	python python/linebench/cli_pexels.py --categories datasets/pexels_categories.yaml --max-items 50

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
	python python/linebench/runner_smoke.py --limit 5 --out results/run_smoke
