<div align="center">
  <img src="assets/icons/graphe-128.png" alt="Graphe icon" width="72" height="72">
  <h1>Graphe</h1>
  <p><em>γραφή</em></p>
  <p>Offline Bible study desktop application written in <a href="https://github.com/anomalyco/blood">Blood</a> (<code>v0.0.26</code>) with pure-Blood SQLite/FTS5 and GPU text rendering.</p>
  <p>
    <a href="https://github.com/occupyjoshua/graphe/releases"><img src="https://img.shields.io/github/v/release/occupyjoshua/graphe?display_name=tag&style=flat-square&color=c45147&labelColor=201c18" alt="Release"></a>
    <a href="https://github.com/occupyjoshua/graphe/actions/workflows/release.yml"><img src="https://img.shields.io/github/actions/workflow/status/occupyjoshua/graphe/release.yml?style=flat-square&label=build&labelColor=201c18" alt="Build"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MITNC--1.0-cfa96e?style=flat-square&labelColor=201c18" alt="License: MITNC-1.0"></a>
  </p>
</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/screenshots/hero-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/screenshots/hero-light.png">
    <img src="assets/screenshots/hero-dark.png" alt="Graphe reading John 1:1 with the Greek word study inspector open on logos (G3056)" width="100%">
  </picture>
</p>

Graphe reads local Bible, interlinear, lexicon, cross-reference, and commentary SQLite packs from disk, and saves notes, highlights, bookmarks, and workspace layouts in a separate `notes.db` file. It runs without accounts or runtime network access.

https://github.com/user-attachments/assets/1bcf0c5b-c84d-438a-b539-facebe9221c8

<table>
  <tr>
    <td width="50%">
      <img src="assets/screenshots/workbench-hebrew.png" alt="Three-pane Original workspace showing BSB, Westminster Leningrad Codex Hebrew RTL, and Hebrew word study for H7225" width="100%">
      <br><sub>BSB, Westminster Leningrad Codex Hebrew (RTL), and Strong's H7225 in the Original workspace.</sub>
    </td>
    <td width="50%">
      <img src="assets/screenshots/workbench-exegesis.png" alt="Three-pane Exegesis workspace showing BSB, Greek word study, and historical commentaries" width="100%">
      <br><sub>BSB, Greek word study, and linked commentaries (Calvin, Chrysostom, Early Church Fathers, Henry, JFB).</sub>
    </td>
  </tr>
</table>

<details>
<summary>More screenshots (Command palette, Book picker, Archival Linen, Written in Blood)</summary>
<br>
<table>
  <tr>
    <td width="50%">
      <img src="assets/screenshots/command-palette.png" alt="Command palette overlay" width="100%">
      <br><sub>Command palette (<code>Ctrl+K</code>): passage jumps, FTS5 search, Strong's lookup, and workspaces.</sub>
    </td>
    <td width="50%">
      <img src="assets/screenshots/book-picker.png" alt="Book and chapter picker overlay" width="100%">
      <br><sub>Book and chapter picker (<code>Ctrl+G</code>) grouped by canonical section.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/screenshots/hero-light.png" alt="Archival Linen light theme" width="100%">
      <br><sub>Archival Linen theme (<code>Ctrl+Shift+T</code>).</sub>
    </td>
    <td width="50%">
      <img src="assets/screenshots/theme-blood.png" alt="Written in Blood theme" width="100%">
      <br><sub>Written in Blood theme with EB Garamond and rubricated chapter initial.</sub>
    </td>
  </tr>
</table>
</details>

## Download and Run

Prebuilt archives are published on [GitHub Releases](https://github.com/occupyjoshua/graphe/releases):

- **Windows (x86-64):** Download `graphe-<version>-windows-x86_64-portable.zip`, extract it to a writable folder, and run `graphe.exe`. Requires 64-bit Windows 10 or 11 with a Direct3D 12 GPU. Unsigned builds may trigger Windows Defender SmartScreen on first launch (*More info* -> *Run anyway*).
- **Linux (x86-64):** Download `graphe-<version>-linux-x86_64-portable.tar.gz`, extract it, and run `./graphe` (or `./graphe.sh` to load the bundled `libwgpu_native.so`). Requires a Vulkan driver plus system Wayland or XCB, FreeType, HarfBuzz, and Fontconfig libraries.
- **Optional historical commentaries:** Download `graphe-<version>-commentaries.zip` (Calvin, Chrysostom, Early Church Fathers, Matthew Henry) and extract it into the same folder so packs land under `resources/<pack-id>/`, then press `Ctrl+L` and click **Rescan**.

Release archives include a `graphe.portable` marker file so `user/notes.db` stays beside the executable. Without that marker (or in a read-only directory), user data is stored in `%APPDATA%\Graphe` on Windows or `$XDG_DATA_HOME/graphe` (`~/.local/share/graphe`) on Linux. Override locations with `--resources-dir <path>` and `--data-dir <path>`.

## Resource Packs

All Bible texts, alignments, lexicons, cross-references, and commentaries are loaded as drop-in SQLite folders under `resources/<pack-id>/` (`manifest.toml` + `pack.db`).

| Pack | Kind | Contents | Upstream License |
| --- | --- | --- | --- |
| `bsb` | Bible | Berean Standard Bible (66 books, headings, poetry, footnotes, FTS5) | CC0 / Public Domain |
| `kjv` | Bible | King James Version (66 books, FTS5) | Public Domain |
| `gnt` | Bible | Nestle 1904 Greek New Testament (27 books, Strong's word links) | Public Domain |
| `wlc` | Bible | Westminster Leningrad Codex Hebrew OT (39 books, RTL, Strong's links) | Public Domain |
| `berean-interlinear` | Alignment | 443,625 Hebrew and Greek aligned words, 13,876 lemmas | CC0 / Public Domain |
| `stepbible-lexicon` | Lexicon | 19,570 Greek and Hebrew entries (searchable by Strong's or transliteration) | CC BY 4.0 |
| `tsk` | Cross-refs | 344,799 ranked cross-references | Public Domain / CC BY 4.0 |
| `jfb` | Commentary | Jamieson-Fausset-Brown (19,464 entries) | Public Domain |
| `calvin` *(optional)* | Commentary | John Calvin (7,332 entries) | Public Domain |
| `chrysostom` *(optional)* | Commentary | St. John Chrysostom homilies (11,451 entries) | Public Domain |
| `church-fathers` *(optional)* | Commentary | Early Church Fathers catena across 23 authors (69,959 entries) | Public Domain |
| `matthew-henry` *(optional)* | Commentary | Matthew Henry Complete Commentary (4,124 entries) | Public Domain |

To build or import custom packs (Bibles, commentaries, cross-references, interlinears, or lexicons), see [docs/IMPORT_RESOURCES.md](docs/IMPORT_RESOURCES.md) and [docs/PACK_SCHEMA.md](docs/PACK_SCHEMA.md).

<details>
<summary>Keyboard shortcuts and CLI flags</summary>

### Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `Ctrl+K` or `/` | Command palette (passage jump, Strong's `G3056`/`H7225`, FTS5 search, commands) |
| `Ctrl+G` | Book and chapter picker |
| `Ctrl+L` | Pack library (mount, rescan, import folder) |
| `Ctrl+,` | Preferences (visible tabs, reading layout, resource priority, highlight labels, copy format) |
| `Ctrl+I` | Toggle study inspector |
| `Ctrl+\` | Toggle 3-pane workbench |
| `Ctrl+B` | Toggle bookmark on active verse |
| `Ctrl+Shift+F` | Toggle Zen reading mode |
| `[` / `]` or `Alt+Left` / `Alt+Right` | Previous / next chapter |
| `Ctrl+Shift+T` | Cycle theme (Warm Obsidian, Archival Linen, Written in Blood) |
| `Esc` | Close overlay, exit Zen mode, or step back a column |

Right-click any English, Greek, or Hebrew word or verse for word study, 5-color highlights, notes, bookmarks, or formatted copying.

### CLI Flags

```sh
./graphe --jump "John 1:1" --strongs G3056 --layout inspector
./graphe --jump "Gen 1:1" --strongs H7225 --workspace original
./graphe --jump "John 1:1" --workspace exegesis --theme linen
./graphe --theme blood --resources-dir ./resources --data-dir ./user
```

</details>

## Build from Source

### 1. Build Resource Packs

Requires Python 3.10+ (standard library only).

```sh
# Download open-licensed datasets and build starter packs under resources/<pack-id>/
python3 pack-builder/build_starter_packs.py --download

# Optional: build historical and patristic commentary packs
python3 pack-builder/build_commentaries.py --download

# Verify Bible packs and run pack-builder tests
python3 pack-builder/verify_pack.py --require-complete resources/bsb
python3 pack-builder/verify_pack.py --require-complete resources/kjv
python3 pack-builder/verify_pack.py resources/gnt
python3 pack-builder/verify_pack.py resources/wlc
python3 -m unittest discover -s pack-builder/tests -v
```

### 2. Build and Test Graphe (Blood `0.0.26`)

- **Linux:** Requires `blood` `0.0.26`, Clang 19+, a Vulkan driver, Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig development packages, and `wgpu-native` v29 in `/usr/local/{include/webgpu,lib}`.
- **Windows:** Requires `blood` `0.0.26` (`blood-0.0.26-windows-x86_64.zip`), LLVM (`clang.exe`, `lld-link.exe`), and Visual Studio Build Tools with the Windows 10/11 SDK.

```sh
blood check
blood lint
blood test
blood build graphe_gui.main -o ./graphe

# Package release archives into dist/
python3 packaging/package_release.py --target linux-x86_64 --version v0.1.0
python3 packaging/package_release.py --target commentaries --version v0.1.0
```

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** ([LICENSE](LICENSE)), a source-available license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (Public Domain / CC0 and CC BY 4.0).
- **Bundled fonts (`resources/fonts/`):** SIL Open Font License 1.1 (Literata, EB Garamond, Noto Serif Hebrew, Inter, JetBrains Mono).
