# SaralSahay - agent instructions

Single Flask app (no monorepo, no Node). SQLite · Jinja2 · Bootstrap 5 · vanilla JS ·
Web Speech API · service worker. Windows-first; must also pass on Linux (CI matrix).

## Commands (exact - no lint/typecheck is configured)
- Install: `pip install -r requirements.txt`
- Run: `python app.py` -> http://127.0.0.1:5000
- Test (authoritative): `python test_app.py`
- Compile check: `python -m compileall -q app.py database.py eligibility.py translations.py`
- Seed/reset DB: delete `instance/schemes.db`, then `python app.py` (or `python database.py`)

## Environment
- `SARALSAHAY_SECRET` - session secret (unset = random per-run, sessions reset on restart)
- `SARALSAHAY_ADMIN_PASSWORD` - creates the `admin` user on first run **only**; there is no default account
- `SARALSAHAY_HTTPS=1` - Secure session cookie (only behind HTTPS)

## Architecture map
- `app.py` - all routes (`/`, `/schemes`, `/scheme/<id>`, `/profile`->results, `/api/schemes.json`,
  `/sw.js`, `/offline`, `/admin/*`), CSRF (`before_request`, token via `csrf_token()`
  context), security headers, language resolution (`?lang=` -> `ss-lang` cookie -> `en`;
  valid: `en|hi|mr|kok`), `localize()` overlay, admin CRUD + translation review.
- `database.py` - schema, `_migrate()` (idempotent column/table adds + legacy repairs),
  SEED list (19 schemes), `_seed_translations()` (drafts, `reviewed=0`, INSERT OR IGNORE).
  `init_db()` inserts missing-by-name seed schemes into existing DBs.
- `eligibility.py` - `check_scheme(scheme, profile)`: pure rule matcher returning
  `likely|manual|unlikely` + `matched[]`, `failed[]`, `manual[]`, `verify_before[]`.
- `translations.py` - draft hi/mr/kok texts keyed by exact English scheme name.
- `templates/` (12) · `static/css/style.css` · `static/js/accessibility.js` (toggles,
  i18n labels, Listen/Speak) · `static/js/offline.js` · `static/sw.js` (cache `saralsahay-v3`).
- `test_app.py` - Flask test-client suite; sets its own test env vars before importing `app`.

## Invariants - never violate
1. **Never invent government facts.** Every scheme field needs an official source URL.
   Conflicting official figures are flagged in-text, never silently resolved.
2. **Never auto-mark verified/reviewed.** New schemes default `verification_status=pending`;
   translations seed `reviewed=0` and only a human checkbox in Admin -> Translations flips it.
3. **Missing translation = English fallback, flagged** (`_fallback_fields`, `_unreviewed` in `localize()`).
4. **Never present a match as eligibility.** Results always say “possible match… department decides”.
5. **Every POST form carries** `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`.
   Tokenless POST -> 403 by design.
6. **Never collect** Aadhaar numbers, bank account numbers, or passwords from users.
7. **Service worker must never cache** `/admin`, POSTs, or profile/results data (`static/sw.js` guards).
8. **Missing profile fields never hard-reject** in eligibility (-> manual). Occupation mismatch is soft.
9. Schema changes go in `_migrate()` as idempotent checks - never edit an existing DB in place by hand;
   `instance/*.db` is git-ignored and may be deleted/recreated freely.

## Gotchas
- Bump the `CACHE` name in `static/sw.js` whenever static JS/CSS changes, or returning users keep stale assets.
- `localize()` returns dicts, not sqlite Rows - templates use `s.field`, code uses `s["field"]`;
  `check_scheme` must keep working with dicts (tests pass plain dicts).
- `test_app.py` resets the test admin hash in the local DB; running it mutates `instance/schemes.db` only (ignored).
- Voice: Listen = `speechSynthesis`, Speak = `SpeechRecognition` (Chrome/Edge only) - always keep typed alternatives.
- Konkani (`kok`) currently ships Devanagari drafts; script/variety is an open human-review decision.

## Workflow
Run `python test_app.py` after any change; add tests for new behaviour (see skills in `.agents/skills/`).
Commits are phased by component (`feat:`/`test:`/`docs:`/`chore:`), pushed to `main`, then CI watched
(`gh run watch <id> --exit-status`); releases get an annotated tag (see `release-check` skill).
Files are LF per `.gitattributes`/`.editorconfig` - keep new files LF even on Windows.
See README.md for full docs, MILESTONE_3/4_REPORT.md for audit history, SECURITY.md/CONTRIBUTING.md for policy.
