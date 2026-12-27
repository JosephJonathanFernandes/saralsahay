---
name: add-verify-scheme
description: Add or re-verify a government scheme in SaralSahay from official sources only. Load when asked to add a scheme, import scheme data, check a scheme's eligibility/benefits/documents/links, or audit scheme accuracy.
---

# Add / verify a scheme

## Rules (non-negotiable)
- Every fact comes from an official government page (department/mindist/portal).
  If a fact cannot be confirmed, omit it or hedge it in-text ("check the portal") - never invent it.
- Conflicting official figures (e.g. department page vs district page) are flagged
  in the scheme text with "confirm at the applying office"; never silently pick one.
- New schemes start `verification_status=pending`. Only set `verified` after the
  official page was actually fetched/read; record that date as `last_verified` (seed uses today).
- URLs must be the scheme's own apply/source URLs from the official page - not search results.

## Procedure
1. Fetch the official scheme page (department site). Extract: administering department,
   eligibility, benefits (amounts/caps), documents, application steps, apply URL, source URL.
2. Append one tuple to `SEED` in `database.py` in the existing column order:
   `(name, department, description, simple_description, eligibility, benefits, documents,
   how_to_apply, apply_url, source_url, level, state, category, target, min_age, max_age,
   max_income, requires_disability, gender_req, occupation_req, verified_flag)`.
   - `simple_description`: short everyday sentences, no jargon.
   - Engine fields from the official criteria only: ages, annual income ceiling
     (convert monthly->yearly x12), `requires_disability=1` only if restricted to PwD,
     `gender_req` only if restricted, `occupation_req` in {farmer, student} style tokens.
   - `verified_flag`: 1 only if steps 1-2 were completed from the official page; else 0 (`sample`).
3. Add draft translations (hi/mr/kok `simple_description`) to `translations.py` `SIMPLE`
   keyed by the **exact** scheme name; add hi/mr full fields to `FULL` only for priority
   schemes. All seed as `reviewed=0` - never mark reviewed yourself.
4. If the scheme's category is new to CATEGORIES in `app.py`, stop and ask - don't silently extend.
5. Verify locally:
   - `python test_app.py` (must stay green; update the scheme-count/category checks if they assert now-stale totals)
   - Visit `/schemes?category=<Category>` and the scheme page; check badges, links, fallback language.
6. Existing DBs pick the scheme up automatically on next `init_db()` (missing-by-name insert) -
   no manual migration. To test a fresh seed, delete `instance/schemes.db` and rerun.
7. Record in the working notes/report: source URLs fetched, date, any conflicts found, anything left unverified.
