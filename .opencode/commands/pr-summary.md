---
description: Draft a PR summary/commit message from recent git history
agent: build
---

Write a concise PR summary (or commit message, if $ARGUMENTS says so) based on the commits and diff below. Follow this repo's phased, conventional style (e.g. `feat:`, `test:`, `docs:`, `chore:`). Include: what changed and why, verification performed (`python test_app.py` result if known), and any flagged data conflicts or pending human reviews (scheme verification, translation review). Do not claim validation (usability study, fluent-speaker review) that has not happened.

Recent commits:
!`git log --oneline -10`

Working-tree status:
!`git status --short`

User instruction:
$ARGUMENTS
