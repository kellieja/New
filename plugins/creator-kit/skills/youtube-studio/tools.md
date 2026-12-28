# Tools

`$SKILL` is this skill's folder; `SKILL.md` gives its full path. Set it in the same command, since it does not carry over.

Checked 2026-12-28 on Linux, CPU only. **Tested** means the command ran and its output was checked; **Not tested** means it comes from the project's docs. On a machine with an NVIDIA GPU, leave out `UV_TORCH_BACKEND=cpu` and pass `cuda` where a device is named.

## Research

**yt-dlp** - Unlicense. Installed and starts; downloads not tested. YouTube also needs a JavaScript runtime (Deno recommended).
```bash
uvx yt-dlp --flat-playlist --print "%(view_count)s %(id)s %(title)s" "<channel-url>/videos"
uvx yt-dlp --skip-download --write-info-json --write-subs --write-auto-subs --sub-langs en -o "research/%(id)s" "<url>"
```

**faster-whisper** - MIT. Tested. The newest `av` breaks it, so keep the pin.
```bash
uv run --no-project --python 3.12 --with faster-whisper --with "av<17" python "$SKILL/scripts/transcribe.py" input.mp4 small.en
```

**Firecrawl** - AGPL-3.0, SDKs MIT. CLI starts; requests not tested. Small keyless allowance, then `FIRECRAWL_API_KEY`.
```bash
npx -y firecrawl-cli@latest search "<topic>" --limit 5
npx -y firecrawl-cli@latest scrape "<url>"
```

## Voice

**Kokoro** - Apache-2.0. Tested. Python 3.12 or lower. The newest PyTorch breaks it, so keep the pin.
```bash
UV_TORCH_BACKEND=cpu uv run --no-project --python 3.12 --with kokoro --with "torch<2.9" --with soundfile --with pip \
  python "$SKILL/scripts/voiceover.py" script.txt audio/vo.wav --voice af_heart
```
Voices starting `a` are American, `b` British. Some words need `espeak-ng` installed.

**Chatterbox** - MIT. Not tested. Its authors retired it in August 2026, so expect no fixes. Built and tested on Python 3.11. Watermarks its output.
```python
from chatterbox.tts import ChatterboxTTS   # package: chatterbox-tts
import torchaudio
m = ChatterboxTTS.from_pretrained(device="cuda")   # or "cpu", "mps"
torchaudio.save("vo.wav", m.generate(text), m.sr)
```

## Edit

**auto-editor** - Unlicense. Tested. `--export premiere` writes a Premiere timeline instead of a video.
```bash
uvx auto-editor input.mp4 --margin 0.2sec -o cut.mp4
```

**PySceneDetect** - BSD-3-Clause. Tested.
```bash
uvx scenedetect -i input.mp4 detect-adaptive list-scenes      # add split-video to write clips
```

**video-use** - MIT. Not tested. A separate Claude skill that needs an ElevenLabs key. Read its `install.md` and install only if the user wants it.
```bash
git clone https://github.com/browser-use/video-use ~/Developer/video-use
ln -sfn ~/Developer/video-use ~/.claude/skills/video-use
cd ~/Developer/video-use && uv sync && cp .env.example .env   # the user adds ELEVENLABS_API_KEY to .env
```

## Graphics

**HyperFrames** - Apache-2.0. Tested. Needs Node 22.19+. Without `--skip-skills`, `init` also installs its skills for every project.
```bash
npx -y hyperframes init graphics/intro --example blank --non-interactive --skip-skills
cd graphics/intro && npx hyperframes check && npx hyperframes render -q delivery -o ../../out/intro.mp4
```
For heavy use, its own skills are better than guessing: `npx skills add heygen-com/hyperframes`.

**Reanimate** - MIT. Tested at the commit below on a caption pop, over plain and busy footage, and on a web page animation. Its browser download was not tested. Needs Bun, on macOS or Linux; Windows is untested. The code at this commit was read before adding it here; read the changes before moving to a newer one.
```bash
git clone https://github.com/NiazMorshed2007/reanimate ~/Developer/reanimate
cd ~/Developer/reanimate && git checkout -q 3f7a55a2986a84ca2173e86ee9127eefe31d046d
cd skills/reanimate/scripts && bun install --frozen-lockfile
```
That is enough for video references. `sheet.ts` and `capture.ts` also need a browser: run `bash setup.sh` in that folder, which downloads Chromium if it is missing.

Extract both clips at the same frame rate, then compare. `$R` is the `scripts` folder above; set it in the same command.
```bash
bun "$R/frames.ts" --in ref.mp4 --out match/ref/frames --fps 30 --start 0:03 --end 0:05
bun "$R/sheet.ts" filmstrip --frames match/ref/frames --out match/ref/sheets      # then look at the sheets
bun "$R/frames.ts" --in mine.mp4 --out match/mine/frames --fps 30
bun "$R/compare.ts" --ref match/ref/frames --clone match/mine/frames --out match/compare --offset 0 --region x,y,w,h
```
- Always pass `--region` around the effect. On the whole frame, a caption with the wrong timing still passed the pixel check, because most of the frame is background.
- Always pass `--offset 0`, with both clips starting at the same moment. Otherwise it lines the clips up itself, which can hide a late start.
- If words, colours or footage differ from the reference, pixel mismatch means little. Measure both clips as below and compare the numbers.

To measure an element, key on its colour. This prints its width in each frame as `[ms,width]`; crop close to it, and use `h`, `x1` or `y1` instead of `w` for height or position.
```bash
ffmpeg -hide_banner -i ref.mp4 -vf "crop=W:H:X:Y,format=rgba,colorkey=0xFFD600:0.15:0,alphaextract,negate,median=radius=6,bbox=min_val=128" -f null - 2>&1 \
  | sed -nE 's/.*pts_time:([0-9.]+) .* w:([0-9]+) .*/\1 \2/p' | awk '{printf "%s[%d,%s]", s, $1*1000, $2; s=","}'
bun "$R/easing.ts" --series '[[533,218],[566,276],...]'
```
Drop readings from before the element appears. `easing.ts` names the curve; "overshoots" means GSAP `back.out(1.7)` is a good first try. It reads slightly short on a pop, since the first visible frame is already part-way through.

**Manim** - MIT. There are two:
- Community edition, package `manim`. Tested, renders without a display. Use this one.
- 3Blue1Brown's own `3b1b/manim`, package `manimgl`. Did not start here: it needs a display and `--with "setuptools<81"`. Use only for scenes written for it.

Linux needs `libpango1.0-dev libcairo2-dev pkg-config`; equations also need LaTeX.
```bash
uvx --python 3.12 manim -qh scene.py SceneName     # -ql for a draft, -qk for 4K
```

**Remotion** - Not tested. Free for individuals and companies of up to 3 people; larger companies need a paid licence. Say so before starting a project with it.
```bash
npx create-video@latest
```
Its skills: `npx remotion skills add` inside the project.

**Motion Canvas** - MIT. Not tested. Exporting is done from its browser editor, so it suits hands-on work more than automation.
```bash
npm init @motion-canvas@latest
```

## Polish

**WhisperX** - BSD-2-Clause. Tested. `--highlight_words True` marks each word as it is spoken.
```bash
UV_TORCH_BACKEND=cpu uvx --python 3.12 whisperx cut.mp4 --model small.en --device cpu --compute_type int8 \
  --language en --highlight_words True --output_format srt --output_dir captions
```
If it stops with an `nltk_data` or `punkt_tab` error (common behind a proxy), run this once:
```bash
mkdir -p ~/nltk_data/tokenizers
curl -fL -o punkt_tab.zip https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip
python3 -m zipfile -e punkt_tab.zip ~/nltk_data/tokenizers/
```
Naming speakers (`--diarize`) needs a Hugging Face token.

**DeepFilterNet** - MIT or Apache-2.0. Installs and starts; cleaning not tested because its model download was blocked here. Needs the older PyTorch pin and 48 kHz WAV.
```bash
ffmpeg -i raw.mp4 -vn -ar 48000 audio/raw.wav
UV_TORCH_BACKEND=cpu uvx --python 3.11 --from deepfilternet --with "torch<2.6" --with "torchaudio<2.6" deepFilter audio/raw.wav -o audio/clean
```
Fallback: `ffmpeg -i audio/raw.wav -af "highpass=f=80,afftdn=nf=-25" audio/clean.wav`

**rembg** - code MIT. Tested. Always pass `-m`: the default model, `bria-rmbg`, needs a paid licence for commercial use, which includes monetised channels. Check the chosen model's own licence too.
```bash
uvx --python 3.12 --from "rembg[cpu,cli]" rembg i -m isnet-general-use photo.jpg cutout.png
```

## Export

**FFmpeg** - LGPL or GPL depending on the build. Tested at 4K with captions.
```bash
ffmpeg -i cut.mp4 -vf "scale=3840:2160:flags=lanczos,subtitles=captions/cut.srt" -af "loudnorm=I=-14:TP=-1.5:LRA=11" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -movflags +faststart out/final.mp4
```
- That `scale` is for 16:9 sources. For a Short use `1080:1920` and crop first.
- Upscaling 1080p to 4K adds no detail. Tell the user if the source is smaller than the export.
- Mix music under a voice: `[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first:normalize=0`
