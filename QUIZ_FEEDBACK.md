# EnglishPro v1.5.3 — Quiz Feedback & Guided Review

Shared website/Android application core: same assets and learning archive, with all Web Reader v1.5.2 improvements retained. Android release package ID `com.englishpro.local.release`, versionCode 10503 and prior signing-key workflow remain compatible with release updates signed by the same key. ABI filters and minSdk 24 remain unchanged.

## Changes

- Custom responsive confirmation (desktop dialog, mobile bottom sheet) replaces browser-native `confirm`, with answered/blank/unsure counts, cancellation, Back/Escape support, focus trap and countdown unchanged. The count includes the current complete unsaved response. On expiration the normal timer flow still closes the attempt; no early answer keys.
- Objective review shows user response, correct response, and the actual item explanation for correct, incorrect and unanswered items. Existing author explanations remain intact. No automatic or fabricated distractor-specific diagnoses. Essay/Speaking remain ungraded self-review.
- Related lessons ranked by concept cues from stem/explanation, then original unit or exam/skill. Direct link to the available lesson and explicit return to the same reviewed question. Legacy one-question result cached in memory for navigation (not persisted across reload). Timed and typed practice reviews continue to use persisted server feedback. Recommendations are shown only after grading and links are filtered to the visible catalog. The built-in guide quick checks remain self-checks rather than graded quizzes.
- Tested in legacy questions, typed practice, TOEFL, IELTS, TOEIC and mock exams. The Mock Exam does not reveal feedback until all sections are finished.

## Verification scope

Structural audit: 999/999 objective items have nonempty original explanations and valid lesson candidates; 666 concept/unit-first and 333 exam/skill fallback-first. This is rule-based structural coverage, not independent semantic or pedagogical validation. 63 lessons, 1,445 total learning objects, 229,284 raw records, 178 listening WAVs and 1,021 pronunciation clips retained. Source data archive unchanged. No data migration necessary for this UI upgrade. All previous data/rights limitations apply. Full WordNet import and Android APK compilation remain required in Colab; physical Android, old WebView and Windows installation not validated here. Native Android tools/exit dialogs remain OS dialogs; quiz completion uses the shared app modal.

## Update website

Stop the server, backup the project, overwrite files in the existing project folder with the provided patch, then `run_app.bat` and Ctrl+F5. Do not delete runtime/output or .venv. Full ZIP users follow README. For Android, build via the new release notebook and reuse existing release keystore. If prior installation is signed with another key, Android will reject in-place update.
