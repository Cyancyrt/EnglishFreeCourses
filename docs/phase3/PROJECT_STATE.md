# EnglishPro v0.4.0 — Phase 3 handoff (2026-12-06)

Local Learning & Question Engine implemented and ready for Phase 4 development. **Not production-ready.** The original eight-phase roadmap stays unchanged. Independent rights and educational review remain blocked by absence of human reviewers; the planned 30 reviewed pilot questions per track gate is not met. No real approvals were fabricated.

## Release inventory
- 229,284 raw records, 229,284 normalized records, 1,000 candidate words, 30 synthetic WAVs. All baseline raw/catalog/draft/review/acquisition rows and all prior data files preserved exactly; 423 prior draft objects plus 66 new original AI-authored drafts = 489. New: 12 lessons and 54 exercises (44 objective, 10 subjective). Total objective practice items: 347 (303 legacy + 44 new). All 489 pending. No external downloads in this phase.
- Twelve curriculum units, two instructional levels per skill, six skills; levels are not validated CEFR. Each track sees shared and matching track-specific units; prerequisites are suggestions, not hard locks.
- Eight exercise types: MCQ (16), cloze (4), reorder (3), matching (3), true/false/not stated (12), short answer (6), essay (5), speaking (5). Legacy prompt and MCQ paths remain available. Reading and listening use existing stimulus assets with dependency gating.
- 81 automated tests passed (62 regression + 19 new); 16 Chromium offline UI workflows passed via real ASGI bridge (10 old + 6 new). Direct browser HTTP navigation blocked again by ERR_BLOCKED_BY_ADMINISTRATOR. Microphone capture/playback not exercised with an actual device. No accounts or real responses bundled.

## Acceptance
| Gate | Result |
|---|---|
| Baseline audit and preserve Phase 1–2 | PASS; no missing/changed baseline data rows |
| Curriculum and six skills | PASS implementation/API/UI; 12 units |
| Eight question types and server-side scoring | PASS structural validation, API submissions; exact accepted variants only |
| Practice sessions, resume, feedback, progress | PASS API and browser bridge; validated full selections auto-save, incomplete selections not saved |
| Content studio, author revision history, template generator | PASS create/edit/archive, validated author-input MCQ generator, no automatic approvals |
| Subjective writing and speaking | IMPLEMENTED typed responses and rubric self-review; optional tab-local audio recording, not device-tested; no ASR or calibrated score |
| Approved-only rules and stale revision protection | PASS synthetic fixture tests; actual production library remains empty |
| Content review target (30 reviewed pilot questions per track) | PENDING independent review |
| Live browser HTTP and real microphone/audio | BLOCKED/not verified |
| Packaging and documentation | PASS |

## Decisions and limitations
Native HTML/CSS/JS + FastAPI + SQLite retained. New `exercise` kind prevents changes to legacy 4-choice MCQ contract. Authoring is original-content only; legacy assets use original import pipeline. CMS provides validated structured JSON editor, starter templates and a deterministic generator for MCQ cloze from author-provided correct answer/distractors; not autonomous AI generation or semantic validation. Author edit has unique origin stamp to invalidate prior approvals even if text is reverted. Author archives preserve history and remove availability. Local DB operator is trusted; app/content writes and audit are not cross-DB atomic. Draft data should not be used for real test equivalence, scoring or publishing. Reviewers must check all answer alternatives, ambiguous prompts, distractor quality, CEFR, licensing and linguistic accuracy. Reorder expects a single target order; short-answer uses Unicode casefold/whitespace normalization only, no semantic grading. No adaptive or official exam scoring, ASR, essay grader, or calibrated assessment. Recording is held only in tab memory, limited to 120 seconds, user can download/discard; no server recording storage. Navigation discards recording; response notes are persisted. Auto-save is debounced and only valid response shapes save; use Save draft before navigating. Practice history shows up to 100 current revision sessions. Deleting a session does not erase completion. Browser test uses isolated temp DB; not live HTTP. External DNS and independent review remain open from prior phases.

## Handoff Phase 4
Use v0.4.0. Preserve Phase 1 pipeline, legacy APIs, governance, app DB v2, curriculum, new exercise types, private keys and revision-aware sessions. Implement TOEFL ITP and iBT 2026 as distinct versioned profiles and section flows, task formats, practice timers and formative scores. Do not treat generic exercises as complete exam simulations. Keep content pending until actual independent review. Extend regression tests, live browser validation if possible, and update documentation. See ARCHITECTURE.md, PORTING_GUIDE.md, TEST_RESULTS.md and docs/phase2/ for historical material.
