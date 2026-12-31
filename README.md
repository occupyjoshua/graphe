# Graphe (*γραφή*) — *written in Blood*

An offline-first, fast, native Bible study application built in **Blood** (`anomalyco/blood` `v0.0.26`) with pure-Blood SQLite/FTS5 (`pkg/bsqlite`) and GPU-accelerated native text rendering (`pkg/ui` + HarfBuzz + FreeType).

Designed for personal study and pastors who want instant passage lookup, full-text search, linked study panes, and modular open-licensed resource packs—with zero accounts, zero cloud lock-in, and zero in-app networking in v0.1.

## Layout

```text
graphe/
  workspace.blood      # Blood 0.0.26 workspace (core + app-gui)
  PLAN.md              # Architecture & roadmap
  NOW.md               # Current session state and next steps
  LICENSE              # MITNC-1.0 (source-available)
  docs/
    PACK_SCHEMA.md     # SQLite + FTS5 pack schema, verse_id spec, manifest.toml
  core/                # Headless Blood engine (ref parser, bsqlite pack loader, FTS5 search)
  pack-builder/        # Reproducible Python pack builders -> resources/<id>/{manifest.toml,pack.db}
  app-gui/             # Native GPU desktop frontend (Blood pkg/ui)
  resources/           # Drop-in resource packs (.db files gitignored; manifests/docs tracked)
  user/                # Local user database schema & personal data (notes.db gitignored)
```

## Quick Start

### 1. Build the Berean Standard Bible (BSB) Pack

Requires Python 3.10+ (stdlib only, no pip dependencies).

```sh
# Download official public-domain BSB and build resources/bsb/pack.db
python3 pack-builder/build_bsb.py

# Verify full 66-book / 1,189-chapter / 31,102-verse pack + FTS5
python3 pack-builder/verify_pack.py --require-complete resources/bsb

# Run offline pack-builder & canon parser tests
python3 -m unittest discover -s pack-builder/tests -v
```

### 2. Test, Build & Run Graphe (Blood `0.0.26`)

Requires `blood` `0.0.26` and `wgpu-native` v29 in `/usr/local/{include/webgpu,lib}`.

```sh
blood check
blood lint
blood test
blood build graphe_gui.main -o ./graphe

# Run the native GPU reader
./graphe
./graphe --jump "Rom 8:1-4" --search "condemnation"
./graphe --theme blood
```

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** (`LICENSE`), a **source-available** license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (e.g., Public Domain / CC0 for the Berean Standard Bible and KJV; CC BY 4.0 for STEPBible datasets).
