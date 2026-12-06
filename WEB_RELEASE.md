# v1.5.0 Web Edition verification

Fresh reconstruction from the exact v1.5.0 Android kit source archive, in a separate folder using the local-index option. The application package (`englishpro/`) and compressed learning-source data are byte-identical to that baseline. Only setup scripts, documentation, ignore rules and screenshots were changed/added. No generated databases, account files, test fixture accounts, or WAV files are distributed. They are regenerated locally.

- Fresh reconstruction: passed; 229,284 linguistic rows, 1,445 learning objects, 178 listening/speaking WAVs (all byte-identical to the original eSpeak output), 1,021 pronunciation WAVs, 153,745 indexed word forms; SQLite quick_check ok.
- Rerun setup: passed, existing data reused; pronunciation manifest verified.
- Full regression: 179/179 Python tests passed; 54/54 offline Chromium UI workflows against real ASGI backend; 6/6 real loopback HTTP checks passed. See `docs/web-verification/`.
- 14 current-version screenshots compressed into WebP, embedded via relative paths in README. Test accounts only. Desktop screenshots downscaled; lesson screenshot cropped to first viewport. No production user data.
- Full WordNet download/import is not verified here: GitHub DNS lookup failed. Default installer requires official release SHA-256 and at least 100,000 defined entries; explicit `--local-index` option is a limited dictionary preview, not a replacement. The actual screenshot dictionary contains local forms and curated notes, not the imported WordNet definitions.
- Windows SAPI pronunciation build and macOS install are implemented but not executed on those operating systems. Full Windows installation and public deployment remain untested. Local-only website, no cloud deployment. Android kit is distributed separately and unchanged.
