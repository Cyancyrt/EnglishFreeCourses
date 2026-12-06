# EnglishPro v0.7.0 — Phase 6 TOEIC Integration (2026-12-06)
Local engineering handoff for Phase 7. Development-ready in explicit preview mode, NOT production-ready or an official TOEIC examination. Eight-phase roadmap unchanged.

## Inventory and implementation
- Baseline v0.6.0 re-run: 114/114 tests passed. SQL EXCEPT and SHA-256 comparisons confirm all 229,284 raw/catalog records, 1,000 vocabulary candidates, 651 prior drafts, 228 author revisions, 2 acquisition records and all 63 baseline data files retained exactly. No real review or new external acquisition. Current inventory: 746 draft objects, 479 objective questions/exercises (303 legacy + 176 typed), 63 lessons, 53 passages/visual stimuli, 62 transcripts/audio, 30 legacy prompts, 235 typed exercises (59 subjective). All pending, zero approved.
- Phase 6: 95 original AI-assisted draft objects, 62 exercises (43 objective, 19 subjective), 8 guides, 12 passages/visual stimuli, 13 synthetic WAVs (~153.75 s). Three original static vector illustrations: office, warehouse, cafe. ETS reference format checked 2026-12-06: L&R 100+100 questions, 45+75 min, total 10–990; speaking 11 items/20 min and writing 8 items/60 min, each 0–200. Reference only, no official content copied. L&R groups p1–p6 and p7 single/double/triple; speaking five groups, writing three groups, total 17. Listening 21, reading 22, speaking 11, writing 8 exercises. Part 1/2 audio-only choices; p3/4 short grouped contexts, one synthetic voice; p7 one source set per variant. S&W counts match official counts in pilot bank, but timing and tasks are simplified; no authentic calibrated mock. Illustrations not actual photos; no diverse natural recorded audio. Audio replay unrestricted.
- Shared backend timed engine (TOEFL/IELTS/TOEIC), separate TOEIC route and table `toeic_attempts`, additive schema v5. Section/task drill, server timer, save/clear, resume, expiry, finish, result/history, abandon. Separate owner and content mode, private keys, revision/approval and media validation. All objective MCQ scored raw accuracy with unanswered incorrect. Speaking/writing self-review only; 300-word internal target for opinion essay, not official minimum. Recording local only, max 120 s, no ASR or voice score. Group timers are not separate per-question preparation/response timers. Native JS UI handlers follow prior exam player structure; no extra runtime dependencies. CMS edit/archive and seed task identity preserved, but custom questions not automatically added to exam banks. `upgrade_phase6.py` installs missing original seeds, retains prior edits/archives. Fixed layout spacing and picture display sizing. No release accounts or test responses.

## Acceptance gates
| Gate | Result |
|---|---|
| Baseline audit and preservation | PASS |
| Three separate profiles and versioned reference | PASS |
| L&R Parts 1–7, single/double/triple documents | PASS pilot drills |
| Picture/audio stimuli, workplace content | PASS pilot; vectors and synthetic audio |
| Five Speaking / three Writing task families | PASS pilot, formative only |
| Session timer, response, resume, expiry, history | PASS |
| Objective feedback, rubric and opinion word count | PASS |
| Governance, privacy, isolation, schema migration | PASS |
| Regression, docs and packaging | PASS |
| Independent approval, difficulty and scaled scores | PENDING |
| Live HTTP browser, real audio/microphone | BLOCKED / not verified |

## Phase 7 handoff
Use v0.7.0. Preserve all prior functionality, schema v5, separate timed attempts, revision/approval and media checks. Implement a common mock orchestration layer, section sequencing, appropriate full-test configurations, spaced repetition, skill progress analytics and evidence-based recommendation. Expand banks sufficiently for non-repeating mock forms and diverse tasks, with explicitly unreviewed content segregated. Do not label a short drill as full-length or give fabricated official scores. Consider simple interpretable mastery model first; retain raw accuracy, uncertainty and unscored subjective responses. Independent content review, open data acquisition, authentic media, calibrated scoring, live browser/device verification, deployment and security review remain production gates. No continuation needed solely for external blockers.

## Verification
130/130 automated tests; 34/34 Chromium offline workflows, including all 28 prior workflows; 4/4 TOEIC profile-section combinations and 17/17 task groups exercised via API. JS syntax, SQLite integrity, foreign keys and 63 baseline data checks passed. Direct localhost Chromium remains blocked; playback and microphone not verified. See TEST_RESULTS.md, test_results.txt, output/phase6_final_audit.json and output/browser/.
