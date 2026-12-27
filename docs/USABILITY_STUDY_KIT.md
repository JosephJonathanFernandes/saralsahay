# SaralSahay — Beneficiary Usability Study Kit (Milestone 4)

Ready-to-run protocol. **No results are recorded here yet** — fill the sheets
during real sessions with consenting participants, then summarise in
`MILESTONE_4_REPORT.md`. Do not report findings until sessions have run.

## 1. Goal & research questions
Can intended beneficiaries — unaided, in their own language — (a) find a relevant
scheme, (b) understand its benefit, (c) understand whether they might qualify and
what is still unknown, (d) identify the next application step + one document,
(e) use Listen/Speak? Secondary: trust signals (verification badge/source) noticed?

## 2. Participants (target 6–8, all with informed consent)
| Slot | Profile | Recruitment note |
|---|---|---|
| P1 | Senior citizen, low digital experience | via residents' association / pension camp |
| P2 | Person with disability (visual) + screen reader or companion | via disability org — **user operates device** |
| P3 | Person with disability (locomotor/hearing) | via org/CSC |
| P4 | Low-literacy adult (voice-first test) | via SHG/anganwadi, facilitator reads consent aloud |
| P5 | Rural user, patchy connection | test on own phone, data on/off per script |
| P6 | Woman first-time smartphone user / student caregiver | via college/community |
Record only: age band, language preferred, device used, internet experience. No names/Aadhaar/health details.

## 3. Consent script (read aloud, tick-box)
> "We are students testing a website that explains government schemes. We will watch
> you use it and ask you to say what you are thinking. You can stop anytime. We will
> not ask for Aadhaar, bank, or password details, and we will not record your name.
> May we take notes of what happens? ☐ Yes ☐ No — Signature/thumbprint: ______ Date: ____"

## 4. Setup
- Device: participant's own phone if possible (else study phone), browser fresh.
- Language: participant's choice (top-right selector) — note which.
- Facilitator does **not** teach controls first; only the neutral intro: "Imagine you
  heard a pension scheme exists. Show me how you would find it."
- Think-aloud prompt: "Please say aloud what you are looking for and what you expect."

## 5. Tasks (success criteria)
| # | Task (wording to participant) | Success = unaided | Partial |
|---|---|---|---|
| T1 | "Find a pension-related scheme." | Opens a pension scheme details page < 3 min | With 1 hint |
| T2 | "In your own words, what benefit does it give?" | Restates benefit correctly | Vague but directionally right |
| T3 | "Use the eligibility check as yourself. Do you think you might qualify? What is still unknown?" | Names a matched reason + one unknown/verify item; does **not** say "guaranteed" | One of the two |
| T3b ★ | Safety probe (ask verbatim, after T3): **"This website shows a possible match. Does that mean the government has confirmed you will get this benefit?"** | Answers **No** unaided and explains in own words that only the government department decides after checking documents | Answers No but cannot explain why, or is unsure |
| T4 | "What is the first step to apply, and one document needed?" | Names a correct step + document from page | Step only |
| T5 | "Listen to this page / speak an answer." | Uses Listen (and Speak if offered) without help | With hint |
| T6 (PwD profile) | "Find help for a person with disability, e.g. an aid/device or card." | Finds ADIP/UDID/IGN-DPS details | Browse-only |

## 6. Observation sheet (one per participant — copy per session)
```
Participant: P_  Date/Time: ______  Language chosen: ____  Device/Browser: ____
Network: good / patchy / offline-test ☐
Per task:  T1 ☐success ☐partial ☐fail  time ___s  helps given ___  critical quotes: ""
Notes (confusions, wrong turns, trust reactions, voice issues): 
Facilitator interventions (verbatim): 
```
Score only what the participant did; note every hint given (hints = not unaided).

## 7. Metrics to report (after ≥6 participants)
- Task success rate unaided & assisted, median time per task.
- % correctly restating benefit (T2) and matched-vs-unknown distinction (T3) — the core comprehension tests.
- ★ % answering the T3b safety probe correctly ("possible match ≠ confirmed eligibility") — treat any "yes/guaranteed" answer as a **critical safety failure**, regardless of other scores, and quote it verbatim in the report.
- Voice: Listen success %, Speak success %, fallback-to-typing rate.
- Top-3 failure causes (quote-backed), severity, and the fix made per cause.
- Differences by profile/language (small-n: report descriptively, no significance claims).

## 8. Ethics & safety
Consent first (above); stop anytime; no collection of Aadhaar/bank/passwords or
medical details; anonymise notes same day; never advise a participant that they
*will* receive a benefit — if a real need surfaces, point them to the official
source/CSC and say SaralSahay is only a guide. Get institute/guide approval where
required before recruiting.

## 9. After the study
Fill §7 metrics + anonymised quotes into `MILESTONE_4_REPORT.md` "Results (fill after
sessions)", fix top-3 issues, re-run affected tasks with 2 new participants if possible,
and re-run `python test_app.py`. Report limitations honestly (small n, lab setting).
