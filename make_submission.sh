#!/usr/bin/env bash
# Build a clean submission archive: source, docs, tests, evaluation evidence.
# Excludes .venv, model weights, caches, secrets, logs. Run from project root.
set -euo pipefail

cd "$(dirname "$0")"
NAME="agentic-research-ai-submission"
OUT="${NAME}.zip"
rm -f "$OUT"

zip -r "$OUT" . \
  -x '*.venv/*' \
  -x '*__pycache__/*' \
  -x '*.pyc' \
  -x '*.pytest_cache/*' \
  -x '*.git/*' \
  -x '*.DS_Store' \
  -x '*.gguf' \
  -x '*.log' \
  -x '*.env' \
  -x "${OUT}" >/dev/null

echo "Created $OUT"
echo "--- contents ---"
unzip -l "$OUT"
