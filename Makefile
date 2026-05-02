VENV ?= .venv

PY := $(shell if [ -x "$(VENV)/bin/python" ]; then echo "$(VENV)/bin/python"; elif [ -x "$(VENV)/Scripts/python.exe" ]; then echo "$(VENV)/Scripts/python.exe"; else echo "python3"; fi)
PIP := $(PY) -m pip
UVICORN := $(PY) -m uvicorn
PYTEST := $(PY) -m pytest

.PHONY: all install venv tun test clean

all: help

help:
	@echo "Makefile targets:"
	@echo "  install  - create virtualenv (if needed) and install requirements"
	@echo "  tun      - run the FastAPI app with uvicorn"
	@echo "  test     - run the test suite with coverage (term-missing)"
	@echo "  clean    - remove virtualenv (dangerous) and pycache"

venv:
	@if [ ! -d "$(VENV)" ]; then \
		echo "Creating virtualenv at $(VENV)..."; \
		$(PY) -m venv $(VENV); \
		$(PIP) install --upgrade pip setuptools wheel; \
	else \
		echo "Virtualenv $(VENV) already exists."; \
	fi

install: venv
	@echo "Installing requirements from requirements.txt..."
	$(PIP) install -r requirements.txt

tun:
	@echo "Starting Uvicorn (http://127.0.0.1:8000)..."
	$(UVICORN) app.main:app --host 127.0.0.1 --port 8000

test:
	@echo "Running tests with coverage..."
	$(PYTEST) --cov=app --cov-report=term-missing

clean:
	@echo "Removing Python caches..."
	-find . -type d -name "__pycache__" -exec rm -rf {} + || true
	-find . -type f -name "*.pyc" -delete || true
	@echo "Note: virtualenv not removed by default. To remove $(VENV) manually, run: rm -rf $(VENV)"
