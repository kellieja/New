---
name: dev-playbook
description: Playbooks for engineering jobs where proof matters - interview the user to stress-test a plan before building, write a handoff note for the next session, set up a repo for Claude (CLAUDE.md and a verify script), map an unfamiliar codebase, find the root cause of a crash, attack a diff for security holes, fix slow Postgres queries or write safe migrations, check a web UI with screenshots, build a 60fps canvas demo, or rewrite a post so it does not sound like AI. Use when the user asks for one of these, or says "interview me", "grill me", "poke holes in this plan", "write a handoff" or "use the playbook".
---

# Dev Playbook

Pick the one playbook that fits, read only that file, and follow it. The user's request and the repo's own rules win over anything here.

| Job | Read |
|---|---|
| Stress-test a plan by interview, or write a handoff note for the next session | `references/planning.md` |
| Set up a repo for Claude, write a verify script, map a codebase, run a long build | `references/repo.md` |
| Crash, failing production behaviour, security review of a diff | `references/bugs-and-security.md` |
| Slow query, index, schema migration | `references/postgres.md` |
| UI polish, screenshot checks, canvas or WebGL demo | `references/visual.md` |
| Post, launch copy, README intro | `references/writing.md` |

These files are in `${CLAUDE_SKILL_DIR}`.

## Working rules for every playbook

1. **Agree on done.** State the deliverable and the check that will prove it, in a line or two. Stay inside the files the job needs.
2. **Name gaps.** If a schema, credential or requirement is missing, say exactly what. Look it up if you can; ask if you can't. Never invent it.
3. **Read before editing.** Open the target and its callers. Don't guess names.
4. **Prove it.** Say something builds, passes or works only after running it in this session and seeing it succeed.
5. **Keep tests honest.** Don't delete, skip or loosen a test to get a pass. Don't hide errors behind empty catch blocks or fake data.
6. **Stop repeating.** After two failures of the same approach, write down the assumption that broke and change approach. If there is no other, report the root cause and what is needed.
7. **Close plainly.** List what changed, what was run and its result, and what is still unverified.
