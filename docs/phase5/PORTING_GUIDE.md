# Phase 2 data contract (v1)

Development uses `output/content.sqlite`. Preserve `content`, `learning_catalog`, `draft_items`, `starter_words`, `review_events`, `acquisition_history`, source registry and media hashes. `content.id` and draft IDs are stable strings, not numeric primary keys. `reviewed_content` and `reviewed_drafts` are the only approved views; legacy `status` fields are compatibility metadata, not authority. Rights and pedagogy are independent, latest decision for exact content fingerprint wins. An approved question also requires its linked stimulus to be approved, including audio metadata for transcripts. A changed stimulus changes question fingerprint. Approval history survives removal and rebuild; exact prior versions can retain their previous decisions. Implement authenticated roles and immutable server audit logging in Phase 2.

## Exports
- `python export_app.py` → `output/approved/learner.json` + `server_private.json`; default production-gated data (currently empty).
- `python export_app.py --preview` → `output/preview/learner.json` + `server_private.json`; explicit offline development only; 423 draft objects, 1,000 candidates. Never expose preview as real verified learning data.
- `learner.json`: `{schema_version, mode, official_exam, items[], vocabulary_candidates[]}`. Each item has ID, kind, skill, exam_scope, payload and review_status. Approved imported items include license, attribution, source_url. Questions omit answer_index and explanation; listening items omit transcript text. Media references paths under data/audio or data/imported_media, plus SHA-256. Server must allowlist and serve only needed approved media.
- `server_private.json`: answers keyed by question ID (zero-based answer_index, explanation) and transcripts keyed by ID. Keep server-only; only return feedback after attempt submission. Static files do not enforce access. Exports are snapshots: regenerate after any decision, revocation or content change; replace active export atomically at deployment.
- CEFR null unless supplied by verified source, not inferred from dictionary. Exam_scope is broad practice family, not test specification. Original authored learning objects are fictional, uncalibrated, and not official questions.

## Module mapping
| Module | Input |
|---|---|
| Pronunciation | `content` pronunciation + catalog normalized lookup, CMUdict ARPAbet |
| Vocabulary | `starter_words` pending candidates, future EnglishCue/WordNet |
| Grammar | POS lookup, original lessons/questions |
| Reading | Passage + linked question stimulus_id |
| Listening | Transcript + audio media hash + linked questions |
| Writing / speaking | Original prompts and generic formative rubric |
| Governance | Source registry, acquisition history, review events and approved views |

Phase 2 may implement React/FastAPI and SQLite development with PostgreSQL migration later, as per blueprint. Suggested API: `/catalog`, `/lessons/{id}`, `/practice/{id}`, `/attempts/{id}/submit`, protected `/admin/sources` and `/admin/review`. Enforce role checks, no answer leakage and source attribution. Add frontend mode indicator and disable production enrollment until independent approval. Phase 2 does not need another Phase 1 prompt to proceed; external dataset acquisition can resume via collector when network permits.

## Phase 2 implementation (v0.3.0)
Use the live FastAPI catalog adapter rather than the JSON exports for the app. See ARCHITECTURE.md for implemented routes and security. Separate `runtime/app.sqlite` migration v1 holds accounts, session hashes, progress, attempts, and audit; it is created on startup. `output/content.sqlite` remains Phase 1 canonical data. Preserve all database revisions and mode boundaries. The UI is native JS/CSS rather than React/TypeScript, with no Node build requirement. Phase 3 should add curriculum, authoring and diverse question types with additive migrations, independent evidence-based review and updated tests.

## Phase 3 / Phase 4 handoff
Use `englishpro/learning.py` and v2 account database. Preserve legacy `/api/practice/{id}/answer` for original four-option questions. New items use `kind=exercise` with `exercise_type` and private `key` (for objective types) or public `rubric` (subjective). Response shapes: integer for MCQ/true_false, list of indices for matching/reorder, text for cloze/short_answer/essay/speaking. Session and feedback must stay owner + mode + revision scoped. Do not use `learning` objective counts as official score. Add versioned examination profiles in Phase 4 rather than hardcoding exam formats into shared curriculum. Add review gate and current stimulus validation for any new question kind. `upgrade_phase3.py` handles existing v0.3 content/account DBs; back up first and stop app. New release DB already upgraded. `build_phase3.py` generates seed JSON, `upgrade_phase3.py` installs once; do not overwrite actual user edits. Re-export after review changes if needed. Keep independent approval and no private exports in static directory.

## Phase 4 handoff (v0.5.0)
TOEFL is now a live local feature. Use `/api/toefl/profiles` for versioned profile/task metadata and content availability; keep official reference counts separate from drill counts. `/api/toefl/attempts` supports independent timed task/section practice; see ARCHITECTURE.md for request contract. Account database migration v3 is automatic. `upgrade_phase4.py` installs both previous and new seed data if absent; back up both DBs before migrating. Phase 4 originals remain pending, and previous content pipeline is preserved. Phase 5 should reuse general question engine and exam timing ideas for IELTS while retaining isolated profiles and full regression. Do not conflate ITP with iBT, or raw accuracy with ETS scale. Do not treat shared ITP pilot data or short iBT drills as calibrated tests. Full mock, adaptive learning and subjective scoring planned Phase 7. 

## Phase 5 handoff (v0.6.0)
Use `GET /api/ielts/profiles` for distinct `academic` and `general` profiles and available groups. `/api/ielts/attempts` contract matches TOEFL; separate schema-v4 table and namespace. Use `upgrade_phase5.py` with backed-up existing databases and custom media, then regenerate preview/approved snapshots if necessary. Source originals are draft, with zero approved. New `multi_select` key is private; public payload carries `select_count` and options. Controlled visual stimuli are structured JSON, not copied official images. Keep word-count feedback separate from language assessment, avoid uncalibrated band predictions. For Phase 6 add a TOEIC profile module and extend the internal exam allowlist/table migration deliberately; preserve both existing endpoints and full regression. Consider consolidating timed-player JS into a reusable renderer when introducing TOEIC. Independent review and actual playback/live HTTP remain release gates.
