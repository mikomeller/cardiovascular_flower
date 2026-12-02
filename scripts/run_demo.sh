#!/usr/bin/env bash
# Author: Miko Meller | Version: 0.1.1 | Purpose: one-command demo (Nemotron if key set, else offline mock)
# Filename: run_demo.sh | Pathname: cardiovascular_flower/scripts/run_demo.sh
set -euo pipefail
cd "$(dirname "$0")/.."
BACKEND=mock; [ -n "${NEBIUS_API_KEY:-}" ] && BACKEND=nebius
for CASE in 0014_H_AO_COA BPM120; do
  uv run cardioflow --backend "$BACKEND" --case "$CASE" \
    "Simulate the blood flow through this patient's aorta and calculate pressure gradient, velocity distribution and wall shear stress."
done
