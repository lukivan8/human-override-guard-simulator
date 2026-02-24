#!/usr/bin/env bash
set -euo pipefail

export LC_ALL=C

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_NAME="${1:-human-override-guard-student-pack.tar.gz}"
OUT_PATH="${ROOT_DIR}/${OUT_NAME}"

cd "${ROOT_DIR}"

tar \
  --exclude='.git' \
  --exclude='.venv' \
  --exclude='.pytest_cache' \
  --exclude='logs' \
  --exclude='*.egg-info' \
  --exclude='__pycache__' \
  -czf "${OUT_PATH}" \
  README.md TASK.md pyproject.toml sim tests .gitignore scripts

echo "Created: ${OUT_PATH}"
