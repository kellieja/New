---
name: 3d-video-sound
description: Pick and install the right open-source tool for 3D scenes, buildings, CAD parts, machine teardowns, physics, launch films, visual explainers, video watching, clipping or local music. Use when the user wants to go from an idea to a 3D world, motion, sound and a finished video, or names CADCraft, Pascal Editor, Blender Skills, Teardown, SolidCraft, Sculta, Physika, Visualize, Dream Loop, Claude Video, AutoClip, Camera to Blender, Cinetic, ACE-Step, HyperFrames, Blender MCP, MapAnything, Hunyuan3D, UniRig or Poly Haven.
---

# 3D, Video and Sound

Twenty tools, installed only when a job needs one. Pick from the table, check whether it is already installed, then use its own skill or docs for the work. For voiceover, captions, cutting and export, use `youtube-studio`.

Most of these are outside projects that run code on the user's machine. Before installing one, say in a line what it is and what it needs, and get a yes. Prefer the commands below to any `curl | sh` installer, and prefer a project install to a global one. New plugins and skills load in the next session.

## Pick one

| The user wants | Use | Needs |
|---|---|---|
| A 2D floor plan or DXF/DWG drawing | CADCraft | Its app or CLI |
| A whole building in 3D | Pascal Editor | Node 22.23+, WebGPU browser |
| A crafted 3D scene, character or render | Blender Skills | Blender 5.2 or 5.3 |
| A whole 3D world, or Claude working live in Blender | Blender MCP + Poly Haven; read [world-building.md](world-building.md) | Blender 3.0+, Python 3.10+, `uv` |
| A real place rebuilt from photos or video | MapAnything; see world-building.md | NVIDIA GPU in practice, or its browser demo |
| A 3D model from one image, free | Hunyuan3D; see world-building.md | 6-16 GB GPU, or its browser demo; not licensed in the EU, UK or South Korea |
| Bones added to a 3D character | UniRig; see world-building.md | NVIDIA GPU, 8 GB+ |
| A part to 3D print or manufacture | SolidCraft | `uv` |
| A quick mesh or simple part, no Blender | Sculta | Node |
| Things breaking, falling, burning, flowing | Physika | Blender 4.5+; cloth, soft bodies and hair need an NVIDIA or Apple GPU |
| A machine taken apart, interactive or filmed | Teardown | Node 20+, ffmpeg, Python |
| Something explained step by step | Visualize | Node 24+ |
| A game or app matched to a target image | Dream Loop | An image generator |
| A real object from one photo | Camera to Blender | Blender 3+, paid Tripo3D key, ngrok |
| Claude to watch a video | Claude Video | Python 3.10+, ffmpeg, yt-dlp |
| Long video cut into Shorts | AutoClip | Python 3.10+, ffmpeg |
| A product launch film | Cinetic | Python 3.10+, ffmpeg |
| A web page or HTML turned into video | HyperFrames | Node 22.19+, ffmpeg; see `youtube-studio` |
| An original song made locally | ACE-Step 1.5 | Python 3.11-3.12, a GPU in practice |

## Install

Commands come from each project's docs, read 2026-12-28. Only Sculta, SolidCraft, HyperFrames and the Blender MCP server were started here. If one fails, read the project's current README rather than guessing.

**Claude Code plugins** (add `--scope project` to save it for this repo)
```bash
claude plugin install blender-agent-skills --marketplace EL4CTEO/blender-skills
claude plugin install pascal-agent-skills --marketplace pascalorg/editor
claude plugin install watch --marketplace bradautomates/claude-video
claude plugin install cinetic --marketplace Leonxlnx/cinetic
```

**Skills**
```bash
npx skills add elvarofficial/teardown -a claude-code     # then, in its folder: npm install && npx playwright install chromium
npx skills add Aaryan1524/Visualize -y
npx skills add achimala/dream-loop
npx skills add voyager-so/physika                        # then: uvx physika install-blender && uvx physika doctor --json
npx skills add wrong-nebula/sculta                       # or without the skill: npx -y sculta-3d --help
npx skills add zhouxiaoka/autoclip                       # or: claude mcp add autoclip -- uvx autoclip-mcp
```
Put `DISABLE_TELEMETRY=1` in front to stop the `skills` installer sending usage data.

**MCP servers**
```bash
claude mcp add solidcraft -- uvx solidcraft mcp          # downloads about 190 MB once
claude mcp add cadcraft -- cadcraft-cli mcp              # install cadcraft-cli first: brew install cadcraft-cli
```

**World building:** the commands for Blender MCP, MapAnything, Hunyuan3D and UniRig are in [world-building.md](world-building.md), with the licence limits to check first.

**Apps**
- Camera to Blender: clone `ahujasid/camera-to-blender` and follow its README. It opens a public ngrok link to the user's machine; close it when finished.
- ACE-Step: clone `ace-step/ACE-Step-1.5`, then `uv sync` and `uv run acestep` (port 7860). Large models download on first run.

## Idea to finished video

1. **Shot list.** Agree on the shots, length and look before building.
2. **World.** One 3D tool, or the chain in world-building.md for a full scene. Approve a still frame before animating.
3. **Motion.** Physika for physics, Blender Skills for keyframes, Cinetic or HyperFrames for titles. Render a low-quality draft first.
4. **Sound.** ACE-Step for music, `youtube-studio` for voice.
5. **Finish.** Captions, mix and export with `youtube-studio`. Look at real frames before calling it done.

## Know before using

- **Uploads:** Camera to Blender sends photos to Tripo3D. Claude Video uploads the video to Google if a Gemini key is set, and audio to Groq or OpenAI if those are used for transcription. AutoClip sends transcripts to whichever cloud model is configured. Tell the user first when footage is private.
- **Licences:** Sculta and Physika's Blender add-on are GPL; that covers the software, not normally the models made with it. ACE-Step's code is MIT, but check its model card before selling songs.
- **CADCraft** is a drafting program. It draws the plan it is told to draw; it does not design a house by itself. Neither it nor Pascal replaces an architect or engineer.
- **Dream Loop** says it has only been tested in Codex.
- **Visualize** may suggest permission rules so it can run unattended. Leave that choice to the user.
