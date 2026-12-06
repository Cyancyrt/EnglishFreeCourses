# EnglishPro v0.2.0 — Open Data Foundation
Python 3.10+ with SQLite JSON functions (standard library; Python 3.11+ recommended). Extract all files; run from project root. Bundled database and WAV files require no extra packages. This is a data foundation, not a runnable learner web application yet.

## Quick start
```
python -m unittest discover -s tests -v
python port_data.py
python export_app.py --preview
python export_app.py
python governance.py summary
```
Preview is explicitly pending/draft. Approved export is empty by design until independent rights and educational review. Do not serve the project root, database, or `server_private.json` to browsers. See PORTING_GUIDE.md. Windows: `run_phase1.bat` runs local rebuild/test/export; `run_collection.bat` attempts external imports.

## External official exports
```
python collect.py --download
python port_data.py
python export_app.py --preview
```
Download covers 8 registered exports only. DNS failed for all in this environment. If manually downloaded from the official source:
```
python collect.py --source englishcue_vocabulary --import-dir "C:\Users\YourName\Downloads"
python port_data.py
```
Filename and schema do not prove authenticity. Keep provenance and license evidence. Cached files are unverified; raw snapshots/checksum history support review. Do not bypass paywall, robots restrictions, or redirects. Remote integration is unverified. For rights-cleared individual resources see `OPEN_ITEM_IMPORT.md`.

## Review
```
python governance.py decide draft lesson-001 rights approved --reviewer "actual reviewer" --evidence "actual documented rights review"
python governance.py decide draft lesson-001 pedagogy approved --reviewer "actual educator" --evidence "actual documented content review"
```
Commands are examples only, not instructions to approve without review. CLI uses trusted local operator, not authenticated multi-user security. Reviewer/evidence are assertions, not proof. History persists across identical rebuilds. Changed content requires renewed review. Regenerate exports after decisions; old export files do not automatically revoke. Database and raw input are trusted local files. No direct SQL modification of content or decisions. Restrict access at OS level. No tamper-proof signing. Imported mixed-rights texts need individual license review including jurisdiction; no automatic clearance. Research-only sources are not collected or approved for production.

## Included content
229,284 raw local lexical rows, 1,000 candidate words, 423 original draft objects, 30 synthetic WAVs, acquisition logs, tests, and Phase 2 data contract. No official exam material. No CEFR calibration or human content approval. 270 template direct-recall questions; full exam fidelity comes later. TextBlob data and frequency selection provenance require review; notices are included. Use eSpeak only if regenerating WAVs (`python build_education.py`); optional TextBlob only if regenerating vocabulary (`python build_vocabulary.py`). Neither dependency required for normal use. Do not regenerate over human edits without backups. `data/draft_items_v011.json` is the generation baseline.

Read PROJECT_STATE.md, CHANGELOG.md, PORTING_GUIDE.md, MODULE_BLUEPRINT.md, TEST_RESULTS.md, and output/final_audit.json for handoff. See licenses/ and sources.json for attribution. Data status is local development-ready, not production-complete.
