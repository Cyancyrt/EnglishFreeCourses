# Blueprint porting EnglishPro

## Keputusan desain
Web app responsif dengan React/TypeScript, FastAPI Python, PostgreSQL produksi, SQLite untuk prototipe offline, object storage untuk media. Bahasa UI Indonesia/Inggris, konten ujian berbahasa Inggris. Modular monolith dahulu; layanan worker terpisah hanya untuk akuisisi, audio, dan penilaian berat. Format ujian menjadi konfigurasi versi, bukan hardcoded UI. Semua skor adalah estimasi latihan, bukan sertifikasi resmi.

## Modul dan kontrak
| ID | Modul | Fungsi / dependensi | Kriteria selesai |
|---|---|---|---|
| M01 | Source registry & acquisition | sources.json, export adapters, per-item rights review, immutable raw snapshots | izin, sumber, versi, hash, log kegagalan; tidak ada akses berbayar |
| M02 | Data staging & QA | staging SQLite -> PostgreSQL; exact/near duplicates, text quality, profanity review | sumber NC/unknown dipisahkan; audit dan approval sebelum publish |
| M03 | Content library | lessons, vocabulary, glossary, sentence corpus, media | filter CEFR (manual/inferred dilabeli), skill, topic, provenance; search |
| M04 | Curriculum | shared foundation A1-C2, exam tracks, lesson prerequisites | peta pembelajaran grammar, reading, listening, writing, speaking |
| M05 | Item authoring | original questions, answer keys, rubric, distractors, human review | soal unik, satu jawaban untuk MCQ, evidence, license inheritance, status approved |
| M06 | Practice engine | MCQ, cloze, sentence reorder, matching, short answer, essay, recording | autosave, feedback, explanations, accessible media controls |
| M07 | TOEFL | ITP L1/L2 and iBT 2026 separate blueprints | grammar ITP; iBT academic/daily contexts, four skills; adaptive practice not certified |
| M08 | IELTS | Academic and General Training | shared listening/speaking; separate reading/writing; 4 skills |
| M09 | TOEIC | L&R seven parts plus separate S&W profile | workplace content, images/audio with cleared rights; timed simulation |
| M10 | Mock exam | test session, timed sections, randomized blueprint, immutable item revision | timer, resume policy, grading, raw score; versioned estimated scoring |
| M11 | Writing/Speaking | rubric-based writing, recorded answers, ASR optional, feedback | user consent, delete/export recording, human-calibrated rubric; no official score promise |
| M12 | Learning analytics | mastery by topic, error notebook, spaced repetition | history, weak-skill diagnostics, baseline non-ML mastery; adaptive model later |
| M13 | Admin & governance | content editor, moderation, rights audit, takedown | review roles, traceable revisions, remove source and derivatives |

## Model data produksi
- `sources`, `source_snapshots`, `license_policies`, `source_assets` (url, creator, attribution, rights evidence, hash, jurisdiction, approval).
- `lexemes`, `pronunciations`, `sentences`, `passages`, `media_assets`, `lessons`, `lesson_revisions`, `skills`, `curriculum_nodes`.
- `items`, `item_revisions`, `item_sources`, `choices`, `answer_keys`, `rubrics`, `item_reviews`, `exam_blueprints`, `exam_sections`, `blueprint_slots`.
- `users`, `practice_sessions`, `exam_attempts`, `responses`, `scores`, `skill_mastery`, `review_queue`, `audit_events`.
- Unique `source_id + external_id + revision`; content hash for exact duplicate; near-duplicate flagged for review rather than deleting blindly; preserve original source/license per asset. Store keys only server-side until submission. Include source deletion propagation via item_sources. Publishing requires source rights and content approval, both independent.

## API boundary (planned)
`GET /v1/tracks`, `/v1/lessons`, `/v1/lexemes`, `/v1/exams/blueprints`;
`POST /v1/practice/sessions`, `/v1/sessions/{id}/responses`, `/v1/sessions/{id}/submit`, `/v1/media/recordings`;
`GET /v1/me/mastery`, `/v1/me/history`;
`POST /v1/admin/imports`, `/v1/admin/items`, `/v1/admin/items/{id}/review`.

## Exam references (facts, not copied exam bank)
- iBT 2026: https://www.ets.org/toefl/test-takers/ibt/about/content..html (four skills; 1–6 scale, updated 21 Jan 2026; adaptivity; 0–120 comparison during transition).
- ITP: https://www.ets.org/toefl/itp/test-content.html (listening, structure/written expression, reading; optional speaking distinct).
- IELTS: https://ielts.org/take-a-test/test-types (Academic and General Training); https://www.ielts.org/take-a-test/test-types/ielts-academic-test
- TOEIC L&R: https://www.ets.org/toeic/about/listening-reading.html (separate S&W profile).

## Development phases (8 execution prompts)
1. **Data foundation:** run real exports, validate each parser against actual files, license ledger, normalize lexemes/sentences, manual import adapters, export DB. Gate: counts & checksums, 0 unknown/NC published, integration tests.
2. **App core:** backend/frontend, accounts, DB migrations, responsive dashboard, library, admin review. Gate: search and approved source content rendered end-to-end.
3. **Curriculum + item authoring:** foundation lessons, skill taxonomy, original question templates, validated answer keys, human review interface. Gate: at least 30 reviewed pilot questions per track; not just generated placeholders.
4. **Practice + TOEFL:** support ITP and iBT 2026 separate config, practice player, objective scoring, audio player. Gate: complete practice flows for each section supported.
5. **IELTS:** Academic/General profiles, matching, headings, T/F/NG, gap fill, writing prompts, speaking flow. Gate: distinct task variants and scoring rubric.
6. **TOEIC:** L&R seven parts, workplace dialogue, original images, S&W profiles, timed mode. Gate: all seven L&R part types exercised.
7. **Mock exams + analytics:** full-length blueprint coverage with enough approved items, estimated scores, writing/speaking feedback, SRS, diagnostics. Gate: reproducible score and session recovery; no claim of equivalence to official exams.
8. **Audit & release:** security, accessibility, performance, cross-device tests, licensing, evaluation, packaging. Gate: documented unresolved issues, tests, deployment steps and PROJECT_STATE.md.

## MVP content targets (not current dataset counts)
30 reviewed lessons, 1,000 curated vocabulary entries, 300 approved original objective items split across tracks, 30 writing/speaking prompts, 30 licensed listening clips. Full mock tests need enough distinct approved items per blueprint (TOEIC L&R alone 200 per complete form). Target pilot first; expand bank after psychometric and language-review calibration. Writing/speaking scoring requires validation against human ratings. Data source corpora are not official question banks.

## Phase 3 implementation note
Shared curriculum and typed practice are implemented in v0.4.0, with 12 units and 54 new exercises. Existing UI remains native JS, not React. The planned 30 independently reviewed pilot questions per track is still pending; 0 approved objects. Phase 4 can proceed in preview mode only. Full exam timing/scoring, adaptive engine and independently validated writing/speaking assessment remain future scope.

## Phase 4 implementation note
M07 is implemented locally as 4 versioned TOEFL profiles and 21 task families, with 59 short original exercises, 6 guides and 15 synthetic WAVs. Fixed practice banks and server-timed session flow are integrated with all earlier modules and governance. Full adaptive/equated tests, official scores and independent pedagogical validation are not provided. Proceed to M08 IELTS in Phase 5, then M09 TOEIC in Phase 6, M10–12 in Phase 7. Release gates remain.

## Phase 5 implementation note
M08 is implemented locally in v0.6.0 as two IELTS profiles, 38 configured task groups, 60 original practice exercises, seven study guides, seven text/visual stimuli and four synthetic clips. IELTS reference format verified at https://ielts.org/take-a-test/test-types/ielts-academic-test and https://ielts.org/take-a-test/test-types/ielts-general-training-test. Rubric criteria and official weighting reference: https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail. No bands are produced. Distinct reading/writing and shared listening/speaking are functional; short simplified practice banks, no official forms or independent review. M09 TOEIC is next; reuse shared timed practice and expand photo/visual assets appropriately. Full mock, intelligent learning and scoring calibration remain Phase 7.

## Phase 6 implementation note
M09 TOEIC integrated in v0.7.0: three profiles, 17 groups across seven L&R parts and eight S&W families; 62 original exercises, 8 guides, 12 passage/visual objects and 13 WAVs. Three workplace vector illustrations instead of authentic photos. M10–12 remain Phase 7: full mock engine, learning analytics and recommendation/adaptive review. Content quality and quantity, review, calibration, live devices and production readiness remain gates. ETS reference format URLs: https://www.ets.org/toeic/about/listening-reading.html and https://www.ets.org/toeic/about/speaking-writing.html.

## Phase 7 implementation note
M10–12 engineering handoff: nine fixed-count practice profiles, sequential mock orchestration, 520 new objective exercises and 5 speaking prompts, analytics, adaptive recommendations (rule-based), self-rated SRS, and formative text/reflection diagnostics. No authentic full test equivalence, independent review, calibrated official score, iBT adaptive routing or automated speech scoring. 147 Python tests and 39 Chromium offline workflows pass. Phase 8 is next; existing production gates remain open.

## Phase 8 status
All eight local engineering handoffs reached. Release v1.0.0 is local preview only. Remaining production gates are independent content/rights review, authentic/varied assessment items and media, calibration, adaptive iBT and subjective automated scoring if promised, dependency/security/deployment audits and physical device/Windows/browser verification. See PROJECT_STATE.md and RELEASE_GUIDE.md.
