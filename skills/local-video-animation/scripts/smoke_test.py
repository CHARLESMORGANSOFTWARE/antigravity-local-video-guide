#!/usr/bin/env python3
"""Test the verification CLI on synthetic local media; no models or images."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

def main():
    with tempfile.TemporaryDirectory(prefix="local-video-animation-test-") as d:
        video = Path(d) / "demo.mp4"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error",
                        "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30",
                        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                        "-t", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-movflags", "+faststart", str(video)], check=True)
        verify = Path(__file__).with_name("verify_media.py")
        cmd = [sys.executable, str(verify), str(video), "--width", "360", "--height", "640",
               "--fps", "30", "--frames", "60", "--require-audio"]
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        receipt = json.loads(result.stdout)
        assert receipt["passed"] and receipt["video"]["decoded_frames"] == 60
        print(result.stdout)
        cmd[cmd.index("--frames")+1] = "61"
        result = subprocess.run(cmd, capture_output=True, text=True)
        assert result.returncode == 1 and not json.loads(result.stdout)["passed"]
        print("PASS: valid media accepted; mismatched frame count rejected.")

if __name__ == "__main__":
    main()
