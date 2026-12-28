# Repo playbooks

## Set up a repo for Claude

1. Read the manifests, scripts, folder layout, CI config and recent commits first.
2. Ask at most three questions, and only what the code can't answer: usually the main user flow, what must never break, and where it deploys.
3. Write `CLAUDE.md` in under 100 lines: a short map, the rules that must hold, exact build and test commands, and shortcuts that are off limits. Every command in it must have been run. If the file exists, edit it; don't replace it.
4. Leave out what the code already shows. Each line costs context in every session.
5. Add `docs/` pages only if there is real content for them.
6. If other agents use the repo, keep one shared file (`AGENTS.md`) and have `CLAUDE.md` import it with `@AGENTS.md`.
7. Add the verify script below.

## Verify script

One command that says whether the repo is healthy. Copy `scripts/verify.template.sh` from the skill folder (its path is in `SKILL.md`) to the repo's `scripts/verify.sh`, then fill in the repo's real commands.

- Order: type check and lint, fast tests, build, then a smoke test if it serves HTTP.
- Aim for under a minute. Put slow suites in a separate command and say so; don't drop them silently.
- Run it. If it fails on problems that were already there, report them and ask before fixing anything beyond the request.

## Map an unfamiliar codebase

One page, real file paths, no filler:
1. **Entry points:** what boots, routes, runs in the background and gets built.
2. **One action end to end:** follow a main user action from the screen to storage and back.
3. **Traps:** up to five things that would break a careless edit, such as hidden environment variables or coupled files. Mark guesses as guesses.
4. **Where new work goes,** and the command to run afterwards.

## Long builds

Keep `progress.json` with `completed`, `verified_facts`, `failed_attempts` and `next_step`. Update it at each milestone, keep it out of git unless the user wants it, and read it first when resuming. Pull only the failing lines out of long logs. Before a major change of direction, summarise the state and check with the user.
