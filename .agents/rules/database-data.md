---
trigger: glob
globs: ["database.py", "translations.py", "**/schemes.db"]
description: SQLite schema, migrations, seed data, and translation seeding rules
---

# Database & data rules (database.py, translations.py)

- Schema changes belong in `_migrate()` as idempotent `PRAGMA table_info` checks -
  never assume a column exists, never edit a live DB by hand. `instance/*.db` is disposable.
- `init_db()` flow is: SCHEMA -> `_migrate()` -> insert missing-by-name SEED schemes ->
  orphan-translation cleanup -> `_seed_translations()`. Keep new seed schemes insertable by exact name.
- `verification_status` backfills only from the legacy `verified` flag while no real
  status exists; new admin-created schemes default to `pending`. Never auto-verify.
- Seed tuples keep the exact column order documented in `translations.py`/`database.py`;
  `verified` flag is the **last** tuple element and insert maps it to
  `last_verified, verified, verification_status` - a past bug swapped these; don't reintroduce it.
- `translations.py` entries are drafts: seed with `reviewed=0` always. Keys are exact
  English scheme names - renaming a scheme orphans its translations (FK cascade + startup cleanup handle deletes).
- Amounts/percentages in translations must match the English source exactly; missing
  translation (empty row) triggers English fallback - never insert English text as a "translation".
- After data changes: `python test_app.py` and a fresh-DB check (delete `instance/schemes.db`, rerun).
