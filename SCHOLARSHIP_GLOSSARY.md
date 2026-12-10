# EnglishPro v2.2.0 — Scholarship Preparation & Contextual Glossary

**Status: local preview, not a certified exam or complete scholarship academy.**

## Implemented
- Added 36 original teaching units, 58 objective practice questions with explanations, 30 academic vocabulary teaching entries, 6 reading passages, 9 device-TTS scripts and 16 guided writing/speaking/application exercises. Includes all 12 named TOEFL iBT 2026 task families as formative teaching tasks, not authentic official forms. IELTS academic reading, listening, writing and speaking strategies and scholarship SOP, interview and proposal exercises are included.
- 296 structured course lessons + 63 legacy lessons = 359 lesson entries (overlap of topics possible). 1364 objective exercises overall, excluding the 24 placement items. All 260 old course records, revisions and IDs are byte-for-byte equal at the logical JSON level.
- A contextual mini-dictionary appears at the bottom of course and legacy lessons. Uses 293 original concise Indonesian definitions with matching aliases, plus contextual lexical entries already present in the lesson. Only explanatory prose and existing vocabulary teaching cards are searched, never hidden quiz keys. Matching is rule-based, not a guarantee that every technical term has been captured or that each sense is perfectly disambiguated. A jump button and disclosure keep long lessons navigable. Existing lesson revisions and user progress unchanged.
- Scholarship goal panel reads the user's preferred exam, placement evidence, prerequisites, actual attempt records and best practice results. Official score estimate explicitly null. Completion measures correct formative answers, not language mastery or probability of scholarship admission. Writing/speaking checklists are self-review, not official band estimates.
- New audio uses offline device TTS if available. Android bridge length increased within TextToSpeech input limit; no bundled new WAV/FLAC assets. Existing normalized SQLite, FLAC deduplication, direct APK playback, single-ABI defaults, Android 7+, account migration and signing retained. New storage footprint not measured on a device.

## References (accessed 2026-12-10)
- ETS, TOEFL iBT updated format: https://www.ets.org/toefl/test-takers/ibt/about/content.html?version=after-jan-2026
- IELTS Academic: https://www.ielts.org/take-a-test/test-types/ielts-academic-test
- IELTS Writing format: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing
- IELTS Speaking format: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking
- IELTS score interpretation: https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail
Original teaching material, not copied exam questions. These sources inform task scope, not empirical validation.

## Verification
197 Python tests, 20 Chromium course/UI checks, 5 signing/configuration and 3 web asset update checks passed on host. API verified each of 296 course lessons and 63 legacy lessons has a glossary; new units tested with both correct and incorrect choices. Long TTS string delivery tested with mocked Android bridge, not a physical native engine. Local dictionary forms only, 153,745 forms; full WordNet still required by production build. APK compilation, SDK validation and physical device benchmark not performed.

## Remaining gaps
The previous 670-lesson, 12,000-question, 10,000–30,000 curated vocabulary, independent mock form and real multi-speaker audio targets remain unfulfilled. No independent linguistic review, calibrated IELTS or TOEFL score prediction, genuine adaptive TOEFL simulation, productive-skill rating, outcome study or scholarship guarantee. This release advances the goal; it does not establish exam readiness or predict scores.

## Inventory of new units
- sch-001 · Vocabulary · Research methods: evidence and measurement
- sch-002 · Vocabulary · Argumentation: concessions and counterclaims
- sch-003 · Vocabulary · Academic data and trends
- sch-004 · Reading · Extended reading: cooling the city
- sch-005 · Reading · Extended reading: university access and retention
- sch-006 · Listening · Academic talk: distinguishing findings and hypotheses
- sch-007 · Listening · Campus conversation: resolving a scheduling conflict
- sch-008 · Writing · IELTS Task 2: develop a defensible position
- sch-009 · Writing · IELTS Task 1: describe a table without inventing causes
- sch-010 · Writing · IELTS Task 2: revise a weak paragraph
- sch-011 · Speaking · IELTS Speaking: extend an answer without memorizing
- sch-012 · Speaking · Academic discussion: explain and challenge politely
- sch-013 · TOEFL · Complete the Words: morphology and context
- sch-014 · TOEFL · Read in Daily Life: campus notices
- sch-015 · TOEFL · Read an Academic Passage: causal reasoning
- sch-016 · TOEFL · Listen and Choose a Response: pragmatic meaning
- sch-017 · TOEFL · Listen to an Announcement: changed arrangements
- sch-018 · TOEFL · Listen to a Conversation: infer the next action
- sch-019 · TOEFL · Listen to an Academic Talk: structure and examples
- sch-020 · TOEFL · Build a Sentence: word order and complements
- sch-021 · TOEFL · Write an Email: clear purpose and request
- sch-022 · TOEFL · Write for an Academic Discussion: extend the debate
- sch-023 · TOEFL · Listen and Repeat: intelligible speech
- sch-024 · TOEFL · Take an Interview: answer with relevant detail
- sch-025 · Scholarship · Statement of purpose: fit and evidence
- sch-026 · Scholarship · Interview: evidence-based personal answers
- sch-027 · Scholarship · Research proposal: question, method and feasibility
- sch-028 · IELTS · Academic Reading: True, False and Not Given
- sch-029 · IELTS · Academic Reading: matching headings and paragraph purpose
- sch-030 · IELTS · Academic Reading: matching information and summaries
- sch-031 · IELTS · Listening: form completion and corrections
- sch-032 · IELTS · Listening: map and route language
- sch-033 · IELTS · Academic Writing Task 1: compare stages in a process
- sch-034 · IELTS · Academic Writing Task 2: discuss both views and give an opinion
- sch-035 · IELTS · Speaking Part 2: organize a sustained response
- sch-036 · IELTS · Speaking Part 3: abstract reasoning and qualification
