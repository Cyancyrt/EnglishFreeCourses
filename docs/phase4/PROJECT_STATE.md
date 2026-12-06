# EnglishPro v0.5.0 — Phase 4 TOEFL Integration (2026-12-06)

Local engineering handoff for Phase 5. Not ready for production or official testing. Preserve the eight-phase roadmap. Full-length mock exams, adaptive selection, psychometric calibration and automated subjective assessment are Phase 7; independent review and external acquisition remain open release gates.

## Inventory
- 229,284 raw and normalized entries; 1,000 vocabulary candidates; 573 learning objects (489 prior + 84 new). All old rows in content, catalog, starter_words, draft_items, author_revisions, review_events and acquisition_history preserved exactly; all 40 baseline data files identical by SHA-256.
- Phase 4: 59 TOEFL exercises (45 objective: 39 MCQ, 3 cloze, 3 reorder; 14 subjective: 4 essay, 10 speaking); 6 guides, 4 reading passages, 15 synthetic WAV stimuli (135.6 s). Total 392 objective questions, 45 WAVs, 48 lessons, 34 passages, 30 legacy prompts and 113 interactive exercises. All 573 pending, zero approved content. No external data acquired this phase.
- 4 profiles (ITP Level 1, Level 2, optional digital Speaking, iBT 2026). 11 profile-section combinations, 21 unique task groups, all 12 official iBT task families represented by short drills. ITP L1/L2 share a bank, not difficulty calibrated. Optional speaking has four tasks (read aloud, two independent, one integrated short audio and situation). Short listening stimuli, single synthetic voice; iBT word completion simplified one word per item, Build a Sentence phrase reorder, speaking notes/self-review with optional local recording. Not authentic official forms.
- API-backed TOEFL center, individual task or section practice, server deadline and resume, validated save/clear, explicit finish or expiry, answer explanations, historical dashboard and owner/mode isolation. Deadline never pauses on navigation. Unanswered objective responses count as wrong; writing/speaking not scored. No scaled-score conversion. Not secure high-stakes testing: exercises are also available in the general practice catalog with feedback, audio can be replayed, task order is stable, there is no proctoring or adaptive selection.
- Application DB schema v3; separate toefl_attempts; live governance/fingerprint checks on access and submission. Phase 4 original seed data can be installed idempotently with upgrade_phase4.py; preserves prior accounts, sessions, edits and archives. CMS can edit/ archive Phase 4 exercises and lessons; task identity fixed. Stimulus assets managed by controlled seed/import process. New general authored items are not automatically assigned to fixed TOEFL bank. No release credentials or responses bundled.

## Acceptance criteria
| Gate | Result |
|---|---|
| Baseline audit / data preservation | PASS |
| Separate versioned ITP L1/L2 and iBT 2026 profiles | PASS reference configurations; shared noncalibrated ITP bank |
| TOEFL-specific guides and task-family drills | PASS 6 guides, 21 groups; simplified pilot formats |
| All 11 section/profile combinations and all 21 task groups exercise API | PASS |
| Timed sessions, save, resume, expiry, finish and review | PASS; short fixed practice only |
| Objective grading and explanatory feedback | PASS raw accuracy; no scaled score |
| Writing/speaking submission and local recording controls | IMPLEMENTED self-review only; actual microphone not tested |
| Live review gate, revocation, revision and account isolation | PASS synthetic fixture tests |
| Migrations, regression, database audit, packaging | PASS |
| Independent content review and calibrated difficulty/score | PENDING independent reviewers and validation data |
| Live HTTP browser and actual microphone/audio playback | BLOCKED/not verified |

## Testing
81 baseline tests passed before changes. Final 98 automated tests (81 regression + 17 new), 21 offline Chromium workflows (16 prior + 5 new), JS syntax check, DB integrity and 0 foreign-key violations. The offline bridge routes JS API calls to actual FastAPI TestClient; direct localhost navigation blocked by ERR_BLOCKED_BY_ADMINISTRATOR. Browser media elements rendered and API WAV bytes verified, real audio playback not verified. See test_results.txt, TEST_RESULTS.md and output/phase4_final_audit.json. 

## Handoff Phase 5 — IELTS Integration
Use v0.5.0. Preserve all previous modules, role/review isolation, content pipeline, schema v3 and TOEFL APIs. Implement Academic and General Training distinct profiles, shared listening/speaking, differing reading/writing, IELTS-specific task formats, rubric review, section drills and versioned official reference metadata. Reuse or refactor timing/session primitives carefully with full regression. Keep independent rights/pedagogy review; no official score claims. Full-length exams and intelligent learning remain Phase 7. Existing DNS, review, device/live browser gates remain pending before release; do not repeat Phase 4 solely for these external blockers.
