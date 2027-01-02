# Sofer — Agent Notes

Offline Bible study app written in **Blood** (`v0.0.26`) with pure-Blood SQLite/FTS5 (`pkg/bsqlite`) and GPU UI (`pkg/ui` + HarfBuzz + FreeType + Vulkan/Wayland). Source-available under `MITNC-1.0`.

## Layout
- `core/` — headless Blood engine (`sofer_core`): canon/ref parser, pack loader, `Library` resolvers, `user/notes.db` persistence.
- `app-gui/` — native GPU desktop app (`sofer_gui` -> `./sofer`).
- `pack-builder/` — stdlib-only Python builders producing `resources/<pack-id>/{manifest.toml,pack.db}`.
- `resources/` — drop-in BYOR resource packs (`.db` files gitignored; `manifest.toml` tracked).
- `user/` — isolated personal notes, highlights, bookmarks, and workspace preferences (`user/notes.db`).
- `docs/IMPORT_RESOURCES.md` — **canonical guide for both humans and AI agents to build and import custom resource packs** (all 5 pack kinds, exact SQLite schemas, `pkg/bsqlite` rules, Python templates, verification).
- `docs/PACK_SCHEMA.md` — Bible pack schema & canonical passage parser contract.

## Commands
```sh
# Blood core + GUI checks, lint, tests, and build
blood check
blood lint
blood test
blood build sofer_gui.main -o ./sofer

# Pack-builder tests & Bible pack verification
python3 -m unittest discover -s pack-builder/tests -v
python3 pack-builder/verify_pack.py --require-complete resources/bsb
python3 pack-builder/verify_pack.py --require-complete resources/kjv
```

## Key Invariants (`Blood v0.0.26`)
- **`pkg/bsqlite`:** Ship packs with `PRAGMA page_size = 4096; PRAGMA journal_mode = DELETE;` (no WAL/SHM). FTS5 must be standalone (`CREATE VIRTUAL TABLE verses_fts USING fts5(text);`) — no `UNINDEXED` columns and no external-content triggers.
- **Canonical `verse_id`:** `book_id * 1_000_000 + chapter * 1_000 + verse` (`1..66` Protestant canon).
- **Strong's IDs:** Strip leading zeros (`G3056`, `H7225`).
- **`pkg/ui`:** On Linux, physical `Ctrl` maps to `ui.Mods { cmd: true }`. `on_input_masked` attaches to `v.last_closed` (call it after closing the block, not inside it). Modal scrims need `v.on_input_masked(ui.InputMask.of(.Down), { move _ev => .Take })` after closing the inner modal card to stop click bubbling.
- **Mixed-BiDi:** Leading RTL Hebrew glyphs inside an LTR English string reverse shaping; strip raw leading Hebrew letters from English verses.
- **Portable x86-64 releases:** Blood defaults x86-64 builds to `-march=x86-64-v3` (AVX2/BMI2), which crashes with `0xC000001D` on older pre-Haswell / DDR3 / AMD FX CPUs. Always set `BLOOD_CPU=generic` for distributed Windows and Linux x86-64 builds.
- **Living docs:** Check `docs/NOW.md` and `docs/BACKLOG.md` before starting work. Never mix user data into `resources/`.
