---
name: youtube-studio
description: Make a YouTube video end to end with free tools - research outlier videos, transcribe, write a script, generate a voiceover, cut pauses, add motion graphics, captions, clean audio, a thumbnail cutout and a 4K export. Use when the user wants to research, voice, edit, animate, caption or export a YouTube video or Short, wants to copy an effect from a reference reel or video (a caption pop, zoom or transition), or names yt-dlp, faster-whisper, Firecrawl, Kokoro, Chatterbox, video-use, auto-editor, PySceneDetect, HyperFrames, Reanimate, Manim, Motion Canvas, Remotion, WhisperX, DeepFilterNet, rembg or FFmpeg.
---

# YouTube Studio

Seventeen free tools, one pipeline. Run only the stages the request needs: "add captions to this clip" is one stage, not seven.

This skill's folder is `${CLAUDE_SKILL_DIR}`. Use that path wherever `tools.md` says `$SKILL`.

`tools.md` has the exact command, licence and known problems for each tool. Read a tool's entry before running it; several fail with their default install.

## Before starting

1. Settle topic, length, landscape or Short, and whether the voice is the user's recording or generated. Ask only for what the request leaves open.
2. Need `ffmpeg`, `uv` and Node 22.19+. The Python tools want conflicting versions, so run each through `uvx` or `uv run` as `tools.md` shows. Never install them into one environment.
3. Work in `videos/<slug>/` with `research/`, `audio/`, `footage/`, `graphics/` and `out/`. Never overwrite the user's source files. Keep media out of git.

## Pipeline

| Stage | Default | Use instead when |
|---|---|---|
| Research | yt-dlp metadata and captions, Firecrawl for the topic | faster-whisper when a video has no captions |
| Script | Write it yourself | |
| Voice | Kokoro | Chatterbox for emotion, or the user's own voice |
| Edit | auto-editor to cut pauses | PySceneDetect to split by shot; video-use for prompt-driven edits of raw takes |
| Graphics | HyperFrames | Manim for maths; Remotion in a React project; Motion Canvas for hand-animated diagrams |
| Match an effect | Reanimate to measure it, HyperFrames to build it | Skip unless the user gives a reference |
| Polish | WhisperX captions, DeepFilterNet audio | rembg for the thumbnail cutout |
| Export | FFmpeg | |

**Research.** List a channel's videos with view counts. An outlier is one far above that channel's own median, not just a big number. Study its hook, structure and pacing, then write something original. Don't reuse another creator's footage, script or voice.

**Script.** Open with the payoff in the first two sentences. Write for the ear, about 150 words a minute. Mark where each graphic goes. Show the user the script before generating voice or graphics, since everything after depends on it.

**Match an effect.** For "make my captions pop like this reel". Commands are in `tools.md` under Reanimate.

1. Get the clip as a file. If it's a link, ask for a screen recording. Agree on one effect and its time range: this copies a single motion, not a creator's pacing, cuts or story.
2. Extract frames, look at them, and measure the moving element. Write down start, duration, from and to, and whether it overshoots.
3. Build it in HyperFrames with the user's own words, fonts and colours. Copy the motion, never the footage, logo or artwork.
4. Render, compare with the reference, fix the biggest difference, repeat. Stop when timing is within 0.08 s, or after 5 rounds, and report what still differs.

**Order matters.** Clean the audio, then cut pauses, then caption. Captions made before a cut drift out of sync. Lock the voiceover before timing any graphics.

**Check before handing over.** Run `ffprobe` for duration, resolution and an audio stream. Extract frames at the start, middle and end and look at them. Read the captions for misheard names. Report what you checked.

## Ask first

- **Voice cloning** (Chatterbox with a reference clip): only the user's own voice, or one they confirm they have permission to use.
- **Downloading video**: the user's own, licensed or public-domain material. For research, metadata and captions are enough. Don't use browser cookies unless the user asks.
- **Anything paid or that uploads footage**: video-use sends audio to ElevenLabs and needs a key; Firecrawl past its free allowance costs credits.
- **Publishing**: this skill stops at a finished file.

Remind the user to turn on YouTube's altered-content disclosure if a generated voice or scene could pass as real.
