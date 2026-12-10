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

# Phase 8 test evidence — v1.0.0

- Baseline v0.8.0: 147/147 (32.073 s) in output/phase8_baseline_tests.log. After initial fixes, 147/147 (33.566 s) in output/phase8_iteration_tests.log. Final suite **156/156** in test_results.txt (35.218 s; 147 prior +9 new); output/phase8_test_exit.txt = 0. Updated old fixture to use separate rights/pedagogy reviewer labels to exercise the stricter contract; no tests removed.
- New tests: governance independence, old same-reviewer pairs remain unapproved, append-only history, actual chunked ASGI body size and replay, private paths/non-ASCII CSRF/security headers, backup round-trip and tamper/path rejection, content correction idempotence and user-edit preservation. Full nine-profile mock sequences remain exercised in regression suite.
- Chromium offline via actual FastAPI ASGI TestClient: 41/41 workflows (39 prior +2 new keyboard/focus and menu checks). A new assertion initially used an admin name after the test had switched to learner; corrected and reran. Final output/browser/results.json and phase8_offline_test.log; output/phase8_browser_exit.txt = 0. Offline injected scripts/styles do not test live browser CSP/network behavior. No unexpected errors in final run. Direct Chromium again blocked; output/browser/phase8_live_attempt.log.
- Actual HTTP over loopback: 6/6 checks (`scripts/release_http.py`, output/phase8_http.json); Uvicorn serves actual assets, health, registration/session, grading, authenticated WAV 206 byte-range, private path isolation/logout. No browser or physical device claim.
- Content audit (`scripts/release_audit.py`): 1,445 drafts, 999 programmed objective keys, 178 WAVs (2,519.86s) validated, no structural errors or exact same-scope signature duplicates; 24 normalized instruction groups covering 119 items flagged for review. Four TOEIC distractors corrected. 196 baseline data files unchanged, no missing IDs, four changed draft rows, 4 appended author revisions, all other compared rows preserved. SQLite integrity ok, no FK violations. Full pedagogical/rights review and calibrated score not performed.
- Full offline backup fixture: output/phase8_backup_recovery.json, 203 files, one account and one progress entry restored, sessions revoked, 1,445 draft and 229,284 raw records retained, sign-in 200, 9.6s. No real user data in release.
- Catalog performance: output/phase8_performance.json; median 7.42ms before and 0.82ms after (20 iterations each), only function-level local test. No production load benchmark.
- Runtime dependency metadata check: output/phase8_dependencies.json, zero unsatisfied transitive runtime requirements in installed Linux environment. Global pip check flagged unrelated moviepy/Pillow conflict in host; not a project runtime dependency. No fresh Windows install or online vulnerability scan. JS syntax and Python compilation pass.
- Official export retry: output/phase8_external_attempt/run_report.json, 0/8 successful, all DNS. Isolated acquisition DB not shipped. No remote data claimed. ZIP CRC verification performed after packaging.


## StudyPlus presentation/dictionary upgrade
63 supplements, 189 worked examples, 63 quick checks, 153,745 real local indexed forms. WordNet definitions not yet downloaded locally; Colab requires >=100,000 defined forms. 161/161 Python tests and 43/43 Chromium offline ASGI flows passed. No new independent approval, no device or APK build verified. See LESSON_STUDY_PLUS.md.

## v1.4.0 local results
174/174 Python tests; 52/52 offline Chromium flows; focused audio and Back tests passed. See PRONUNCIATION_UPGRADE.md.


## v2.0.0 curriculum expansion
See [COURSE_EXPANSION.md](COURSE_EXPANSION.md) for implemented scope, new module, validation and known gaps. New original draft course: 160 units; existing course retained.
