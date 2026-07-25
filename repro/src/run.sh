#!/usr/bin/env bash
# Fixed run command for every experiment node. Self-bootstraps uv if missing
# (the only system-pip use is the uv binary itself; all project deps come from
# the locked uv.lock via `uv sync --frozen`), then runs the cumulative verifier.
set -euo pipefail
cd "$(dirname "$0")/../.."
command -v uv >/dev/null 2>&1 || python -m pip install --quiet uv
uv sync --frozen
uv run --no-sync python repro/src/verify_all.py
