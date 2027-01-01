# NOW — Graphe Status

- **Target:** Offline Bible study desktop app.
- **Milestone:** **Public GitHub Repo Polish & 1080p60 Trailer Ready**

## Current State (Verified)
1. **Offline Resource Packs (`pack-builder/` -> `resources/*/pack.db`):**
   - `resources/bsb/` (12.5 MB): 66 books, 1,189 chapters, 31,102 verses, 3,104 pericope headings (HTML entities unescaped), 6,085 USFM paragraph starts, 8,908 poetry verses, 4,270 translation footnotes, FTS5 (`verify_pack.py --require-complete` passed).
   - `resources/kjv/` (12.8 MB): 66 books, 1,189 chapters, 31,102 verses, FTS5 (`verify_pack.py --require-complete` passed; Psalm 119 acrostics cleaned to keep LTR shaping).
   - `resources/gnt/` (4.7 MB): Nestle 1904 Greek New Testament — 27 NT books, 260 chapters, 7,941 verses in canonical Greek manuscript order, FTS5 verified, every word linked 1-to-1 to Strong's IDs.
   - `resources/wlc/` (15.0 MB): Westminster Leningrad Codex Hebrew & Aramaic Old Testament — 39 OT books, 929 chapters, 23,144 verses in canonical Hebrew manuscript order, RTL pointed Hebrew, FTS5 verified, every word linked 1-to-1 to Strong's IDs.
   - `resources/berean-interlinear/` (66.8 MB): 443,625 OT Hebrew + NT Greek aligned words, 13,876 Strong's lemmas, BSB frequency tables.
   - `resources/stepbible-lexicon/` (5.0 MB): 19,570 Greek & Hebrew lexicon entries (searchable by Strong's ID and normalized transliteration such as `logos`, `agape`, `chesed`).
   - `resources/tsk/` (12.9 MB): 344,799 ranked cross-references.
   - `resources/calvin/` (50.4 MB): 7,332 John Calvin commentary entries (Public Domain / CCEL).
   - `resources/chrysostom/` (19.2 MB): 11,451 St. John Chrysostom homily entries (AD 407, Public Domain / HCF).
   - `resources/church-fathers/` (113.0 MB): 69,959 curated orthodox Early Church Fathers catena entries across 23 Fathers (Ignatius, Polycarp, Justin Martyr, Irenaeus, Clement of Alexandria, Hippolytus, Cyprian, Athanasius, Hilary, Ephrem, Basil, Cyril of Jerusalem, Gregory of Nazianzus, Gregory of Nyssa, Ambrose, Jerome, Augustine, Cyril of Alexandria, Theodoret, Leo the Great, Gregory the Great, Bede, John of Damascus).
   - `resources/matthew-henry/` (32.8 MB): 4,124 Matthew Henry Complete Commentary entries (Public Domain / HelloAO).
   - `resources/jfb/` (12.9 MB): 19,464 Jamieson–Fausset–Brown commentary entries.
   - Python tests: `python3 -m unittest discover -s pack-builder/tests -v` (`12/12 OK`).
2. **Core Engine (`core/src/{canon,pack,user_db,library,core_tests}.blood`):**
   - `blood check` (`ok`), `blood lint` (`0 lint findings`), `blood test` (`13/13 passed`).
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
     - **Customization Without Clutter (`prefs.blood` + top-bar Workspace switcher + `Ctrl+,` Preferences):**
       - Single top-bar `Workspace ▾` switcher popover with 7 built-in presets (`Focus`, `Study`, `Workbench`, `Exegesis`, `Sermon Prep`, `Devotional`, `Original`), custom saved workspaces (save/apply/delete), 1–3 column selector, independent Pane 2/Pane 3 role assignment (`Inspector`, `Parallel`, `Greek/Heb`, `Refs`, `Comm`, `Notes`), and drag-resizable hairline dividers (double-click to reset).
       - **Right-Click Bible Text Context Menu:** Right-clicking any English, Greek, or Hebrew word/verse in Pane 1 or Pane 2 opens a compact menu with Word Study (`Strong's`), inline 5-color highlight swatches (with custom labels), Copy verse (using configured citation format), Add/Edit note, Bookmark, enabled study tabs, Display (`AA`), and Preferences.
       - **Full Linked Greek & Hebrew Reading:** Standalone `GNT` (Nestle 1904 Greek NT) and `WLC` (RTL Westminster Leningrad Codex Hebrew OT) packs playable in Pane 1 or Pane 2 with clickable/right-clickable RTL Hebrew and polytonic Greek words linked to Strong's/lexicons, plus automatic `WLC` ↔ `GNT` testament switching.
       - Expanded `AA` Reading & Display popover (text size, compact/book/airy spacing, narrow/book/wide measure, paragraph vs per-verse flow, Literata/Garamond, verse numbers/headings/highlights toggles, themes, Zen mode `Ctrl+Shift+F`).
       - `Ctrl+,` Preferences modal across 5 quiet sections: **Capabilities** (toggle visible Inspector tabs, annotation rail, inline word clicks, startup workspace), **Reading** (all typography & visual filters including footnotes, drop-caps, margin indicators), **Resources** (Logos-style Bible & commentary priority reordering), **Highlights & copy** (custom meaning labels for all 5 highlight colors + live-previewed citation copy format), and **Behavior** (scroll speed, Link Set A defaults, reset preferences).
     - Keyboard-first `Ctrl+K` Command Palette (includes all built-in/custom workspaces, `Preferences`, `Zen`, `Reset pane widths`) & `Ctrl+G` Book Picker (with auto-focus), Pack Library `Rescan` & `+ Import Pack Folder`.
   - **Desktop Launcher:** Installed `~/.local/share/applications/graphe.desktop` and hicolor PNG/SVG icons (`packaging/graphe.desktop`).

## Known `pkg/ui` v0.0.26 Engine Limits
- **No inline rich-text span / float drop-cap primitive:** `Kind.Text` renders one uniform font/color/direction run; Scripture prose uses per-verse containers with `View.measure_text` word-run line packing rather than true flowing multi-verse inline paragraphs around a floated drop-cap.
- **`v.scroll` has no programmatic `scroll_to` API in `ui.app.Runner`:** Reader and Parallel panes use `v.list` (`ui.ListAt` anchor + `top`) with `v.on_input` wheel handling to achieve exact scroll-to-verse and Link Set A sync.
- **`v.field` / `v.text_field` are single-line only, and `v.editor` (`SharedDocument`) is not routed by `ui.app.Runner`:** Multi-line note editing is implemented natively via `v.on_input` (`Text`, `Key`, `Focus`, `Blur`) with UTF-8 safe caret handling (no click-to-place-caret inside wrapped lines or text drag-selection yet).
- **Mixed-BiDi shaping in `text_box`:** A leading Hebrew character (e.g. Psalm 119 acrostic letter) inside an English string triggers RTL shaping on the run even with `Direction.LeftToRight`; KJV Psalm 119 strips leading raw Hebrew glyphs while keeping Latin acrostic stanza labels (`NUN.`, etc.).

## Next Step
- Optional: build a shared-core `app-tui/` terminal frontend or add additional Bible translations (e.g. WEB / ASV / SBLGNT standalone packs).

## Key Paths
- `core/src/{canon,pack,user_db,library,core_tests}.blood`
- `app-gui/src/{theme,inspector,overlays,prefs,main}.blood`
- `pack-builder/{build_commentaries,build_starter_packs,build_bsb,verify_pack,canon,schema.sql}`
- `packaging/graphe.desktop`
- `docs/{DESIGN_SYSTEM,PACK_SCHEMA,IMPORT_RESOURCES}.md`
