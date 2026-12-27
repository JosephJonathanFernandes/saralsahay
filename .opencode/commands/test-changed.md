---
description: Run SaralSahay's full test suite and compile check, report failures
agent: build
---

Run the project's verification commands and report results honestly (pass counts, exact failures with file/line):

1. `python test_app.py` - the authoritative test suite.
2. `python -m compileall -q app.py database.py eligibility.py translations.py`

If anything fails, show the failing check names and the relevant traceback lines, suggest the minimal fix, and re-run after fixing if the user asked for fixes. There is no lint/typecheck configured in this repo - do not invent one. Optional focus from the user:
$ARGUMENTS
