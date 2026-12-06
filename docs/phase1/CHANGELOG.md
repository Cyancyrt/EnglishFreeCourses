# Changelog
## 0.1.1 — Phase 1 continuation
- Retain v0.1.0 pronunciation CSV, raw CMUdict and baseline report.
- Add TextBlob POS raw lexicon, parser and source notices.
- Validate documented EnglishCue CSV headers and required key fields; reject duplicate headers and conflicting record IDs; enable SQLite foreign keys. Preserve source attribution at dataset page level.
- Add manual official-download import directory; preserve raw files/checksums; all remote attempts remain failed due to DNS.
- Add indexed normalized learning catalog, quality flags, explicit review gating and starter word selection.
- Add separately labeled original draft content to support subsequent app module implementation.
- Add 13 new tests (7 fixture/unit and 6 actual database checks), 19 total passing.

## 0.2.0 — Phase 1 engineering handoff
- Reimport both local sources; preserve raw record contents and IDs exactly. Add acquisition history and staged remote/manual refresh, checksum snapshots, decompression/record limits and XML entity rejection.
- Append-only local review event history by versioned fingerprint with separate rights and pedagogy decisions; preserve approvals across unchanged rebuilds, invalidate changed content/metadata/stimulus dependencies, reject restricted raw licenses. Old `status` fields are not authority.
- Add operator-supplied mixed-rights text/WAV import with source and rights evidence; separate media attribution and hash.
- Expand original draft content to 423 objects, candidate vocabulary to 1,000, and generate 30 synthetic WAVs. Correct ambiguous baseline grammar item. Preserve old source and draft snapshots.
- Add approved-only and explicitly draft-only development export with server-private answers/transcripts and media verification. No frontend or production authentication in this phase.
- 41 tests pass; external attempts still fail DNS; zero approved content. See final audit and state.
