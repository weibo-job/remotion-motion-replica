#!/usr/bin/env python3
"""Validate equal video timelines and write a side-by-side comparison plus per-frame PSNR."""
import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path


def stream(path, ffprobe):
    result = subprocess.check_output([
        ffprobe, "-v", "error", "-select_streams", "v:0", "-count_frames",
        "-show_entries", "stream=width,height,avg_frame_rate,nb_read_frames", "-of", "json", str(path),
    ])
    info = json.loads(result)["streams"][0]
    return info["width"], info["height"], Fraction(info["avg_frame_rate"]), int(info["nb_read_frames"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("replica", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()
    a, b = stream(args.original, args.ffprobe), stream(args.replica, args.ffprobe)
    if a != b:
        parser.error(f"片段分辨率、帧率或帧数不同: {a} vs {b}")
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    log = output.with_suffix(".psnr.txt")
    orig, replica = (args.original.resolve(), args.replica.resolve())
    graph = (
        "[0:v]setpts=PTS-STARTPTS,format=yuv420p,split[original][metrics0];"
        "[1:v]setpts=PTS-STARTPTS,format=yuv420p,split[replica][metrics1];"
        "[original][replica]hstack=inputs=2:shortest=1[pair];"
        f"[metrics0][metrics1]psnr=stats_file={log.name}[checked];[checked]nullsink"
    )
    subprocess.run([
        args.ffmpeg, "-v", "error", "-y", "-i", str(orig), "-i", str(replica),
        "-filter_complex", graph, "-map", "[pair]", "-an", "-c:v", "libx264",
        "-r", str(a[2]), "-pix_fmt", "yuv420p", "-movflags", "+faststart", output.name,
    ], cwd=output.parent, check=True)
    if len(log.read_text().splitlines()) != a[3] or stream(output, args.ffprobe)[3] != a[3]:
        raise RuntimeError("输出帧数或对照日志不完整")
    print(f"核对 {a[3]} 帧，{a[2]} fps")


if __name__ == "__main__":
    main()
