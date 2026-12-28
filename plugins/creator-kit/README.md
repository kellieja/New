# creator-kit

Five Claude skills:

- `youtube-studio`: research, voice, edit, animate, caption and export a YouTube video
- `youtube-to-skill`: turn a YouTube video or channel into a new Claude skill, with your approval before it is written
- `3d-video-sound`: pick and install the right tool for 3D, video and music
- `ad-creative-review`: look at ad images and videos, tie them to the numbers, and write new versions to test
- `free-ai-apis`: search a live list of free AI APIs

Install for every project on a computer:

```bash
claude plugin install creator-kit --marketplace kellieja/New
```

After changing a skill, raise `version` in `.claude-plugin/plugin.json` so installed copies update. `.claude/skills/` in this repo links here, so edit the files in this folder.
