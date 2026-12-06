# EnglishPro v0.8.0 — Phase 7 Intelligent Learning & Mock Exam (2026-12-06)
Local engineering handoff for Phase 8. This is development preview, NOT production-ready or official examination software. Eight-phase roadmap unchanged.

## Inventory
- Baseline v0.7.0 re-run: 130/130 tests passed. SQL EXCEPT comparison confirms 229,284 raw/catalog rows, 1,000 vocabulary candidates, 746 drafts, 325 author revisions, 2 acquisition records unchanged; all 78 baseline data files have identical SHA-256.
- 1,445 objects: 303 legacy objective questions, 760 typed exercises (696 objective + 64 subjective), 63 lessons, 111 passages/visuals, 178 transcripts/audio, 30 legacy subjective prompts. 999 objective questions total. 699 new original template-assisted draft objects: 525 exercises (520 objective + 5 speaking), 58 passages, 116 WAVs (1,613.42 s). New exercise counts by skill: 222 listening, 40 grammar, 248 reading, 10 writing, 5 speaking. Zero approved. No external open data newly acquired.
- Nine fixed-count mock practice profiles: ITP L1 140/115 min, ITP L2 95/70, optional ITP speaking 4/15, iBT 2026 reference 120/90 (fixed form, not adaptive), IELTS Academic and General each 85 exercise objects (40 listening, 40 reading, 2 writing tasks, 3 speaking parts; 163 min with 13-min speaking), TOEIC L&R 200/120, Speaking 11/20, Writing 8/60. Count of exercise objects is not official subquestion count (compound matching/multi-select count as one). One main form per profile with shared banks/overlap; unique IDs within each form. Short synthetic audio, replay permitted, repeated templates, simple academic hypothetical studies, illustrations rather than authentic photos, uncalibrated difficulty. Not a full-fidelity official exam.
- Sequential mock engine: server deadlines, inter-section pause (untimed), locked previous section, save/clear/resume, expiry grading saved responses, final-only mock review, raw accuracy (unanswered objectives incorrect), subjective responses unscored, idempotent closure, abandon. Existing short-drill and learning APIs preserved. Schema v6 adds mock_attempts and repetition_cards; migration idempotent. Separate user/mode, CSRF, current-revision and media validation, CMS identity lock; no bundled runtime accounts or test responses.
- Intelligent learning: aggregate current-revision actual responses from all existing practice and finished mocks. Latest distinct objective response per item, Beta(1,1) smoothing, no estimate with zero evidence, limited evidence flag, daily accuracy and repeated-attempt counts. Exclude unanswered timed items from learning evidence. Track-aware adaptive recommendations by weaker/under-observed skills and instructional level; no trained model. SRS self-rating with due date/interval and review history count. Writing approximate text diagnostics and checklist; speaking reflection notes, optional local recording, no ASR or pronunciation scoring. No official scaled score or CEFR calibration.

## Acceptance gates
| Gate | Result |
|---|---|
| Baseline and integration preservation | PASS |
| Bank count expansion and unique item IDs in forms | PASS preview; fidelity and diversity limited |
| Nine versioned mock profiles and section orchestration | PASS fixed-count practice |
| Deadline, save/clear, recovery, final review | PASS |
| Learning analytics from real submitted practice | PASS |
| Rule-based adaptive recommendations and spaced repetition | PASS |
| Formative writing / speaking review | PASS limited diagnostics; automated linguistic/audio evaluation NOT implemented |
| Governance, privacy, isolation, additive migration | PASS |
| Automated regression, documentation, packaging | PASS |
| Authentic independently approved bank, calibrated scores and adaptive iBT | PENDING |
| Direct HTTP browser and physical devices | BLOCKED / not verified |

## Phase 8 handoff
Baseline v0.8.0. Final Audit & Release must preserve all 7 phases and perform local release engineering, UI/accessibility, security, performance, backup/restore, installation, licensing and integration audits. Independent educator/rights review, external data acquisition, real audio/voice testing, authentic media and question fidelity, calibrated scoring and representative forms, external security/deployment verification remain gates. Do not present production or official exam equivalence merely because tests pass. See `output/phase7_final_audit.json`, `TEST_RESULTS.md`, `ARCHITECTURE.md` and `README.md`. Local engineering can proceed to Phase 8; no extra phase solely for external blockers.

## Verification
147/147 Python tests (130 prior +17 new); 39/39 Chromium offline workflows (34 prior +5 new), all nine mock profile sequences exercised via API. SQLite integrity and foreign keys, 78 baseline data files, 116 new WAV checks and JS syntax passed. Direct localhost Chromium blocked by environment, real audio and mic not verified.
