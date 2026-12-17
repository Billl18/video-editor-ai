#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then
  echo "[error] Node.js / npm is required." >&2
  exit 1
fi

if [ ! -d "node_modules/@remotion/cli" ]; then
  npm install --no-audit --no-fund
fi

npx remotion browser ensure || true
echo "[ok] Video Editor AI (Remotion) ready at $ROOT_DIR"
