# Changelog

All notable changes to SaralSahay are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning is loosely [SemVer](https://semver.org/) — `0.x` while real-world
validation (usability study, translation review) is still pending.

## [Unreleased]
### Pending (validation, not features)
- Real-user usability study execution (`docs/USABILITY_STUDY_KIT.md`) — protocol
  prepared, no sessions run yet; results table intentionally blank.
- Fluent-speaker review of Hindi/Marathi/Konkani draft translations.
- Line-by-line re-verification of older scheme contents against official sources.

## [0.5.0] - 2026-12-31
### Added
- Standardised AI-agent configuration: root `AGENTS.md`, shared skills under
  `.agents/skills/` (incl. `release-check`), Antigravity scoped rules/agents,
  OpenCode agents and slash commands (`.opencode/`).
- Professional repository polish: MIT `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`,
  issue/PR templates, `.editorconfig`, `.gitattributes`.
- CI matrix (Ubuntu/Windows × Python 3.11/3.12) running the full test suite.

### Changed
- README: badges, project-status table, contents, license section.

## [0.4.0] - 2026-12-27
### Added
- Disability scheme coverage from official sources: ADIP, UDID, Indira Gandhi
  National Disability Pension Scheme (Maharashtra), Sanjay Gandhi Niradhar
  Anudan Yojana (Maharashtra) — 19 schemes total; conflicting district-level
  figures flagged in-app rather than silently resolved.
- Usability study kit (`docs/USABILITY_STUDY_KIT.md`) with consent script,
  six tasks (incl. the T3b “possible match ≠ confirmed eligibility” probe),
  observation sheets, and metrics plan. No sessions run yet.

## [0.3.0] - 2026-12-27
### Added
- Milestone 3 reliability pass: scheme URL audit (`MILESTONE_3_REPORT.md`),
  side-by-side translation review UI with coverage summary, richer eligibility
  explanations (“verify before applying”), first-time-user guide, WCAG 2.2 AA
  principle fixes (contrast, focus, 44px targets, reduced motion, form errors).
- Boundary/conflict/missing-value eligibility tests (58 checks total at the time).

## [0.2.0] - 2026-12-27
### Added
- Multilingual scheme content (hi/mr/kok drafts, `reviewed=0`, English fallback),
  per-section voice Listen/Speak improvements, verification statuses
  (verified/pending/sample), offline service worker + banner, CSRF protection,
  env-only admin credentials, security headers.

## [0.1.0] - 2026-12-27
### Added
- Core MVP: Flask + SQLite scheme database (15 schemes), rule-based eligibility
  checker, simple-language explanations, accessibility controls, voice readout,
  admin CRUD, 15 initial automated checks.

[Unreleased]: https://github.com/JosephJonathanFernandes/saralsahay/compare/v0.5.0...HEAD
[0.5.0]: https://github.com/JosephJonathanFernandes/saralsahay/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/JosephJonathanFernandes/saralsahay/releases/tag/v0.4.0
