# Contributing to SaralSahay

Contributions are welcome — especially **translation reviews by fluent
Hindi/Marathi/Konkani speakers** and help verifying scheme data against official
sources. Please read the rules below first; they exist because incorrect welfare
information can cost someone a benefit.

## Ground rules
1. **No invented government information.** Every scheme fact needs an official
   source URL. New schemes start as `pending` verification in the admin panel;
   never mark anything `verified` without checking the official page, and record
   `last_verified` honestly.
2. **Translations are drafts until a human reviews them.** Add them via
   Admin → Translations (`reviewed=0`). Only a fluent reviewer ticks “Reviewed”.
3. **Keep the stack simple:** Flask + SQLite + Bootstrap + vanilla JS. No new
   frameworks, paid APIs, or ML models without discussion in an issue first.
4. **Never collect sensitive data** (Aadhaar numbers, bank accounts, passwords).
5. **Accessibility is a feature, not polish:** every new control needs a text
   label, visible focus, and keyboard operability.

## Development setup
```bat
set SARALSAHAY_ADMIN_PASSWORD=choose-a-strong-password
set SARALSAHAY_SECRET=choose-a-long-random-string
pip install -r requirements.txt
python app.py
```

## Before submitting a PR
- Run the full suite: `python test_app.py` (62 checks, also run by CI).
- Add tests for new behaviour (eligibility rules, routes, fallback paths).
- Check affected pages by keyboard only, and in Big Text / High Contrast modes.
- Describe verification performed (PR template) — including any conflicts you
  found between official sources; flag them, don't silently pick one.

## Reporting scheme-data errors
Open a bug issue with the scheme name and the official source link showing the
correct information. Please don't paste anyone's personal details.
