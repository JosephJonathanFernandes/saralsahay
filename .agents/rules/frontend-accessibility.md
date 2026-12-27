---
trigger: glob
globs: ["templates/**", "static/**"]
description: Templates, CSS, and JS accessibility/voice rules for SaralSahay UI work
---

# Frontend accessibility & voice rules

- Every control needs a visible text label (icons are decorative, `aria-hidden`),
  keyboard operability, and a visible `:focus-visible` outline. One `<h1>` per page.
- Preserve JS contracts in `static/js/accessibility.js`: `data-read-aloud="<id>"`,
  `data-voice-input="<id>"` (+`data-voice-submit`), `data-simple-toggle`,
  `data-lang-select`, `#voice-status` aria-live region, `.voice-unsupported` notes.
- Voice is enhancement-only: typed alternatives always exist; unsupported browsers
  get the explanatory note, never a dead button or a bare alert.
- Big Text / High Contrast classes (`html.large-text`, `html.high-contrast`) and their
  localStorage persistence must keep working on every page (scripts load in `base.html`).
- Bump the `CACHE` version string in `static/sw.js` after any `static/` change.
- The service worker must never cache `/admin`, POST responses, or profile results.
- Every POST form needs the CSRF hidden input; GET search forms must not require it.
- Check 360px-wide layout: no horizontal scroll, buttons >=44px tall, text wraps.
- Verify with `python test_app.py` plus a manual keyboard-only pass before finishing.
