# EnglishPro — Exam & Review v1.5.0 (Web Edition)

**An offline-first English study workspace for TOEFL, IELTS, and TOEIC.** Built with FastAPI, SQLite, and responsive HTML/CSS/JavaScript. This is the full local website, not a static demo or a reduced Android port.

> Local Preview Release — original draft learning materials; no official exam affiliation, independent approval, or calibrated proficiency scores. See [limitations](#limitations).

![EnglishPro dashboard](docs/previews/dashboard.webp)

## Page previews

Screenshots from Chromium running the actual v1.5.0 interface against an isolated real ASGI backend using fixture accounts. They show the local-index dictionary preview, not a completed WordNet import. Desktop: 1440 × 1000; mobile: 390 × 844. Images are compressed WebP for the compact download.

### Desktop — learning and examinations

| Learning material | Dictionary |
| --- | --- |
| [![Lesson](docs/previews/lesson.webp)](docs/previews/lesson.webp) | [![Dictionary](docs/previews/dictionary.webp)](docs/previews/dictionary.webp) |

| TOEFL | IELTS | TOEIC |
| --- | --- | --- |
| [![TOEFL](docs/previews/toefl.webp)](docs/previews/toefl.webp) | [![IELTS](docs/previews/ielts.webp)](docs/previews/ielts.webp) | [![TOEIC](docs/previews/toeic.webp)](docs/previews/toeic.webp) |

| Mock examination | Learning analytics |
| --- | --- |
| [![Mock exam](docs/previews/mock.webp)](docs/previews/mock.webp) | [![Learning analytics](docs/previews/analytics.webp)](docs/previews/analytics.webp) |

### Mobile — study and review

| Lesson | Vocabulary | Essay |
| --- | --- | --- |
| ![Mobile lesson](docs/previews/mobile-lesson.webp) | ![Mobile vocabulary](docs/previews/mobile-vocabulary.webp) | ![Essay auto-save](docs/previews/mobile-essay.webp) |

| Ragu / unsure | Result review | Rule layout |
| --- | --- | --- |
| ![Ragu marker](docs/previews/mobile-unsure.webp) | ![Result review](docs/previews/mobile-results.webp) | ![Lesson rules](docs/previews/mobile-rules.webp) |

## Features

- **Learning:** 63 bilingual lesson guides, 189 worked examples, highlighted structures, common mistakes and self-checks across six skills.
- **Vocabulary:** 153,745 locally indexed word forms, IPA derived from CMUdict, 187 curated bilingual words and 218 senses, collocations, related words, and 1,021 offline pronunciation clips. Full dictionary setup imports the pinned Open English WordNet 2025 release with checksum verification and at least 100,000 defined entries. Not every indexed form has a definition or Indonesian translation.
- **Practice:** TOEFL ITP/iBT 2026, IELTS Academic/General, TOEIC L&R/Speaking/Writing; nine fixed-form mock profiles; 999 objective items and 178 listening/speaking WAVs. Essay autosave, persistent Ragu marker, colored answer navigator and direct feedback after finishing.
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

The Android and web editions share the same v1.5.0 application code and learning sources. Web packaging adds a cross-platform pronunciation build, repeatable installer and this preview gallery. The Android build kit remains separate. See [EXAM_REVIEW.md](EXAM_REVIEW.md), [PRONUNCIATION_UPGRADE.md](PRONUNCIATION_UPGRADE.md), [MOBILE_READING.md](MOBILE_READING.md), [LESSON_STUDY_PLUS.md](LESSON_STUDY_PLUS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [PROJECT_STATE.md](PROJECT_STATE.md), [RELEASE_GUIDE.md](RELEASE_GUIDE.md) and [CHANGELOG.md](CHANGELOG.md). Prior reports are retained as historical evidence; [WEB_RELEASE.md](WEB_RELEASE.md) describes this specific package. To rerun Python regression tests use `run_tests.bat` or `python -m unittest discover -s tests -v` after setup. The screenshot-producing `scripts/browser_smoke.py` requires Playwright with Chromium installed separately.

## Limitations

The app is bound to localhost, not deployed to the internet. Public deployment requires separate security, licensing, operational and pedagogical review. No content is independently approved; all 1,445 learning objects are drafts. Full WordNet import remains unverified in this build environment. Audio is synthetic (Windows voices may differ from eSpeak). Writing and speaking are self-review rather than calibrated scoring; iBT mock practice is fixed-form rather than adaptive. Browser microphone access and pronunciation fallback depend on the device. Android Back handling and native TTS belong to the separate APK build. Account data is not included in the ZIP or shared automatically across devices. Do not publish runtime databases, generated data, or private answer keys. Preserve the source/license notices under `licenses/`.
"# EnglishFreeCourses" 
