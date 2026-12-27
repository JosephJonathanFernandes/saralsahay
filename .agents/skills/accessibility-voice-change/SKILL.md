---
name: accessibility-voice-change
description: Change SaralSahay templates, CSS, or accessibility/voice JavaScript. Load when editing templates/, static/css/style.css, static/js/accessibility.js, static/js/offline.js, or static/sw.js, or when adding any user-visible control.
---

# Accessibility & voice changes

## Current mechanisms (preserve these contracts)
- `static/js/accessibility.js`: Big Text (`html.large-text`) + High Contrast
  (`html.high-contrast`) persisted in localStorage (`ss-large`, `ss-contrast`);
  language select persists `ss-lang` (localStorage + cookie) and reloads with `?lang=`;
  Listen via `data-read-aloud="<element-id>"` (speechSynthesis, lang from `langMap`);
  Speak via `data-voice-input="<input-id>"` (+ `data-voice-submit` to auto-submit search);
  simple/official toggle via `data-simple-toggle`; guide dismiss (`ss-guide-dismissed`).
- `static/css/style.css`: `:focus-visible` outlines, `.btn{min-height:44px}`,
  large-text also enlarges form controls, `prefers-reduced-motion` respected.
- `static/sw.js`: cache-first static, network-first public pages; never caches
  `/admin`, POSTs, or `/profile` results. **Bump the `CACHE` version** (currently
  `saralsahay-v3`) on any static change or returning users keep stale assets.

## Rules for new/changed UI
1. Every interactive element: visible text label (never icon-only), `aria-label`
   where needed, keyboard-operable, visible focus. One `<h1>` per page; labelled sections.
2. Voice features are enhancement-only: typed equivalents must always exist, and
   unsupported browsers must show the `.voice-unsupported` note instead of failing silently.
   Announce voice state in `#voice-status` (`aria-live="polite"`), don't alert-spam.
3. Form errors: server-flashed messages (`role="alert"` area in `base.html`) plus
   `aria-describedby` hints - never colour-only signalling.
4. Every POST form includes the CSRF hidden input (`{{ csrf_token() }}`); GET search forms don't.
5. Keep the skip-link, landmarks (`nav aria-label`, `main#main`), and breadcrumb pattern in `base.html`.

## Procedure
1. Make the change in the smallest file that owns it (template vs CSS vs JS above).
2. Bump SW cache version if you touched anything under `static/`.
3. Verify: `python test_app.py` (covers pages, headers, offline/SW artifacts),
   then manually - keyboard-only pass (Tab/Shift-Tab/Enter), Big Text + High Contrast
   on/off persisted across reload, Listen reads the target section only, Speak fills
   search/age/state in Chrome/Edge, language switch reloads localized scheme content,
   360px-wide layout has no horizontal scroll or clipped buttons.
4. If you renamed/removed any `data-*` hook or element id used by the JS, grep for its
   other usages first (`data-read-aloud`, `data-voice-input`, `data-simple-toggle`, `guide-*`).
