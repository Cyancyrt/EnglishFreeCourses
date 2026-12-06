# EnglishPro v0.3.0 — Phase 2 handoff (2026-12-06)

**Local application foundation implemented; Phase 3 development can proceed. NOT production-ready.** The original 8-phase roadmap remains unchanged. The Phase 1 handoff and historical tests are in docs/phase1/. The release content database has the exact same SHA-256 as v0.2.0. No external acquisition or real content approval was performed in Phase 2.

## Measured release inventory
- 229,284 raw rows (CMUdict 135,166; TextBlob POS 94,118); 423 draft objects (30 lessons, 303 objective items, 30 passages, 30 listening transcripts and 30 writing/speaking prompts); 1,000 candidate words; 30 synthetic WAVs. Zero approved objects, zero actual review events. Draft quality limitations from Phase 1 persist.
- 62 automated tests passed: 41 Phase 1 regression, 21 new application/review tests. Ten offline Chromium UI workflows passed against real ASGI backend via TestClient bridge. Live localhost browser navigation blocked by policy, not confirmed; audio bytes/range verified separately at API. User-side live script provided. No real user credentials or runtime DB bundled.

## Phase 2 acceptance
| Gate | Status |
|---|---|
| Preserve Phase 1 functionality/data | PASS: regression and byte-level content DB comparison |
| Runnable backend and responsive frontend | IMPLEMENTED; ASGI and offline Chromium exercised; live browser networking not verified |
| Account registration, login, logout, profile, roles | PASS API and UI flows (preview) |
| Data migration, persistent account/progress | PASS SQLite v1, user isolation, restart-equivalent UI load |
| Dashboard, exam tracks, searchable catalog, vocabulary | PASS API + offline UI |
| Starter lesson, audio, bookmark, progress and objective practice | PASS API + offline UI; playback not tested in live browser |
| Admin users, sources, review queue and audit | PASS API and offline UI inspection |
| Approved-only content and revocation | PASS synthetic fixtures (including approved raw source item), actual release still empty |
| Security baseline | PASS tested auth, role, CSRF/origin, body cap, login throttling, no public keys or project files; not independent penetration test |
| Packaging and documentation | PASS |
| Live browser HTTP end-to-end | BLOCKED by environment; run scripts/browser_live.py locally |
| Production approval and independent review | PENDING from Phase 1 |

## Design choices and limits
- FastAPI, native browser JavaScript/CSS, SQLite; React/TypeScript/Tailwind not used to avoid npm build/install dependencies. UI English for now. Future frontend framework migration is optional; API stays separate. No PostgreSQL migration, cloud deployment, password reset/email, MFA, full audit immutability against a filesystem operator, or general production security claim. Audit triggers protect against ordinary SQL update/delete, not privileged tampering. Local loopback only by launcher. Python dependencies need installation.
- Content database and account database are separate; live reads check review views, current item fingerprint, media hash. Mode is set server-side, and progress is separated by mode + revision. A browser can retain already-delivered content until reload; no retrospective revocation. Preview can show unreviewed drafts and candidate lexicon, never approved by implication. Account roles are shared across modes, no implicit production enrollment with no approved items. Separate reviewer roles, evidence and revision checks enforce workflow, not actual educational/legal expertise. Content review events and app audit writes use separate databases; not cross-database atomic. Admins are trusted local operators. Run collection/rebuild while app is stopped.
- Catalog uses approved candidate IDs and in-memory filtering of current accessible items; appropriate for bundled volume, not benchmarked for large approved corpora. Approved raw import fields support registered source schemas, including WordNet raw XML as escaped text; live external dataset shapes still unverified. No real independent licenses/pedagogy decisions or test equivalence.
- Basic MCQ practice is formative only; users may retry and see answer after submitting. No calibrated score or secure high-stakes exam, no writing/speaking recording/scoring, no full mock exams, no adaptive system. These belong to Phase 3–7.

## Phase 3 handoff
Use v0.3.0 baseline. Read ARCHITECTURE.md, PORTING_GUIDE.md, MODULE_BLUEPRINT.md, TEST_RESULTS.md. Preserve API, role checks, database migrations, original Phase 1 pipeline, and draft/approved separation. Build curriculum and item authoring workflows, diverse question types, richer practice engine, revision-aware feedback, content validation. Independent review remains mandatory; do not manufacture real approvals. Add migrations for new persistent tables, expand tests, keep existing IDs and answer confidentiality. The `run_app.bat` preview is usable now; approved mode default intentionally empty.
