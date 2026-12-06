# Web Reader v1.5.2

A web-only presentation upgrade on the exact v1.5.0 core. All source data, 63 built-in learning guides, existing exam and vocabulary logic, database schema and Android release remain unchanged. This update does not certify or rewrite the teaching material.

## Changes

- Desktop lesson outline at 1250px and above, with section jump and keyboard focus; does not modify route history or discard Quick Check input.
- Responsive editorial typography, paired examples/explanations, clearer pattern grid and application prose, before/after cards and full-width narrow-screen layout. Desktop vocabulary and dictionary have larger definitions and more readable examples.
- Versioned asset URLs prevent stale CSS/JS for the new index. Preview-only guides still require the existing matching built-in lesson payload and preview mode. Custom or edited materials and approved mode intentionally use their original content.
- README uses 16 actual Chromium screenshots converted to palette PNG. Minor color quantization is possible.

## Updating an existing installation

Stop the local server first. Back up the project. Extract the reader patch into the existing website root (where `run_app.bat` is) and overwrite only the supplied files. Do not delete `runtime`, `output`, generated files, or your existing `.venv`. Run `run_app.bat`, open the usual URL and hard-refresh (Ctrl+F5). No database rebuild, dependency reinstall or WordNet download is required by this UI-only update. If using a fresh full ZIP, follow the README installer instructions instead.

## Evidence

- 179/179 Python regression tests passed.
- 54/54 existing Chromium workflows passed, plus 7 focused reader checks, including section jump, preservation of self-check text, and 9 viewport widths (320–1920 px).
- 6/6 real loopback HTTP checks and versioned asset serving passed.
- Tests used Linux and real Chromium with the ASGI bridge, with local-only dictionary data. Full WordNet import, physical Android WebView and Windows deployment were not revalidated here. No Android build is produced by this web-only update.

## Evidence files

`docs/web-reader/` contains the current regression logs and browser check results. Previous reports are historical.
