#!/usr/bin/env python3
"""
Single-command headless HyperFrames renderer (automatically uses portable .tools/ Node 22):
  python3 scripts/render_video.py . --out output/result.mp4
  python3 scripts/render_video.py work/my_clip --out output/my_clip.mp4 --fps 30
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _build_env() -> dict[str, str]:
    env = os.environ.copy()
    tools_dir = ROOT / ".tools"
    if tools_dir.is_dir():
        for cand in sorted(tools_dir.glob("node-v22*-linux-x64/bin")):
            if (cand / "node").is_file():
                env["PATH"] = f"{cand}:{env.get('PATH', '')}"
                break

    if not env.get("HYPERFRAMES_BROWSER_PATH"):
        for br in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
            if Path(br).is_file():
                env["HYPERFRAMES_BROWSER_PATH"] = br
                break
    return env


def _run_step(cmd: list[str], cwd: Path, env: dict[str, str]) -> None:
    print(f"[run] {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=str(cwd), env=env)
    if res.returncode != 0:
        raise SystemExit(res.returncode)


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint, check, and render a HyperFrames project to MP4.")
    parser.add_argument("project", nargs="?", default=".", help="Path to folder containing index.html (default: repo root).")
    parser.add_argument("--out", default="output/result.mp4", help="Output MP4 path.")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30).")
    parser.add_argument("--skip-check", action="store_true", help="Skip headless check gate before render.")
    args = parser.parse_args()

    proj_dir = Path(args.project)
    if not proj_dir.is_absolute():
        proj_dir = (Path.cwd() / proj_dir).resolve()
    if not (proj_dir / "index.html").is_file():
        print(f"[error] index.html not found inside {proj_dir}", file=sys.stderr)
        return 1

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = (ROOT / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    env = _build_env()
    npx_bin = shutil.which("npx", path=env.get("PATH")) or "npx"

    _run_step([npx_bin, "hyperframes", "lint", str(proj_dir)], cwd=ROOT, env=env)
    if not args.skip_check:
        _run_step([npx_bin, "hyperframes", "check", str(proj_dir)], cwd=ROOT, env=env)

    render_cmd = [
        npx_bin, "hyperframes", "render", str(proj_dir),
        "--output", str(out_path),
        "--fps", str(args.fps),
    ]
    if env.get("HYPERFRAMES_BROWSER_PATH"):
        render_cmd.extend(["--browser-path", env["HYPERFRAMES_BROWSER_PATH"]])

    _run_step(render_cmd, cwd=ROOT, env=env)

    if not out_path.is_file():
        print(f"[error] Render finished without output file: {out_path}", file=sys.stderr)
        return 1
    print(f"[ok] Rendered MP4: {out_path} ({out_path.stat().st_size / 1024 / 1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
