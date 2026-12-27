---
name: release-check
description: Prepare and verify a SaralSahay release or phased push (tests, compile check, phased conventional commits, CI watch, annotated tag). Load when asked to commit, push, release, tag, or publish repo polish.
---

# Release check

## Preconditions (all must hold before pushing)
1. `python test_app.py` passes locally; `python -m compileall -q app.py database.py eligibility.py translations.py` succeeds.
2. `git status --short` shows only intended files. `instance/*.db` and `__pycache__/` are git-ignored - if either appears staged, stop and fix `.gitignore` first.
3. No secrets, real passwords, or scheme/translation flags flipped without evidence (`verified`/`reviewed`).

## Procedure
1. Group changes into phase commits by component, conventional prefixes:
   `feat:` (app code) -> `test:` -> `docs:` -> `chore:` (CI/tooling). Commit and push each phase to `main`.
2. After pushing, watch CI to green: `gh run watch <run-id> --exit-status --compact`
   (find ids with `gh run list --limit 3`). Matrix: Ubuntu+Windows x Python 3.11/3.12 (`.github/workflows/ci.yml`).
3. If CI fails, read the failing job log (`gh run view <id> --log-failed`), fix minimally, re-run locally, push a fix commit. Never force-push `main`.
4. For a release: `git tag -a vX.Y.Z -m "<summary>"` then `git push origin vX.Y.Z`.
   Versioning follows milestones (e.g. v0.4.0 = Milestone 4 preparation).
5. License gotcha: GitHub only auto-detects MIT from the verbatim license text -
   keep `LICENSE` free of extra paragraphs (put notes in README instead).
6. Static changes require bumping the `CACHE` string in `static/sw.js` in the same phase.

## Report back
Commits pushed (hash + subject), CI result per matrix job, tag (if any), and anything deliberately left pending
(e.g. usability sessions, translation reviews) - never describe pending validation as done.
