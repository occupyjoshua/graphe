# Graphe — Project Plan

Offline Bible study desktop application built in **Blood** (`v0.0.26`) with a headless SQLite/FTS5 core (`core/`) and a native GPU frontend (`app-gui/`). See [NOW.md](NOW.md) for current verified status and [BACKLOG.md](BACKLOG.md) for active tasks.

## Architecture Decisions
- **Split core and UI:** `core/` holds canon/reference parsing, pack discovery, query resolvers, and `user/notes.db` persistence; `app-gui/` renders via Blood's `pkg/ui` (Metal on macOS, Direct3D 12 on Windows, Vulkan on Linux).
- **Offline-only runtime:** Zero network calls or accounts at runtime. Reproducible Python builders in `pack-builder/` compile 28 open-licensed packs into `resources/<pack-id>/{manifest.toml,pack.db}`.
- **Isolated user data:** Notes, highlights, bookmarks, and workspace layouts live in OS app-data (`%APPDATA%\Graphe`, `~/Library/Application Support/Graphe`, `~/.local/share/graphe`) so upgrades preserve user data. Opt into folder-local portable mode with a `graphe.portable` marker file.
- **Licensing:** Source code under `MITNC-1.0` (`LICENSE`); resource packs preserve their upstream Public Domain / CC0 / CC BY / CC BY-SA licenses in each `manifest.toml`.

## Post-v0.2 Roadmap
- **Additional open packs:** Septuagint (LXX) with morphology/alignment, modernized public-domain commentaries, and an open Factbook pack.
- **Direct file importers:** In-app conversion of SWORD, USFM, Markdown/Obsidian, and EPUB sources into `resources/<pack-id>/`.
- **Code signing:** Windows Authenticode and macOS Developer ID notarization once beta testing stabilizes.
- **Terminal frontend (`app-tui/`):** Optional `pkg/tui` client sharing `core/`.
