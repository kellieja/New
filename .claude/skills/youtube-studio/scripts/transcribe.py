"""Print a timestamped transcript: transcribe.py MEDIA [MODEL] [DEVICE]. Run command: see tools.md."""
import sys

from faster_whisper import WhisperModel

if len(sys.argv) < 2:
    sys.exit(__doc__)
media = sys.argv[1]
name = sys.argv[2] if len(sys.argv) > 2 else "small.en"
device = sys.argv[3] if len(sys.argv) > 3 else "cpu"

model = WhisperModel(name, device=device, compute_type="int8" if device == "cpu" else "float16")
segments, _ = model.transcribe(media, vad_filter=True)
for s in segments:
    print(f"[{s.start:.2f}-{s.end:.2f}] {s.text.strip()}", flush=True)
