# NOW — Graphe Status

- **Target:** Personal-use Bible study desktop app (and for pastor friends).
- **Host:** `omarchy` (laptop), `/home/joshy/Projects/occupy/graphe`
- **Milestone:** **Vertical Slice #1 + AAA Editorial UI ("Editorial Study + Precision Instrument") Complete & Verified**

## Completed & Verified
1. **Repo & Blood `0.0.26` Workspace:** `workspace.blood`, `core/` (`graphe_core`), `app-gui/` (`graphe_gui`), `pack-builder/`, `resources/bsb/`, `user/schema.sql`, `LICENSE` (`MITNC-1.0`).
2. **Full Berean Standard Bible Pack (`resources/bsb/pack.db`):**
   - Official public-domain `bsb.txt` ingested (`66` books, `1,189` chapters, `31,102` verses), verified with `verify_pack.py --require-complete` and `12/12` Python tests.
   - `bsqlite` v0.0.26 FTS5 gotcha solved: `verses_fts` indexes `(text)` with `rowid = verse_id` (no column-level `UNINDEXED`).
3. **Headless Blood `core/` Engine (`graphe_core`):**
   - `core/src/canon.blood`: 66-book canon, `BBCCCVVV` verse IDs, canonical reference parser (passes all 75 golden JSON vectors + 900 `verify.property` trials).
   - `core/src/pack.blood`: linear `BiblePack` (`bsqlite.Database` + `defer close()`), chapter/passage queries, and FTS5 search with safe fallback quoting.
   - `core/src/user_db.blood`: `user/notes.db` SQLite persistence for verse highlights (`brass`, `sage`, `slate`, `crimson`, `lavender`) and anchored verse notes.
   - `blood check` (`ok`), `blood lint` (`0 lint findings`), `blood test` (`7 passed, 0 failed`).
4. **AAA Editorial Study UI (`app-gui/` -> `./graphe`):**
   - **3 Locked Themes (`app-gui/src/theme.blood`):** Warm Obsidian (default dark), Archival Linen (light), and Written in Blood (easter egg), with 100% palette-aware ghost/segmented controls (zero hardcoded `.Dark` `ui.kit` buttons).
   - **Real Serif Book Typography:** Registered `NotoSerif-Regular`, `NotoSerif-Medium`, `NotoSerifDisplay-Medium`, and `NotoSerif-Italic` via `ui.app.Runner.font` (`FACE_USER` slots 16–19), paired with system sans for UI chrome and `FACE_MONO` for refs/shortcuts; ~635pt measure, `1.68x` leading, antique-brass chapter/pericope eyebrows, rubric-crimson drop-cap chapter numeral, subtle muted verse numbers, and floating sheets inside the desk well.
   - **Anti-Logos Chrome & Keyboard Craft (`app-gui/src/main.blood`):** Single 36px unified top bar (`Γ · John 1 · BSB`, `● A` pill when split, `Jump or search… Ctrl+K` trigger, `Focus | Inspector`, `AA` size cycle, theme cycle); modal `Ctrl+K` / `/` Command Palette overlay (`v.zstack` + `Style { overlay: true, blocks_input: true }`) with live ref detection & FTS5 previews; `[`/`]` or `Alt+Left/Right` chapter stepping; layered `Esc` unwind.
   - **Progressive Disclosure & 38px Gutter Rail:** Opens in State 1 (Focus Reader); clicking any verse or toggling Inspector opens State 2 with the 38px center gutter rail (`U` clear + 5 highlight dots persisted to `user/notes.db` + Note + Copy via `wl-copy`) and the right Study Inspector sheet with a single hairline tab strip (`Search`, `Notes`, `Refs`, `Parallel`, `Greek`).
   - Verified live on Hyprland across Warm Obsidian Focus, Warm Obsidian Split Inspector, Archival Linen Split Inspector, and Written in Blood `Ctrl+K` Command Palette.

## Next Steps (Vertical Slice #2)
- Multi-pack `Library` mounting in `core/` (discover `resources/*/manifest.toml` + `pack.db`).
- Pack builders for KJV (`Parallel` tab + State 3 workbench), Treasury of Scripture Knowledge (`Refs` tab), and a classic commentary (JFB / Matthew Henry).
- Verse-synced multi-pane Link Set A scrolling & State 3 3-column workbench (`Ctrl+\`).

## Key Paths
- `docs/DESIGN_SYSTEM.md`, `design/review-board.html`, `design/concept-art/`
- `core/src/{canon,pack,user_db,core_tests}.blood`
- `app-gui/src/{theme,main}.blood`
- `pack-builder/{build_bsb,verify_pack,canon}.py`
