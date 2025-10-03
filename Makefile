# Commands

smoke:
	@echo "[SMOKE] Creating venv and verifying Python..." && \
	bash scripts/bootstrap.sh && \
	echo "[SMOKE] Starting API (background) ..." && \
	. .venv/bin/activate && \
	python -m uvicorn services.api.main:app --host 127.0.0.1 --port 8000 --reload &
