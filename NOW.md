# NOW — Graphe Status

- **Target:** Personal-use Bible study desktop app (and for pastor friends); pivoted off Tuesday live stream.
- **Host:** `omarchy` (laptop), `/home/joshy/Projects/occupy/graphe`
- **Milestone:** **Vertical Slice #1 Complete & Verified**

## Completed & Verified
1. **Repo & Blood workspace:** Local-only git repo with `MITNC-1.0` (`LICENSE`), `workspace.blood` (Blood `0.0.26`), `core/` (`graphe_core`), `app-gui/` (`graphe_gui`), `pack-builder/`, `resources/bsb/`, `user/schema.sql`.
2. **Full BSB Pack (`resources/bsb/pack.db`):**
   - Downloaded official public-domain `bsb.txt` and built `resources/bsb/{manifest.toml,pack.db}` (`66` books, `1,189` chapters, `31,102` verses).
   - Verified with `python3 pack-builder/verify_pack.py --require-complete resources/bsb` and `12/12` Python tests.
   - Gotcha solved & documented in `docs/PACK_SCHEMA.md`: `bsqlite` v0.0.26 FTS5 DDL does not accept column-level `UNINDEXED` modifiers, so `verses_fts` indexes `(text)` with `rowid = verse_id` (`BBCCCVVV`).
3. **Blood `core/` engine (`graphe_core`):**
   - Canonical 66-book Bible table & passage reference parser (`core/src/canon.blood`) passing all 75 shared golden vectors (`core/tests/ref_parser_cases.json`) and 3 `verify.property` suites (900 trials).
   - Pure-Blood `bsqlite` pack loader & FTS5 search (`core/src/pack.blood`) verified live against the full 31,102-verse BSB pack.
   - `blood check` (`ok`), `blood lint` (`0 lint findings`), `blood test` (`6 passed, 0 failed`).
4. **Native GPU Reader (`app-gui/` -> `./graphe`):**
   - Built with Blood `pkg/ui` + `ui.app.run` (`app-gui/src/main.blood`): centered chapter reader, reference jump bar (`Rom 8:1`, `1 Cor 13:4-7`), Prev/Next chapter navigation, clickable verse highlighting, FTS5 search drawer with click-to-jump hits, and Ink / *"Written in Blood"* theme toggle.
   - Built cleanly (`blood build graphe_gui.main -o graphe`) and verified mapped live on Hyprland (`1256x750`, `"Graphe — written in Blood"`).

## Next Steps (Vertical Slice #2)
- Multi-pack `Library` mounting in `core/` (discover `resources/*/manifest.toml` + `pack.db`).
- Pack builders for KJV, Treasury of Scripture Knowledge (TSK) cross-references, and a classic commentary (JFB / Matthew Henry).
- Side-by-side linked study panes ("Link Set A") in `app-gui/`, plus book/chapter picker popover and verse-level notes in `user/notes.db`.

## Key Paths
- `workspace.blood`, `core/package.blood`, `app-gui/package.blood`
- `core/src/canon.blood`, `core/src/pack.blood`, `core/src/core_tests.blood`
- `app-gui/src/main.blood`
- `pack-builder/build_bsb.py`, `pack-builder/verify_pack.py`, `pack-builder/schema.sql`
- `docs/PACK_SCHEMA.md`
