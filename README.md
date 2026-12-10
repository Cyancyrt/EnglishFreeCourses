# EnglishPro v2.4.0 — Reference Library

Additive update: 561 bilingual reference entries in 19 tables, recall mode, search, filters and browser-local memorization marks. See [REFERENCE_LIBRARY.md](REFERENCE_LIBRARY.md) for usage, upgrade steps and verification limits. The original v2.3.0 documentation follows below.

# EnglishPro v2.3.0 — Examination & Score Evidence

New 40-item IELTS Academic Reading section, experimental two-stage TOEFL Reading routing, diagnostic marks and Exam score lab with external benchmarks. No empirical score predictor is shipped. See [method, evidence and limitations](EXAM_SCORE_EVIDENCE.md).

Open **Mock examinations** for the new forms and **Exam score lab** for score evidence. All existing lessons and optimized storage are retained.

![Exam reader](docs/previews/exam-reader-desktop.png)

![Score lab — simulated benchmark](docs/previews/exam-lab-desktop.png)

| Mobile exam | Mobile score lab |
|---|---|
| ![Exam](docs/previews/exam-reader-mobile.png) | ![Lab](docs/previews/exam-lab-mobile.png) |

## Historical documentation

# EnglishPro v2.2.0 — Scholarship Preparation & Mini Glossary

36 additional original learning units, 58 new formative questions, 293 glossary definitions, contextual mini-dictionaries across 296 course and 63 legacy lessons. Goal-oriented progress for IELTS Academic 7.5+ / TOEFL iBT 5.5+ is not a score prediction. [Scope, evidence and limitations](SCHOLARSHIP_GLOSSARY.md).

Open **English course** for the scholarship panel; choose IELTS or TOEFL in your profile. In each lesson, use **Mini kamus** to jump to concise Indonesian explanations at the bottom.

![Scholarship goal](docs/previews/scholarship-goal.png)

| Desktop glossary | Mobile glossary |
|---|---|
| ![Desktop](docs/previews/glossary-desktop.png) | ![Mobile](docs/previews/glossary-mobile.png) |

## Historical v2.1.0 and earlier documentation

# EnglishPro v2.1.0 — Grammar Foundations & Advanced Reference

166 grammar units across 14 chapters, including 100 new original lessons, 100 checks, 200 explained examples, and prerequisite links. Total 260 structured course units. Existing library and exam bank retained. [Grammar research, scope and validation](GRAMMAR_EXPANSION.md).

![Grammar reference and lesson](docs/previews/grammar-deep.png)

Previous curriculum expansion: [v2.0.0 scope](COURSE_EXPANSION.md).

### Course previews

![Desktop course](docs/previews/course-grammar-desktop.png)

| Mobile lesson | Vocabulary |
|---|---|
| ![Mobile lesson](docs/previews/course-grammar-mobile.png) | ![Vocabulary](docs/previews/course-vocabulary-mobile.png) |

![Answer feedback](docs/previews/course-feedback.png)

## Previous v1.6.0 features

**An offline-first English study workspace for TOEFL, IELTS, and TOEIC.** Built with FastAPI, SQLite, and responsive HTML/CSS/JavaScript. This is the full local website, not a static demo or a reduced Android port.

> Local Preview Release — original draft learning materials; no official exam affiliation, independent approval, or calibrated proficiency scores. See [limitations](#limitations).

![EnglishPro dashboard](docs/previews/dashboard.png)

## Personalised learning — v1.6.0

On first sign-in, learners can take a 24-item placement screening, resume it later, or postpone it. The four objective skill estimates guide a live learning queue that links to lessons and exercises. Writing and speaking remain formative self-review. Results are internal instructional estimates, not certified CEFR/exam scores. [Design and validation](PLACEMENT_PATH.md).

| Onboarding | Placement question | Skill results |
|---|---|---|
| ![Onboarding](docs/previews/placement-onboarding.png) | ![Placement question](docs/previews/placement-question.png) | ![Placement results](docs/previews/placement-result.png) |

### Personal learning path — desktop
![Personalised path](docs/previews/placement-path-desktop.png)

### Personal learning path — mobile
![Mobile personalised path](docs/previews/placement-path-mobile.png)


## Page previews

Screenshots from Chromium running the actual EnglishPro interface (v1.5.2 reader and v1.5.3 quiz review) against an isolated real ASGI backend using fixture accounts. They show the local-index dictionary preview, not a completed WordNet import. Desktop: 1440 × 1000; mobile: 390 × 844. Images are palette-compressed PNG for the compact download.

### Desktop — learning and examinations

| Learning material | Core material and corrections |
| --- | --- |
| [![Lesson](docs/previews/lesson.png)](docs/previews/lesson.png) | [![Lesson rules](docs/previews/lesson-rules.png)](docs/previews/lesson-rules.png) |

| Vocabulary | Dictionary |
| --- | --- |
| [![Vocabulary](docs/previews/vocabulary.png)](docs/previews/vocabulary.png) | [![Dictionary](docs/previews/dictionary.png)](docs/previews/dictionary.png) |

| TOEFL | IELTS | TOEIC |
| --- | --- | --- |
| [![TOEFL](docs/previews/toefl.png)](docs/previews/toefl.png) | [![IELTS](docs/previews/ielts.png)](docs/previews/ielts.png) | [![TOEIC](docs/previews/toeic.png)](docs/previews/toeic.png) |

| Mock examination | Learning analytics |
| --- | --- |
| [![Mock exam](docs/previews/mock.png)](docs/previews/mock.png) | [![Learning analytics](docs/previews/analytics.png)](docs/previews/analytics.png) |

### Mobile — study and review

| Lesson | Vocabulary | Essay |
| --- | --- | --- |
| ![Mobile lesson](docs/previews/mobile-lesson.png) | ![Mobile vocabulary](docs/previews/mobile-vocabulary.png) | ![Essay auto-save](docs/previews/mobile-essay.png) |

| Ragu / unsure | Result review | Rule layout |
| --- | --- | --- |
| ![Ragu marker](docs/previews/mobile-unsure.png) | ![Result review](docs/previews/mobile-results.png) | ![Lesson rules](docs/previews/mobile-rules.png) |

### Quiz completion and guided review — v1.5.3

| Desktop completion | Desktop correct answer review |
| --- | --- |
| ![Finish quiz](docs/previews/quiz-finish.png) | ![Correct answer review](docs/previews/correct-answer-review.png) |

| Mobile completion | Mobile incorrect answer and lesson link |
| --- | --- |
| ![Mobile finish quiz](docs/previews/mobile-quiz-finish.png) | ![Mobile answer review](docs/previews/mobile-answer-review.png) |

## Features

- **Web Reader:** desktop section outline, side-by-side examples and explanations, clear rule blocks, comparison of common errors, and single-column mobile layout.
- **Learning:** 63 bilingual lesson guides, 189 worked examples, highlighted structures, common mistakes and self-checks across six skills.
- **Vocabulary:** 153,745 locally indexed word forms, IPA derived from CMUdict, 187 curated bilingual words and 218 senses, collocations, related words, and 1,021 offline pronunciation clips. Full dictionary setup imports the pinned Open English WordNet 2025 release with checksum verification and at least 100,000 defined entries. Not every indexed form has a definition or Indonesian translation.
- **Practice:** TOEFL ITP/iBT 2026, IELTS Academic/General, TOEIC L&R/Speaking/Writing; nine fixed-form mock profiles; 999 objective items and 178 listening/speaking WAVs. Essay autosave, persistent Ragu marker, colored answer navigator and direct feedback after finishing.
- **Guided review:** custom finish dialog, answered/empty/Ragu counts, explanations for every objective response, comparison of submitted and expected responses, direct contextual lesson links with a return to review. Rule-based concept/unit or skill fallback; not a diagnostic assessment.
- **Personal learning:** account-based progress, history, mastery estimates, recommendations, spaced repetition, authoring and review, offline backup tools.
- **Architecture:** browser → local FastAPI/ Uvicorn → private SQLite and WAV media. No Node, GPU, paid API, or external server at runtime. Browser pronunciation fallback requires an available local English voice.

## Run locally on Windows

1. Extract the complete ZIP to a new folder (do not overwrite an existing installation). Install Python 3.11+ on PATH and an English desktop speech voice in Windows. Allow at least 1.5 GB free disk space, including temporary reconstruction and dependencies. Windows PowerShell and curl are required for the default setup; alternatively install eSpeak and use `--engine espeak`.
2. Open `install_app.bat`. This installs dependencies, reconstructs the original database and audio, builds pronunciation WAVs, and imports the full WordNet dictionary. Internet is required for pip and the dictionary download; no separate application ZIPs are needed.
3. Open `run_app.bat`. Visit [http://127.0.0.1:8000](http://127.0.0.1:8000) and register with a password of at least 12 characters. Keep the server window open. Once setup completes, core features run offline.

### Linux / macOS

Install Python 3.11+ (with venv), curl and eSpeak through your package manager. From the extracted folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python setup_website.py --engine espeak
python run_app.py --preview
```

Linux tested; macOS and Windows installation paths are not device-tested.

### WordNet download recovery

The default setup checks the GitHub release first, then the official WordNet site, with retries and SHA-256 verification. If both fail, download [english-wordnet-2025.xml.gz](https://github.com/globalwordnet/english-wordnet/releases/download/2025-edition/english-wordnet-2025.xml.gz) from the official release, then from the project folder run:

```bat
install_app.bat --xml "C:\Downloads\english-wordnet-2025.xml.gz"
```

If you want an explicitly limited preview without the external definitions, use `install_app.bat --local-index` (Linux: `python setup_website.py --local-index`). It does **not** satisfy the full dictionary definition threshold. Later rerun the normal installer to import WordNet. An existing verified full dictionary will be retained; completed database reconstruction and pronunciation audio are reused. Stop the running server before setup or maintenance. For interrupted reconstruction, follow [COMPACT_INSTALL.md](COMPACT_INSTALL.md) and never delete personal databases to retry.

## Verification and documentation

The Android and web editions share the v1.6.0 application core and unchanged learning sources. All v1.5.2 reader changes are retained in both editions. See [QUIZ_FEEDBACK.md](QUIZ_FEEDBACK.md) for the new completion and review flow, and `docs/quiz-feedback/` for verification. Android release build kit is provided separately; actual APK compilation is not verified here. Web packaging also includes a cross-platform pronunciation build, repeatable installer and this preview gallery. See [WEB_READER_UPDATE.md](WEB_READER_UPDATE.md). See [EXAM_REVIEW.md](EXAM_REVIEW.md), [PRONUNCIATION_UPGRADE.md](PRONUNCIATION_UPGRADE.md), [MOBILE_READING.md](MOBILE_READING.md), [LESSON_STUDY_PLUS.md](LESSON_STUDY_PLUS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [PROJECT_STATE.md](PROJECT_STATE.md), [RELEASE_GUIDE.md](RELEASE_GUIDE.md) and [CHANGELOG.md](CHANGELOG.md). Prior reports are retained as historical evidence; [WEB_RELEASE.md](WEB_RELEASE.md) describes this specific package. To rerun Python regression tests use `run_tests.bat` or `python -m unittest discover -s tests -v` after setup. The screenshot-producing `scripts/browser_smoke.py` and `scripts/web_reader_preview.py` require Playwright with Chromium installed separately.

## Limitations

The app is bound to localhost, not deployed to the internet. Public deployment requires separate security, licensing, operational and pedagogical review. No content is independently approved; all 1,445 learning objects are drafts. Full WordNet import remains unverified in this build environment. Audio is synthetic (Windows voices may differ from eSpeak). Writing and speaking are self-review rather than calibrated scoring; iBT mock practice is fixed-form rather than adaptive. Browser microphone access and pronunciation fallback depend on the device. Android Back handling and native TTS belong to the separate APK build. Account data is not included in the ZIP or shared automatically across devices. Do not publish runtime databases, generated data, or private answer keys. Preserve the source/license notices under `licenses/`.
