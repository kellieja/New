# Bugs and security

## Crash hunt

1. Separate the symptom (what the trace shows) from the broken rule (what should always be true and wasn't).
2. Rank by user impact when there are several. Take the top three first.
3. Write a test that fails on the current code for that reason. If it can't be reproduced, say so and add logging instead of guessing at a fix.
4. Fix the cause where the bad state begins, not where it surfaces.
5. Show the new test failing before and passing after, then run the full suite.
6. Write up: root cause, what changed, how to roll back.

## Security review of a diff

For code the user owns or is authorised to review. Skip style.

Look for: access to other users' records (IDOR), server-side request forgery, SQL and command injection, cross-site scripting, token and session mistakes, race conditions around money or limits, webhook replay or missing signatures, path traversal, leaked secrets.

- Follow each input to where it is used. A missing check may exist in middleware, and a present one may be skipped by another caller, so read both.
- Report each finding as: severity, `file:line`, how it would be exploited step by step, smallest fix.
- Report only what you traced. List suspicions separately with what would confirm them.
- Don't soften real risks or pad the list. "No exploitable issue found in these files" is a valid result; name what was not covered.
- If a live secret is found, say where it is without repeating it, and advise rotating it.
