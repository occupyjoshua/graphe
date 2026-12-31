# NOW — Graphe Status

- **Target:** Personal-use offline Bible study desktop app (and for pastor friends).
- **Host:** `omarchy` (laptop), `/home/joshy/Projects/occupy/graphe`
- **Milestone:** **Full Interactive Prototype Parity Complete & Verified (All 6 Real Offline Packs + 3 Workspace States + All 4 Overlays)**

## Completed & Verified
1. **All 6 Reproducible Offline Starter Packs (`pack-builder/build_starter_packs.py` -> `resources/*/pack.db`):**
   - `resources/bsb/` — Berean Standard Bible (`66` books, `1,189` chapters, `31,102` verses, `3,104` pericope headings, FTS5) — CC0 / Public Domain.
   - `resources/kjv/` — King James Version 1769 (`66` books, `1,189` chapters, `31,102` verses, FTS5) — Public Domain.
   - `resources/berean-interlinear/` — Berean Hebrew OT + Greek NT Reverse Interlinear (`443,625` aligned words, `13,876` Strong's lemmas, precomputed BSB translation frequency tables) — CC0 / Public Domain.
   - `resources/stepbible-lexicon/` — STEPBible `TBESG` + `TBESH` Concise Greek & Hebrew Lexicons (`19,570` entries) — CC BY 4.0.
   - `resources/tsk/` — Treasury of Scripture Knowledge / OpenBible Cross-References (`344,799` ranked links) — CC BY 4.0 / Public Domain.
   - `resources/jfb/` — Jamieson–Fausset–Brown Commentary (`19,464` verse-synced exposition entries) — Public Domain.
2. **Headless Blood `core/` Engine (`core/src/{canon,pack,user_db,library,core_tests}.blood`):**
   - Canonical 66-book Bible table, `BBCCCVVV` verse IDs, passage reference parser (all 75 golden JSON vectors + 900 `verify.property` trials), and Strong's query parser (`G3056`, `H7225`).
   - Multi-pack `Library` auto-discovery (`discover_packs`), pure-Blood `bsqlite` FTS5 search, TSK cross-ref resolver, Berean interlinear + STEPBible lexicon + frequency-filtered verse occurrence resolver, multi-pack parallel verse resolver (BSB + KJV + Greek/RTL Hebrew), JFB commentary resolver, and `user/notes.db` persistence for highlights and notes.
   - `blood check` (`ok`), `blood lint` (`0 lint findings`), `blood test` (`8 passed, 0 failed`).
3. **Full Prototype Native GPU App (`app-gui/src/{theme,inspector,overlays,main}.blood` -> `./graphe`):**
   - **3 Progressive Workspace States (`Focus | Inspector | Workbench`, `Ctrl+I`, `Ctrl+\`):** Focus Reader, Book + 38px Center Gutter Rail + Study Inspector, and 3-Pane Disciplined Workbench (`BSB | KJV Link Set A | Study Inspector`).
   - **All 6 Live Study Inspector Tabs:** `Greek` (polytonic Greek & RTL pointed Hebrew lemmas, Strong's + morph badge, STEPBible gloss, clickable BSB translation frequency bars, clickable reverse-interlinear word cards, clickable verse occurrences), `Refs` (344k TSK cross-refs with BSB previews), `Parallel` (BSB + KJV + SBLGNT/WLC), `Comm` (JFB exposition), `Notes` (`user/notes.db`), and `Search` (FTS5).
   - **All 4 Interactive Overlays:** `Ctrl+K`/`/` Command Palette (passages + Strong's + FTS5 + commands), `Ctrl+G` 66-Book Canonical Picker & Chapter Matrix (click `John 1 ▾`), `Ctrl+L` Offline BYOR Pack Library with live mount toggles & `manifest.toml` provenance (click `BSB`), and `AA` Typography & Theme Popover (`A−/A+`, verse numbers toggle, Noto/Liberation Serif toggle, Warm Obsidian / Archival Linen / Written in Blood themes).
   - **Inline Clickable English Words (`core/src/library.blood` -> `app-gui/src/main.blood`):** Every verse aligns its English words 1-to-1 to Berean Interlinear Strong's IDs in a single chapter query; words wrap via cached `View.measure_text`, tint antique brass on hover, and highlight all matching Strong's occurrences in rubric crimson when clicked—opening the exact Greek/Hebrew Word Study in place.
   - **Written in Blood Scriptorium Craft (`app-gui/src/theme.blood`):** Bundled SIL OFL fonts (`UnifrakturMaguntia-Book`, `CinzelDecorative-Bold`, `EBGaramond-Variable`) + GPU `ui.View.canvas` illuminated drop-cap cartouche with double crimson hairlines, corner filigree vines, and antique-brass diamonds.
   - Verified live on Hyprland across Greek Interlinear (`John 1:1` `G3056` with inline rubric `"Word"` pills), Hebrew RTL (`Gen 1:1` `H7225`), Written in Blood (`Heb 9:1` illuminated blackletter `9` + `αἷμα` `G129`), Archival Linen 3-Pane Workbench (`BSB + KJV + JFB`), 66-Book Picker, and 6-Pack Library.

## Next Polish / Future Milestones
- `.desktop` launcher entry + SVG/PNG app icon installation (`design/icons/graphe-icon-01-rubric-gamma-*.png`) for Omarchy's app launcher.
- BYOR importers (USFM / Markdown / Obsidian) & `app-tui/` terminal frontend sharing `core/`.

## Key Paths
- `core/src/{canon,pack,user_db,library,core_tests}.blood`
- `app-gui/src/{theme,inspector,overlays,main}.blood`
- `pack-builder/{build_starter_packs,build_bsb,verify_pack,canon}.py`
- `docs/{DESIGN_SYSTEM,PACK_SCHEMA}.md`
