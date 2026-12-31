# NOW — Graphe Status

- **Target:** Personal-use Bible study desktop app (and for pastor friends); pivoted off Tuesday live stream.
- **Host:** `omarchy` (laptop), `/home/joshy/Projects/occupy/graphe`

## Completed & Verified
1. **Local git repo & project layout scaffolded:** `LICENSE` (MITNC-1.0), `.gitignore`, `README.md`, `docs/PACK_SCHEMA.md`, `core/tests/ref_parser_cases.json`, `pack-builder/`, `app-gui/`, `resources/bsb/manifest.toml`, `user/schema.sql`.
2. **Pack schema & canonical passage parser oracle:**
   - 66-book Protestant canon (`pack-builder/canon.py`, 1,189 chapters: 929 OT + 260 NT), `BBCCCVVV` canonical `verse_id`, alias lookup, and passage reference parser.
   - 75 golden test cases (50 valid + 25 invalid) in `core/tests/ref_parser_cases.json` shared as the oracle for Blood `core/`.
   - SQLite 3 + standalone FTS5 pack schema (`pack-builder/schema.sql`) and isolated user DB schema (`user/schema.sql`).
3. **Reproducible BSB pack builder & verifier:**
   - `pack-builder/build_bsb.py` supports official public-domain `bsb.txt` (TSV) and USFM files/directories/zips (from `BSB-publishing/bsb2usfm`), builds atomically, and writes `manifest.toml` + `pack.db`.
   - `pack-builder/verify_pack.py` validates manifest keys, SQLite integrity, canonical `verse_id` encoding, book/chapter/verse sums, and FTS5 parity + `MATCH` queries.
   - Offline test suite (`python3 -m unittest discover -s pack-builder/tests -v`): all 12 tests passing.

## Blocked on Approval / Outside-Sandbox Access (Next Steps)
1. **Download & build full BSB pack (`resources/bsb/pack.db`):** Needs network access outside sandbox:
   ```sh
   python3 pack-builder/build_bsb.py
   python3 pack-builder/verify_pack.py --require-complete resources/bsb
   ```
2. **Inspect Blood `v0.0.26` workspace/package layout & build `core/` + `app-gui/`:** `~/.blood/toolchains/v0.0.26` is outside the terminal sandbox, so `blood` could not be invoked yet. Once approved to run `blood` outside the sandbox:
   - Inspect `blood new` / `package.blood` / `workspace.blood` and `pkg/bsqlite` + `pkg/ui` APIs on `v0.0.26`.
   - Implement `core/` passage reference parser (matching `core/tests/ref_parser_cases.json` + Blood `std.Tape`/`verify` property tests), pack loader, and FTS5 search.
   - Implement `app-gui/` native GPU reader in `pkg/ui` (chapter view, reference jump bar, FTS5 search) and verify live on Hyprland.

## Key Paths
- `PLAN.md` — full roadmap and Blood `v0.0.26` smoke-test notes
- `docs/PACK_SCHEMA.md` — `pack.db` + `manifest.toml` + `verse_id` + parser spec
- `core/tests/ref_parser_cases.json` — golden test vectors for Blood `core/`
- `pack-builder/build_bsb.py` & `pack-builder/verify_pack.py` — BSB pack toolchain
- `user/schema.sql` — personal notes/highlights/bookmarks schema
