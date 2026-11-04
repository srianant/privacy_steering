#!/usr/bin/env bash
# Generate Figure 1 (paper/figures/fig1_checks_raw.png) with Nano Banana 2 via paperbanana.
#   GOOGLE_API_KEY=... scripts/fig1_generate.sh [extra paperbanana args]
# Model id verified on aistudio.google.com/docs/models on 2026-11-04: Nano Banana 2 = gemini-3.1-flash-image.
# The label list the image must match is paper/figures/fig1_labels.md; the prompt is paper/figures/fig1_source.txt.
# Iteration outputs go to $OUT_DIR (default: a scratch directory), never into the repo.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
: "${GOOGLE_API_KEY:?set GOOGLE_API_KEY in the environment (never in a file)}"
OUT_DIR="${OUT_DIR:-${TMPDIR:-/tmp}/paperbanana_fig1}"
mkdir -p "$OUT_DIR"
CAPTION='A steering pipeline in five stages, left to right; under four of them the failure point found in that stage (red) and the check that catches it (green). Only the fixed labels; no numbers.'
exec uvx --from "paperbanana[mcp]" paperbanana generate \
  -i "$ROOT/paper/figures/fig1_source.txt" \
  -c "$CAPTION" \
  -o "$ROOT/paper/figures/fig1_checks_raw.png" \
  --output-dir "$OUT_DIR" \
  --image-provider google_imagen --image-model "${IMAGE_MODEL:-gemini-3.1-flash-image}" \
  --aspect-ratio 16:9 --format png --no-save-prompts \
  "$@"
