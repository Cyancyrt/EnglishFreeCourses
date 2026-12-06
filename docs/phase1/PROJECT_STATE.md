# EnglishPro v0.2.0 — Phase 1 handoff (2026-12-06)

**Local engineering scope complete; development-ready, NOT production-ready. External acquisition and independent review gates remain open.** Proceed to Phase 2 using explicit draft preview, rather than scheduling another Phase 1 execution. Original eight-phase roadmap is unchanged.

## Measured release results
- All 229,284 baseline raw records retained unchanged: CMUdict 135,166, TextBlob POS 94,118. Both reimported from bundled local files. Not internet scraping. Full SQL set comparison: zero changed/missing/new raw records.
- All 41 original draft IDs retained; one ambiguous grammar question corrected and three existing listening scripts now have synthetic audio. Added 382 original learning objects. Total 423: 30 lessons, 30 reading passages, 303 objective questions, 30 writing/speaking prompts, 30 listening transcripts. All pending review. 270 questions are direct-recall template variants, not 270 independently authored exam-quality questions. No full mock tests or calibrated difficulty.
- 1,000 candidate word forms: 155 previous manual candidates + 845 selected by local frequency/POS/pronunciation heuristic. No validated CEFR or pedagogical suitability claim. 999 with pronunciation; 998 with POS.
- 30 actual eSpeak-generated WAV files, validated by SHA-256 and WAV reader. Synthetic speech, not official exam audio or scraped recordings. Requires independent audio quality/rights review; engine notice included.
- 41 automated tests passed (19 baseline + 22 new); includes local database checks, regression, fixtures for external parsers, rights and pedagogical gate, review survival/revocation and stale dependencies, malicious XML entity rejection, media verification and export separation. No live remote parser validation. Review events table remains empty; 0 approved raw or drafts.
- All 8 remote export attempts failed DNS. No real external dataset downloaded; local import and mixed-rights manifest available. No VOA/Gutenberg/LibriVox/OER items acquired. Detailed acquisition reports preserved in output/.

## Acceptance gates
| Gate | Result |
|---|---|
| Preserve baseline, reproducible local data, normalized catalog | PASS |
| Implement validated acquisition/import, source metadata and checksum | PASS locally / remote integration unverified |
| Item-level local import and independent rights/pedagogy decisions | PASS fixture |
| Draft MVP volume (1,000 words, 30 lessons, 300 questions, 30 prompts, 30 audio) | PASS volume only |
| Database integrity, regression, export separation | PASS |
| External open-data download and live schema verification | BLOCKED (DNS) |
| Independent educational and item-level rights clearance | PENDING (not performed) |
| Production approval | NOT MET |

## Phase 2 instructions
Use current codebase, output/content.sqlite, and PORTING_GUIDE.md. `python export_app.py --preview` is explicitly development-only. `python export_app.py` is approved-only (0 items). Keep private answers/transcripts server-side. Do not expose the database or entire project directory as static web root. Implement authentication/authorization and actual application modules in Phase 2. Retain all rights notices, review history, and separate raw data from learner data. Re-export after every review or revocation. External data can be imported in parallel with later phases when network/rights review is available; do not call Phase 1 production-complete.
