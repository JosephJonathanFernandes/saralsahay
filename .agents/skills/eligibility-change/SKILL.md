---
name: eligibility-change
description: Change SaralSahay's rule-based eligibility matching (eligibility.py, profile form, results page) or scheme criteria. Load when touching check_scheme, profile fields, income bands, or recommendation explanations, and when adding eligibility tests.
---

# Eligibility matching changes

## How it works today
- `eligibility.py::check_scheme(scheme, profile)` is pure and dict-based (works on
  localized dicts from `app.localize()` and on plain dicts in tests). Profile keys:
  `age, income (annual int|None), gender, disability (bool|None), state, occupation`.
- Per criterion it appends to `matched[]` / `failed[]` / `manual[]`; status:
  any failed -> `unlikely`; else any matched -> `likely`; else `manual`.
  Plus `verify_before[]` (documents + official source + not-an-approval steps).
- `app.py /profile` POST maps the income-range select to annual values
  (`below1`=100000, `1to2.5`=250000, `2.5to6`=600000, `6to12`=1200000, `above12`=None=unknown)
  and validates age 0-120 / state whitelist, flashing errors while still showing results.

## Semantics that must not change silently
1. **Missing input never hard-rejects** -> `manual` with an explanation ("age not given…").
2. **Boundaries are inclusive**: age == min/max passes; income == ceiling passes.
3. **Occupation is a soft check** (manual note only) - land/study papers are verified by departments.
4. Gender/state/disability hard-fail only when the scheme actually restricts them
   (`gender_req`, non-"All India" `state`, `requires_disability=1`).
5. Results UI (`templates/results.html`) must keep the "possible match, not government
   approval" disclaimer and the satisfied / still-unknown / did-not-match split.

## Procedure
1. Change `check_scheme` (or the profile mapping in `app.py`) minimally; keep it dict-in/dict-out, no I/O.
2. Add/extend unit checks in `test_app.py` covering: exact min age, exact max age,
   just-outside ages, income exactly at/above ceiling, all-missing profile -> `manual`
   with no failures, disability-required unknown -> manual (not fail), conflicting
   failures produce >=2 reasons, `verify_before` present.
3. If profile fields change, update `templates/profile.html` (labels + `aria-describedby`
   hints + CSRF hidden input), the income select mapping, and `templates/results.html`.
4. Run `python test_app.py` and `python -m compileall -q app.py database.py eligibility.py translations.py`.
5. Manually submit the form as: senior low-income (likely matches), blank-everything
   (manual everywhere, zero rejections), and a young high-income profile (failures explained).
