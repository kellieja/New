"""Turn a text file into one voiceover WAV with Kokoro. Run command: see tools.md."""
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

RATE = 24000

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("script", type=Path)
p.add_argument("output", type=Path)
p.add_argument("--voice", default="af_heart")
p.add_argument("--speed", type=float, default=1.0)
p.add_argument("--gap", type=float, default=0.35, help="seconds of silence between paragraphs")
a = p.parse_args()

# A voice's first letter is its Kokoro language code.
pipeline = KPipeline(lang_code=a.voice[0], repo_id="hexgrad/Kokoro-82M")
paragraphs = [" ".join(t.split()) for t in a.script.read_text(encoding="utf-8").split("\n\n") if t.strip()]
if not paragraphs:
    p.error(f"{a.script} is empty")

parts = []
for i, text in enumerate(paragraphs):
    if i:
        parts.append(np.zeros(int(RATE * a.gap), dtype=np.float32))
    parts += [np.asarray(audio) for _, _, audio in pipeline(text, voice=a.voice, speed=a.speed)]

wav = np.concatenate(parts)
a.output.parent.mkdir(parents=True, exist_ok=True)
sf.write(a.output, wav, RATE)
print(f"{a.output}: {len(wav) / RATE:.1f}s, {len(paragraphs)} paragraphs")
