---
description: Review staged changes for SaralSahay (correctness, a11y/voice, data integrity, security, tests)
agent: reviewer
---

Review the staged changes below. Use the reviewer checklist: correctness/regressions, accessibility & voice contracts, CSRF on POST forms, invented/unverified government facts, `reviewed`/`verified` flag misuse, service-worker caching, and whether `python test_app.py` covers the change. Report findings in severity order with file:line references, then a merge verdict.

Staged diff stat:
!`git diff --cached --stat`

Staged diff:
!`git diff --cached`

Extra focus from the user ($ARGUMENTS may be empty):
$ARGUMENTS
