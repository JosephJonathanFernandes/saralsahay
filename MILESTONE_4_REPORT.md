# SaralSahay — Milestone 4 Report: Disability Coverage + Beneficiary Validation (in progress)

Date: 2026-12-27 · Tests: **62/62 passed** (`python test_app.py`) · Schemes: **19**

Milestone 4 is deliberately *not* a feature milestone. Two parts: (A) close the
verified disability-coverage gap found in Milestone 3, (B) prepare — honestly,
not fabricate — real-user validation. **No usability sessions have been run yet;
all study results sections are intentionally blank until they have.**

## A. Disability scheme coverage (done, from official sources)

Researched only official department/portal pages (fetched 2026-12-27). Added 4 schemes:

| Scheme | Source of truth | Key verified facts used | Category / engine settings |
|---|---|---|---|
| ADIP Scheme — aids & appliances | depwd.gov.in ADIP page (revised 26.09.2024) + ARJUN portal | UDID/40% + Aadhaar; ≤₹22,500/mo 100%, ₹22,501–30,000/mo 50%; ≤₹15,000/3 yrs, ≤₹30,000 high-end prostheses, ≤₹50,000 motorised tricycle/wheelchair (16+, 80%+) | Persons with Disabilities; Central/All India; disability-required; income ceiling ₹3,60,000/yr (=₹30,000/mo) |
| UDID Card & Disability Certificate | depwd.gov.in UDID page + swavlambancard.gov.in FAQ | 21 RPwD categories; free; white <40% / yellow 40–79% / blue 80%+; medical-board assessment; speed-post delivery | Persons with Disabilities; Central/All India; disability-required |
| Indira Gandhi National Disability Pension (Maharashtra) | Maharashtra SJSA dept. page (upd. 29.04.2025) | 18–79 yrs; ₹300 central + ₹1,200 state = ₹1,500/mo; apply Collector/Tehsildar/Talathi | Persons with Disabilities; Central, Maharashtra; 18–79; disability-required |
| Sanjay Gandhi Niradhar Anudan Yojana (Maharashtra) | Maharashtra SJSA dept. page (upd. 25.04.2025) | Includes all categories of disabled persons; BPL or income ≤₹21,000 (dept. page); ₹1,500/mo | Financial Assistance; State/Maharashtra; 18–65; income left unset (see conflicts) |

**Conflicts found and flagged in-app (not silently resolved):** Maharashtra district
pages (Amravati/Thane, Govt. of Maharashtra) report different figures — income up to
₹50,000 for disabled beneficiaries, enhanced ₹2,500/month from Oct 2025, and varying
age/disability-% conditions for IGNDPS. The scheme texts therefore present the
*department* page figures and explicitly tell users to confirm the current amount/
conditions at the Tehsil office. ADIP text likewise tells users to confirm currently
applicable guidelines (the DEPwD page records continuation approval to 31.03.2026 —
extension status must be re-checked on the portal).

Implementation notes:
- `database.py`: 4 new SEED rows; `init_db()` now inserts *missing-by-name* seed
  schemes so existing DBs upgrade automatically (19 schemes), no manual migration.
- `translations.py`: hi/mr/kok draft simple descriptions for all 4; hi/mr full
  eligibility/benefits/how-to-apply for ADIP + UDID — all seeded `reviewed=0` drafts
  with English fallback, as before. Fluent-speaker review still pending.
- Tests updated: the Milestone-3 “known gap” pin now asserts full category coverage
  and ≥3 PwD-category schemes; added PwD filter + disabled-profile behaviour checks.

Not added (insufficient verification, deliberately): NHFDC loans, Top-Class
scholarship for PwD, state-specific Maharashtra grants beyond the two above —
each needs its own official-page check before import.

## B. Beneficiary validation — kit ready, sessions pending

Prepared `docs/USABILITY_STUDY_KIT.md`: consent script (read-aloud, no sensitive data),
6 participant profiles, neutral-intro + think-aloud protocol, the 5 core tasks
(+ T6 disability-discovery task) with success criteria, per-participant observation
sheet, metrics plan (unaided success, times, benefit-restatement and
matched-vs-unknown comprehension, voice success/fallback), ethics/safety rules.

### Results — FILL ONLY AFTER REAL SESSIONS
| Metric | Result (n=__) |
|---|---|
| T1 find scheme (unaided) | — not yet run — |
| T2 restate benefit correctly | — |
| T3 matched vs unknown understood | — not yet run — |
| T3b ★ "possible match ≠ confirmed eligibility" understood | — not yet run — |
| T4 next step + document | — |
| T5 Listen / Speak used unaided | — |
| T6 find disability help | — |
Top-3 failures & fixes: — pending sessions —

## Remaining limitations
- Maharashtra pension figures conflict across official pages (flagged in-app; verify at Tehsil).
- ADIP continuation/extension beyond Mar 2026 to re-check on DEPwD portal.
- All translations remain unreviewed drafts pending fluent speakers (incl. Konkani script decision).
- Goa sample schemes unverified; content re-verification of older schemes from
  Milestone 3 still outstanding.
- **No real-user validation has taken place yet** — Milestone 4's central claim
  ("people can use it successfully") remains unproven until the kit in §B is run.
