# Security policy

## Reporting a vulnerability
Please **do not** open a public issue for security problems. Email the maintainer
via the GitHub profile (https://github.com/JosephJonathanFernandes) with details
and reproduction steps. We aim to acknowledge within a few days.

Please never include real Aadhaar numbers, bank details, passwords, or other
people's personal data in reports, issues, or screenshots.

## How SaralSahay handles security
- **No default accounts.** An admin user is created only when
  `SARALSAHAY_ADMIN_PASSWORD` is set before first run. Sessions use
  `SARALSAHAY_SECRET` (random per-run fallback with a startup warning).
- **CSRF protection** on every POST (token rotated at login), HttpOnly +
  SameSite=Lax session cookies (Secure when `SARALSAHAY_HTTPS=1`).
- **Security headers:** `X-Content-Type-Options: nosniff`,
  `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`.
- **Input validation:** length caps, URL scheme whitelist, age/state checks,
  no user-supplied identifiers (never Aadhaar/bank/password fields).
- **Offline worker never caches** `/admin`, POST results, or profile data.
- Admin passwords are stored only as Werkzeug hashes; the SQLite file
  (`instance/*.db`) is git-ignored and must be treated as sensitive.

## Deployment notes
SaralSahay is a student/community project, not a hardened production service.
Before any public deployment: set strong `SARALSAHAY_SECRET` and admin password,
serve over HTTPS with `SARALSAHAY_HTTPS=1`, put it behind a production WSGI
server (not Flask's dev server), and keep dependencies patched.
