# EnglishPro v2.1.0 — Grammar Foundations & Advanced Reference

Status: local preview; original teaching drafts, not a certified CEFR course. Baseline v2.0.0. The Android packaging remains based on v1.7.0 lossless media and database normalization.

## Scope and preservation

- 100 additional distinct grammar units, 166 grammar units in the structured course, organized into 14 chapters.
- 260 structured course units total, plus the 63 existing legacy materials = 323 listed lessons. The counts refer to lesson entries, not guaranteed unique concepts across both libraries.
- 100 new objective checks with feedback, 200 explained examples, 100 contrast/correction pairs, 300 explanatory steps, and 100 guided self-review tasks. Course objective checks: 307; legacy objective bank: 999; combined: 1,306 (excluding the separate 24 placement questions).
- Existing 160 course objects verified byte-equivalent at the logical object level, including IDs and revisions. Existing archive is SHA-256 identical. No deletion of audio, dictionary, exercises, or exam modes. No database rebuild needed for a website update. Existing progress remains revision-compatible.
- New lessons explicitly link to one suggested prerequisite, chapter metadata, and two or more external topic references. Grammar chapter filter applies to all 166 course grammar units.

## Chapter inventory

| Chapter | All structured grammar units | New units |
|---|---:|---:|
| Foundations and syntax | 10 | 8 |
| Nouns and word formation | 8 | 7 |
| Articles and determiners | 13 | 7 |
| Pronouns and reference | 11 | 7 |
| Adjectives and adverbs | 10 | 7 |
| Agreement, negation and questions | 13 | 7 |
| Tense and aspect | 18 | 8 |
| Future and modality | 15 | 7 |
| Verb patterns and complements | 11 | 7 |
| Nonfinite forms and voice | 10 | 7 |
| Clauses and sentence combining | 14 | 8 |
| Conditionals and information structure | 15 | 7 |
| Prepositions and discourse | 9 | 6 |
| Mechanics, register and editing | 9 | 7 |

## Instructional levels

Pre-A1: 2, A1: 10, A2: 20, B1: 27, B2: 29, C1: 9, C2: 3. These are authored teaching levels; no CEFR psychometric validation.

## Research and provenance

Reviewed topic indices and reference descriptions on 10 December 2026. Sources are used to identify topics, conventional terminology, distinctions, and coverage; no third-party lessons, examples, images, or exercise banks are copied or bundled. EnglishPro explanations, example sentences and checks are authored for this expansion. Source links are reference links only, not evidence of permission to redistribute. Purdue OWL explicitly reserves reproduction rights. No claim of endorsement.

- British Council LearnEnglish: https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference — foundational categories, determiners, pronouns, verbs and levels.
- Cambridge English Grammar Today: https://dictionary.cambridge.org/grammar/british-grammar/ — word and phrase classes, clauses, complements, focus, dialect and register. Reference search results accessible; one index URL could not be opened directly.
- Perfect English Grammar: https://www.perfect-english-grammar.com/grammar-explanations.html — tense/aspect contrasts, modal/conditional constructions and verb patterns.
- EnglishPage: https://englishpage.com/grammar/index.html — tense/aspect, irregular forms, prepositions and patterns.
- Purdue OWL: https://owl.purdue.edu/owl/general_writing/grammar/index.html — grammar, editing and punctuation topics.
- EnglishGrammar.org: https://www.englishgrammar.org/rules/ — coverage checklist for word classes, verb forms and mechanics.

## Verification

- 193/193 Python regression tests passed after reconstructing missing preview export fixtures. New API test exercised all 100 units with correct and incorrect submissions, checked keys hidden before submission, feedback, prerequisites and progress.
- 15/15 Chromium course browser checks passed, including chapter filtering, new content, references and widths 320/390/768/1440. This is browser testing using the real ASGI backend on Linux, not physical Android testing.
- Android signing and web asset update: 8/8 host unit tests passed. Android Colab preserves mandatory complete WordNet, pure Python Pydantic 1 port, and build checks.
- First regression attempt had five missing fixture errors; copied the matching baseline restored preview/approved outputs and reran the entire suite successfully. No tests disabled.

## Limitations

The grammar curriculum is substantially wider, not exhaustive; new units are mostly concise and have one objective check each. Advanced linguistics, detailed construction-specific exceptions, larger assessment banks, full independent linguistic review, full WordNet import and real Android APK/device acceptance remain unverified. The entire prior curriculum audit target outside grammar is not met. Source examples and practice are not official exam material. Android size must be measured on a real device after complete WordNet import.

## Android local payload preparation

Completed successfully with the local-only dictionary fixture. 1,199 logical WAV references verified PCM-equivalent, 1,179 unique FLAC assets, normalized database 110,522,368 bytes. ZIP payload 45,780,003 bytes, extracted files 112,357,495 bytes, FLAC 70,224,229 bytes; combined 228,361,727 bytes, before Python module bytecode, Android runtime, complete WordNet and user/device overhead. This is not a compiled APK. Actual Android runtime tests with the pinned Pydantic 1 environment are mandatory in Colab and were not run here.
