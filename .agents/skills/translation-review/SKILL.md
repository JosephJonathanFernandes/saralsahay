---
name: translation-review
description: Add, edit, or review hi/mr/kok scheme translations in SaralSahay. Load when working on translations.py, scheme_translations data, the admin translation review page, language fallback, or draft/reviewed badging.
---

# Translation workflow

## Model
- Table `scheme_translations(scheme_id, lang, field, value, reviewed)`,
  fields: `name, simple_description, eligibility, benefits, how_to_apply`; langs: `hi, mr, kok`.
- `translations.py` holds seed drafts keyed by **exact English scheme name**
  (`SIMPLE` = simple_description for all schemes; `FULL` = hi/mr full fields for priority schemes).
  `_seed_translations()` in `database.py` inserts them `reviewed=0`, `INSERT OR IGNORE`.
- `localize()` in `app.py` overlays a translation only if non-empty; missing fields keep
  English and are listed in `_fallback_fields`; any unreviewed applied field sets `_unreviewed`
  (UI badges "draft pending human review"). English (`en`) never reads this table.

## Invariants
1. **Never set `reviewed=1` programmatically or by assumption.** Only the explicit
   "Reviewed by a human" checkbox in Admin -> Translations may do it, after a fluent
   human compared it against the English original shown beside it.
2. Draft text must not paraphrase facts differently from English: amounts, ages,
   percentages, and conditions must match the English exactly (numbers are facts too).
3. Konkani (`kok`) drafts are Devanagari. Script/variety choice is an open human
   decision - flag it, don't silently change script conventions.
4. Empty translation = English fallback (by design). Never copy English text into a
   translation row to "fill coverage".

## Procedure
1. Edit/add entries in `translations.py` (drafts only). Keep sentences short and simple.
2. Run `python test_app.py` - it asserts seed translations exist and are unreviewed,
   Hindi/Marathi rendering, draft badging, and reviewed-badge removal.
3. Spot-check `/scheme/<id>?lang=hi|mr|kok` and `/schemes?lang=hi`: translated fields in
   the chosen language, fallback notice where fields are missing, draft badge where unreviewed.
4. For review work: open `/admin/translations/<id>`, use the coverage summary
   (translated x/5, reviewed count, missing/draft lists), compare against the English
   column, edit, and tick Reviewed per field only when checked.
5. Search must still find the scheme by translated words (`query_schemes` EXISTS subquery) -
   verify with a translated keyword if you changed seeding.
