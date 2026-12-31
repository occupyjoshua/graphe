# NOW — Graphe Status

- **Target:** Personal-use offline Bible study desktop app (and for pastor friends).
- **Host:** `omarchy` (laptop), `/home/joshy/Projects/occupy/graphe`
- **Milestone:** **Two-Pass AAA Visual Craft & Study Usability Upgrade Complete & Verified**

## Current State (Verified)
1. **Offline Resource Packs (`pack-builder/` -> `resources/*/pack.db`):**
   - `resources/bsb/` (12.5 MB): 66 books, 1,189 chapters, 31,102 verses, 3,104 pericope headings (HTML entities unescaped), 6,085 USFM paragraph starts, 8,908 poetry verses, 4,270 translation footnotes, FTS5 (`verify_pack.py --require-complete` passed).
   - `resources/kjv/` (12.8 MB): 66 books, 1,189 chapters, 31,102 verses, FTS5 (`verify_pack.py --require-complete` passed; Psalm 119 acrostics cleaned to keep LTR shaping).
   - `resources/berean-interlinear/` (66.8 MB): 443,625 OT Hebrew + NT Greek aligned words, 13,876 Strong's lemmas, BSB frequency tables.
   - `resources/stepbible-lexicon/` (5.0 MB): 19,570 Greek & Hebrew lexicon entries (searchable by Strong's ID and normalized transliteration such as `logos`, `agape`, `chesed`).
   - `resources/tsk/` (12.9 MB): 344,799 ranked cross-references.
   - `resources/jfb/` (12.9 MB): 19,464 Jamieson–Fausset–Brown commentary entries.
   - Python tests: `python3 -m unittest discover -s pack-builder/tests -v` (`12/12 OK`).
2. **Core Engine (`core/src/{canon,pack,user_db,library,core_tests}.blood`):**
   - `blood check` (`ok`), `blood lint` (`0 lint findings`), `blood test` (`9/9 passed`).
   - Persists full `workspace_state` (last book/chapter/verse, theme, layout, font size, verse numbers, prose face, primary/secondary Bible packs, unmounted pack IDs), multi-line verse-range notes + `notes_fts`, highlights (filterable by color), and bookmarks in `user/notes.db`.
   - Reports real pack file sizes (`MB`) and supports paginated word-study occurrences (`has_more_occ`) and multi-pack commentary loading.
3. **Native GPU App (`app-gui/src/{theme,inspector,overlays,main}.blood` -> `./graphe`):**
   - **Bundled OFL Fonts (`resources/fonts/`):** `Literata` (default Scripture prose), `EB Garamond` (`AA` selectable + Written in Blood prose & classical initial), `Inter` (UI chrome), `JetBrains Mono` (Strong's/refs/keycaps).
   - **AAA Visual Craft:** Alpha-blended 24–30% borders, subtle bottom hairline underline on anchored verses (2px left accent bar in Written in Blood & synced Workbench rows), crisp 1.5px `v.canvas` vector icons, real capsule toggle switches, fluid `v.grid` Fr-track BSB frequency bars, sentence-boundary STEPBible lexicon formatting with `"Show full entry"` toggle, scrubbed clean editorial copy.
   - **Study & Navigation Capabilities:**
     - Native `v.list` scroll-to-verse & Link Set A scroll sync (e.g. `Psalm 119:105` lands directly on v105 in both Pane 1 and Pane 2).
     - Inline clickable English words aligned to Strong's lemmas with soft rubric tint.
     - Switchable Primary & Workbench Pane 2 Bible translations (via top `[BSB]` badge popover or Pack Library).
     - Real multi-line note editor (`Enter` newline, `Ctrl+Enter` save, verse-range stepper) + `Saved` Bookmarks & Highlights browser (color-filterable) + `Ctrl+B` bookmarking.
     - Keyboard-first `Ctrl+K` Command Palette (`↑`/`↓` + `Enter`, workspace actions/themes/layouts, passage jump, Strong's, transliteration search, `notes_fts`, FTS5) and `Ctrl+G` Book Picker (`↑`/`↓` + `Ctrl+Left/Right` + `Enter`).
     - USFM paragraph spacing, poetry indentation, inline translation footnotes (`†`), wide-window (`>= 1320pt`) Focus-mode outer marginalia ticks, dynamic `"Hebrew"`/`"Greek"` Inspector tab label, `"Load more occurrences"`, Pack Library `Rescan` & `+ Import Pack Folder`.
   - **Desktop Launcher:** Installed `~/.local/share/applications/graphe.desktop` and hicolor PNG/SVG icons (`packaging/graphe.desktop`).

## Known `pkg/ui` v0.0.26 Engine Limits
- **No inline rich-text span / float drop-cap primitive:** `Kind.Text` renders one uniform font/color/direction run; Scripture prose uses per-verse containers with `View.measure_text` word-run line packing rather than true flowing multi-verse inline paragraphs around a floated drop-cap.
- **`v.scroll` has no programmatic `scroll_to` API in `ui.app.Runner`:** Reader and Parallel panes use `v.list` (`ui.ListAt` anchor + `top`) with `v.on_input` wheel handling to achieve exact scroll-to-verse and Link Set A sync.
- **`v.field` / `v.text_field` are single-line only, and `v.editor` (`SharedDocument`) is not routed by `ui.app.Runner`:** Multi-line note editing is implemented natively via `v.on_input` (`Text`, `Key`, `Focus`, `Blur`) with UTF-8 safe caret handling (no click-to-place-caret inside wrapped lines or text drag-selection yet).
- **Mixed-BiDi shaping in `text_box`:** A leading Hebrew character (e.g. Psalm 119 acrostic letter) inside an English string triggers RTL shaping on the run even with `Direction.LeftToRight`; KJV Psalm 119 strips leading raw Hebrew glyphs while keeping Latin acrostic stanza labels (`NUN.`, etc.).

## Next Step
- Optional: add a second public-domain commentary pack (e.g. Matthew Henry Concise) or build the shared-core `app-tui/` terminal frontend.

## Key Paths
- `core/src/{canon,pack,user_db,library,core_tests}.blood`
- `app-gui/src/{theme,inspector,overlays,main}.blood`
- `pack-builder/{build_starter_packs,build_bsb,verify_pack,canon,schema.sql}`
- `packaging/graphe.desktop`
- `docs/{DESIGN_SYSTEM,PACK_SCHEMA}.md`
