---
name: category-video-editing
description: "Video editing category: Edit real footage: cut, caption, reframe, clip long videos into shorts, talking-head reels, B-roll, delivery specs. Selecting it turns on the whole 18-skill toolkit for the task."
disable-model-invocation: true
argument-hint: "[what you want to make or do]"
---

# Category: Video editing

The user picked the **Video editing** category instead of choosing skills one by one.
Treat every skill below as switched on for this task.

The task: $ARGUMENTS

## How to work

1. If no task was given above, ask in one line what they want to make or do, then continue.
2. Pick every skill in the list whose description fits any part of the task, not just the single best one,
   and load each with the Skill tool before you rely on it. Load them as the work reaches them rather than all
   at once, so their instructions stay in context.
3. Prefer these skills over similar skills outside this category. Use an outside skill only when nothing here
   covers that part of the task, and say so.
4. When two skills here overlap, follow the more specific one for that step (for example a platform skill over
   the general one).
5. In your first reply, say in one short line which of these skills you are using for this task.

## Skills in this category (18)

- `ffmpeg-skill`: Edit video and audio with local FFmpeg: cut, join, reframe, speed, captions, overlays, silence removal, sync, loudness, HDR to SDR, platform exports and checks.
- `shorts`: Interactive longform-to-shortform video creator.
- `ghost-editor`: Open-source AI video editor for Claude Code.
- `talking-head-b-roll`: Add b-roll motion graphics to a talking-head video.
- `talking-head`: Create an AI talking head from the user's own photos plus a voice sample, or from a self-recorded video by extracting face frames and speech.
- `caption-animation`: This skill should be used when the user asks to "add animated captions", "make TikTok captions", "karaoke captions", "word-by-word subtitles", "auto subtitle...
- `beat-sync-editing`: This skill should be used when the user asks to "cut to the beat", "fix the pacing", "edit this sequence", "sync cuts to music/BPM", "add a match cut / J-cut...
- `short-form-video`: This skill should be used when the user asks to "make a Reels/TikTok/YouTube Shorts video", "build a short-form video template", "write a hook for a short", ...
- `audiogram`: This skill should be used when the user asks to "make an audiogram", "turn a podcast into a video", "create a waveform video", "make a podcast clip video", "...
- `photo-slideshow`: This skill should be used when the user asks to "make a photo slideshow", "turn photos into a video", "create a photo montage video", "make a picture slidesh...
- `youtube-intro-outro`: This skill should be used when the user asks to "make a YouTube intro", "create a channel intro", "build a logo sting/bumper", "design an outro / end screen ...
- `reverse-any-video`: Rebuild any video file as an editable HyperFrames project - motion graphics, talking heads, live action or AI-generated footage - checked against the origina...
- `video-delivery-specs`: This skill should be used when the user asks "what are the specs for Instagram Reels / TikTok / YouTube / broadcast", "export settings for social", "what asp...
- `media-use`: Get or make any media for a HyperFrames video - music, sound effects, images, icons, logos, voiceover, avatar and generated video, transcripts, cutouts, colo...
- `agent-reach`: Read-only access to platform content: search, read posts, view comments, fetch subtitles, stock quotes and jobs.
- `dubbing`: Dub audio and video into other languages using the ElevenLabs Dubbing API (dubbing_v2), preserving the original speakers' voices.
- `voice-isolator`: Remove background noise and isolate vocals/speech from audio using ElevenLabs Voice Isolator (audio isolation) API.
- `speech-to-text`: Transcribe audio to text using ElevenLabs Scribe v3.

## Agents in this category (2)

Hand a whole self-contained job to one of these with the Agent tool (its own context; it reports back),
for example a full review, an audit or a finished build. Do the coordinating yourself and check what each
agent returns before relying on it. Use them only when the job is big enough to be worth a separate run.

- `timestamp-precision-specialist`: Frame-accurate timestamp extraction specialist.
- `audio-quality-controller`: Audio quality enhancement and analysis specialist.
