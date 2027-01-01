<div align="center">
  <img src="assets/icons/graphe-128.png" alt="Graphe icon" width="72" height="72">
  <h1>Graphe</h1>
  <p><em>γραφή</em></p>
  <p>Offline Bible study desktop application for Windows, macOS, and Linux, written in <a href="https://github.com/anomalyco/blood">Blood</a> (<code>v0.0.26</code>) with pure-Blood SQLite/FTS5 and GPU text rendering.</p>
  <p>
    <a href="https://occupyjoshua.github.io/graphe/"><img src="https://img.shields.io/badge/website-graphe-9e2d29?style=flat-square&labelColor=201c18" alt="Website"></a>
    <a href="https://github.com/occupyjoshua/graphe/releases"><img src="https://img.shields.io/github/v/release/occupyjoshua/graphe?display_name=tag&style=flat-square&color=c45147&labelColor=201c18" alt="Release"></a>
    <a href="https://github.com/occupyjoshua/graphe/actions/workflows/release.yml"><img src="https://img.shields.io/github/actions/workflow/status/occupyjoshua/graphe/release.yml?style=flat-square&label=build&labelColor=201c18" alt="Build"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MITNC--1.0-cfa96e?style=flat-square&labelColor=201c18" alt="License: MITNC-1.0"></a>
  </p>
</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/screenshots/hero-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/screenshots/hero-light.png">
    <img src="assets/screenshots/hero-light.png" alt="Graphe reading John 1:1 with the Greek word study inspector open on logos (G3056)" width="100%">
  </picture>
</p>

Graphe reads local Bible, interlinear, lexicon, cross-reference, commentary, and topical/dictionary SQLite packs from disk, and saves notes, highlights, bookmarks, and workspace layouts in a separate `notes.db` file. It runs without accounts or runtime network access.

https://github.com/user-attachments/assets/32932a13-c67f-405f-a5d5-db2086bdfea4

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
<summary>More screenshots (Command palette, Book picker, Archival Linen, Warm Obsidian)</summary>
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
      <img src="assets/screenshots/hero-dark.png" alt="Warm Obsidian dark theme" width="100%">
      <br><sub>Warm Obsidian theme (<code>Ctrl+Shift+T</code>).</sub>
    </td>
  </tr>
</table>
</details>

## Download and Run

Prebuilt installers and archives are published on [GitHub Releases](https://github.com/occupyjoshua/graphe/releases). Every release bundles the app, fonts, and all 28 offline resource packs ready to use without extra downloads:

- **Windows (x86-64):** Run `graphe-<version>-windows-x86_64-setup.exe` (user-level install to `%LOCALAPPDATA%\Graphe`, no admin required, adds a Start Menu shortcut), or extract `graphe-<version>-windows-x86_64.zip` to a permanent folder and run `graphe.exe`. Requires 64-bit Windows 10 or 11 with a Direct3D 12 GPU. Because builds are not code-signed yet, click *More info* then *Run anyway* if Windows Defender SmartScreen appears.
- **macOS (Apple Silicon):** Open `graphe-<version>-macos-arm64.dmg` and drag `Graphe.app` into `Applications`. Requires macOS 14+ on Apple Silicon (Metal). On first launch for unsigned builds, right-click `Graphe.app` and choose *Open* (or approve it in *System Settings -> Privacy & Security -> Open Anyway*).
- **Linux (x86-64):** Extract `graphe-<version>-linux-x86_64.tar.gz` and run `./graphe` (or `./graphe.sh` to load the bundled `libwgpu_native.so`). Run `./install.sh` to install under `~/.local/share/graphe-app` and add a desktop launcher entry. Requires a Vulkan driver plus system Wayland or XCB, FreeType, HarfBuzz, and Fontconfig libraries.

Personal data (`notes.db` and user-imported packs) is stored in your OS app-data directory so upgrading to a new version keeps all notes, highlights, bookmarks, and saved workspaces intact:
- Windows: `%APPDATA%\Graphe`
- macOS: `~/Library/Application Support/Graphe`
- Linux: `$XDG_DATA_HOME/graphe` (`~/.local/share/graphe`)

For USB-drive portable mode, create an empty file named `graphe.portable` beside the executable so `user/notes.db` stays inside that folder. Override paths anytime with `--resources-dir <path>` and `--data-dir <path>`.

## Resource Packs

All 28 bundled packs are loaded as drop-in SQLite folders under `resources/<pack-id>/` (`manifest.toml` + `pack.db`). Toggle any pack on or off in **Pack library** (`Ctrl+L`).

| Pack | Kind | Contents | Upstream License |
| --- | --- | --- | --- |
| `bsb` | Bible | Berean Standard Bible (66 books, headings, poetry, footnotes, FTS5) | CC0 / Public Domain |
| `kjv` | Bible | King James Version 1769 (66 books, FTS5) | Public Domain |
| `web` | Bible | World English Bible (66 books, headings, poetry, footnotes, FTS5) | Public Domain |
| `asv` | Bible | American Standard Version 1901 (66 books, FTS5) | Public Domain |
| `lsv` | Bible | Literal Standard Version (66 books, FTS5) | CC BY-SA 4.0 |
| `sblgnt` | Bible | SBL Greek New Testament (27 books, Strong's word links) | CC BY 4.0 |
| `gnt` | Bible | Nestle 1904 Greek New Testament (27 books, Strong's word links) | Public Domain |
| `wlc` | Bible | Westminster Leningrad Codex Hebrew OT (39 books, RTL, Strong's links) | Public Domain |
| `berean-interlinear` | Alignment | 443,625 Hebrew and Greek aligned words, 13,876 lemmas | CC0 / Public Domain |
| `stepbible-lexicon` | Lexicon | 19,570 Greek and Hebrew entries (searchable by Strong's or transliteration) | CC BY 4.0 |
| `tsk` | Cross-refs | 344,799 ranked cross-references | Public Domain / CC BY 4.0 |
| `tyndale-notes` | Commentary | Tyndale Open Study Notes (15,169 entries) | CC BY-SA 4.0 |
| `calvin` | Commentary | John Calvin's Commentaries (7,332 entries) | Public Domain |
| `chrysostom` | Commentary | St. John Chrysostom Homilies (11,451 entries) | Public Domain |
| `church-fathers` | Commentary | Early Church Fathers catena across 23 authors (69,959 entries) | Public Domain |
| `aquinas` | Commentary | St. Thomas Aquinas Commentaries & Catena Aurea (9,476 entries) | Public Domain |
| `theophylact` | Commentary | Theophylact of Ohrid Commentaries (6,355 entries) | Public Domain |
| `keil-delitzsch` | Commentary | Keil & Delitzsch Old Testament Commentary (6,515 entries) | Public Domain |
| `matthew-henry` | Commentary | Matthew Henry Complete Commentary (4,124 entries) | Public Domain |
| `john-gill` | Commentary | John Gill's Exposition of the Entire Bible (29,707 entries) | Public Domain |
| `adam-clarke` | Commentary | Adam Clarke's Commentary (13,318 entries) | Public Domain |
| `barnes` | Commentary | Albert Barnes' New Testament Notes (7,431 entries) | Public Domain |
| `geneva` | Commentary | Geneva Bible Study Notes 1599 (14,680 entries) | Public Domain |
| `spurgeon-psalms` | Commentary | Spurgeon's Treasury of David, Psalms (2,662 entries) | Public Domain |
| `jfb` | Commentary | Jamieson-Fausset-Brown Commentary (19,464 entries) | Public Domain |
| `tyndale-dict` | Dictionary | Tyndale Open Bible Dictionary (5,914 articles, 45,580 verse links) | CC BY-SA 4.0 |
| `eastons-dict` | Dictionary | Easton's Bible Dictionary (3,962 articles, 22,900 verse links) | Public Domain |
| `naves-topical` | Dictionary | Nave's Topical Bible (5,319 topics, 68,595 verse links) | Public Domain |

To build or import custom packs (Bibles, commentaries, cross-references, interlinears, lexicons, or dictionaries), see [docs/IMPORT_RESOURCES.md](docs/IMPORT_RESOURCES.md) and [docs/PACK_SCHEMA.md](docs/PACK_SCHEMA.md).

<details>
<summary>Keyboard shortcuts and CLI flags</summary>

### Keyboard Shortcuts

On macOS, use `Cmd` where `Ctrl` is listed below.

| Key | Action |
| --- | --- |
| `Ctrl+K` or `/` | Command palette (passage jump, Strong's `G3056`/`H7225`, topics, FTS5 search, commands) |
| `Ctrl+G` | Book and chapter picker |
| `Ctrl+L` | Pack library (mount, rescan, import folder) |
| `Ctrl+,` | Preferences (visible tabs, reading layout, resource priority, highlight labels, copy format) |
| `?` | Quick guide and keyboard shortcuts |
| `Ctrl+I` | Toggle study inspector |
| `Ctrl+\` | Toggle 3-pane workbench |
| `Ctrl+D` / `Ctrl+Shift+D` | Split active pane right / down |
| `Ctrl+Shift+Z` / `Ctrl+W` | Zoom active pane / close active pane |
| `Ctrl+B` | Toggle bookmark on active verse |
| `Ctrl+Shift+F` | Toggle Zen reading mode |
| `[` / `]` or `Alt+Left` / `Alt+Right` | Previous / next chapter |
| `Ctrl+Shift+T` | Toggle theme (Linen / Obsidian) |
| `Esc` | Close overlay, exit Zen mode, or step back a column |

Right-click any English, Greek, or Hebrew word or verse for word study, 5-color highlights, notes, bookmarks, or formatted copying. Right-click any pane header or drag a pane header to split, dock, swap, or close panes.

### CLI Flags

```sh
./graphe --jump "John 1:1" --strongs G3056 --layout inspector
./graphe --jump "Gen 1:1" --strongs H7225 --workspace original
./graphe --jump "John 1:1" --workspace exegesis --theme linen
./graphe --resources-dir ./resources --data-dir ./user
```

</details>

## Build from Source

### 1. Build Resource Packs

Requires Python 3.10+ (standard library only).

```sh
# Download open-licensed datasets and build all 28 packs under resources/<pack-id>/
python3 pack-builder/build_starter_packs.py --download
python3 pack-builder/build_commentaries.py --download
python3 pack-builder/build_extra_packs.py --download

# Verify Bible packs and run pack-builder tests
python3 pack-builder/verify_pack.py --require-complete resources/bsb
python3 pack-builder/verify_pack.py --require-complete resources/kjv
python3 pack-builder/verify_pack.py --require-complete resources/web
python3 pack-builder/verify_pack.py --require-complete resources/asv
python3 pack-builder/verify_pack.py --require-complete resources/lsv
python3 pack-builder/verify_pack.py resources/gnt
python3 pack-builder/verify_pack.py resources/wlc
python3 pack-builder/verify_pack.py resources/sblgnt
python3 -m unittest discover -s pack-builder/tests -v
```

### 2. Build and Test Graphe (Blood `0.0.26`)

- **Linux:** Requires `blood` `0.0.26`, Clang 19+, a Vulkan driver, Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig development packages, and `wgpu-native` v29 in `/usr/local/{include/webgpu,lib}`.
- **macOS (Apple Silicon):** Requires `blood` `0.0.26` (`blood-0.0.26-macos-arm64.tar.gz`) and Xcode Command Line Tools (`xcode-select --install`). Uses Apple system frameworks (AppKit, Metal, CoreText) with no external libraries.
- **Windows:** Requires `blood` `0.0.26` (`blood-0.0.26-windows-x86_64.zip`), LLVM (`clang.exe`, `lld-link.exe`), and Visual Studio Build Tools with the Windows 10/11 SDK.

```sh
blood check
blood lint
blood test
blood build graphe_gui.main -o ./graphe

# Package release artifacts into dist/
python3 packaging/package_release.py --target linux-x86_64 --version v0.2.0
python3 packaging/package_release.py --target macos-arm64 --version v0.2.0
```

## Licensing

- **Source code (`core/`, `app-gui/`, `pack-builder/`):** Licensed under **MITNC-1.0** ([LICENSE](LICENSE)), a source-available license (MIT with an exclusion for Anthropic / Claude). It is not an OSI-approved open-source license.
- **Resource packs (`resources/`):** Each drop-in pack preserves its upstream open license in `manifest.toml` (Public Domain / CC0 and CC BY 4.0).
- **Bundled fonts (`resources/fonts/`):** SIL Open Font License 1.1 (Literata, EB Garamond, Noto Serif Hebrew, Inter, JetBrains Mono).
