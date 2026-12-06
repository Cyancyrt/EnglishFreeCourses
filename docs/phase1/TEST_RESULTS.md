# Phase 1 test results
- Baseline v0.1.1: 19/19 passed in original bundle, rerun before changes.
- v0.2.0: 41/41 passed; 19 previous + 22 new, including 7 new release-snapshot tests and 15 governance/fixture tests. See test_results.txt for exact output.
- Actual dataset reimport: CMUdict 135,166; TextBlob POS 94,118; exact set comparison to baseline raw records, zero missing/changed/new. SQLite integrity ok; foreign-key violations 0.
- Actual generated media: 30 WAVs validated. Actual preview export: 423 draft objects, 303 private answers, 30 private transcripts, 1,000 candidates. Approved export zero.
- Remote: 0/8, DNS failures. Parser testing for remote datasets uses synthetic fixtures only. Mixed-rights import tested with synthetic manifest only. No claim of live network integration, independent pedagogical validation, full examination fidelity, penetration testing, or multi-user authorization.
