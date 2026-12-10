# EnglishPro v2.3.0 — Examination & Score Evidence

Status: local preview; not a validated score predictor or official exam simulator.

## Changes
- Retain all 359 lesson entries, 1,364 prior objective exercises and 24 placement items. Add 58 mock-only objective items: IELTS Academic Reading B (40 items, 60 min, three original passages of 512/534/509 words) and a TOEFL Reading routing pilot (18 bank items, 12 per attempt, two 8-minute stages). Six first-stage items route to foundation or extension at 4/6; stage one locked, review after completion. This is NOT the ETS adaptive algorithm. Nine older fixed full-count profiles retained, plus two preview-only supplemental forms. Neither new form is a full four-skill independent exam. New material is original, not copied from official or commercial practice banks.
- Diagnostic points account for subanswers separately while preserving old all-or-nothing item scores. No conversion of EnglishPro accuracy to official IELTS/TOEFL scores. Official IELTS external practice reference calculator uses typical published raw-score anchors for 40-item Academic Reading and Listening; brackets between anchors, not exact predictions.
- Exam score lab: account-owned self-reported external official examination / official practice / teacher-rated benchmarks. Validate each section on the appropriate scale, round complete overall averages half-up, distinguish incomplete records, display goals. Optional link to an owned, completed matching mock. Self-reports never train a model automatically. No real scores supplied with this release.
- Reading UI: desktop split-pane, mobile single column, preserved scroll position, compact sticky timer and navigator, custom finish confirmation, post-test explanations and related lessons. Compact mock API sends shared stimuli once (173,243 -> 35,430 bytes on Reading B example, 79.55% reduction); request-local stimulus cache. Native official-resource browser bridge uses exact allowlist. No Android runtime or native bridge acceptance yet.

## Calibration protocol
Use scripts/calibrate_exam.py to fit separate monotone linear models for Reading or Listening by exam, profile, exact form hash, content mode and score maximum. Collect consented, independently verified official scores paired within 30 days with first-attempt results. Record participant pseudonyms, preassign disjoint splits before analysis; do not tune on holdout. Minimum per model: 60 training, 30 calibration, 30 independent test. CSV header:

```csv
participant_id,split,exam,profile,form_hash,mode,section,raw,maximum,official_band,days_between,verified,first_attempt
```

Use complete form hash from the mock API, not its abbreviated UI label. `verified=yes` and `first_attempt=yes` are operator attestations, not automatically verified by software. Protect identifiers and exam score reports; obtain consent and control access. Execute `python scripts/calibrate_exam.py verified_pairs.csv --output candidate.json`. The model uses a 90% split-conformal residual radius. Proposed project gates: independent MAE <=0.5 band and better than constant baseline, interval coverage >=85%, radius <=1.5 bands. These are not official validation standards and are minimum feasibility gates, not proof of generalization. Review performance by subgroup, sampling bias, test difficulty, and repeated exposure; collect additional data before deployment. Only after independent human review may the operator install candidate JSON as `runtime/reviewed_exam_models.json`. No model shipped. The current software does not verify the authenticity of a score report or operator attestation. No validated productive-skill scoring or overall score prediction; self-review remains. Synthetic fixtures only test code paths, never actual outcome claims.

## Research references (reviewed 2026-12-10)
- IELTS scoring: https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail
- IELTS Academic practice: https://ielts.org/take-a-test/preparation-resources/sample-test-questions/academic-test
- British Council IELTS Ready: https://takeielts.britishcouncil.org/prepare/ielts-ready
- ETS TOEFL TestReady: https://testready.ets.org/
- ETS 2026 structure: https://www.ets.org/toefl/test-takers/ibt/about/content.html
- ETS study RM-15-09 (2015): https://www.ets.org/research/policy_research_reports/publications/report/2015/jvgm.html — older format evidence cannot establish 2026 equivalence.
- IDP IELTS: https://ielts.idp.com/
- Magoosh: https://toefl.magoosh.com/
Provider features and testimonials are design references, not independent comparative effectiveness evidence.

## Verification
204 Python regression tests; 58 legacy Chromium checks (profile-card count adjusted to preserve nine legacy plus two additions); 10 new Chromium checks; 5 signing and 3 web-update host tests. Screenshots are actual test-browser captures with simulated benchmark entries, not real participant results. Host payload integrity/manifest verified. 13 logical DB table checksums retained; 1,199 audio references, 1,179 unique FLACs, PCM verification 1,199/1,199. No new large media. Measured host total including small web-update bundle: 228.45 MB. Full WordNet import, Android native compilation, physical WebView/audio acceptance, startup/RAM benchmark and installed size not verified. Colab requires full WordNet definitions and port tests. Existing course quality/coverage gaps remain. Full realistic Listening, productive assessment, multiple independent complete forms, calibrated multistage adaptive tests and verified outcomes are not delivered in this release.
