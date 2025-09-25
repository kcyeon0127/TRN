#!/usr/bin/env bash
set -euo pipefail

if command -v conda >/dev/null 2>&1; then
  echo "[setup] Using conda environment.yml"
  conda env update -f environment.yml --prune
elif command -v poetry >/dev/null 2>&1; then
  echo "[setup] Using poetry"
  poetry install --with dev
else
  echo "[setup] Falling back to pip install"
  python -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
fi
