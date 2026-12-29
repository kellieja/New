# creator-kit

Fifteen Claude skills:

- `youtube-studio`: research, voice, edit, animate, caption and export a YouTube video, or match an effect from a reference clip
- `youtube-to-skill`: find popular creators in a niche, and turn a YouTube video or channel into a new Claude skill, with your approval before it is written
- `3d-video-sound`: pick and install the right tool for 3D, video and music
- `ad-creative-review`: look at ad images and videos, tie them to the numbers, and write new versions to test
- `meta-ads-plan`: plan a Facebook and Instagram ads campaign, then decide when to wait, test, scale or stop
- `landing-page-plan`: plan and write a page that turns visitors into enquiries or sales (Jack Roberts' method)
- `lead-follow-up`: reply to enquiries in under a minute, then follow up and know when to stop (Nick Saraev's method)
- `lead-to-booking`: find where people drop out between ad click and booking, and join the two skills above
- `teaching-videos`: plan YouTube lessons - topic, title, thumbnail, opening and outline (Jack Roberts' and Nick Saraev's method)
- `teaching-community`: start, price and run a paid teaching community, and keep members (Nick Saraev's and Jack Roberts' method)
- `reverse-engineer-marketing`: work out how a company grew from public evidence, and which plays to copy (by Corey Haines, MIT)
- `when-to-use-rea`: decide whether REA is the right way to find out how an app's feature works, and what is off limits
- `free-ai-apis`: search a live list of free AI APIs
- `3d-prompts`: search a live gallery of about 500 3D prompts and adapt one to your own idea (gallery by TripoGrowthLab)
- `second-brain`: turn a folder of repos, PDFs and notes into a linked Obsidian vault with a source line for every claim, then check it (adapted from a Claude Course prompt)

Install for every project on a computer:

```bash
claude plugin install creator-kit --marketplace kellieja/New
```

After changing a skill, raise `version` in `.claude-plugin/plugin.json` so installed copies update. `.claude/skills/` in this repo links here, so edit the files in this folder.
