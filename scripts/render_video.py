#!/usr/bin/env python3
"""
Single-command headless video renderer for Video Editor AI (Remotion):
  python3 scripts/render_video.py work/timeline.json --out output/result.mp4
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _stage_media_if_local(src: str, media_dir: Path) -> str:
    if not src or src.startswith(("http://", "https://", "data:")):
        return src
    p = Path(src)
    if not p.is_absolute():
        cand = (ROOT / p).resolve()
        if not cand.is_file():
            return src
        p = cand
    if not p.is_file():
        raise FileNotFoundError(f"Media file not found: {src}")
    media_dir.mkdir(parents=True, exist_ok=True)
    dst = media_dir / p.name
    if p.resolve() != dst.resolve():
        shutil.copy2(p, dst)
    return f"media/{dst.name}"


def prepare_props(timeline_path: Path) -> Path:
    data = json.loads(timeline_path.read_text(encoding="utf-8"))
    media_dir = ROOT / "public" / "media"

    if isinstance(data.get("bgm"), dict) and data["bgm"].get("src"):
        data["bgm"]["src"] = _stage_media_if_local(str(data["bgm"]["src"]), media_dir)

    for sc in data.get("scenes", []):
        if isinstance(sc, dict):
            if sc.get("src"):
                sc["src"] = _stage_media_if_local(str(sc["src"]), media_dir)
            if sc.get("imageSrc"):
                sc["imageSrc"] = _stage_media_if_local(str(sc["imageSrc"]), media_dir)

    staged = timeline_path.with_suffix(".staged.json")
    staged.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return staged


def main() -> int:
    parser = argparse.ArgumentParser(description="Render timeline.json into MP4 via headless Remotion.")
    parser.add_argument("timeline", help="Path to timeline JSON file (e.g. work/timeline.json).")
    parser.add_argument("--out", default="output/video.mp4", help="Output MP4 path.")
    parser.add_argument("--comp", default="MainVideo", help="Remotion composition ID (default: MainVideo).")
    args = parser.parse_args()

    tl_path = Path(args.timeline)
    if not tl_path.is_absolute():
        tl_path = (Path.cwd() / tl_path).resolve()
    if not tl_path.is_file():
        print(f"[error] Timeline JSON not found: {tl_path}", file=sys.stderr)
        return 1

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = (ROOT / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    staged_props = prepare_props(tl_path)
    npx_bin = shutil.which("npx") or "npx"
    cmd = [
        npx_bin,
        "remotion",
        "render",
        "src/index.ts",
        args.comp,
        str(out_path),
        f"--props={staged_props}",
    ]
    print(f"[run] {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        return res.returncode
    if not out_path.is_file():
        print(f"[error] Render finished without output file: {out_path}", file=sys.stderr)
        return 1
    print(f"[ok] Rendered MP4: {out_path} ({out_path.stat().st_size / 1024 / 1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
