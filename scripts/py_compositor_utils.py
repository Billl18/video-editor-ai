#!/usr/bin/env python3
"""
Anti-corrupt video, audio, SFX, and subtitle utilities for the Python compositor
fallback (OpenCV + Pillow + NumPy -> FFmpeg) when headless Chrome blocks localhost.
"""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import wave
from pathlib import Path
from typing import Iterator

import numpy as np


class FFmpegFrameWriter:
    """Stream BGR24 frames safely to FFmpeg (-g fps -bf 0) via temp file + atomic rename."""

    def __init__(
        self,
        out_path: str | Path,
        width: int,
        height: int,
        fps: int = 30,
        crf: int = 18,
        preset: str = "medium",
    ) -> None:
        self.out_path = Path(out_path)
        self.out_path.parent.mkdir(parents=True, exist_ok=True)
        self.tmp_path = self.out_path.with_name(f"{self.out_path.stem}_tmp{self.out_path.suffix}")
        self.width = int(width)
        self.height = int(height)
        self.fps = int(fps)
        self.frames_written = 0

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{self.width}x{self.height}",
            "-r", str(self.fps),
            "-i", "-",
            "-an",
            "-c:v", "libx264",
            "-preset", preset,
            "-crf", str(crf),
            "-g", str(self.fps),
            "-bf", "0",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            str(self.tmp_path),
        ]
        self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)

    def write(self, frame_bgr: np.ndarray) -> None:
        if self._proc.stdin is None:
            raise RuntimeError("FFmpeg stdin is closed")
        if frame_bgr.shape[0] != self.height or frame_bgr.shape[1] != self.width:
            raise ValueError(f"Expected {self.width}x{self.height}, got {frame_bgr.shape[1]}x{frame_bgr.shape[0]}")
        if frame_bgr.dtype != np.uint8:
            frame_bgr = np.clip(frame_bgr, 0, 255).astype(np.uint8)
        self._proc.stdin.write(np.ascontiguousarray(frame_bgr).tobytes())
        self.frames_written += 1

    def close(self) -> Path:
        if self._proc.stdin is not None:
            self._proc.stdin.flush()
            self._proc.stdin.close()
        stderr_bytes = self._proc.stderr.read() if self._proc.stderr else b""
        rc = self._proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed (rc={rc}): {stderr_bytes.decode('utf-8', 'replace')[-800:]}")
        os.replace(self.tmp_path, self.out_path)
        return self.out_path

    def __enter__(self) -> "FFmpegFrameWriter":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is not None:
            if self._proc.stdin is not None and not self._proc.stdin.closed:
                self._proc.stdin.close()
            self._proc.kill()
            self._proc.wait()
            return
        self.close()


def verify_video_integrity(
    video_path: str | Path,
    expected_frames: int | None = None,
    fps: float | None = None,
    tolerance_frames: int = 2,
) -> dict:
    """Run ffprobe -v error -count_frames and assert zero decode errors & expected frame count."""
    p = Path(video_path)
    if not p.is_file() or p.stat().st_size == 0:
        raise RuntimeError(f"Video file missing or empty: {p}")

    res = subprocess.run(
        [
            "ffprobe", "-v", "error", "-count_frames",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height,nb_read_frames,duration,avg_frame_rate",
            "-of", "json", str(p),
        ],
        capture_output=True, text=True,
    )
    if res.returncode != 0 or (res.stderr and res.stderr.strip()):
        raise RuntimeError(f"ffprobe integrity error on {p}: {res.stderr.strip()}")

    streams = json.loads(res.stdout or "{}").get("streams", [])
    if not streams:
        raise RuntimeError(f"No video stream found in {p}")
    st = streams[0]
    nb_frames = int(st.get("nb_read_frames") or 0)
    if nb_frames <= 0:
        raise RuntimeError(f"Video has 0 readable frames: {p}")

    if expected_frames is not None and abs(nb_frames - expected_frames) > tolerance_frames:
        raise RuntimeError(f"Frame count mismatch in {p}: got {nb_frames}, expected ~{expected_frames}")
    if fps is not None and st.get("duration"):
        dur_frames = round(float(st["duration"]) * float(fps))
        if abs(nb_frames - dur_frames) > tolerance_frames:
            raise RuntimeError(f"Duration*FPS mismatch in {p}: {nb_frames} vs ~{dur_frames}")
    return st


def iter_frames_sequential(video_path: str | Path) -> Iterator[tuple[int, np.ndarray]]:
    """Read video strictly sequentially with cap.read() (never cap.set()) to avoid seeking hangs."""
    import cv2

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")
    idx = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            yield idx, frame
            idx += 1
    finally:
        cap.release()


def safe_envelope(wave_arr: np.ndarray, power: float = 1.0) -> np.ndarray:
    """Wrap sine/power envelopes safely to prevent NaN from negative bases."""
    arr = np.maximum(0.0, np.asarray(wave_arr, dtype=np.float64))
    if power != 1.0:
        arr = arr ** power
    return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)


def write_wav_mono(path: str | Path, samples: np.ndarray, sample_rate: int = 48000) -> Path:
    """Write NaN-safe mono float [-1, 1] array to 16-bit PCM WAV."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    clean = np.nan_to_num(np.asarray(samples, dtype=np.float64), nan=0.0, posinf=1.0, neginf=-1.0)
    pcm = np.clip(clean * 32767.0, -32767.0, 32767.0).astype("<i2")
    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())
    return out


def make_sfx_wavs(out_dir: str | Path, sample_rate: int = 48000) -> dict[str, Path]:
    """Generate clean, NaN-free whoosh, pop, and riser WAV assets."""
    d = Path(out_dir)
    rng = np.random.default_rng(42)

    # Whoosh (0.28s)
    t_w = np.linspace(0.0, 0.28, int(sample_rate * 0.28), endpoint=False)
    env_w = safe_envelope(np.sin(math.pi * t_w / 0.28), power=1.6)
    noise = rng.normal(0.0, 1.0, size=t_w.shape[0])
    whoosh = np.convolve(noise, np.ones(18) / 18.0, mode="same") * env_w * 0.35

    # Pop (0.12s)
    t_p = np.linspace(0.0, 0.12, int(sample_rate * 0.12), endpoint=False)
    freq_p = 520.0 - 260.0 * (t_p / 0.12)
    env_p = np.exp(-t_p * 32.0) * safe_envelope(np.sin(math.pi * np.minimum(1.0, t_p / 0.02)))
    pop = np.sin(2.0 * math.pi * np.cumsum(freq_p) / sample_rate) * env_p * 0.45

    # Riser (0.45s)
    t_r = np.linspace(0.0, 0.45, int(sample_rate * 0.45), endpoint=False)
    freq_r = 90.0 + 240.0 * (t_r / 0.45) ** 2
    env_r = safe_envelope(np.sin(math.pi * t_r / 0.45), power=1.2) * (t_r / 0.45)
    riser = np.sin(2.0 * math.pi * np.cumsum(freq_r) / sample_rate) * env_r * 0.28

    return {
        "whoosh": write_wav_mono(d / "sfx_whoosh.wav", whoosh, sample_rate),
        "pop": write_wav_mono(d / "sfx_pop.wav", pop, sample_rate),
        "riser": write_wav_mono(d / "sfx_riser.wav", riser, sample_rate),
    }


def _norm_text(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def dedupe_jumpcut_subtitles(phrases: list[dict]) -> list[dict]:
    """
    Remove consecutive duplicate subtitle phrases produced at jump-cut boundaries.
    Each item expects keys: {'text': str, 'start': float, 'end': float}.
    """
    cleaned: list[dict] = []
    for item in phrases:
        txt = (item.get("text") or "").strip()
        if not txt:
            continue
        start = float(item["start"])
        end = max(start + 0.08, float(item["end"]))
        if cleaned:
            prev = cleaned[-1]
            if _norm_text(prev["text"]) == _norm_text(txt):
                # Merge duplicate boundary cue instead of double-flashing the same phrase
                prev["end"] = max(prev["end"], end)
                continue
            if start < prev["end"]:
                prev["end"] = max(prev["start"] + 0.05, start - 0.01)
        cleaned.append({**item, "text": txt, "start": start, "end": end})
    return cleaned


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, float(u)))
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0


def smooth_cx_track(cx_values: list[float], window: int = 15) -> list[float]:
    """Smooth per-frame face center X coordinates to avoid jittery 9:16 pans."""
    if not cx_values:
        return []
    arr = np.asarray(cx_values, dtype=np.float64)
    w = max(3, int(window) | 1)
    pad = w // 2
    padded = np.pad(arr, (pad, pad), mode="edge")
    kernel = np.hanning(w + 2)[1:-1]
    kernel /= kernel.sum()
    return np.convolve(padded, kernel, mode="valid").tolist()
