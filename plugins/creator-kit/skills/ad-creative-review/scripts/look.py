"""Turn an ad into images Claude can look at.

  look.py AD_FILE --out DIR [--frames 16] [--at 1.2,7.5]

Image: a phone-width copy. Video: contact sheets of the hook and the whole ad,
plus cuts and sound level. --at saves full-size stills instead. Needs ffmpeg.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PER_SHEET = 8
IMAGE_FORMATS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".avif"}


def run(*cmd):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, errors="replace")
    except FileNotFoundError:
        sys.exit(f"{cmd[0]} not found. Install ffmpeg first.")


def ffmpeg(*args):
    return run("ffmpeg", "-hide_banner", "-nostdin", "-y", *args)


def probe(path):
    r = run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path)
    if r.returncode:
        sys.exit(f"Can't read {path}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def grab(src, t, dest, scale=None):
    """Save the frame at t seconds. False if there is no frame there."""
    vf = ["-vf", scale] if scale else []
    ffmpeg("-ss", f"{t:.3f}", "-i", src, "-frames:v", 1, *vf, "-update", 1, dest)
    return dest.exists() and dest.stat().st_size > 0


def sheets(src, times, out, name, box, cols):
    w, h = box
    fit = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
           f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=rgb24")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        got = []
        for t in times:
            if grab(src, t, tmp / f"{len(got):03d}.png", fit):
                got.append(t)
        for page, start in enumerate(range(0, len(got), PER_SHEET), 1):
            part = got[start:start + PER_SHEET]
            rows = -(-len(part) // cols)
            dest = out / f"{name}-{page}.png"
            r = ffmpeg("-start_number", start, "-i", tmp / "%03d.png", "-frames:v", 1,
                       "-vf", f"tile={cols}x{rows}:nb_frames={len(part)}:padding=8:color=white",
                       "-update", 1, dest)
            if r.returncode:
                sys.exit(f"Could not build {dest}: {r.stderr[-500:]}")
            print(f"{dest}  ({cols} across, left to right then down)")
            print("  " + "  ".join(f"{t:.1f}s" for t in part))
    if not got:
        sys.exit(f"No frames could be read for the {name} sheet.")


def spread(start, end, n):
    return [start + (end - start) * i / (n - 1) for i in range(n)] if n > 1 else [start]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ad", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--frames", type=int, default=16, help="frames across the whole video")
    ap.add_argument("--at", help="comma-separated seconds to save full size")
    a = ap.parse_args()
    if not a.ad.is_file():
        sys.exit(f"No such file: {a.ad}")
    if a.frames < 1:
        sys.exit("--frames must be at least 1")

    info = probe(a.ad)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not video:
        sys.exit("No picture in this file.")
    a.out.mkdir(parents=True, exist_ok=True)

    if a.ad.suffix.lower() in IMAGE_FORMATS:
        dest = a.out / "phone.png"
        r = ffmpeg("-i", a.ad, "-vf", "scale=390:-1", "-frames:v", 1, "-update", 1, dest)
        if r.returncode:
            sys.exit(f"Could not resize: {r.stderr[-500:]}")
        print(f"Image {video['width']}x{video['height']}\n{dest}")
        return

    duration = float(info["format"].get("duration") or video.get("duration") or 0)
    if duration <= 0:
        sys.exit("Can't tell how long this video is.")

    if a.at:
        for t in (float(x) for x in a.at.split(",")):
            dest = a.out / f"still-{t:.2f}s.png"
            dest.unlink(missing_ok=True)
            print(dest if grab(a.ad, t, dest) else f"No frame at {t}s (video is {duration:.1f}s)")
        return

    # Measure a real frame: phones store sideways video plus a rotation flag.
    with tempfile.TemporaryDirectory() as tmp:
        first = Path(tmp) / "first.png"
        if not grab(a.ad, 0, first):
            sys.exit("Can't read the first frame.")
        size = probe(first)["streams"][0]
    w, h = size["width"], size["height"]
    print(f"Video {w}x{h}, {duration:.1f}s")

    if any(s["codec_type"] == "audio" for s in info["streams"]):
        r = ffmpeg("-i", a.ad, "-vn", "-af", "volumedetect", "-f", "null", "-")
        m = re.search(r"max_volume: (\S+) dB", r.stderr)
        peak = float(m[1]) if m else None
        print("Sound: could not measure" if peak is None else
              "Sound: track is silent" if peak < -60 else f"Sound: yes, peak {peak} dB")
    else:
        print("Sound: none")

    r = ffmpeg("-i", a.ad, "-an", "-vf", "scale=320:-2,select='gt(scene,0.3)',showinfo", "-f", "null", "-")
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    print(f"Hard cuts found: {len(cuts)}" + (": " + ", ".join(f"{c:.1f}s" for c in cuts[:40]) if cuts else "")
          + "  (fades and similar-looking shots are missed)")

    box, cols = ((640, 360), 2) if w > h * 1.2 else ((360, 640), 4) if h > w * 1.2 else ((400, 400), 4)
    last = max(0.0, duration - 0.15)
    for old in [*a.out.glob("hook-*.png"), *a.out.glob("body-*.png")]:
        old.unlink()
    sheets(a.ad, spread(0, min(3.5, last), 8), a.out, "hook", box, cols)
    sheets(a.ad, spread(0, last, a.frames), a.out, "body", box, cols)


if __name__ == "__main__":
    main()
