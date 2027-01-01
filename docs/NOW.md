# NOW — Graphe Status

- **Target:** Offline Bible study desktop app.
- **Milestone:** **v0.2.0 Public Launch Ready (Windows, macOS, Linux + Landing Site)**

## Current State (Verified)
1. **Offline Resource Packs (`pack-builder/` -> `resources/*/pack.db`, 28 local packs):**
   - **Bibles (8):**
     - `resources/bsb/` (12.5 MB): Berean Standard Bible — 66 books, 31,102 verses, headings/paragraphs/poetry/footnotes, FTS5 (`--require-complete` passed).
     - `resources/web/` (12.6 MB): World English Bible (Public Domain / eBible.org USFM) — 66 books, 31,098 verses, headings/paragraphs/poetry/footnotes, FTS5 (`--require-complete` passed).
     - `resources/asv/` (12.9 MB): American Standard Version 1901 (Public Domain / eBible.org USFM) — 66 books, 31,086 verses, FTS5 (`--require-complete` passed).
     - `resources/lsv/` (12.8 MB): Literal Standard Version (CC BY-SA 4.0 / eBible.org USFM) — 66 books, 31,104 verses, FTS5 (`--require-complete` passed).
     - `resources/kjv/` (12.8 MB): King James Version 1769 — 66 books, 31,102 verses, FTS5 (`--require-complete` passed).
     - `resources/sblgnt/` (4.7 MB): SBL Greek New Testament (CC BY 4.0 / Faithlife) — 27 NT books, 7,927 verses, clickable Strong's alignment with punctuation-stripped fallback.
     - `resources/gnt/` (4.7 MB): Nestle 1904 Greek New Testament — 27 NT books, 7,941 verses, Strong's aligned.
     - `resources/wlc/` (15.0 MB): Westminster Leningrad Codex Hebrew & Aramaic OT — 39 OT books, 23,144 verses, RTL pointed Hebrew, Strong's aligned.
   - **Languages & Cross-References (3):**
     - `resources/berean-interlinear/` (66.8 MB): 443,625 OT Hebrew + NT Greek aligned words, 13,876 Strong's lemmas, BSB frequency tables.
     - `resources/stepbible-lexicon/` (5.0 MB): 19,570 Greek & Hebrew lexicon entries.
     - `resources/tsk/` (12.9 MB): 344,799 ranked cross-references.
   - **Commentaries & Study Notes (14):**
     - `resources/tyndale-notes/` (5.7 MB): 15,169 Tyndale Open Study Notes entries (CC BY-SA 4.0 / HelloAO).
     - `resources/calvin/` (50.4 MB): 7,332 John Calvin entries; `resources/chrysostom/` (19.2 MB): 11,451 Chrysostom homilies; `resources/church-fathers/` (113.0 MB): 69,959 Early Church Fathers catena entries; `resources/aquinas/` (17.7 MB): 9,476 St. Thomas Aquinas entries; `resources/theophylact/` (5.8 MB): 6,355 Theophylact of Ohrid entries.
     - `resources/keil-delitzsch/` (24.8 MB): 6,515 Keil & Delitzsch OT entries; `resources/matthew-henry/` (32.8 MB): 4,124 Matthew Henry entries; `resources/john-gill/` (56.3 MB): 29,707 John Gill entries; `resources/adam-clarke/` (14.7 MB): 13,318 Adam Clarke entries; `resources/barnes/` (17.5 MB): 7,431 Albert Barnes NT entries; `resources/geneva/` (5.6 MB): 14,680 Geneva Bible (1599) study notes; `resources/spurgeon-psalms/` (8.9 MB): 2,662 Spurgeon *Treasury of David* entries; `resources/jfb/` (12.9 MB): 19,464 Jamieson–Fausset–Brown entries.
   - **Topical Indexes & Bible Dictionaries (`kind = "dictionary"`, 3):**
     - `resources/tyndale-dict/` (28.9 MB): 5,914 Tyndale Open Bible Dictionary articles, 45,580 verse links (CC BY-SA 4.0 / BibleAquifer).
     - `resources/eastons-dict/` (10.7 MB): 3,962 Easton's Bible Dictionary articles, 22,900 verse links (Public Domain).
     - `resources/naves-topical/` (10.0 MB): 5,319 Nave's Topical Bible outlines, 68,595 verse links (Public Domain).
   - Python tests: `python3 -m unittest discover -s pack-builder/tests -v` (`12/12 OK`).
2. **Core Engine (`core/src/{canon,pack,user_db,library,core_tests}.blood`):**
   - `blood check` (`ok`), `blood lint` (`0 lint findings`), `blood test` (`15/15 passed`), `graphe_core.version() == "0.2.0"`, default first-launch theme `linen`.
   - Study data export & backup: `export_study_markdown(StudyExportSpec)` (notes, bookmarks, highlights -> Markdown) and `backup_user_db(db_path, out_path)`.
   - Persists full `workspace_state` (book/chapter/verse, active workspace, 1–3 column pane roles & split percentages, link-set flags, typography/spacing/measure/verse-layout/visual-filter toggles, enabled Inspector tabs, startup workspace, Bible & commentary priority order, custom 5-color highlight labels, citation copy format, Zen mode, unmounted packs), custom `saved_workspaces`, multi-line verse-range notes + `notes_fts`, highlights (filterable by color), and bookmarks in `user/notes.db`.
   - Reports real pack file sizes (`MB`), paginated word-study occurrences (`has_more_occ`), per-book usage distribution (`book_bars`), inflected scriptural forms (`form_counts`), prioritized Bible/commentary ordering, citation formatting, and multi-pack commentary loading (`pack_id` / `pack_short` tagging).
3. **Native GPU App (`app-gui/src/{theme,inspector,overlays,prefs,main}.blood` -> `./graphe`):**
   - **Bundled OFL Fonts (`resources/fonts/`):** `Literata` (default Scripture prose), `EB Garamond` (`AA` selectable + Written in Blood Easter egg prose & illuminated initial — unlocked by clicking `"blood"` / `G129` / `H1818` in Scripture or typing `written in blood` in `Ctrl+K`), `NotoSerifHebrew` (100% coverage of all 80 WLC Hebrew/nikkud/cantillation codepoints), `Inter` (UI chrome), `JetBrains Mono` (Strong's/refs/keycaps).
   - **Study & Navigation Capabilities:**
     - **Continuous Multi-Chapter Stream & Customizable Link Set A:** Seamless chapter-to-chapter and book-to-book `v.list` stream with zero-jump upward prepending, live top-bar chapter breadcrumbs, inline chapter hairline dividers + drop-caps, interactive `● A` Link Set popover (independent Pane 2 sync, Inspector pin, and Follow-Reader-Scroll Interlinear/study updates), laptop-brisk scroll speed (`2.2x`/`2.6x`, `Shift+wheel` `4.8x`/`5.5x`), `Up`/`Down` verse stepping across chapter boundaries, and exact Genesis 1:1 top clamping.
     - **Focus Mode & UI Craft:** Whole-verse prose clicking in Focus mode, non-modal floating `AA`/translation/Link popovers, unified double-hairline pane borders, click-through hover tooltips on all controls, and clean typographic Inspector headers without brass pill bubbles.
     - Inline clickable English words aligned to Strong's lemmas in **both** Pane 1 and Workbench Pane 2, plus in-place anchored translation dropdowns directly below each Workbench pane's own chevron.
     - **Word Study Usage Overview:** Searching a Greek/Hebrew word (`Ctrl+K` Strong's or transliteration) switches Section 2 from current-verse Interlinear to `Distribution by Book` (clickable book filter bars) + `Inflected Forms in Scripture`, with a `Usage | Verse` toggle.
     - **Commentary Hub:** Source filter chips wrapped 3 per row (`All`, `Calvin`, `Chrysostom`, `Fathers`, `Henry`, `JFB`), monospace source badges, clean ~520-byte excerpts with `"Read full commentary"` expand toggle, and `Ctrl+K` commentary commands (`calvin`, `chrysostom`, `augustine`, `athanasius`, etc.).
     - **Multi-line Hebrew RTL Rendering:** Dedicated `NotoSerifHebrew` face and explicit logical top-to-bottom RTL line wrapping in Parallel (working around `pkg/ui` v0.0.26's reversed multi-line `text_box` RTL line ordering).
     - Real multi-line note editor (`Enter` newline, `Ctrl+Enter`/`Ctrl+S` save, verse-range stepper) + `Saved` Bookmarks & Highlights browser + `Ctrl+B` bookmarking.
     - **Customization Without Clutter (`tiling.blood` + `prefs.blood` + top-bar Workspace switcher + `Ctrl+,` Preferences):**
       - **2D Tiling Split Tree, Multi-Tab Workspaces & Floating/Minimizable Panes:** Arbitrary horizontal & vertical pane splits (up to 6 panes) with drag-resizable H/V dividers (double-click to reset), per-pane header controls (`Zoom` / `Ctrl+Shift+Z`, `···` pane menu for `Split right` `Ctrl+D`, `Split down` `Ctrl+Shift+D`, `Float pane` `Ctrl+Shift+P`, `Minimize pane` `Ctrl+M`, role switching, `Close` `Ctrl+W`), double-click header to zoom, right-click anywhere on a pane header or background to open the cursor-anchored pane tiling menu (plus quick Split/Zoom/Pane/Close controls in the Bible text right-click context menu), live drag-to-dock drop zones (`Left`/`Right`/`Top`/`Bottom`/`Swap`), live multi-tab workspaces (`Ctrl+T` new tab, `Ctrl+Tab` / `Ctrl+Shift+Tab` cycle, toggleable top tab bar `Ctrl+Shift+B`), toggleable left sidebar (`Ctrl+Shift+S`), visual canvas-wireframe layout template picker (8 built-in templates + saved custom layouts), non-modal draggable/resizable floating panes, bottom minimized pane dock, Vim `j`/`k`/`g`/`G` navigation + `n`/`N` word-occurrence stepping, and SQLite `layout_tree` / chrome persistence.
       - **Exact Link Set A Parallel Sync:** Visual character width accounting (UTF-8 Greek polytonic & Hebrew combining marks) and direct visible-verse anchoring keep Greek (`GNT`/`SBLGNT`), Hebrew (`WLC`), and English translations aligned verse-for-verse across continuous scrolling with zero cumulative drift.
       - Single top-bar `Workspace ▾` switcher popover with 8 built-in presets (`Focus`, `Study`, `Workbench`, `Exegesis`, `Sermon Prep`, `Devotional`, `Original`, `Study Grid`), custom saved workspaces (preserving exact 2D split trees), quick `Split right`/`Split down` actions, and 1–3 column shortcuts.
       - **Right-Click Bible Text Context Menu:** Right-clicking any English, Greek, or Hebrew word/verse in Pane 1 or Pane 2 opens a compact menu with Word Study (`Strong's`), inline 5-color highlight swatches (with custom labels), Copy verse (using configured citation format), Add/Edit note, Bookmark, enabled study tabs, Display (`AA`), and Preferences.
       - **Full Linked Greek & Hebrew Reading:** Standalone `GNT` (Nestle 1904 Greek NT) and `WLC` (RTL Westminster Leningrad Codex Hebrew OT) packs playable in Pane 1 or Pane 2 with clickable/right-clickable RTL Hebrew and polytonic Greek words linked to Strong's/lexicons, plus automatic `WLC` ↔ `GNT` testament switching.
       - Expanded `AA` Reading & Display popover (text size, compact/book/airy spacing, narrow/book/wide measure, paragraph vs per-verse flow, Literata/Garamond, verse numbers/headings/highlights toggles, themes, Zen mode `Ctrl+Shift+F`).
       - `Ctrl+,` Preferences modal across 5 quiet sections: **Capabilities** (toggle visible Inspector tabs, annotation rail, inline word clicks, startup workspace), **Reading** (all typography & visual filters including footnotes, drop-caps, margin indicators), **Resources** (Logos-style Bible & commentary priority reordering), **Highlights & copy** (custom meaning labels for all 5 highlight colors + live-previewed citation copy format), and **Behavior** (scroll speed, Link Set A defaults, reset preferences).
     - Keyboard-first `Ctrl+K` Command Palette (includes all built-in/custom workspaces, `Preferences`, `Quick guide`, `Export notes to Markdown`, `Backup notes.db`, `Zen`, `Reset pane widths`), `Ctrl+G` Book Picker (with auto-focus), `?` Quick Guide & Shortcuts modal (adapts `Cmd` on macOS / `Ctrl` on Windows & Linux), Notes tab & Preferences export/backup buttons, and Pack Library `Rescan` & `+ Import Pack Folder`.
   - **Packaging & Distribution (`packaging/`, `.github/workflows/{release,pages}.yml`, `site/`):**
     - Windows: Inno Setup user-level installer (`graphe-<ver>-windows-x86_64-setup.exe`, embedded `assets/icons/graphe.ico`) + zip archive.
     - macOS (Apple Silicon): `.app` bundle + `.dmg` (`graphe-<ver>-macos-arm64.dmg`, `Contents/Resources/resources` lookup + ad-hoc signing + `Graphe.icns`).
     - Linux (x86-64): `.tar.gz` with bundled `libwgpu_native.so` + `./install.sh` desktop installer (`packaging/graphe.desktop`).
     - Default releases store user data in OS app-data (`%APPDATA%\Graphe`, `~/Library/Application Support/Graphe`, `~/.local/share/graphe`) so upgrades preserve notes; USB portable mode is opt-in via `graphe.portable`.
     - Static site (`site/`) with interactive word study, 4-step keyboard quick guide, OS-aware direct downloads, and first-launch instructions, wired for GitHub Pages (`pages.yml`).

## Known `pkg/ui` v0.0.26 Engine Limits
- **No inline rich-text span / float drop-cap primitive:** `Kind.Text` renders one uniform font/color/direction run; Scripture prose uses per-verse containers with `View.measure_text` word-run line packing rather than true flowing multi-verse inline paragraphs around a floated drop-cap.
- **`v.scroll` has no programmatic `scroll_to` API in `ui.app.Runner`:** Reader and Parallel panes use `v.list` (`ui.ListAt` anchor + `top`) with `v.on_input` wheel handling to achieve exact scroll-to-verse and Link Set A sync.
- **`v.field` / `v.text_field` are single-line only, and `v.editor` (`SharedDocument`) is not routed by `ui.app.Runner`:** Multi-line note editing is implemented natively via `v.on_input` (`Text`, `Key`, `Focus`, `Blur`) with UTF-8 safe caret handling (no click-to-place-caret inside wrapped lines or text drag-selection yet).
- **Mixed-BiDi shaping in `text_box`:** A leading Hebrew character (e.g. Psalm 119 acrostic letter) inside an English string triggers RTL shaping on the run even with `Direction.LeftToRight`; KJV Psalm 119 strips leading raw Hebrew glyphs while keeping Latin acrostic stanza labels (`NUN.`, etc.).

## Next Step
- Enable GitHub Pages (Source: GitHub Actions) in repository settings, register custom domain if desired, and push tag `v0.2.0` to publish Windows/macOS/Linux release artifacts.
- Post-v0.2: Septuagint (LXX) pack, direct SWORD/USFM/PDF importers, code signing, and optional `app-tui/` terminal frontend.

## Key Paths
- `core/src/{canon,pack,user_db,library,core_tests}.blood`
- `app-gui/src/{theme,tiling,inspector,overlays,prefs,main}.blood`
- `pack-builder/{build_commentaries,build_extra_packs,build_starter_packs,build_bsb,verify_pack,canon,schema.sql}`
- `packaging/graphe.desktop`
- `docs/{DESIGN_SYSTEM,PACK_SCHEMA,IMPORT_RESOURCES}.md`
