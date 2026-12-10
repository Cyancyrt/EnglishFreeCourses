# Application architecture — v0.3.0

## Layers
Browser HTML/CSS/JS → same-origin FastAPI JSON endpoints → catalog / core / governance → SQLite.
- englishpro/web/index.html and assets/ are the sole static public files. No CDN, remote fonts, build system or third-party runtime JS.
- englishpro/app.py: API, security headers, validation, routes, role and CSRF checks.
- englishpro/core.py: versioned application DB migration, user accounts, password KDF, sessions, progress, attempts, audit, throttling.
- englishpro/catalog.py: live Phase 1 adapter, approved view enforcement, revision hashes, explicit learner payload field allowlist, media path + hash validation.
- governance.py, collect.py, port_data.py, export_app.py and related Phase 1 tools remain unchanged.
- output/content.sqlite: curriculum/data/rights decisions; runtime/app.sqlite: accounts, session hashes, progress, attempts, audit. Runtime DB is created on startup and excluded from ZIP. Run Phase 1 collection/rebuild while web app is stopped; no automatic external downloading.

## API contract
Public GET /api/config, /api/health, POST /api/register and /api/login; app UI / and /assets.
Authenticated GET /api/me, /api/tracks, /api/dashboard, /api/catalog, /api/catalog/{id}, /api/vocabulary, /api/media/{id}; PATCH /api/me, POST /api/me/password, POST /api/logout, PUT /api/progress/{id}, POST /api/practice/{id}/answer.
Admin only GET/POST /api/admin/users, PATCH /api/admin/users/{id}, GET /api/admin/audit. Staff GET /api/admin/sources and /api/admin/review. POST /api/admin/review only appropriate reviewer dimension; independent account and content revision required. Reviews use actual review_events table. Review evidence must be genuine; fixture evidence does not count.

Mutation requests require X-EnglishPro: 1, same-origin when Origin present; session mutations also require X-CSRF-Token from /api/me. Cookie HttpOnly, SameSite Strict, expires 12h. Server stores SHA-256 token, salted scrypt password. Local HTTP only by default; no public exposure. Request validation, login throttling, content security policy, host allowlist, no-store dynamic responses, authenticated media. Password change and admin role/status change invalidate prior sessions. Bootstrap administrator via interactive CLI, no default password. No CORS. If deployed publicly in a future phase use HTTPS secure cookies, proper proxy setup, secret and backup management, production auth/rate limiting and independent security review.

## Content and revisions
Server default approved mode uses reviewed_drafts and reviewed_content. `--preview` explicitly enables draft_items and starter_words. Question public payload omits answer_index/explanation, transcript omits text; answers returned only after formative submission. A question with linked stimulus requires the linked item to be accessible. WAV allowed only from data/audio or data/imported_media, hash verified on each request. Revocation applies to subsequent requests; old downloaded copies cannot be recalled. Separate review fingerprints and mode-aware progress preserve data integrity. Phase 1 static snapshots are not served; re-export only when external consumers need them.

## Migration and extension
`PRAGMA user_version=1` for runtime DB. Add additive migrations in Phase 3; never rewrite or wipe existing user DB. Persist item fingerprints on attempts, keep historical attempt count distinct from current completion. For mock tests, introduce immutable session-level item revisions, delayed feedback, timers and calibrated scoring later. Add production indexing and pagination at DB level as approved corpus grows. For full deployment, consider PostgreSQL/object storage and independent assessment. No public deployment included.

## Phase 3 extension (v0.4.0)
- `englishpro/learning.py`: strict exercise validation, deterministic generator, response grading, curriculum aggregation, authoring and session routes. `build_phase3.py` creates a separately labeled authored seed; `upgrade_phase3.py` installs it idempotently into a Phase 2 content DB, updates views and migrates existing account DB. `port_data.py` preserves `p3-*` drafts; old source rebuild remains independent.
- Account schema v2: `learning_sessions(id,user_id,mode,item_id,revision,response,result,submitted,updated_at)`; unique open session per user/mode/item/revision, transactional save/submit, no duplicate submit. Session response and result are private to owner. Revision/availability checked on each access, and mode separation retained. Legacy `attempts` table unchanged; dashboard exposes separate `learning` counts.
- Content `author_revisions` append-only journal. New content remains `draft_items` pending, governance fingerprint includes payload and linked stimulus. Edit stamps a new revision, archive deletes current draft but preserves history. Rebuild retains new IDs, seed installation does not restore archived items. Current approval is evaluated against the live review views. Local operators remain trusted.
- Public `exercise` fields whitelist title/stem/type/options/tokens/left/right/rubric/unit/level/stimulus_id. Private `key` and explanation are returned only after submission or authorized admin/reviewer access. `export_app.py` separates objective keys and transcript text. No official scores.

| Method / endpoint | Purpose |
|---|---|
| GET `/api/learning/curriculum` | Current track units and current revision progress |
| POST `/api/learning/sessions` | Start/resume with item_id |
| GET, PUT, DELETE `/api/learning/sessions/{id}` | Owner-only read, save response, delete response |
| POST `/api/learning/sessions/{id}/submit` | Validate and finalize; server-only scoring |
| GET `/api/learning/history` | Most recent 100 available current-revision sessions |
| GET, POST `/api/admin/authoring` | Admin search/create |
| PUT, DELETE `/api/admin/authoring/{id}` | Revision-checked update/archive |
| GET `/api/admin/authoring/{id}/history` | Revision snapshots |
| POST `/api/admin/generate` | Validate author-supplied MCQ template, return editable draft without saving |

Recording uses browser MediaRecorder if supported and permission granted; blob URL in tab memory, no server transfer, navigation discards. CSP permits local blob media only alongside same-origin assets. No real microphone capture was tested. Objective exact grading is formative; subjective response uses checklist self-review, no automatic score. See PROJECT_STATE.md for limitations.

## Phase 4: TOEFL
`englishpro/toefl.py` holds versioned PROFILES, TASKS and API mount; `data/toefl_tasks.json` is the explicit original seed item-to-task manifest. `englishpro/toefl_seed.py` installs JSON drafts idempotently without TTS. `build_phase4.py` is the original authoring/build script (eSpeak only needed to regenerate missing WAV files). Existing Phase 3 question validation and grading functions reused. All fixed task-group entries checked against kind/skill/track/type/unit and live governance. Phase 4 exercise and lesson edits are possible through Content Studio; identity locked; archive removes availability and seed history prevents resurrection. A custom Phase 3 authored item is not automatically placed into a fixed TOEFL drill. Do not replace seed IDs or edit bundled audio without updating hashes and independent review.

App DB v3: `toefl_attempts(id,user_id,mode,profile,version,section,task,slots,answers,started_at,deadline,state,finished_at,summary,feedback)`. `slots` holds immutable item IDs/task IDs/revision fingerprints. Partial unique index limits one active attempt per account and mode. Transactional mutations (BEGIN IMMEDIATE); owner/mode queries; auth/CSRF inherited. Active/finished access rechecks all content fingerprints and media validity; stale/withdrawn sessions must be abandoned if active. Historical aggregate summaries may remain in private history, but withdrawn item contents/feedback cannot be retrieved via attempt endpoint. No cross-DB atomic snapshot against concurrent operator actions; next request rechecks current data. Trust local DB and server clock. Session records are stored locally; no public endpoint or packaged user data.

| API | Method | Behavior |
|---|---|---|
| /api/toefl/profiles | GET | Profile reference metadata, task availability, no answer keys |
| /api/toefl/lessons | GET | Live TOEFL study guides |
| /api/toefl/attempts | GET | Own last 100 history records, summaries |
| /api/toefl/attempts | POST | `{profile,section,task?}` opens short drill with server deadline |
| /api/toefl/attempts/{id} | GET | Resume/review; expired active attempts finalized from saved responses |
| /api/toefl/attempts/{id}/response | PUT | `{item_id,response}` validate/save, null clears; reject after deadline |
| /api/toefl/attempts/{id}/finish | POST | Idempotent finish, return raw scores and feedback |
| /api/toefl/attempts/{id}/abandon | POST | Mark active attempt abandoned, including stale content |

No answer keys/ explanations before finish in timed session API. General practice exposes feedback after independent submissions by design; not an exam-security boundary. Deadline uses server wall-clock seconds; timer display derives from server time, doesn't pause. Manual save or question navigation saves complete response. Expiry grades last saved responses; unsaved response not guaranteed to be captured. Raw accuracy = correct / all objective items * 100. Subjective submissions count but are excluded from objective score. Incomplete objectives count as incorrect. History/dashboard summarises up to 100 recent sessions; no official scaled score or learning mastery inference. Native UI reused; local recording is tab-only and disappears on question navigation. 

References checked 2026-12-06: https://www.ets.org/toefl/test-takers/ibt/about/content.html?version=after-jan-2026 ; https://www.ets.org/toefl/itp/test-content.html ; https://www.ets.org/toefl/itp/scoring..html . ETS counts are reference facts, not drill counts. ITP Level 1: 140 items / 115 minutes; L2: 95 / 70; optional digital Speaking: 4 / about 15. iBT approximate base: 120 items / 90 minutes excluding directions, adaptive actual length varies. Scores 1–6 with comparable overall 0–120 during transition; no conversion implemented.

## Phase 5 — IELTS / shared timed practice (v0.6.0)
`englishpro/ielts.py` defines two profiles, task mapping and versioned official-reference metadata. `englishpro/toefl.py::mount` accepts an internal exam configuration, reusing session and scoring logic; SQL table names are chosen only from the internal TOEFL/IELTS allowlist. Existing `/api/toefl/*` remains compatible. `/api/ielts/profiles`, `/api/ielts/lessons`, `/api/ielts/attempts` (GET history, POST start), `/api/ielts/attempts/{id}` (GET), `/response` (PUT `{item_id,response}`), `/finish` and `/abandon` (POST) follow the Phase 4 contract. Start accepts `{profile: academic|general, section: reading|listening|writing|speaking, task: string|null}`; task must belong to section/profile. Each user may have one open attempt per exam and mode. Deadline from server; `resolve` checks current item + stimulus fingerprint, compatible track/skill and media integrity. Writing/speaking choose one available prompt per task, writing individual durations 20/40 minutes; short reading/listening drills have their own durations.

App DB schema v4 adds `ielts_attempts` with the same fields/indexes/ownership constraints as `toefl_attempts`. Existing DB migration is additive; `upgrade_phase5.py` idempotently installs missing original seeds, preserves edited/archived items, and migrates account DB when present. New static seed files `data/phase5_items.json`, `data/ielts_tasks.json`; `port_data.py` preserves p5 IDs. Draft assets and all keys stay server-side. Live independent governance still controls approved-mode availability. Existing general catalog can expose answers after formative submission: not a secure/proctored high-stakes test.

`multi_select` payload: `options` (3–8 unique strings), `select_count` (2..len(options)-1), private `key` (distinct valid indices of required cardinality), `explanation`. Responses are lists of exactly that many distinct integer indices; order-independent all-or-nothing score. Existing eight types unchanged. `visual` in controlled passage/transcript assets supports `bar` (`labels`, `values`, `unit`), `grid` (`headers`, `rows`), `flow` (`labels`). Rendered via escaped labels and numeric SVG geometry, no HTML supplied by source. Visuals are part of the stimulus fingerprint; listening text remains private. Writing responses are strings and receive formative rubric, `word_count`, `minimum_words`, `meets_word_target` on finish; no band. Local-only recording is not server assessment. Shared response controls, feedback rendering and stylesheet; separate timed UI handlers for each exam remain, a refactoring opportunity before TOEIC/Phase 7.

## Phase 6 — TOEIC (v0.7.0)
`englishpro/toeic.py` provides the versioned `lr`, `speaking`, `writing` profiles. Section/task groups are internal constants; `mount_timed` in `englishpro/toefl.py` accepts the TOEIC namespace. Endpoints `GET /api/toeic/profiles`, `/lessons`, `/attempts`, `POST /attempts`, `GET /attempts/{id}`, `PUT /attempts/{id}/response`, `POST /attempts/{id}/finish`, `/abandon` share the prior contract, CSRF and auth rules. `toeic_attempts` follows the same SQL layout and ownership constraints as IELTS; schema v5 migrates additively. One active session per user and mode, separate per exam. Session slots pin revision fingerprints including linked stimulus; approval and media checksum are validated live. Section drill includes available items of every group; task drill includes all available items in selected group. Timing uses server deadlines; section timers and practice group timers are not official per-item timings. Writing opinion has 300-word internal practice target. Objective MCQ uses raw accuracy; unanswered counts incorrect. Speaking/writing are not scored.
`data/phase6_items.json` / `toeic_tasks.json` contain bundled originals and fixed task IDs. `visual.kind=scene` selects a fixed allowlisted SVG illustration in native JS; no arbitrary SVG/HTML from content. Illustration IDs office/warehouse/cafe are static; changes to drawing require content version review before production. Part 1/2 audio includes spoken choices and public option labels only. Synthetic transcript text and keys remain private. `upgrade_phase6.py` installs missing seeds without overriding prior edits/archives; `port_data.py` preserves p6 content. CMS protects seed task identity. Native JS retains separate per-exam UI handlers (shared backend); future refactor recommended. No additional runtime packages. General learning catalog can expose formative answers after submission, so this is not a proctored high-stakes examination system.

## Phase 7 — fixed-count mock and learning intelligence
`englishpro/mock.py` uses internal versioned profiles from the three existing modules and `data/mock_tasks.json`. `blueprint()` specifies exact exercise-object counts, section duration, and per-task quotas. Plan rejects insufficient available items or duplicate IDs; chooses a fixed subset (ITP L2 and some subjective groups). A profile reference count is not evidence of authentic test equivalence. Existing examination namespaces/short drills unchanged. `englishpro/mock_seed.py`, `upgrade_phase7.py`, `academic_mock_content.py`, and `build_phase7.py` implement original draft seed generation/installation and migration. CMS permits p7 exercise edit/archive while locking task identity. No auto-approval or automatic insertion of arbitrary CMS items into the fixed manifest.

Schema v6 adds `mock_attempts` (id, user_id, mode, exam, profile, version, sections with revision-pinned slots, section_index, answers, results, started_at, deadline, state, finished_at) and `repetition_cards` (user_id, mode, item_id, revision, due_at, interval_days, reviews, rating). Additive migration; unique active/between mock per user/mode. States active → between → active, or finished; active/between can abandon. `BEGIN IMMEDIATE` serializes writes; re-resolve live content, linked stimulus fingerprint, track, skill, and media before use. No keys through mock payload before final completion. Review for a withdrawn/changed section is denied; private historical aggregates can remain. Other general practice routes are not a high-stakes security boundary.

| Endpoint | Method / request |
|---|---|
| `/api/mock/profiles` | GET availability, quotas, profile metadata |
| `/api/mock/attempts` | GET own history; POST `{exam,profile}` |
| `/api/mock/attempts/{id}` | GET current section; `?review=N` only after finished |
| `/api/mock/attempts/{id}/response` | PUT `{item_id,response}`; null clears |
| `/api/mock/attempts/{id}/finish-section` | POST grade saved answers, lock section; safe repeated finish |
| `/api/mock/attempts/{id}/next` | POST begin next timed section only in between state |
| `/api/mock/attempts/{id}/abandon` | POST close open mock |
| `/api/intelligence/dashboard` | GET live own evidence, recommendations, trend, review cards |
| `/api/intelligence/review` | POST `{item_id,revision,rating}` (`again`, `hard`, `good`, `easy`), first or due-only |
| `/api/intelligence/review/{item_id}` | DELETE own review card |

`intelligence.py` reads legacy attempts, submitted general sessions, finished timed drills and finished mocks; filters current revisions and live visible content. Skill estimate = (latest distinct correct items + 1)/(latest distinct objective items + 2); no evidence gives null; <5 distinct graded items limited. Repeated attempts contribute UTC date trend and attempt count, not duplicate mastery observations. Same-second ordering is deterministic per source, cross-source ties have arbitrary stable ordering. Not a learned model, CEFR estimate, calibrated probability of passing or psychometric measurement. Recommendations rank low evidence / lower estimate, prioritize wrong answers and unattempted exercises in preferred track; prefer development only with >=5 distinct graded items and >=80% observed accuracy, otherwise foundation; fallback to available content. Review schedule: Again 10 min, Hard max(1,ceil(1.2×previous days, using 1 minimum base)), Good 1 day initially then 2× days, Easy at least 3 days / 3× days, cap 180 days. Ratings are self-reported, separate from objective scores. Due cards are stored locally and invalidated for current display when revision changes. The dashboard recalculates from existing records; no training data collection or external service. Writing diagnostics count approximate words, sentences, paragraphs and distinct words, with basic review suggestions; speaking only reflection-note count and checklist. Neither is automated proficiency assessment. Server-side audio upload and ASR are not implemented.

## Phase 8 release additions
`englishpro/security.py` bounds actual ASGI request chunks before routing; existing same-origin and header/CSRF checks retained. `governance.setup` refreshes views with two distinct effective reviewer labels and append-only SQL triggers. `englishpro/release_content.py` applies targeted correction once on unmodified seeds; previous revisions are preserved. Schema v6 unchanged. `backup_release.py` implements offline SQLite snapshot, source/media copy, checksum manifest validation and recovery into a new directory with session revocation. `scripts/release_audit.py` structurally audits release data; `scripts/release_http.py` checks real loopback transport. See RELEASE_GUIDE.md; deployment remains loopback local preview, no production certification.


## v2.0.0 curriculum expansion
See [COURSE_EXPANSION.md](COURSE_EXPANSION.md) for implemented scope, new module, validation and known gaps. New original draft course: 160 units; existing course retained.
