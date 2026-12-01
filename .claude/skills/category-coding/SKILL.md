---
name: category-coding
description: "Lean coding category: Write, review and audit code the lean way: smallest change that works, plain-English reviews, repo audits, and tracking deliberate shortcuts. Selecting it turns on the whole 14-skill toolkit for the task."
disable-model-invocation: true
argument-hint: "[what you want to make or do]"
---

# Category: Lean coding

The user picked the **Lean coding** category instead of choosing skills one by one.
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

## Skills in this category (14)

- `ponytail`: Lazy senior dev mode: the smallest change that fully solves the task, and a reply a busy human understands in one read.
- `ponytail-review`: Quality review of a change: is the logic right, is it safe, does it hold under real load, is risky code tested, is it fast enough, and is every line needed.
- `ponytail-audit`: Quality audit of a whole repo: bugs, security holes, what breaks under real load, risky code without tests, slow paths, and what to delete, merge or split.
- `ponytail-debt`: List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger.
- `ponytail-gain`: Show ponytail's measured savings (code, cost, speed) from the benchmark.
- `ponytail-help`: Quick reference for ponytail levels, skills and commands.
- `systematic-debugging`: Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes
- `verification-before-completion`: Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output...
- `using-git-worktrees`: Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists vi...
- `finishing-a-development-branch`: Use when implementation is complete, all tests pass, and you need to decide how to integrate the work
- `tdd`: Test-driven development.
- `playwright-cli`: Automate browser interactions, test web pages and work with Playwright tests.
- `supply-chain-risk-auditor`: Audits a project's dependencies for supply-chain risk: version-matched advisories for direct dependencies and the full lockfile tree, abandoned or archived u...
- `gha-security-review`: GitHub Actions security review for workflow exploitation vulnerabilities.
