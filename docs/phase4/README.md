# EnglishPro v0.4.0 — Learning & Question Engine
Local web application for TOEFL, IELTS, TOEIC development. Not an official examination platform. Phase 1 data is retained; all 489 objects are still draft, and 1,000 words are uncalibrated candidates. Only approved data is served in approved mode (zero in release).

## Quick start (Windows)
1. Extract the entire ZIP. Install Python 3.11–3.13 (3.13.5 tested).
2. Double-click `install_app.bat` (requires internet or local dependency wheels), or run `python -m pip install -r requirements.txt`.
3. Double-click `run_app.bat`, which explicitly starts **development preview**, or run `python run_app.py --preview`.
4. Open http://127.0.0.1:8000 in your browser; select Create account and register your own username/password (12+ characters). No default account. Leave terminal open. Stop with Ctrl+C.

Linux/macOS use the equivalent commands in Terminal. Change port using `python run_app.py --preview --port 8001`. No Node.js or npm required. The application does not need Internet after Python dependencies are installed. The launcher binds only to loopback. The approved-only mode is `python run_app.py` (no flag): registration is paused until content is approved; existing authorized accounts can sign in.

## Administrator and reviewers
Run `python run_app.py --create-admin --username admin` from the project root; enter and repeat a strong password interactively. Start app and sign in as admin. User management creates or changes accounts; admin cannot review either dimension directly. Create two distinct users with rights_reviewer and pedagogy_reviewer roles; sign in separately to review actual evidence in Content review. Do not approve drafts without genuine rights and educator review. Reviewer decisions immediately affect approved catalog, and do not update old JSON export files automatically. Keep both DBs backed up; runtime/app.sqlite stores actual accounts and activity. Never distribute that file or expose output/data as a web directory.

## Tests
`python -m unittest discover -s tests -v` (81 passed in release; requires installed dependencies). `python scripts/browser_live.py` optionally runs real localhost browser test with Playwright installed and Chromium available. Install `python -m pip install playwright` and `python -m playwright install chromium` or set CHROMIUM_PATH. Tests use isolated fixture accounts. `python scripts/browser_smoke.py` instead tests Chromium offline via ASGI bridge, not network; screenshots in output/browser. TestClient verifies media range independently. Live browser navigation was blocked by environment; see TEST_RESULTS.md.

## Phase 1 tools
Original source code, data, audio, exports and licensing retained. See docs/phase1/README.md, OPEN_ITEM_IMPORT.md and PORTING_GUIDE.md. Stop app before collecting or rebuilding. `run_collection.bat` attempts registered external imports; all eight previously failed DNS, not reattempted in Phase 2. `python port_data.py`, `python export_app.py --preview`, `python export_app.py` regenerate catalog/exports, not auto-approve. The web app reads live views, not stale exported JSON.

See PROJECT_STATE.md for gates and limitations, ARCHITECTURE.md for APIs and security, MODULE_BLUEPRINT.md for original 8-phase roadmap.

## Phase 3 learning and authoring
Use **Learning paths** for 12 units and six skills; choose Practise, save a valid response, submit for formative feedback, or resume via Practice history. New exercises support MCQ, cloze, reorder, matching, true/false/not stated, short answer, essay and speaking. Writing/speaking use self-review; recording is optional, local to the tab, and not uploaded. Actual device playback is unverified. All content remains draft until independent review. Admin Content studio supports structured templates, author-input MCQ generator, edit/archive, and revision history.

Existing Phase 2 users: stop app, back up both databases and any user data, copy your actual databases into the new project (do not overwrite backups), then run `python upgrade_phase3.py` before launching. The bundled release DB needs no migration beyond automatic account schema setup. Old data files and original pipeline retained. For actual review status, regenerate exports after changes using `python export_app.py --preview` and `python export_app.py`. Do not replace an existing account database with a new empty one.

16 Chromium offline workflows passed, 81 automated tests passed. Direct browser HTTP and actual microphone capture not verified. See TEST_RESULTS.md and PROJECT_STATE.md.

## Phase 4 — TOEFL practice center (v0.5.0)
Use existing Windows `install_app.bat`, then `run_app.bat`; or `python -m pip install -r requirements.txt` then `python run_app.py --preview`. Visit http://127.0.0.1:8000 and register. Use **TOEFL practice center** in sidebar or from TOEFL pathway. Expand a section, start section drill or individual task, save complete responses (or navigate between questions), resume via history; timer runs even when away. Finish to see raw objective accuracy and explanations. Writing/speaking use notes and formative rubric, optional tab-local recording; no official grading. Audio may be replayed. Official counts and time are reference data; these are short fixed practice drills, not full test simulation. ITP levels share the original pilot bank. Content is draft and preview-only until independent approval.

Existing Phase 3 users: stop application, back up `runtime/app.sqlite`, `output/content.sqlite` and any custom media. Extract new bundle to separate directory. Copy backed-up database files and custom media to corresponding paths without replacing bundled seed assets. Run `python upgrade_phase4.py` (or explicit --content-db / --app-db paths). It installs missing Phase 3/4 seeds without reverting edits/archives and upgrades account DB to schema 3. Then regenerate exports (`python export_app.py --preview` and `python export_app.py`) if needed and launch. Bundled content database already includes all seeds, so fresh installation does not need upgrade. Do not overwrite user account DB with a new empty DB. 

Testing: `python -m unittest discover -s tests -v` (98 tests); optional `python scripts/browser_smoke.py` (Playwright + Chromium required, 21 workflows using offline ASGI bridge). `python scripts/browser_live.py` is optional actual localhost verification; blocked in authoring environment. No external datasets downloaded; independent review remains required before using approved mode. See PROJECT_STATE.md, TEST_RESULTS.md, ARCHITECTURE.md for limits.
