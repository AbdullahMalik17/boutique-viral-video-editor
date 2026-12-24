#!/usr/bin/env python3
"""Reframe raw boutique video to 1080x1920 (9:16), apply true-to-life color grade, slow-mo, and audio fades."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

GRADE_PRESETS = {
    "true_luxury": (
        "eq=contrast=1.06:brightness=0.015:saturation=1.06:gamma=1.02,"
        "colorbalance=rs=0.02:gs=0.005:bs=-0.02:rh=0.02:bh=-0.015,"
        "unsharp=3:3:0.35:3:3:0.0"
    ),
    "bridal_gold": (
        "eq=contrast=1.08:brightness=0.01:saturation=1.07:gamma=1.01,"
        "colorbalance=rs=0.03:gs=0.01:bs=-0.03:rh=0.035:gh=0.01:bh=-0.025,"
        "unsharp=3:3:0.4:3:3:0.0"
    ),
    "pastel_clean": (
        "eq=contrast=1.04:brightness=0.025:saturation=1.03:gamma=1.03,"
        "colorbalance=rs=0.005:gs=0.005:bs=0.0:rh=0.01:bh=0.005,"
        "unsharp=3:3:0.3:3:3:0.0"
    ),
    "raw_safe": "eq=contrast=1.03:brightness=0.01:saturation=1.00:gamma=1.01",
}


def has_audio_stream(input_path: Path) -> bool:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            str(input_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return "audio" in res.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare vertical 9:16 graded boutique clip.")
    parser.add_argument("--input", required=True, help="Raw input video path")
    parser.add_argument("--output", required=True, help="Output MP4 path")
    parser.add_argument("--grade", choices=sorted(GRADE_PRESETS.keys()), default="true_luxury")
    parser.add_argument("--fps", type=int, default=30, choices=[24, 30, 60])
    parser.add_argument("--start", type=float, default=None, help="Trim start time in seconds")
    parser.add_argument("--end", type=float, default=None, help="Trim end time in seconds")
    parser.add_argument("--slow-mo", type=float, default=1.0, help="Playback speed multiplier (e.g. 0.6 for slow-mo)")
    parser.add_argument("--crf", type=int, default=18, help="H.264 CRF quality (lower = sharper)")
    parser.add_argument("--mute", action="store_true", help="Drop original audio track")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    speed = max(0.25, min(4.0, args.slow_mo))
    pts_factor = round(1.0 / speed, 5)

    vf_parts = [
        "scale=1080:1920:force_original_aspect_ratio=increase",
        "crop=1080:1920",
        "setsar=1",
        GRADE_PRESETS[args.grade],
    ]
    if abs(speed - 1.0) > 0.01:
        vf_parts.append(f"setpts={pts_factor}*PTS")
    vf_parts.append(f"fps={args.fps}")

    cmd: list[str] = ["ffmpeg", "-y"]
    if args.start is not None:
        cmd.extend(["-ss", str(args.start)])
    if args.end is not None:
        cmd.extend(["-to", str(args.end)])
    cmd.extend(["-i", str(in_path)])
    cmd.extend(["-vf", ",".join(vf_parts)])

    keep_audio = (not args.mute) and has_audio_stream(in_path)
    if keep_audio:
        af_parts: list[str] = []
        if abs(speed - 1.0) > 0.01:
            # atempo supports 0.5..2.0 per stage
            rem = speed
            while rem < 0.5:
                af_parts.append("atempo=0.5")
                rem *= 2.0
            while rem > 2.0:
                af_parts.append("atempo=2.0")
                rem /= 2.0
            af_parts.append(f"atempo={round(rem, 4)}")
        af_parts.append("afade=t=in:st=0:d=0.03")
        af_parts.append("loudnorm=I=-14:TP=-1.0:LRA=11")
        af_parts.append("aresample=48000")
        af_parts.append("aformat=sample_fmts=fltp:channel_layouts=stereo")
        cmd.extend(["-af", ",".join(af_parts), "-c:a", "aac", "-b:a", "192k"])
    else:
        cmd.append("-an")

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            str(args.crf),
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(out_path),
        ]
    )

    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 and keep_audio and "NaN" in res.stderr:
        # Pure-silence / malformed audio track can cause loudnorm NaNs; retry cleanly without loudnorm
        safe_af = [p for p in af_parts if not p.startswith("loudnorm=")]
        retry_cmd = list(cmd)
        af_idx = retry_cmd.index("-af")
        retry_cmd[af_idx + 1] = ",".join(safe_af)
        res = subprocess.run(retry_cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(f"ERROR: FFmpeg failed:\n{res.stderr}", file=sys.stderr)
        return res.returncode

    print(f"Prepared 9:16 clip: {out_path} (grade={args.grade}, speed={speed}x, fps={args.fps})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
