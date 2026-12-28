# Planning and handoff

## Plan interview

For stress-testing a plan before anything is built. The goal is that no decision gets made silently.

1. **Read first.** Go through the plan, the code and the docs it touches. Look up every fact yourself; a question the repo can answer wastes the user's turn.
2. **List the open decisions** and which ones depend on others. Typical ones: who it is for, what counts as done, what is out of scope, data and where it lives, what happens when something fails, cost, and what is hard to undo.
3. **Ask in rounds.** Each round holds only decisions that can be settled now. If a question depends on another answer, it waits for a later round. Put the ones that would change the plan most first, about five at a time.
4. **Recommend an answer to every question,** with a one-line reason, worded so "yes" accepts it. Use plain words and say what each choice means in practice.
5. **Wait for the reply.** Then drop questions the answers made pointless, add any they opened, and ask the next round. If an answer conflicts with an earlier one or with the code, say so.
6. **Stop when nothing important is open,** or when the user says enough. Don't invent questions to fill a round. On an early stop, list the recommended answers you will assume.
7. **Play it back:** the decisions, what is out of scope, the assumptions, and the first step. Start building only after the user confirms it.

Format:

```
**1. <short title>:** <question>
Recommended: <answer>, because <reason>.
```

If the user can't answer something, park it with who can or what would settle it. Skip the interview for small, easily reversed changes; make the obvious choice and mention it.

## Handoff note

For ending a session so another one, with no memory of this one, can carry on. For state kept during a single long build, use `progress.json` in `repo.md` instead.

Aim for one page:

1. **Written:** date, time, repo, branch and last commit. Say that anything below may have changed since, so check it before acting.
2. **Goal:** what the user wants, in their words where it matters, and what done looks like.
3. **State:** finished, in progress, not started. Mark each finished item as verified (with the command or check) or unverified.
4. **Decisions:** what was chosen and why, including what the user ruled out.
5. **Dead ends:** what was tried and why it failed, so it isn't repeated.
6. **Next step:** one concrete action, then anything waiting on the user.
7. **Skills to use,** if any apply.

- Check the state (`git status`, the branch, open pull requests) rather than writing it from memory.
- Link to plans, issues, commits and files instead of copying them.
- Leave out keys, passwords and personal details. Say where a secret is kept, never its value.
- Point out uncommitted or unpushed work. In a cloud session it can be lost when the session ends.
- Save it outside the repo unless the user wants it committed. If that place won't outlast the session, give the user the file or the full text in chat.
- If the user said what the next session is for, keep only what helps with that.

---
Ideas adapted from the `grilling` and `handoff` skills by Matt Pocock (https://github.com/mattpocock/skills, MIT), checked 2026-12-28.
