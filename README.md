<h1 align="center">SaralSahay</h1>
<p align="center"><strong>Government benefits, made simple for everyone.</strong></p>
<p align="center">
  A multilingual, voice-first web app that helps citizens — especially senior citizens,
  persons with disabilities, low-literacy and rural users — discover Indian government
  welfare schemes in simple language.
</p>
<p align="center">
  <a href="https://github.com/JosephJonathanFernandes/saralsahay/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/JosephJonathanFernandes/saralsahay/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
  <img alt="Python 3.11+" src="https://img.shields.io/badge/Python-3.11%2B-blue">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-3.x-lightgrey">
  <img alt="Test suite" src="https://img.shields.io/badge/Tests-Flask%20test--client-brightgreen">
</p>

> **Disclaimer:** SaralSahay is a student/community project and is **not** a government
> website. It never guarantees eligibility or benefits — the government department decides
> after document verification. Always confirm details on the official link shown with
> each scheme.

**Contents:** [Features](#features-milestone-2) · [Quick start](#run-it-windows) ·
[Architecture](#architecture) · [Database schema](#database-schema-sqlite-instanceschemesdb) ·
[Eligibility logic](#eligibility-matching-logic-eligibilitypy) ·
[Translation workflow](#translation-workflow) · [Verification](#scheme-verification-workflow) ·
[Security](#security-considerations) · [Testing](#test-it) · [Limitations](#known-limitations) ·
[Contributing](CONTRIBUTING.md) · [Security policy](SECURITY.md)

### Project status
| Area | Status |
|---|---|
| Core application, database, eligibility engine | ✅ Complete |
| Accessibility, voice-first UI, offline support | ✅ Implemented |
| Disability scheme coverage (ADIP, UDID, Maharashtra pensions) | ✅ Expanded |
| Automated tests | ✅ 62/62 passing (CI) |
| Translation review by fluent speakers | ⏳ Pending |
| Real-user usability study | ⏳ Protocol prepared, sessions pending — see [study kit](docs/USABILITY_STUDY_KIT.md) |

## Stack (Windows-friendly, no Node/Mongo)
Python Flask · SQLite (built-in `sqlite3`) · Jinja2 · Bootstrap 5 · vanilla JS · Web Speech API · Service Worker

## Run it (Windows)
```bat
cd saralsahay
set SARALSAHAY_ADMIN_PASSWORD=choose-a-strong-password
set SARALSAHAY_SECRET=choose-a-long-random-string
pip install -r requirements.txt
python app.py
```
Open **http://127.0.0.1:5000**

- **No default admin account exists.** On first run, an `admin` user is created
  *only* if `SARALSAHAY_ADMIN_PASSWORD` is set. Without it the app runs with no
  admin login (you'll see a warning). `SARALSAHAY_SECRET` should be set in any
  real deployment; otherwise a random per-run secret is used (sessions then
  reset on restart). Delete `instance/schemes.db` to re-seed / reset admin.
- First run seeds 19 schemes: 17 linked to official portals (marked `verified`,
  incl. Milestone-4 disability schemes ADIP, UDID, IGNDPS-Maharashtra and
  Sanjay Gandhi Niradhar Yojana — see `MILESTONE_4_REPORT.md`), 2 Goa schemes
  marked `sample/unverified`. New schemes added in admin default to
  **Pending verification** — never auto-verified. Existing DBs gain new seed
  schemes automatically by exact name on startup.
- **Upgrading from v1?** Existing `admin/admin123` hashes in an old DB are left
  untouched — change that password or delete `instance/schemes.db` and re-seed
  with the env vars above. A v1 seed bug (date/flag columns swapped) in old DBs
  is auto-repaired on startup.

## Languages & translations
- UI + scheme content: **English, Hindi (hi), Marathi (mr), Konkani (kok)** —
  pick in the top bar, open any link with `?lang=hi`, or set the `ss-lang` cookie.
- Translations live in the `scheme_translations` table
  `(scheme_id, lang, field, value, reviewed)` for fields `name,
  simple_description, eligibility, benefits, how_to_apply`. Search also matches
  translated text.
- Seeded translations are **drafts (`reviewed=0`)**: simple descriptions for all
  19 schemes in hi/mr/kok, plus full eligibility/benefits/how-to-apply for 7
  priority schemes in hi/mr. Missing fields fall back to English and the page
  says so. Review them in **Admin → Translations** (tick “Reviewed” only after
  human checking) — unreviewed text is badged “draft translation” in the UI.
  Reviewing the Goa sample schemes on goa.gov.in is still pending.

## Features (milestone 2)
| Area | What works |
|---|---|
| Verification | Every scheme shows status (**Verified / Pending / Sample-unverified**), last-checked date, official source URL and direct Apply link (details page + cards) |
| Eligibility checker | Age / income band / gender / disability / state / occupation → likely-match, needs-checking, not-matching, each with reasons. Missing answers never hard-reject. No Aadhaar/bank/password collected. |
| Voice-first | Per-section **Listen** buttons (What/Benefits/Eligibility/Documents/How-to-apply), “Listen to categories” on home, live voice-status announcements (`aria-live`), **Speak** for search, age and state on the eligibility form. Text alternatives + unsupported-browser notes everywhere; recognition needs Chrome/Edge + mic permission |
| Accessibility | Big Text, High Contrast (persisted), skip-link, focus outlines, ARIA labels/live regions, screen-reader-friendly landmarks, responsive |
| Offline | Service worker (`/sw.js`): static assets cache-first, public pages/JSON network-first with cache fallback + `/offline` page, offline banner showing last-online time (“may be outdated”). `/admin`, POST results and profile data are **never** cached. Public data also at `/api/schemes.json` |
| Security | CSRF token on every POST (rotated at login), no default credentials, env-based secrets, HttpOnly/SameSite session cookies, `nosniff`/`DENY`/referrer headers, input trimming/length caps, URL scheme whitelist, age/state validation |

## Project map
```
app.py             routes, CSRF/lang/headers, localization overlay, admin + translations
database.py        schema, migrations, seed (19 schemes), draft-translation seeding
translations.py    draft hi/mr/kok texts (all reviewed=0)
eligibility.py     rule-based matcher (likely / manual / unlikely + reasons)
templates/         base, index, schemes, scheme_details, profile, results,
                   offline, admin_login/dashboard, scheme_form, translations_form
static/sw.js       offline caching      static/js/offline.js   SW register + banner
static/css/style.css        large-text / high-contrast modes
static/js/accessibility.js  toggles, i18n labels, read-aloud, voice input
instance/schemes.db         created on first run (SQLite)
```

## Architecture
```
Browser (Bootstrap + vanilla JS: accessibility.js, offline.js, sw.js)
   │  GET pages / JSON          POST forms (CSRF token)
Flask app.py ─ routes, language resolution (?lang=/ss-lang cookie, English fallback),
   │           localization overlay, security headers, admin + translation review
   ├─ eligibility.py ─ rule-based matcher → likely / manual / unlikely + reasons
   └─ database.py ──── SQLite: schemes, scheme_translations, admin (see schema below)
```
```mermaid
flowchart LR
    U[Citizen<br/>senior / PwD / low-literacy / rural] -->|GET pages, JSON| F[Flask app.py]
    U -->|POST form + CSRF token| F
    F -->|localize: ?lang= / cookie, English fallback| T[templates/]
    F --> E[eligibility.py<br/>likely / manual / unlikely]
    F --> D[(SQLite<br/>schemes · translations · admin)]
    E --> R[Results: matched / unknown / verify-before-applying]
    R --> U
    F -.->|official source + apply links| G[Government portals]
    SW[Service worker<br/>offline cache] -.-> U
```

Key flows: scheme pages render English fields overlaid with `scheme_translations`
for the active language (missing fields keep English and are flagged); eligibility
POST runs `check_scheme` per scheme and renders matched/unknown/failed +
“verify before applying” steps; the service worker caches static assets and
previously visited *public* pages only.

## Database schema (SQLite, `instance/schemes.db`)
- `schemes`: id, name, department, description, simple_description, eligibility,
  benefits, documents, how_to_apply, apply_url, source_url, level, state, category,
  target, min_age, max_age, max_income, requires_disability, gender_req,
  occupation_req, last_verified, verified (legacy 0/1), **verification_status**
  (`verified`/`pending`/`sample`). Migrations run on startup (`_migrate` in
  `database.py`): added column backfilled from legacy `verified`; a v1 seed bug
  (date/flag swapped) is auto-repaired. Nothing unverified is auto-upgraded.
- `scheme_translations`: (scheme_id FK CASCADE, lang, field, value, reviewed),
  PK (scheme_id, lang, field); fields: name, simple_description, eligibility,
  benefits, how_to_apply.
- `admin`: username, password_hash (werkzeug). Created only from env var (below).

## Eligibility matching logic (`eligibility.py`)
Per scheme, compares profile vs structured criteria: age range, income ceiling,
disability-only, gender requirement, state-specificity, occupation hint.
Outcomes per criterion are **matched / failed / manual(unknown)**; occupation is a
soft check (manual, never a hard fail) and missing profile fields never reject.
Exactly-at-boundary age/income passes. Status: any failure → `unlikely`; else any
match → `likely`; else `manual`. Every result also carries `verify_before` steps
(documents + official source). The UI always states this is a *possible match*,
not government approval.

## Translation workflow
Drafts in `translations.py` seed as `reviewed=0`. Admin → Translations shows the
English original beside each field with Missing/Draft/Reviewed badges and a coverage
summary (also printed in `MILESTONE_3_REPORT.md`). Reviewers edit and tick
“Reviewed by a human” **only after checking against the English** — review is never
automatic. Unreviewed/missing text is badged in the UI; missing falls back to English.

## Scheme verification workflow
Status lives on each scheme (`verified`/`pending`/`sample`) with source_url +
last_verified shown on cards and detail pages. Admin edits set the status explicitly
(new schemes default to `pending`). Milestone 3's URL-reachability audit and its
limits are in `MILESTONE_3_REPORT.md` — reachability is not content verification;
line-by-line re-checking against official pages and fluent-speaker translation
review are still pending, as is a real-user usability study (protocol in the report).

## Security considerations
Env-only admin creation (`SARALSAHAY_ADMIN_PASSWORD`), `SARALSAHAY_SECRET` for the
session key (random per-run fallback), CSRF token on every POST (rotated on login),
HttpOnly/SameSite cookies, `nosniff`/`DENY`/referrer headers, strict-ish input
validation (length caps, URL scheme whitelist, age/state checks), login required for
all `/admin` routes. The service worker never caches `/admin`, POSTs, or profile data.
Run behind HTTPS in any real deployment (`SARALSAHAY_HTTPS=1` for Secure cookies).

## Known limitations
- Translations are unreviewed drafts; Konkani full-field coverage and scheme-name
  translations are missing (English fallback shown). Konkani script choice needs a
  fluent-speaker decision.
- 2 Goa schemes are unverified samples. Disability coverage (Milestone 4) has
  3 schemes in the PwD category (ADIP, UDID, IGNDPS-Maharashtra) plus Sanjay
  Gandhi Niradhar Yojana in Financial Assistance — but Maharashtra pension
  amounts/conditions conflict between official district pages (flagged in-text).
- Scheme contents were not re-verified line-by-line in Milestone 3 (see report);
  several official URLs were unreachable from the audit environment.
- Voice input depends on browser support (Chrome/Edge) + microphone permission;
  speech quality varies by device. Offline covers previously visited public pages.
- NO usability study with real users has been conducted yet; accessibility was
  improved against WCAG 2.2 AA principles but is **not** certified compliant.

## Test it
```bat
python test_app.py
```
62 checks: pages, security headers, CSRF rejection, eligibility (incl. Milestone-3
boundary/conflict/missing-value unit tests and Milestone-4 disability profiles),
Hindi/Marathi rendering + English fallback, draft-vs-reviewed translation display,
verification statuses, full category coverage incl. Persons with Disabilities, service
worker/offline/JSON, env-only admin creation (fresh temp DB), admin CRUD incl.
translations, invalid-input handling, DB persistence. See `MILESTONE_3_REPORT.md`.

Manual checks (browser-only): Big Text & High Contrast persist after refresh;
Listen reads a single section; Speak fills search/age/state in Chrome/Edge;
language switch reloads scheme content; go offline — banner appears and
previously visited scheme pages still open labelled with their saved time.

## License
MIT — see [LICENSE](LICENSE). Scheme data belongs to the respective government
departments; always rely on the official source linked for each scheme.
See [CHANGELOG.md](CHANGELOG.md) for release history and `CITATION.cff` to cite this project.
