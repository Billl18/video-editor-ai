#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

NODE_VER="22.24.0"
NODE_SHA256="d97f6cf3dcda8aac8401ffc168b0e6b6debb387a10816752e40e4bc88de33fa2"
NODE_DIR="$ROOT_DIR/.tools/node-v${NODE_VER}-linux-x64"

need_node22() {
  if ! command -v node >/dev/null 2>&1; then
    return 0
  fi
  local cur
  cur="$(node -v | sed 's/^v//')"
  local maj min
  maj="${cur%%.*}"
  min="${cur#*.}"; min="${min%%.*}"
  if [ "$maj" -lt 22 ] || { [ "$maj" -eq 22 ] && [ "$min" -lt 19 ]; }; then
    return 0
  fi
  return 1
}

if need_node22; then
  if [ ! -x "$NODE_DIR/bin/node" ]; then
    echo "== Installing portable Node.js v${NODE_VER} into .tools/ =="
    mkdir -p "$ROOT_DIR/.tools"
    TGZ="$ROOT_DIR/.tools/node-v${NODE_VER}-linux-x64.tar.xz"
    curl -fL --retry 3 -o "$TGZ.part" "https://nodejs.org/dist/v${NODE_VER}/node-v${NODE_VER}-linux-x64.tar.xz"
    if command -v sha256sum >/dev/null 2>&1; then
      [ "$(sha256sum "$TGZ.part" | cut -d' ' -f1)" = "$NODE_SHA256" ]
    fi
    mv "$TGZ.part" "$TGZ"
    tar -xJf "$TGZ" -C "$ROOT_DIR/.tools"
    rm -f "$TGZ"
  fi
  export PATH="$NODE_DIR/bin:$PATH"
fi

echo "[ok] node: $(node -v)"
command -v ffmpeg >/dev/null 2>&1 || { echo "[error] ffmpeg not found in PATH" >&2; exit 1; }
echo "[ok] ffmpeg: $(command -v ffmpeg)"

if [ ! -d "$ROOT_DIR/node_modules/hyperframes" ]; then
  npm install --no-audit --no-fund
fi

if [ -f "$ROOT_DIR/node_modules/gsap/dist/gsap.min.js" ]; then
  mkdir -p "$ROOT_DIR/assets"
  cp -f "$ROOT_DIR/node_modules/gsap/dist/gsap.min.js" "$ROOT_DIR/assets/gsap.min.js"
fi

npx hyperframes --help >/dev/null
echo "[ok] HyperFrames Video Editor ready at $ROOT_DIR"
