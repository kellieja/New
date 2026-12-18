# Third-party skills: provenance

Copied verbatim (byte-identical, no edits) into `.claude/skills/` from the commits below.
Each upstream is MIT-licensed; its license is kept next to this file.

| Skill | Upstream | Commit | Path |
|---|---|---|---|
| test-driven-development | obra/superpowers | 522986d | skills/test-driven-development |
| systematic-debugging | obra/superpowers | 522986d | skills/systematic-debugging |
| verification-before-completion | obra/superpowers | 522986d | skills/verification-before-completion |
| spec-driven-development | addyosmani/agent-skills | 57d90c8 | skills/spec-driven-development |
| planning-and-task-breakdown | addyosmani/agent-skills | 57d90c8 | skills/planning-and-task-breakdown |
| security-and-hardening | addyosmani/agent-skills | 57d90c8 | skills/security-and-hardening |
| source-driven-development | addyosmani/agent-skills | 57d90c8 | skills/source-driven-development |
| grill-me | mattpocock/skills | 61703f8 | skills/productivity/grill-me |
| grilling | mattpocock/skills | 61703f8 | skills/productivity/grilling |

## Audit at these commits (2026-12-18)

- No network calls or shell-exec code in any copied skill. The only bundled script is
  `systematic-debugging/find-polluter.sh` (local test bisection, runs `npm test`; not used by this Python repo).
- No hidden/bidi Unicode. No instructions to conceal actions from the user or override user instructions.
- No hooks copied. Superpowers' SessionStart hook (injects `using-superpowers`) and the
  `brainstorming` visual companion (logo-pixel telemetry) were deliberately left out.
- Internal cross-references resolve within this set: systematic-debugging → test-driven-development,
  verification-before-completion; source-driven-development → security-and-hardening.
  References to skills not copied (e.g. `observability-and-instrumentation`) are advisory only.
- `grill-me` has `disable-model-invocation: true`: run it as `/grill-me`.

## Updating

Don't pull upstream blindly. Re-clone at a new commit, diff against these folders, re-run the audit, then update this table.
