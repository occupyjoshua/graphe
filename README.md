# Graphe (*γραφή*) — *written in Blood*

An offline-first, fast, native Bible study application built in **Blood** (`anomalyco/blood` `v0.0.26`) with pure-Blood SQLite/FTS5 (`pkg/bsqlite`) and GPU-accelerated native text rendering (`pkg/ui` + HarfBuzz + FreeType + Vulkan/Wayland).

Designed for personal study and pastors who want print-grade book reading, instant passage lookup, full-text search, reverse-interlinear Greek & RTL Hebrew word study, linked parallel panes, cross-references, commentary, and local notes—with zero accounts, zero cloud lock-in, and zero in-app networking.

## Quick Start

### 1. Build All 6 Offline Starter Packs

Requires Python 3.10+ (stdlib only, no pip dependencies).

```sh
# Download open-licensed datasets (BSB, KJV, Berean Interlinear, STEPBible Lexicons, TSK, JFB)
# and compile resources/<pack-id>/{manifest.toml,pack.db}
python3 pack-builder/build_starter_packs.py --download

# Verify Bible packs + run offline pack-builder tests
python3 pack-builder/verify_pack.py --require-complete resources/bsb
python3 pack-builder/verify_pack.py --require-complete resources/kjv
python3 -m unittest discover -s pack-builder/tests -v
```

### 2. Test, Build & Run Graphe (Blood `0.0.26`)

Requires `blood` `0.0.26` and `wgpu-native` v29 in `/usr/local/{include/webgpu,lib}`.

```sh
blood check
blood lint
blood test
blood build graphe_gui.main -o ./graphe

# Launch Graphe
./graphe
./graphe --jump "Gen 1:1" --strongs H7225 --layout inspector
./graphe --jump "John 1:1" --layout workbench --tab comm --theme linen
./graphe --theme blood
```

### Keyboard Shortcuts

- `Ctrl+K` or `/` — Command Palette (passage jump, Strong's `G3056`/`H7225`, FTS5 search, actions)
- `Ctrl+G` — 66-Book Canonical Picker & Chapter Matrix (or click the chapter breadcrumb)
- `Ctrl+L` — Offline BYOR Pack Library (or click the `BSB` badge)
- `Ctrl+I` — Toggle Study Inspector · `Ctrl+\` — Toggle 3-Pane Workbench (`BSB | KJV | Inspector`)
- `[` / `]` or `Alt+Left` / `Alt+Right` — Previous / Next Chapter
- `Ctrl+Shift+T` — Cycle Theme (Warm Obsidian / Archival Linen / Written in Blood)
- `Esc` — Layered unwind (Overlay → Workbench → Inspector → Focus)

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** (`LICENSE`), a **source-available** license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (Public Domain / CC0 for BSB, KJV, Berean Interlinear, and JFB; CC BY 4.0 for STEPBible Lexicons and OpenBible/TSK).
