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
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _default_frames_cache() -> str:
    tmp_root = Path("/tmp") if Path("/tmp").is_dir() else Path(tempfile.gettempdir())
    return str(tmp_root / "hf_frames")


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
    print(f"[run] {' '.join(cmd)}", flush=True)
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    lines: list[str] = []
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
        lines.append(line)
    rc = proc.wait()
    if rc != 0:
        joined = "".join(lines)
        if "ERR_BLOCKED_BY_ADMINISTRATOR" in joined:
            print(
                "\n[BLOCKED] Chrome blocked localhost/127.0.0.1 (net::ERR_BLOCKED_BY_ADMINISTRATOR).\n"
                "Do NOT retry HyperFrames browser check/render. Switch immediately to "
                "scripts/py_compositor_utils.py (OpenCV + Pillow + NumPy -> FFmpeg).",
                file=sys.stderr,
                flush=True,
            )
            raise SystemExit(2)
        raise SystemExit(rc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint, check, and render a HyperFrames project to MP4.")
    parser.add_argument("project", nargs="?", default=".", help="Path to folder containing index.html (default: repo root).")
    parser.add_argument("--out", default="output/result.mp4", help="Output MP4 path.")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30).")
    parser.add_argument("--frames-cache-dir", default=_default_frames_cache(), help="Temp frame cache dir (default: /tmp/hf_frames).")
    parser.add_argument("--skip-check", action="store_true", help="Skip headless check gate before render.")
    parser.add_argument("--lint-only", action="store_true", help="Run hyperframes lint only and exit.")
    args = parser.parse_args()

    proj_dir = Path(args.project)
    if not proj_dir.is_absolute():
        proj_dir = (Path.cwd() / proj_dir).resolve()
    if not (proj_dir / "index.html").is_file():
        print(f"[error] index.html not found inside {proj_dir}", file=sys.stderr)
        return 1

    env = _build_env()
    npx_bin = shutil.which("npx", path=env.get("PATH")) or "npx"

    _run_step([npx_bin, "hyperframes", "lint", str(proj_dir)], cwd=ROOT, env=env)
    if args.lint_only:
        return 0

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = (ROOT / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not args.skip_check:
        _run_step([npx_bin, "hyperframes", "check", str(proj_dir)], cwd=ROOT, env=env)

    cache_dir = Path(args.frames_cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Note: HyperFrames reads HYPERFRAMES_BROWSER_PATH from env; do NOT pass --browser-path CLI flag.
    render_cmd = [
        npx_bin, "hyperframes", "render", str(proj_dir),
        "--output", str(out_path),
        "--fps", str(args.fps),
        "--frames-cache-dir", str(cache_dir),
    ]

    _run_step(render_cmd, cwd=ROOT, env=env)

    if not out_path.is_file():
        print(f"[error] Render finished without output file: {out_path}", file=sys.stderr)
        return 1
    print(f"[ok] Rendered MP4: {out_path} ({out_path.stat().st_size / 1024 / 1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
