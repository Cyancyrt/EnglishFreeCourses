# EnglishPro v1.0.0 — Compact single-ZIP installer

Same application and all source learning content as v1.0.0 Local Preview. This distribution deliberately excludes the large prebuilt SQLite database, WAV files, redundant pronunciation CSV, generated JSON exports, and historical screenshots. The installer reconstructs the first four locally; screenshots are not needed by the application. Original sources and all license notices, source code, test code, and text reports are included. Historical reports refer to the original release, not the compact file layout.

## Windows (recommended)

1. Extract the entire ZIP into a **new folder** using Windows Extract All. Do not run inside the ZIP or overwrite an old installation.
2. Install Python 3.11 or newer and ensure `python` works in CMD. Have at least 1 GiB free disk space, plus space for the Python environment. Internet is needed only to install the pinned Python dependencies if not already installed (normal pip downloads). No separate EnglishPro dataset or media downloads are needed.
3. Double-click `install_app.bat`. It builds a virtual environment, installs dependencies, verifies the compressed source archive, reconstructs the exact pronunciation CSV, generates 178 synthetic WAVs, rebuilds SQLite and exports, verifies counts and integrity, then exits. Keep its window open during setup.
4. Double-click `run_app.bat`. Visit http://127.0.0.1:8000 and register (12+ character password). After installation, the application works offline.

Audio on Windows is generated with Windows PowerShell and System.Speech using an installed **English desktop TTS voice**. It may not sound identical to the original eSpeak WAVs; missing UK voice falls back to an installed English voice. Checksums and metadata are updated for regenerated media, original transcripts are unchanged, and all content remains draft. If no English desktop voice is available, enable one through Windows speech/language settings, or use an installed eSpeak executable on PATH with the commands below. The SAPI branch was not tested on a real Windows computer. If PowerShell execution policy blocks the local script, use installed eSpeak rather than disabling security policy.

Alternative commands in CMD after extraction:
```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe compact_restore.py
.venv\Scripts\python.exe run_app.py --preview
```
With eSpeak on PATH instead of Windows SAPI:
```
.venv\Scripts\python.exe compact_restore.py --engine espeak
```
Run this before the first successful restoration; the restore script will not overwrite an existing installation. Linux users can install eSpeak with their package manager, install Python dependencies, run `python compact_restore.py --engine espeak`, then `python run_app.py --preview`.

## Recovery and verification

- Do not delete an existing installation to retry. Use a fresh extraction folder if installation fails or is interrupted; keep the old folder and any personal data safe. The installer uses a temporary staging directory, refuses to overwrite existing content/account databases, and cleans up failed publication in ordinary error cases.
- Run `run_tests.bat` after installation, or `python -m unittest discover -s tests -v` in the Python environment.
- Read `output/compact_restore_report.json` for restored counts, media engine, original vs locally generated hashes, and validation status. Original source JSON (including original audio hashes) remains in `learning_sources.tar.xz`; the restored JSON reflects the generated WAVs.
- All 1,445 learning objects, 999 objective questions, 1,000 vocabulary candidates, 229,284 linguistic records, 178 media transcripts, and nine mock profiles are restored; no content is independently approved. External open data downloads are still not included because the original project did not acquire them.
- The previous v1.0.0 release guide, backup/recovery tooling and update scripts remain available after installation. This compact installer is for fresh installs only; don't point it at an existing user database. Use the original migration and backup instructions for user data.
