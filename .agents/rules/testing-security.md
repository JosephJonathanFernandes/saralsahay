---
trigger: glob
globs: ["test_app.py", "app.py", ".github/**"]
description: Test suite and application security rules
---

# Testing & security rules

- Authoritative test command: `python test_app.py`. It sets its own
  `SARALSAHAY_SECRET`/`SARALSAHAY_ADMIN_PASSWORD` test env vars before importing
  `app` -- never hardcode real credentials in tests or code.
- Compile check (CI): `python -m compileall -q app.py database.py eligibility.py translations.py`.
  There is **no** configured linter or typechecker -- don't invent one in instructions.
- CSRF: `before_request` rejects every POST without a valid `csrf_token`.
  Any new POST route/form must include the token (`{{ csrf_token() }}` in templates);
  login rotates the token. Tests must fetch a page first and reuse its token.
- Admin accounts are env-only (`SARALSAHAY_ADMIN_PASSWORD`, first run). Never add a
  default/fallback password, and never commit `instance/*.db` (hashes live there).
- Keep `SESSION_COOKIE_HTTPONLY/SAMESITE`, security headers in `_set_headers`, and
  input validation (length caps, URL whitelist, age/state checks) intact when editing routes.
- Eligibility changes need boundary tests (exact min/max age, income ceiling,
  all-missing -> manual, conflicting criteria) -- see `.agents/skills/eligibility-change/`.
- Access-control tests must prove unauthenticated `/admin` redirects and that
  tokenless POSTs (incl. delete) return 403.
- Run the suite before committing; CI runs it on Ubuntu+Windows, Python 3.11/3.12.
