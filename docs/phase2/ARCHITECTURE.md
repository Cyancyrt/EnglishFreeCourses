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
