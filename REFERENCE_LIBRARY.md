# EnglishPro 2.4.0 — Reference Library

Additive update to the supplied v2.3.0 website. Open **Workspace → Reference library** after signing in to draft preview. The original course, dictionary, exam, account and progress modules remain present.

## Content
561 original bilingual draft entries across 19 tables: regular verbs (100), irregular verbs (114), verb-form usage (11), personal/possessive pronouns (9), pronoun examples (14), nouns (44), personal phrases (33), adjectives (21), adverbs (21), prepositions (27), conjunctions/connectors (17), articles/quantifiers (18), tense patterns (12), auxiliaries/modals (19), questions/sentence patterns (19), phrasal verbs (25), collocations (20), word families (20), academic/scholarship phrases (17).

## Features
- Select one category or all categories. Search across the displayed category by English or Indonesian terms, examples or forms.
- 25 entries per page; wide tables scroll inside their own container on smaller screens.
- Recall mode hides designated answer columns. Reveal individual rows and mark entries as memorized. Filter by memorized/unmemorized status. Marks are self-reported and stored per account in this browser's local storage; clearing storage or using another device loses access to these marks. They do not affect course or official exam scores.
- Authenticated read-only `/api/reference`, available only in preview, with draft status. No new package requirements, cloud service or database migration. The module does not require separate audio files.

## Upgrade an existing installation
Back up `runtime/` and `output/content.sqlite` first. Stop the server. Copy **only** `englishpro/app.py`, `englishpro/reference.py`, `englishpro/reference_data.py`, `englishpro/web/index.html`, `englishpro/web/assets/app.js`, `englishpro/web/assets/app.css`, and `englishpro/web/assets/reference.js` from this release into the corresponding paths in the installed folder. Do not replace `data/`, `runtime/`, or `output/`. Restart using the same preview command as before: `python run_app.py --preview` (or `run_app.bat` on Windows). For a fresh install, extract into a new directory and follow the baseline README installation steps.

## Verification
- `python -m unittest discover -s tests -p test_reference.py -v` (after restoring sources): two tests passed with an isolated minimal content DB and real app authentication/preview gate.
- `node --check` passed for app.js and reference.js.
- Chromium live acceptance script is included (`python scripts/reference_browser.py`), but this environment blocked localhost navigation (ERR_BLOCKED_BY_ADMINISTRATOR). Browser desktop/mobile behavior and full legacy regression suite are not verified in this run.
- Original learning content still requires independent rights/pedagogy review before public approved-mode release. The reference tables are not an exhaustive dictionary and have not been independently reviewed.
