#!/usr/bin/env bash

set -euo pipefail

echo "==> Ruff lint"
uv run ruff check .

echo "==> Ruff formatting"
uv run ruff format --check .

echo "==> Django migration checks"
uv run python src/manage.py makemigrations --check --dry-run

echo "==> Django system checks"
uv run python src/manage.py check

echo ""
echo "✅ All checks passed"