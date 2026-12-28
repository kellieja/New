#!/usr/bin/env python3
"""Turn a video link, or a saved caption file, into a timestamped transcript.

  transcript.py URL [--lang en] [--out notes.md]
  transcript.py captions.vtt|.srt|.json3|.txt [--out notes.md]

Standard library only. Links need yt-dlp, or uv to run it.
Exit codes: 0 ok, 1 other error, 2 site blocked the request, 3 no captions.
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PARAGRAPH_SECONDS = 20
BLOCKED = re.compile(r"HTTP Error (429|403)|not a bot|Too Many Requests", re.I)
TIME = r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{3})"
CUE = re.compile(TIME + r"\s*-->\s*" + TIME)


class Failure(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def yt_dlp(*args):
    if shutil.which("yt-dlp"):
        base = ["yt-dlp"]
    elif shutil.which("uvx"):
        base = ["uvx", "--from", "yt-dlp[default]", "yt-dlp"]
    else:
        raise Failure("Need yt-dlp or uv on this computer.")
    run = subprocess.run([*base, "--no-playlist", *args], capture_output=True, text=True)
    if run.returncode:
        errors = [l for l in run.stderr.splitlines() if l.startswith("ERROR")]
        message = "\n".join(errors) or run.stderr[-800:]
        raise Failure(message, 2 if BLOCKED.search(run.stderr) else 1)
    return run.stdout


def pick_track(info, lang):
    """Return (language key, is_auto). Human captions beat automatic ones."""
    def match(tracks):
        for key in (f"{lang}-orig", lang):
            if key in tracks:
                return key
        return next((k for k in tracks if k.startswith(lang + "-")), None)

    for field, auto in (("subtitles", False), ("automatic_captions", True)):
        key = match(info.get(field) or {})
        if key:
            return key, auto
    found = [k for k in (info.get("subtitles") or {}) if k != "live_chat"]
    found += [k for k in (info.get("automatic_captions") or {}) if k.endswith("-orig")]
    hint = f" Available: {', '.join(found)} (use --lang)." if found else ""
    raise Failure(f"No '{lang}' captions on this video.{hint}", 3)


def fetch(url, lang):
    info = json.loads(yt_dlp("-J", "--skip-download", "--", url))
    key, auto = pick_track(info, lang)
    with tempfile.TemporaryDirectory() as tmp:
        yt_dlp("--skip-download", "--write-auto-subs" if auto else "--write-subs",
               "--sub-langs", re.escape(key), "--sub-format", "json3/vtt/srt/best",
               "-o", f"{tmp}/video.%(ext)s", "--", url)
        files = [p for p in Path(tmp).iterdir() if p.suffix in (".json3", ".vtt", ".srt")]
        if not files:
            raise Failure("Captions are listed but could not be downloaded.", 3)
        return info, parse(files[0]), f"{key}, {'automatic' if auto else 'human-made'}"


def clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\s+", " ", text).strip()


def parse_json3(text):
    for event in json.loads(text).get("events", []):
        line = clean("".join(s.get("utf8", "") for s in event.get("segs", [])))
        if line:
            yield event.get("tStartMs", 0) / 1000, line


def parse_cues(text):
    """VTT and SRT. Automatic VTT repeats each line in the next cue; drop repeats."""
    previous = []
    text = text.replace("\r\n", "\n")
    cues = list(CUE.finditer(text))
    for cue, following in zip(cues, [*cues[1:], None]):
        h, m, s, ms = cue.groups()[:4]
        start = int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
        body = text[cue.end():following.start() if following else len(text)]
        # First row holds cue settings; an empty row ends the cue.
        rows = body.partition("\n")[2].split("\n\n")[0].split("\n")
        lines = [c for c in map(clean, rows) if c]
        overlap = next((n for n in range(min(len(previous), len(lines)), 0, -1)
                        if previous[-n:] == lines[:n]), 0)
        if lines[overlap:]:
            yield start, " ".join(lines[overlap:])
        if lines:
            previous = lines


def parse(path):
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix == ".json3":
        return list(parse_json3(text))
    if CUE.search(text):
        return list(parse_cues(text))
    return text.strip()  # pasted transcript: keep as is


def stamp(seconds):
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02}:{s:02}" if h else f"{m}:{s:02}"


def render(lines):
    if isinstance(lines, str):
        return lines
    paragraphs = []
    for start, text in lines:
        if not paragraphs or start - paragraphs[-1][0] >= PARAGRAPH_SECONDS:
            paragraphs.append((start, []))
        paragraphs[-1][1].append(text)
    return "\n\n".join(f"[{stamp(t)}] {' '.join(words)}" for t, words in paragraphs)


def header(info, captions):
    out = [f"# {info.get('title')}", "",
           f"- Link: {info.get('webpage_url')}",
           f"- By: {info.get('channel') or info.get('uploader')}",
           f"- Uploaded: {info.get('upload_date')}",
           f"- Length: {stamp(info.get('duration') or 0)}",
           f"- Captions: {captions}"]
    chapters = info.get("chapters") or []
    if chapters:
        out += ["", "## Chapters", ""]
        out += [f"- {stamp(c['start_time'])} {c['title']}" for c in chapters]
    out += ["", "## Description", "", info.get("description") or "(empty)",
            "", "## Transcript", ""]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    try:
        if re.match(r"https?://", args.source):
            info, lines, captions = fetch(args.source, args.lang)
            top = header(info, captions)
        else:
            path = Path(args.source)
            if not path.is_file():
                raise Failure(f"No such file: {path}")
            lines, top = parse(path), ""
        if not lines:
            raise Failure("The captions are empty.", 3)
    except Failure as error:
        print(error, file=sys.stderr)
        return error.code
    text = top + render(lines) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Wrote {args.out} ({len(text.split())} words)")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
