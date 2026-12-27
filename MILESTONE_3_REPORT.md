# SaralSahay — Milestone 3 Report: Accuracy, Reliability & Real-World Validation

Date: 2026-12-27 · Stack unchanged: Flask + SQLite + Bootstrap 5 + vanilla JS
Tests: **58/58 passed** (`python test_app.py`), plus live-server smoke (200 on `/`, `/schemes?lang=hi`, `/scheme/3?lang=mr`, `/profile`, `/sw.js`, `/offline`, `/api/schemes.json?lang=kok`).

> Honesty note: this milestone did **not** re-verify scheme contents line-by-line
> against official documents, and no scheme was newly marked verified. The URL
> audit below records only what was automatically checkable from this machine on
> 2026-12-27. Accessibility was improved against WCAG 2.2 AA *principles* — no
> compliance is claimed without testing by disabled users / assistive tech.

## 1. Government scheme data audit (15 schemes)

Method: inspected every row of `schemes` (all descriptive fields populated — zero
schemes missing name/simple_description) and fetched each apply/source URL
automatically. `last_verified` values in the DB are the *seed* dates from
Milestones 1–2 and were **not** refreshed by this audit.

| # | Scheme | Status in DB | Apply URL reachable from audit machine | Source URL | Audit note |
|---|---|---|---|---|---|
| 1 | Atal Pension Yojana | verified | ✗ DNS failure (`npscra.nsdl.co.in`) | ✓ india.gov.in 200 | Content not re-checked; rates in text already say “check portal” |
| 2 | PM Vaya Vandana Yojana | verified | ✓ licindia.in 200 | ✓ india.gov.in 200 | Rate text hedged (7.4% “for current tranche — check LIC”) |
| 3 | IGNOAPS pension | verified | ✗ DNS failure (`nsap.nic.in`) | same as apply | Amounts are central share only; state top-ups flagged in text |
| 4 | PM-JAY / Ayushman | verified | ✓ beneficiary.nha.gov.in 200 | ✗ 503 transient (`nha.gov.in`) | 70+ Ayushman Vay Vandana inclusion noted in text |
| 5 | PM-KISAN | verified | ✗ local TLS verify failure | same | e-KYC requirement stated |
| 6 | PMAY-Gramin | verified | ✗ DNS failure (`pmayg.nic.in`) | same | Amounts hedged (“per current framework; see portal”) |
| 7 | PM Ujjwala | verified | ✓ pmuy.gov.in 200 (redirect to index.aspx) | same | One connection/household stated |
| 8 | Sukanya Samriddhi | verified | ✗ local TLS verify failure | ✓ india.gov.in 200 | Interest rate “notified quarterly” stated |
| 9 | PM Mudra | verified | ✗ local TLS verify failure | same | Tarun Plus limit flagged as “check portal” |
| 10 | Stand-Up India | verified | ✓ standupmitra.in 200 | same | — |
| 11 | PM SVANidhi | verified | ✓ pmsvanidhi.mohua.gov.in 200 | same | Tranche amounts hedged (“per guidelines”) |
| 12 | National Scholarship Portal | verified | ✗ local TLS verify failure | same | Correctly described as portal for many schemes, criteria vary |
| 13 | PMJJBY | verified | ✗ local TLS verify failure | same | Premium “check current rate” stated |
| 14 | Griha Aadhar (Goa) | **sample** | ✓ goa.gov.in 200 (generic) | same | **Unverified sample — content not checked against any Goa source** |
| 15 | Dayanand SS Scheme (Goa) | **sample** | ✓ goa.gov.in 200 (generic) | same | **Unverified sample — content not checked against any Goa source** |

Findings:
- **Incorrect:** none proven by this audit (content-level re-verification still pending — see §6).
- **Missing/unreachable-from-here:** 6 apply URLs could not be resolved/verified from the audit environment (DNS/TLS of this machine, incl. several `*.nic.in` hosts). That is *not* evidence the URLs are dead for users; they must be re-checked on a normal network.
- **Outdated-risk (already hedged in text):** PMVVY rate, PMJJBY premium, Mudra Tarun Plus, PMAY-G assistance amounts, NSAP state top-ups.
- **Category gap:** no scheme is categorised **Persons with Disabilities** (Dayanand covers divyangjan but sits under Senior Citizens). Pinned by test so it can't be forgotten. Recommended next verified addition: a disability-specific central scheme (e.g. ADIP aids/appliances) verified against its official portal before import — not added now to avoid inventing data.
- Latent v1 seed bug found & fixed in Milestone 2 (date/flag columns swapped in seed insert); existing DBs are auto-repaired on startup.

## 2. Translation review workflow (improved)

Admin → Translations (`/admin/translations/<id>`) now shows, per field and language:
the **English original beside the translation**, badges (**Missing / Draft / Reviewed**),
and a **coverage summary** (translated x/5, reviewed count, missing & draft field lists).
`reviewed` is set only by an explicit human checkbox; seeded translations remain
`reviewed=0` drafts with English fallback. Coverage today: simple_description in
hi/mr/kok for 15/15 schemes; full fields (eligibility/benefits/how_to_apply) for
5/15 in hi/mr, none yet in kok and no `name` translations seeded. **No translation
has been human-reviewed yet** — Konkani script/variety choice (Devanagari used
here) needs a fluent-speaker decision before review.

## 3. Eligibility explanations (improved)

Results now show, per scheme: **✅ satisfied**, **❔ still unknown / department will check**,
**Before you apply, verify:** (documents to keep ready + official source link + “ask at
CSC/Panchayat, don't pay intermediaries” + not-an-approval note), apply links, and a
plain-language summary count. Missing answers never hard-reject (unit-tested).
Boundary semantics: age exactly at min/max and income exactly at ceiling **pass**;
occupation mismatch is a soft “manual check”, never a failure.

## 4. Usability improvements

- **First-time guide** on the homepage: 3 steps, Listen button, dismissible (remembered on-device).
- Voice is now discoverable from the guide, the search page tip, and the eligibility form (Speak for age/state, with typed alternative always available).
- Predictable navigation unchanged; results summary states counts up front.

## 5. Accessibility fixes applied (WCAG 2.2 AA principles, not a certification)

- Verified-badge contrast darkened (#059669 → #065f46, white text) and stronger `:focus-visible` outlines; 44px minimum button height; large-text mode now also enlarges form controls; `prefers-reduced-motion` respected.
- Form errors: invalid age/state now produce visible flashed messages + `aria-describedby` hint on age.
- Results use `<article aria-label>`, summary has `role="status"`; voice status remains `aria-live="polite"`; headings audited (one `<h1>`/page, sections labelled).
- Not yet validated with screen readers (NVDA/JAWS/VoiceOver) or by blind/low-vision users — that real-user testing is the next step (§7).

## 6. Unresolved issues / next verification tasks

1. Line-by-line content re-verification of all 13 “verified” central schemes against official pages (eligibility, benefits, documents, steps) — URL-reachability ≠ content-verified.
2. Verify/replace the 2 Goa sample schemes on goa.gov.in, or remove them.
3. Add a verified Persons-with-Disabilities scheme; consider verified Women/Education depth.
4. Human review of all draft translations (hi/mr/kok), incl. Konkani script decision; translate remaining fields + scheme names.
5. Re-check the 6 URLs unreachable from the audit machine on a normal network.
6. Screen-reader and keyboard-only passes with real assistive tech.

## 7. Real-user usability study (protocol ready to run — not yet conducted)

Recruit (with consent) ~6–8 participants across: senior citizens, low-literacy users,
a blind/low-vision user (screen reader), a user with limited mobility, a rural user on
patchy connection. Tasks, observed (think-aloud), success = completed unaided:
1. Find a pension scheme. 2. Say (in your words) what benefit it gives.
3. From the checker, say whether *you* might qualify and what is still unknown.
4. State the first application step and one document needed. 5. Use Listen and Speak.
Record task success, time, errors, and verbatim quotes; fix the top 3 failures; re-test.
Do not report results until this is actually run.

## Tests

58/58 pass: original 34 (pages, CSRF, admin env-only creation, CRUD, offline/SW, JSON,
hi/mr rendering + fallback) plus Milestone-3 additions — eligibility boundaries
(exact min/max age, income ceiling, all-missing → manual, disability/gender/state
conflicts, soft occupation), category coverage with the known gap pinned, missing-data
admin rejection, reviewed-vs-draft badge behaviour, English-original review UI,
invalid-age error message.
