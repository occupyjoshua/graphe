# Graphe (*γραφή*)

Offline Bible study desktop app written in **Blood** (`anomalyco/blood` `v0.0.26`), using pure-Blood SQLite/FTS5 (`pkg/bsqlite`) and GPU text rendering (`pkg/ui` over Direct3D 12/DirectWrite on Windows, Vulkan/HarfBuzz/FreeType on Linux, Metal/CoreText on macOS).

Reads local Bible (BSB, KJV, Nestle 1904 Greek NT, Westminster Leningrad Codex Hebrew OT), interlinear, lexicon, cross-reference, and commentary packs from disk, and stores notes, highlights, bookmarks, and saved workspaces in `notes.db`. Right-click any English, Greek, or Hebrew word/verse for word study, highlights, notes, or copying. No accounts or runtime network calls.

## Download & Run (Prebuilt Portable Bundles)

Prebuilt archives are published on the GitHub Releases page:

- **Windows (x86-64):** Download `graphe-<version>-windows-x86_64-portable.zip`, extract it to a writable folder, and open `graphe.exe`. Requires 64-bit Windows 10 or 11 with a Direct3D 12 GPU. Because builds are unsigned, Windows Defender SmartScreen may prompt on first launch (*More info* → *Run anyway*).
- **Linux (x86-64):** Download `graphe-<version>-linux-x86_64-portable.tar.gz`, extract it, and run `./graphe` (or `./graphe.sh` to use the bundled `libwgpu_native.so`). Requires a Vulkan driver plus system Wayland/XCB, FreeType, HarfBuzz, and Fontconfig libraries.
- **Optional historical commentaries:** Download `graphe-<version>-commentaries.zip` (Calvin, Chrysostom, Early Church Fathers, Matthew Henry) and extract it into the same folder so packs land under `resources/<pack-id>/`, then press `Ctrl+L` and click **Rescan**.

Portable bundles include a `graphe.portable` marker file so `user/notes.db` stays beside the binary. Without that marker (or when installed in a read-only system directory), Graphe stores user data in `%APPDATA%\Graphe` on Windows or `$XDG_DATA_HOME/graphe` (`~/.local/share/graphe`) on Linux. Override paths with `--resources-dir <path>` and `--data-dir <path>`.

## Build From Source

### 1. Build Starter & Commentary Resource Packs

Requires Python 3.10+ (stdlib only, no pip dependencies).

```sh
# Download open-licensed datasets (BSB, KJV, Nestle 1904 Greek NT, WLC Hebrew OT, Berean Interlinear, STEPBible Lexicons, TSK, JFB)
# and compile resources/<pack-id>/{manifest.toml,pack.db}
python3 pack-builder/build_starter_packs.py --download

# Optional: build historical & patristic commentary packs (Calvin, Chrysostom, Early Church Fathers, Matthew Henry)
python3 pack-builder/build_commentaries.py --download

# Verify Bible packs + run offline pack-builder tests
python3 pack-builder/verify_pack.py --require-complete resources/bsb
python3 pack-builder/verify_pack.py --require-complete resources/kjv
python3 pack-builder/verify_pack.py resources/gnt
python3 pack-builder/verify_pack.py resources/wlc
python3 -m unittest discover -s pack-builder/tests -v
```

To build or import custom Bibles, commentaries, cross-references, interlinears, or lexicons, see [docs/IMPORT_RESOURCES.md](docs/IMPORT_RESOURCES.md).

### 2. Test, Build & Package (Blood `0.0.26`)

- **Linux:** Requires `blood` `0.0.26`, Clang 19+, Vulkan driver, Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig dev packages, and `wgpu-native` v29 in `/usr/local/{include/webgpu,lib}`.
- **Windows:** Requires `blood` `0.0.26` (`blood-0.0.26-windows-x86_64.zip`), LLVM (`clang.exe`, `lld-link.exe`), and Visual Studio Build Tools with the Windows 10/11 SDK. No external runtime DLLs are needed.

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

# Package portable release archives into dist/
python3 packaging/package_release.py --target linux-x86_64 --version v0.1.0
python3 packaging/package_release.py --target commentaries --version v0.1.0
```

### Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `Ctrl+K` or `/` | Command palette (jump to passage, Strong's `G3056`/`H7225`, search, commands) |
| `Ctrl+G` | Book picker |
| `Ctrl+L` | Pack library |
| `Ctrl+,` | Preferences (capabilities, reading filters, resource priority, highlight labels, copy format) |
| `Ctrl+I` | Toggle inspector |
| `Ctrl+\` | Toggle workbench (`BSB \| KJV \| Inspector`) |
| `Ctrl+Shift+F` | Toggle Zen reading mode |
| `[` / `]` or `Alt+Left` / `Alt+Right` | Previous / next chapter |
| `Ctrl+Shift+T` | Cycle theme (Obsidian, Linen, Blood) |
| `Esc` | Close overlay, exit Zen mode, or step back a column |

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** (`LICENSE`), a **source-available** license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (Public Domain / CC0 for BSB, KJV, GNT, WLC, Berean Interlinear, and JFB; CC BY 4.0 for STEPBible Lexicons and OpenBible/TSK).
