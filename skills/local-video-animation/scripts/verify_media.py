#!/usr/bin/env python3
"""Verify local film format, frame count, A/V duration, full decode and SHA-256."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

def run(args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout

def duration(stream):
    value = stream.get("duration")
    return float(value) if value not in (None, "N/A") else None

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--fps", type=Fraction)
    p.add_argument("--frames", type=int)
    p.add_argument("--require-audio", action="store_true")
    p.add_argument("--av-tolerance", type=float, default=0.09, help="Seconds")
    p.add_argument("--ffmpeg", default="ffmpeg")
    p.add_argument("--ffprobe", default="ffprobe")
    args = p.parse_args()
    if not args.file.is_file():
        p.error("file does not exist")
    for executable in (args.ffmpeg, args.ffprobe):
        if shutil.which(executable) is None:
            p.error(f"missing executable: {executable}")
    if any(n is not None and n <= 0 for n in (args.width,args.height,args.fps,args.frames)) or args.av_tolerance < 0:
        p.error("expected dimensions, FPS and frame count must be positive; tolerance nonnegative")
    errors = []
    try:
        probe = json.loads(run([args.ffprobe, "-v", "error", "-count_frames",
                               "-show_streams", "-show_format", "-of", "json", str(args.file)]))
        video = next((s for s in probe["streams"] if s["codec_type"] == "video"), None)
        audio = next((s for s in probe["streams"] if s["codec_type"] == "audio"), None)
        if video is None:
            raise ValueError("no video stream")
        frames = int(video["nb_read_frames"]) if video.get("nb_read_frames", "N/A") != "N/A" else None
        rate = Fraction(video["avg_frame_rate"])
        vd = duration(video)
        ad = duration(audio) if audio else None
        for name, actual, expected in (("width", video["width"], args.width),
                                       ("height", video["height"], args.height),
                                       ("fps", rate, args.fps),
                                       ("decoded frames", frames, args.frames)):
            if expected is not None and actual != expected:
                errors.append(f"{name}: expected {expected}, got {actual}")
        if args.require_audio and audio is None:
            errors.append("required audio stream missing")
        if vd is not None and ad is not None and abs(vd-ad) > args.av_tolerance:
            errors.append(f"A/V duration difference: {abs(vd-ad):.3f}s")
        if args.frames is not None and args.fps and vd is not None and abs(vd-float(args.frames/args.fps)) > max(.01,1/float(args.fps)):
            errors.append("video duration does not match requested frame clock")
        run([args.ffmpeg, "-v", "error", "-xerror", "-i", str(args.file), "-f", "null", "-"])
        report = {"passed": not errors, "errors": errors, "file": args.file.name,
                  "sha256": digest(args.file), "bytes": args.file.stat().st_size,
                  "video": {"width": video["width"], "height": video["height"], "codec": video["codec_name"],
                            "fps": str(rate), "decoded_frames": frames, "duration_seconds": vd},
                  "audio": {"codec": audio.get("codec_name"), "sample_rate": audio.get("sample_rate"),
                            "channels": audio.get("channels"), "duration_seconds": ad} if audio else None,
                  "full_decode": True}
    except (subprocess.CalledProcessError, ValueError, KeyError, TypeError, StopIteration, ZeroDivisionError) as exc:
        report = {"passed": False, "errors": [str(exc)], "file": args.file.name, "full_decode": False}
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
