# EnglishPro v2.4.0 — Reference Library

Additive update: 561 bilingual reference entries in 19 tables, recall mode, search, filters and browser-local memorization marks. See [REFERENCE_LIBRARY.md](REFERENCE_LIBRARY.md) for usage, upgrade steps and verification limits. The original v2.3.0 documentation follows below.

# EnglishPro v2.3.0 — Examination & Score Evidence

New 40-item IELTS Academic Reading section, experimental two-stage TOEFL Reading routing, diagnostic marks and Exam score lab with external benchmarks. No empirical score predictor is shipped. See [method, evidence and limitations](EXAM_SCORE_EVIDENCE.md).

Open **Mock examinations** for the new forms and **Exam score lab** for score evidence. All existing lessons and optimized storage are retained.

204 Python tests, 58 legacy and 10 new Chromium checks passed. See EXAM_SCORE_EVIDENCE.md. Native APK and validated score model not yet available.

## Historical records

# EnglishPro v2.2.0 — Scholarship Preparation & Mini Glossary

36 additional original learning units, 58 new formative questions, 293 glossary definitions, contextual mini-dictionaries across 296 course and 63 legacy lessons. Goal-oriented progress for IELTS Academic 7.5+ / TOEFL iBT 5.5+ is not a score prediction. [Scope, evidence and limitations](SCHOLARSHIP_GLOSSARY.md).

Open **English course** for the scholarship panel; choose IELTS or TOEFL in your profile. In each lesson, use **Mini kamus** to jump to concise Indonesian explanations at the bottom.

197 Python regression tests and 20 Chromium checks passed. Native APK/device acceptance and full WordNet import not verified. See SCHOLARSHIP_GLOSSARY.md.

## Historical records

## v1.6.0 — Placement and personalised learning path

24-item screening, per-skill internal estimates, live personal study queue, additive schema v8. See PLACEMENT_PATH.md. Original learning archive unchanged. 185 Python tests and 67 Chromium checks/workflows passed locally. APK build and device testing pending.

# v1.5.3 — Quiz Feedback & Guided Review

Custom app confirmation, objective feedback cards, post-grade lesson recommendations, synchronized web/Android core, preserved release package ID and source data. See [QUIZ_FEEDBACK.md](QUIZ_FEEDBACK.md).

## Web Reader v1.5.2 — desktop presentation update

- Responsive reading layout for all 63 existing guides, including sticky section outline on wide screens, side-by-side worked examples and comparison, more readable rule and vocabulary typography.
- Versioned asset URLs and 16 PNG README previews.
- Core API and all learning data remain at v1.5.0; Android build unchanged.

# Changelog
## 0.1.1 — Phase 1 continuation
- Retain v0.1.0 pronunciation CSV, raw CMUdict and baseline report.
- Add TextBlob POS raw lexicon, parser and source notices.
- Validate documented EnglishCue CSV headers and required key fields; reject duplicate headers and conflicting record IDs; enable SQLite foreign keys. Preserve source attribution at dataset page level.
- Add manual official-download import directory; preserve raw files/checksums; all remote attempts remain failed due to DNS.
- Add indexed normalized learning catalog, quality flags, explicit review gating and starter word selection.
- Add separately labeled original draft content to support subsequent app module implementation.
- Add 13 new tests (7 fixture/unit and 6 actual database checks), 19 total passing.

## 0.2.0 — Phase 1 engineering handoff
- Reimport both local sources; preserve raw record contents and IDs exactly. Add acquisition history and staged remote/manual refresh, checksum snapshots, decompression/record limits and XML entity rejection.
- Append-only local review event history by versioned fingerprint with separate rights and pedagogy decisions; preserve approvals across unchanged rebuilds, invalidate changed content/metadata/stimulus dependencies, reject restricted raw licenses. Old `status` fields are not authority.
- Add operator-supplied mixed-rights text/WAV import with source and rights evidence; separate media attribution and hash.
- Expand original draft content to 423 objects, candidate vocabulary to 1,000, and generate 30 synthetic WAVs. Correct ambiguous baseline grammar item. Preserve old source and draft snapshots.
- Add approved-only and explicitly draft-only development export with server-private answers/transcripts and media verification. No frontend or production authentication in this phase.
- 41 tests pass; external attempts still fail DNS; zero approved content. See final audit and state.

## 0.3.0 — Phase 2 Core Application Foundation
- Keep Phase 1 source code, data, notices, reports and exact content database bytes unchanged. Archive previous handoff documentation under docs/phase1/.
- Add FastAPI modular application, SQLite user database schema migration v1, responsive local HTML/CSS/JavaScript frontend (no npm build), and explicit preview/approved launch modes.
- Add username/password registration and login, salted scrypt hashes, expiring hashed session tokens, CSRF and same-origin controls, account/profile settings, password rotation, role management, account deactivation and audit log.
- Add dashboard, track routes, live content library with filters, vocabulary lookup, saved items and completion progress, authenticated audio and starter objective practice with server-only keys.
- Add admin source registry, user administration and separate rights/pedagogical reviewers, revision checks and immediate approval/revocation in live catalog. Do not auto-approve content.
- Optimize approved raw catalog by selecting reviewed IDs instead of scanning the full staging corpus when no raw decisions exist. Browser UI includes responsive navigation and explicit draft labels.
- 62 unit/API/regression tests passed (41 baseline + 21 new). Ten Chromium offline UI/API bridge workflows passed. Live browser localhost navigation was blocked by the execution environment; live script included for user-side verification. No production deployment or independent content approval.

## 0.4.0 — Phase 3 Learning & Question Engine
- Preserve 423 baseline draft items, 229,284 raw and catalog rows, 1,000 candidate words, all original data files and Phase 1 scripts; extend rebuild to keep Phase 3 author drafts.
- Add 12 original draft lessons, 54 typed exercises, 12 curriculum units across six skills and track-aware filtering. New kind `exercise` keeps legacy MCQ APIs compatible.
- Add persistent revision-aware sessions with validated auto-save, resume, objective feedback, writing/speaking self-review, history and response deletion; schema migration v2.
- Add optional local-only microphone capture/playback/download/discard; no recording upload or automated subjective score.
- Add admin content studio, structured JSON templates, author-input MCQ generator, create/edit/archive, append-only revision history and stale-edit rejection. Keep independent review roles and require stimulus approval for new exercises.
- Keep answer keys private in API and exports; add separate structured-learning summary to dashboard. Expand tests and responsive UI. 81 automated tests and 16 offline browser workflows pass; live browser HTTP remains blocked and actual microphone not verified. All 489 objects are drafts.

## 0.5.0 — Phase 4 TOEFL Integration
- Verify official ETS ITP L1/L2 and optional Speaking structure; iBT format effective 2026-01-21 (12 task families, reference counts/times and 1–6 score scale). No copied official question content.
- Add 84 original pending objects: 59 exercises (45 objective, 14 subjective), 6 guides, 4 passages, 15 short single-voice synthetic audio files. Preserve all previous dataset rows/files and IDs.
- Add TOEFL practice center, 4 versioned profiles, 21 groups, section and task drills with server-enforced deadline, save/clear/resume, finish/expiry, review, history and raw objective accuracy. No adaptive or full-length simulation, no official scaled score.
- Add schema v3 migration and owner/mode isolation, live content/asset validation, revision checking, transactional save and idempotent finish, abandon stale attempts. Extend Content Studio to edit/archive TOEFL lesson/exercise drafts without changing task identity.
- Preserve Phase 4 seeds on normalization rebuild; idempotent upgrade_phase4.py; regenerated preview/approved exports; archived Phase 3 docs and screenshots. 98/98 automated tests, 21/21 offline browser workflows. Live HTTP and actual audio/microphone still unverified.

## 0.6.0 — Phase 5 IELTS Integration
- Preserve baseline data and archive Phase 4 documentation/evidence under docs/phase4 and output/phase4_browser.
- Add Academic and General Training reference profiles, shared listening/speaking, distinct reading/writing, 38 practice groups and 60 original draft exercises (44 objective, 16 subjective).
- Add seven study guides, seven reading/writing passages or visual stimuli and four synthetic WAVs. Add original chart, table, flow and floor-plan visual rendering.
- Parameterize server-timed TOEFL implementation for IELTS with separate API and `ielts_attempts` table/schema v4. Sample one writing/speaking prompt per group; support deadline enforcement, persistence and raw feedback.
- Add multi_select exercise schema, order-independent exact grading, generic player and CMS template. Add IELTS-specific rubrics, word count and minimum target feedback. No bands or automatic writing/speaking grade.
- Extend authoring, revision protection, seed installation, port/rebuild preservation and private exports to Phase 5. Correct ambiguous GT essay prompt and prevent replacing existing synthetic media with changed bytes during generation.
- 98 baseline tests, 114 final tests, 28 offline browser workflows. Direct localhost browser remains blocked. No real independent reviews or external downloads; production gate remains open.

## 0.7.0 — Phase 6 TOEIC integration
- Add versioned TOEIC Listening & Reading, Speaking, Writing profiles; 17 practice groups, all seven L&R parts and five speaking / three writing task families.
- Add 95 original pending learning objects: 43 objective items, 19 subjective prompts, 8 guides, 12 passages/visual stimuli, 13 synthetic WAV files. Three fixed original illustrations, audio-only picture/question-response choices, single/double/triple document reading and schedule-based speaking.
- Extend shared timed engine with fixed TOEIC namespace, separate `toeic_attempts`, schema v5 additive migration; task-specific practice deadlines, raw accuracy and formative feedback including 300-word practice target for opinion essay. No scaled score, official forms or automatic subjective evaluation.
- Preserve p6 seeds and archives through Phase 1 rebuild; extend CMS edit/archive and task identity checks; refresh preview/private exports and version labels. Preserve previous records and assets.
- Retest baseline: 114/114. New test suite: 16 additional tests covering profiles, actual WAV bytes, all tasks, review/revocation, ownership, deadline and migration. Fix ambiguous tense cue and clarify one picture explanation before packaging. Browser verification details in TEST_RESULTS.md.

## 0.8.0 — Phase 7 Intelligent Learning & Mock Exam
- Add 699 original template-assisted draft objects: 520 objective exercises, five speaking prompts, 58 passages and 116 synthetic WAV clips (1,613.42 s). Retain all 746 prior drafts and 78 data files. Refine 16 short academic passages and corresponding questions with original hypothetical studies, and clarify error-identification feedback.
- Add explicit mock task quotas and fixed-count forms for all nine profiles, separate from original short section drills. Sequential server-enforced section deadlines, break state, save/clear/resume, final-only feedback, per-section review, idempotent finish and abandon. No duplicate item IDs within a single form; repeated template structures and cross-profile bank overlap remain.
- Add schema v6 `mock_attempts` and `repetition_cards`, live revision/media checks, isolated mode/account access, and idempotent seed migration preserving edits/archives.
- Add six-skill latest-distinct-item practice evidence, Beta(1,1) smoothed estimates, daily raw accuracy, track-aware rule-based recommendations, and self-rated spaced repetition. No data yields no estimate. Unanswered timed items do not feed mastery; objective score still treats them as incorrect. Subjective diagnostic metrics and self-review, not language/speech scores.
- Add responsive mock and intelligence pages and review controls; collapse long question navigators by default. Original APIs and workflows preserved. 147 automated tests and 39 Chromium offline workflows pass. Live HTTP still blocked. Zero approved items. No external download or calibration completed.

## 1.0.0 — Phase 8 local preview release
- Preserve Phase 1–7 data and APIs. Add four TOEIC distractor revisions with migration that skips custom edits/archives. No IDs removed; all 196 baseline data files identical. Refresh exports; 0 approved.
- Enforce distinct reviewer labels across CLI/view approval and append-only review history; actual ASGI body bounds; non-ASCII CSRF failure handling, cookie deletion attributes and permissions policy. No independent penetration-test claim.
- Optimize preview catalog counts with SQL grouping, improve keyboard focus/skip navigation/mobile menu, and flush pending valid learning draft on navigation. Add backup/verify/recover with checksum and session revocation, and Windows venv install/test/approved launch scripts.
- Audit all object structures, objective keys, WAV files and mock quotas. Retry official exports (0/8 DNS), retain data. 156/156 Python tests, 41/41 offline Chromium workflows, 6/6 direct HTTP checks via Uvicorn/HTTPX; direct Chromium remains blocked. No official score, calibrated adaptive iBT, production deployment, or independent approval. Release class local preview.


## StudyPlus presentation/dictionary upgrade
63 supplements, 189 worked examples, 63 quick checks, 153,745 real local indexed forms. WordNet definitions not yet downloaded locally; Colab requires >=100,000 defined forms. 161/161 Python tests and 43/43 Chromium offline ASGI flows passed. No new independent approval, no device or APK build verified. See LESSON_STUDY_PLUS.md.

## v1.4.0 — Pronunciation & Android Back
See PRONUNCIATION_UPGRADE.md for the new features, tests and limitations.
# EnglishPro 1.5.0 — Exam Review

Cumulative update from Pronunciation 1.4.0; existing vocabulary, IPA, audio, lessons, navigation, dictionary import and offline payload unchanged.

- TOEFL, IELTS, TOEIC section drills and all mock profiles share the question navigator. In timed essay tasks the explicit Save answer button is removed; Next, Previous, numbered navigation, Finish and leaving through the application Back save the essay. A 650 ms debounced draft save also persists edits while typing; writes are serialized per item. The timer continues. Edits after expiry cannot be accepted. Clear answer remains explicit. Non-essay Save answer remains for existing workflows, including single-item drills.
- Mark unsure (Ragu) toggles a persisted marker independently from answer content; amber with question-mark, count, remove toggle, and finish warning. No forced change to the answer. Markers cannot be edited in closed sessions or outside an active mock section. No answer correctness is exposed during active practice. Mock sections are locked when finished; results only after full mock completion.
- Review navigator shows green correct, red incorrect, gray unanswered (objective unanswered still counts as incorrect in totals), blue submitted subjective/self-review. Current question uses an outline. Clicking a number opens its review. Essay and speaking are not assigned automated correctness scores.
- Schema 7 adds a JSON flags column with empty defaults to each of the four attempt tables. Migration retains existing records. No content data changes. Android app ID remains that of v1.4.0, versionCode 10500; upgrade requires matching signing key. This is a host-tested preview; physical device and actual Colab APK build remain unverified. Full WordNet import remains a mandatory build gate.

## v1.5.0 — Web distribution
- Added a compact local website package with a README gallery of actual desktop and mobile UI screenshots.
- Added setup_website.py: restores original data, builds pronunciation audio on Windows SAPI/eSpeak, verifies WordNet release hash and definition count, supports explicit local-index preview, and retains an already verified full dictionary.
- The existing v1.5.0 UI, backend and learning-source archive are unchanged.


## v2.0.0 curriculum expansion
See [COURSE_EXPANSION.md](COURSE_EXPANSION.md) for implemented scope, new module, validation and known gaps. New original draft course: 160 units; existing course retained.


## v2.1.0 — Grammar expansion
100 new original units, 14 grammar chapters, chapter search, prerequisite links, new feedback and references. Existing content IDs and progress unchanged. See GRAMMAR_EXPANSION.md.
