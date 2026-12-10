## v1.6.0 — Placement and personalised learning path

24-item screening, per-skill internal estimates, live personal study queue, additive schema v8. See PLACEMENT_PATH.md. Original learning archive unchanged. 185 Python tests and 67 Chromium checks/workflows passed locally. APK build and device testing pending.

# EnglishPro v1.0.0 — Phase 8 Final Audit & Release (2026-12-06)

## Release decision
Eight-phase local engineering roadmap complete (8/8 handoffs), **local preview release only**, NOT production-ready. No independent educator/rights approval has been recorded. The application is not an official examination or validated score predictor. Remaining release gates are listed below; no false claims of production completeness.

## Preserved application
Phase 1–7 source modules and functionality remain: local acquisition/import and review pipeline; accounts, catalog, progress, admin; six skills and nine typed exercise formats; three test centers; nine fixed-count mock profiles; rule-based recommendations, Beta-smoothed mastery, self-rated review queue and analytics; formative writing diagnostics and speaking self-review. Application schema stays v6. No runtime dependency additions. All 196 baseline data files unchanged; no missing IDs or baseline raw/catalog/vocabulary/review/acquisition rows. Four existing TOEIC distractors corrected with stable IDs, unchanged answer index and additional append-only revision events. 1,445 learning objects / 999 objective questions / 64 typed subjective exercises / 30 legacy prompts; 63 lessons, 111 passages/visuals, 178 synthetic WAVs (2,519.86 s); 229,284 raw and normalized records, 1,000 vocabulary candidates. 0 approved items. All 9 mock profiles meet configured count with unique IDs; this does not establish authentic official question counts, difficulty or format.

## Phase 8 work
- Harden actual ASGI body limits, CSRF comparison with non-ASCII headers, cookie clearing and permissions policy. Require distinct reviewer labels in the governance views and CLI; prevent normal SQL updates/deletes of review events. Local file owner remains trusted; no claim of tamper-proof logging or independent security assessment.
- Add release migration and idempotent four-distractor correction (p7-0617/0622/0627/0632); preserve seed files and user edits/archives. Refresh private/public snapshots. Check all current objects and all WAV hashes, flag repeated instructions (24 groups / 119 items, not necessarily duplicates). No exact same-scope structural signatures found, no structural errors. This is not a semantic audit of every answer.
- Preview catalog count uses grouped SQL: median 7.42 ms previous implementation vs 0.82 ms grouped SQL (20 runs each, local function measurement only). Improve keyboard focus, skip link, dynamic title, mobile navigation state/inert main, contrast and target sizing; not full WCAG conformance.
- Add local backup/verify/recover CLI with SQLite snapshot, file checksums, safe paths and session revocation. Full real content fixture restored 1,445 drafts, 229,284 raw entries, one test account and one progress entry; 203 files, 0 old sessions, sign-in works. Add Windows venv installation, preview/approved/test launchers and recovery guide. Windows fresh install is untested; installed runtime dependency metadata check has no unsatisfied requirements in tested Linux environment (not a CVE scan).
- Retry all eight official export downloads in isolated output: 0 imported, DNS failures. Preserve original database.

## Verification
147/147 baseline tests; final 156/156 Python tests (147 prior + 9 new), 41/41 Chromium offline ASGI workflows (39 prior +2 keyboard flows), 6/6 live HTTP smoke checks with Uvicorn and HTTPX. Chromium direct localhost still blocked (`ERR_BLOCKED_BY_ADMINISTRATOR`); physical playback/mic and full Windows/browser/device tests remain unverified. DB integrity ok, zero foreign-key violations; all 178 WAVs structural/hash validation; JavaScript syntax passed. See TEST_RESULTS.md and output/phase8_final_audit.json. No fixture account shipped.

## Release gates
| Gate | Result |
|---|---|
| Full functional regression | PASS (local tested paths) |
| Question structure / keys / references | PASS structural; semantic review pending |
| Content completeness | PASS configured mock counts; authentic variety pending |
| UI / responsiveness | PASS tested flows |
| Accessibility | PARTIAL (keyboard and targeted contrast, no formal audit) |
| Security | PASS local targeted tests; independent production audit pending |
| Performance | PASS local count optimization; no load test |
| Acquisition | PASS importer regressions; downloads blocked |
| Backup and recovery | PASS offline fixture and full database snapshot |
| Installation and deployment | PASS local Linux runtime; Windows fresh install not verified, production not configured |
| Packaging and evidence | PASS ZIP verified |
| Independent pedagogical / rights review, calibrated official scoring, authentic media | BLOCKED / not completed |

No next numbered phase is required for this local preview release. Outstanding production gates must not be silently waived. See RELEASE_GUIDE.md for use, upgrade and recovery.


## StudyPlus presentation/dictionary upgrade
63 supplements, 189 worked examples, 63 quick checks, 153,745 real local indexed forms. WordNet definitions not yet downloaded locally; Colab requires >=100,000 defined forms. 161/161 Python tests and 43/43 Chromium offline ASGI flows passed. No new independent approval, no device or APK build verified. See LESSON_STUDY_PLUS.md.

## v1.4.0 handoff
See PRONUNCIATION_UPGRADE.md; 174 Python tests and 52 browser workflows passed locally. Native APK and actual WordNet import remain pending Colab.


## Current update: 1.5.0
See [EXAM_REVIEW.md](EXAM_REVIEW.md) for the cumulative timed exam navigation upgrade and schema 7.


## v2.0.0 curriculum expansion
See [COURSE_EXPANSION.md](COURSE_EXPANSION.md) for implemented scope, new module, validation and known gaps. New original draft course: 160 units; existing course retained.
