.PHONY: install hooks build check lint format test e2e run clean

install:
	uv sync --all-extras

# Point git at the versioned hooks: gitleaks refuses a commit that holds a secret.
hooks:
	git config core.hooksPath .githooks

build:
	uv build

# Run it on the PC before merging and before tagging: nothing on GitHub does.
check: lint test

lint:
	uv run ruff check src tests scripts
	uv run ruff format --check src tests scripts
	uv run mypy

format:
	uv run ruff format src tests scripts
	uv run ruff check --fix src tests scripts

test:
	uv run pytest

# The end-to-end tier: the installed console script over stdio against the
# real gog v0.40.0, downloaded once into .cache/gog/ and SHA256-checked.
e2e:
	GOG_BRIDGE_E2E_GOG=$$(uv run python scripts/fetch_gog.py) uv run pytest -m e2e -v

run:
	uv run mcp-gog-bridge

clean:
	rm -rf dist .pytest_cache .ruff_cache .mypy_cache
	find src tests -name __pycache__ -type d -exec rm -rf {} +
