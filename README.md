# Graphe (*γραφή*)

Offline Bible study app written in **Blood** (`anomalyco/blood` `v0.0.26`), using pure-Blood SQLite/FTS5 (`pkg/bsqlite`) and GPU text rendering (`pkg/ui`, HarfBuzz, FreeType, Vulkan/Wayland).

Reads local Bible, interlinear, lexicon, cross-reference, and commentary packs from disk, and stores notes, highlights, and bookmarks in `user/notes.db`. No accounts or runtime network calls.

## Quick Start

### 1. Build Starter & Commentary Resource Packs

Requires Python 3.10+ (stdlib only, no pip dependencies).

```sh
# Download open-licensed datasets (BSB, KJV, Berean Interlinear, STEPBible Lexicons, TSK, JFB)
# and compile resources/<pack-id>/{manifest.toml,pack.db}
python3 pack-builder/build_starter_packs.py --download

# Optional: build historical & patristic commentary packs (Calvin, Chrysostom, Early Church Fathers, Matthew Henry)
python3 pack-builder/build_commentaries.py --download

# Verify Bible packs + run offline pack-builder tests
python3 pack-builder/verify_pack.py --require-complete resources/bsb
python3 pack-builder/verify_pack.py --require-complete resources/kjv
python3 -m unittest discover -s pack-builder/tests -v
```

To build or import custom Bibles, commentaries, cross-references, interlinears, or lexicons, see [docs/IMPORT_RESOURCES.md](docs/IMPORT_RESOURCES.md) (or [AGENTS.md](AGENTS.md) for agent setup).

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

| Key | Action |
| --- | --- |
| `Ctrl+K` or `/` | Command palette (jump to passage, Strong's `G3056`/`H7225`, search, commands) |
| `Ctrl+G` | Book picker |
| `Ctrl+L` | Pack library |
| `Ctrl+I` | Toggle inspector |
| `Ctrl+\` | Toggle workbench (`BSB \| KJV \| Inspector`) |
| `[` / `]` or `Alt+Left` / `Alt+Right` | Previous / next chapter |
| `Ctrl+Shift+T` | Cycle theme (Obsidian, Linen, Blood) |
| `Esc` | Close overlay or step back a layout (Workbench → Inspector → Focus) |

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** (`LICENSE`), a **source-available** license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (Public Domain / CC0 for BSB, KJV, Berean Interlinear, and JFB; CC BY 4.0 for STEPBible Lexicons and OpenBible/TSK).
