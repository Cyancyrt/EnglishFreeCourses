# Phase 5 test results — EnglishPro v0.6.0

Executed locally on 2026-12-06, Python 3.13.5, FastAPI 0.128.2, native JS, SQLite. See `test_results.txt` and `output/phase5_baseline_tests.log` for actual logs.

| Test | Result |
|---|---|
| Baseline before changes | 98/98 passed |
| Regression suite after changes | 98/98 passed |
| Phase 5 new tests | 16/16 passed |
| Final automated suite | 114/114 passed in 21.145 seconds; no failures/errors |
| IELTS profile-section combinations | 8/8 through API |
| IELTS task group availability and submission | 38/38 through API |
| Browser regression workflows | 21/21 |
| IELTS browser workflows | 7/7 |
| Total offline Chromium workflows | 28/28; no unexpected console/page errors |
| Node syntax check | PASS |
| DB integrity and foreign key check | PASS, zero violations |
| SQL baseline rows / data file preservation | PASS, zero missing or changed |
| Real browser localhost HTTP | BLOCKED: ERR_BLOCKED_BY_ADMINISTRATOR |
| Actual sound playback / microphone | Not verified |

Tests cover versioned profiles, distinct/shared bank structure, all registered key shapes and expected responses, visual stimulus data, WAVs and public/private export, multi-select cardinality and order, preserved seed/archived records, schema migration, profile mismatch rejection, CSRF, user/mode isolation, separate TOEFL/IELTS attempts, save/clear/resume, idempotent finish, server expiry, revision and approval withdrawal, CMS seed identity, selected writing/speaking prompts, word counts and self-review only. Governance approval tests operate on isolated synthetic fixtures; release has no real approvals. Browser uses actual HTML/CSS/JS in Chromium with a TestClient ASGI bridge; no HTTP navigation in this mode. Screenshots and actual logs in output/browser/. The direct navigation error is recorded in phase5_live_attempt.log. Do not interpret offline browser tests as live network or media-device tests.

Historical test counts updated only where they assert previous release inventory or DB schema; prior slices preserved (exclude p5 IDs) and original functions retained. Fixed SQLite connection closure in one test. During development a matching UI selector was corrected; final complete suite rerun. Audit corrected one under-specified GT Task 2 prompt and added server-side word-count feedback, after which the final suite passed again. No independent language review, band calibration, production load test, accessibility audit, or external scraping verification performed.
