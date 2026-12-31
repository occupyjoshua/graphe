# Graphe (*γραφή*) — *written in Blood*

An offline-first, fast, native Bible study application built in **Blood** (`anomalyco/blood`) with pure-Blood SQLite/FTS5 (`pkg/bsqlite`) and GPU-accelerated native text rendering (`pkg/ui` + HarfBuzz + FreeType).

Designed for personal study and pastors who want instant passage lookup, full-text search, linked study panes, and modular open-licensed resource packs—with zero accounts, zero cloud lock-in, and zero in-app networking in v0.1.

## Layout

```text
graphe/
  PLAN.md              # Architecture & roadmap
  NOW.md               # Current session state and next steps
  LICENSE              # MITNC-1.0 (source-available)
  docs/
    PACK_SCHEMA.md     # SQLite + FTS5 pack schema, verse_id spec, manifest.toml
  core/                # Headless Blood engine (ref parser, pack loader, FTS5 search)
  pack-builder/        # Reproducible Python pack builders -> resources/<id>/{manifest.toml,pack.db}
  app-gui/             # Native GPU desktop frontend (Blood pkg/ui)
  resources/           # Drop-in resource packs (.db files gitignored; manifests/docs tracked)
  user/                # Local user database schema & personal data (notes.db gitignored)
```

## Quick Start (Pack Builder)

Requires Python 3.10+ (stdlib only, no pip dependencies).

```sh
# Download official public-domain Berean Standard Bible and build resources/bsb/pack.db
python3 pack-builder/build_bsb.py

# Or build from a local bsb.txt or USFM archive
python3 pack-builder/build_bsb.py --input /path/to/bsb.txt

# Verify any built pack
python3 pack-builder/verify_pack.py resources/bsb

# Run pack-builder & canonical reference parser tests (offline)
python3 -m unittest discover -s pack-builder/tests -v
```

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** (`LICENSE`), a **source-available** license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (e.g., Public Domain / CC0 for the Berean Standard Bible and KJV; CC BY 4.0 for STEPBible datasets).
