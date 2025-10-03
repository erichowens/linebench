# Commands

smoke:
	@echo "[SMOKE] Creating venv and verifying Python..." && \
	bash scripts/bootstrap.sh && \
	echo "[SMOKE] Starting API (background) ..." && \
	. .venv/bin/activate && \
	python -m uvicorn services.api.main:app --host 127.0.0.1 --port 8000 --reload &

pexels:
	. .venv/bin/activate && \
	python python/linebench/cli_pexels.py --categories datasets/pexels_categories.yaml --max-items 50

wireframe:
	. .venv/bin/activate && \
	python python/linebench/data/ingest_wireframe.py --url $(URL) --name wireframe

yud:
	. .venv/bin/activate && \
	python python/linebench/data/ingest_yud.py --url $(URL) --name yud
