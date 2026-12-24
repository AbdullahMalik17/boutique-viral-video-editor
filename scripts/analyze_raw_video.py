#!/usr/bin/env python3
"""Analyze a raw boutique video using ffprobe/ffmpeg and generate analysis.json, edl.json, and contact_sheet.jpg."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def probe_video(video_path: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    res = run_cmd(cmd)
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {res.stderr.strip()}")
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise RuntimeError("No video stream found in input file.")

    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))
    rotation = 0
    for sd in v_stream.get("side_data_list", []):
        if "rotation" in sd:
            rotation = int(round(float(sd["rotation"])))
    if abs(rotation) in (90, 270):
        width, height = height, width

    fps_raw = v_stream.get("r_frame_rate", "30/1")
    num, den = (fps_raw.split("/") + ["1"])[:2]
    fps = round(float(num) / max(float(den), 1.0), 3)
    duration = float(data.get("format", {}).get("duration", v_stream.get("duration", 0.0)))

    return {
        "file": str(video_path.resolve()),
        "width": width,
        "height": height,
        "orientation": "vertical" if height >= width else "landscape",
        "aspectRatio": round(width / max(height, 1), 3),
        "fps": fps,
        "durationSec": round(duration, 3),
        "codec": v_stream.get("codec_name"),
        "hasAudio": a_stream is not None,
        "audioCodec": a_stream.get("codec_name") if a_stream else None,
        "rotationApplied": rotation,
    }


def detect_scene_cuts(video_path: Path, threshold: float = 0.28) -> list[float]:
    cmd = [
        "ffmpeg",
        "-i",
        str(video_path),
        "-filter_complex",
        f"select='gt(scene,{threshold})',showinfo",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd)
    cuts: list[float] = []
    for match in re.finditer(r"pts_time:([0-9]+(?:\.[0-9]+)?)", res.stderr):
        t = round(float(match.group(1)), 3)
        if not cuts or t - cuts[-1] >= 0.4:
            cuts.append(t)
    return cuts


def detect_silences(video_path: Path, noise_db: str = "-35dB", min_dur: float = 0.5) -> list[dict]:
    cmd = [
        "ffmpeg",
        "-i",
        str(video_path),
        "-af",
        f"silencedetect=noise={noise_db}:d={min_dur}",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd)
    silences: list[dict] = []
    start: float | None = None
    for line in res.stderr.splitlines():
        m_start = re.search(r"silence_start:\s*([0-9.]+)", line)
        if m_start:
            start = float(m_start.group(1))
        m_end = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m_end and start is not None:
            end = float(m_end.group(1))
            silences.append({"start": round(start, 3), "end": round(end, 3), "duration": round(end - start, 3)})
            start = None
    return silences


def build_contact_sheet(video_path: Path, duration: float, out_path: Path) -> bool:
    if duration <= 0:
        return False
    interval = max(1.0, round(duration / 12.0, 2))
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vf",
        f"fps=1/{interval},scale=270:-1,tile=4x3",
        "-frames:v",
        "1",
        str(out_path),
    ]
    res = run_cmd(cmd)
    return res.returncode == 0 and out_path.exists()


def build_starter_edl(meta: dict, cuts: list[float]) -> dict:
    dur = meta["durationSec"]
    boundaries = [0.0] + [c for c in cuts if 0.5 < c < dur - 0.5] + [dur]
    ranges: list[dict] = []
    beat_labels = ["HOOK", "REVEAL", "DETAIL", "DRAPE", "BORDER", "OUTRO"]

    if len(boundaries) <= 2:
        # Single continuous take: slice into viral 1.8s–2.5s boutique pacing windows
        t = 0.0
        idx = 0
        max_len = min(dur, 15.0)
        while t < max_len - 0.5 and idx < 6:
            seg_len = 2.4 if idx == 0 else (2.0 if idx == 1 else (1.5 if idx < 5 else 2.5))
            end = min(max_len, round(t + seg_len, 3))
            ranges.append(
                {
                    "source": "RAW_01",
                    "start": round(t, 3),
                    "end": end,
                    "beat": beat_labels[min(idx, len(beat_labels) - 1)],
                    "speed": 0.65 if idx == 1 and meta["fps"] >= 50 else 1.0,
                    "reason": "Auto-paced boutique window — refine using contact_sheet.jpg",
                }
            )
            t = end
            idx += 1
    else:
        for i in range(len(boundaries) - 1):
            start = round(boundaries[i], 3)
            end = round(boundaries[i + 1], 3)
            if end - start < 0.6:
                continue
            ranges.append(
                {
                    "source": "RAW_01",
                    "start": start,
                    "end": min(end, round(start + 2.5, 3)),
                    "beat": beat_labels[min(i, len(beat_labels) - 1)],
                    "speed": 1.0,
                    "reason": f"Detected natural scene cut at {start}s–{end}s",
                }
            )

    total = round(sum((r["end"] - r["start"]) / r.get("speed", 1.0) for r in ranges), 3)
    return {
        "version": 1,
        "pipeline": "boutique-viral-video-editor",
        "sources": {"RAW_01": meta["file"]},
        "grade": "true_luxury",
        "targetSpec": {"width": 1080, "height": 1920, "fps": 30},
        "ranges": ranges,
        "overlays": [],
        "subtitles": None,
        "total_duration_s": total,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze raw boutique video for viral editing.")
    parser.add_argument("--input", required=True, help="Path to raw input video")
    parser.add_argument("--out-dir", default="edit", help="Output directory for analysis artifacts")
    parser.add_argument("--scene-threshold", type=float, default=0.28, help="FFmpeg scene cut sensitivity (0-1)")
    args = parser.parse_args()

    video_path = Path(args.input)
    if not video_path.exists():
        print(f"ERROR: Input video not found: {video_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = probe_video(video_path)
    cuts = detect_scene_cuts(video_path, args.scene_threshold)
    silences = detect_silences(video_path) if meta["hasAudio"] else []
    sheet_path = out_dir / "contact_sheet.jpg"
    has_sheet = build_contact_sheet(video_path, meta["durationSec"], sheet_path)

    analysis = {
        "metadata": meta,
        "sceneCutsSec": cuts,
        "silences": silences,
        "contactSheet": str(sheet_path.resolve()) if has_sheet else None,
        "recommendations": {
            "needsVerticalReframe": meta["orientation"] != "vertical" or (meta["width"], meta["height"]) != (1080, 1920),
            "slowMoReady": meta["fps"] >= 50,
            "suggestedGrade": "true_luxury",
            "suggestedHookWindowSec": [0.0, round(min(2.5, meta["durationSec"]), 2)],
        },
    }

    edl = build_starter_edl(meta, cuts)

    (out_dir / "analysis.json").write_text(json.dumps(analysis, indent=2), encoding="utf-8")
    (out_dir / "edl.json").write_text(json.dumps(edl, indent=2), encoding="utf-8")

    print(f"Analyzed: {video_path.name}")
    print(f"  Resolution : {meta['width']}x{meta['height']} ({meta['orientation']}) @ {meta['fps']}fps")
    print(f"  Duration   : {meta['durationSec']}s | Audio: {meta['hasAudio']}")
    print(f"  Scene cuts : {len(cuts)} | Silences: {len(silences)}")
    print(f"  Outputs    : {out_dir / 'analysis.json'}, {out_dir / 'edl.json'}")
    if has_sheet:
        print(f"  Contact    : {sheet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
