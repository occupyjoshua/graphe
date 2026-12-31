# Graphe — *written in Blood*

> A lightweight, offline-first, open-source-friendly Logos Bible study competitor built in **Blood** (`anomalyco/blood`), developed live on weekly Occupy Tuesday Workshop streams.

## 1. Locked Decisions (Dec 26, 2026)

- **Name & Tagline:** `graphe` (*γραφή*) — *"written in Blood"*
- **Language & Stack:** **Blood** (`anomalyco/blood`), split into a **headless core engine** (`core/`) + thin UI frontends:
  - **v0.1:** Native GPU GUI via Blood's built-in `pkg/ui` (HarfBuzz + FreeType + Vulkan/Wayland/XCB)
  - **v0.2+:** Terminal UI via `pkg/tui` sharing the exact same `core/` engine
- **Storage & Search:** Pure-Blood SQLite with FTS5 (`pkg/bsqlite` / `sql.sqlite`)
- **Offline-First:** Zero in-app networking in v0.1 (avoids Blood's pre-alpha unaudited TLS/crypto). Reproducible pack-builder scripts live in git; pre-built offline starter packs ship attached to GitHub Releases.
- **License & Repo:**
  - **Codebase:** **MITNC-1.0** ("MIT + No Claude"), labeled plainly as source-available in `README.md`.
  - **Resource Packs:** Preserve upstream open licenses (**Public Domain / CC0** and **CC BY 4.0**) so packs remain compatible with upstream open-Bible datasets (Berean, STEPBible, MACULA, OSHB).
  - **Repo staging:** Local-only git repo during early stream development; push to public GitHub at **v0.1**.

## 2. v0.1 Core Study Loop

1. **Linked multi-pane workspace:** Side-by-side panes (e.g., BSB + KJV, Treasury of Scripture Knowledge cross-references, commentary) synced by verse ("Link Set A").
2. **Instant command-bar jump & search:** Jump by reference (`Rom 8:1`, `1 Cor 13:4-7`) and run instant FTS5 full-text and Strong's/lemma search across mounted packs.
3. **English-first reverse-interlinear inspector:** Click any English word in BSB to inspect its Greek/Hebrew lemma, transliteration, Strong's ID, morphology, lexicon gloss, and clickable verse occurrences in a side/bottom panel. *(Full RTL Hebrew reading panes deferred to v0.2 if `pkg/ui` BiDi is rough.)*

## 3. Modular BYOR Pack Architecture (Day 1)

Every resource—including the default starter bundle—is a drop-in pack inside `resources/<pack-id>/`:

```text
resources/
  bsb/
    manifest.toml   # pack id, kind (bible|lexicon|alignment|xref|commentary|notes|factbook), version, license, attribution
    pack.db         # bsqlite database with FTS5 indexes
  kjv/
  berean-interlinear/
  stepbible-lexicon/
  tsk/
  jfb-commentary/
user/
  notes.db          # personal notes, highlights, bookmarks, saved layouts (isolated from resource packs)
```

- **Default v0.1 Starter Pack (PD + CC BY 4.0):**
  - **Bibles (PD / CC0):** Berean Standard Bible (BSB), KJV
  - **Original-Language Alignment & Lexicons (PD / CC BY 4.0):** Berean Interlinear (`BSB-publishing/bsb2usfm`) + STEPBible (`STEPBible/STEPBible-Data`) morphology & concise lexicons
  - **Cross-References & Commentaries (PD):** Treasury of Scripture Knowledge (TSK) + 1–2 classic commentaries (Jamieson-Fausset-Brown / Matthew Henry)
- **BYOR Importers (v0.2+):** USFM, Markdown/Obsidian, EPUB, CrossWire SWORD modules, plus optional personal-use API bridge (e.g., ESV API with user's own key) without ever making the app dependent on proprietary publishers.

## 4. Open Pack Ecosystem Roadmap (Post-v0.1 / Community GitHub Repo)

Rather than creating an AI-translated English Bible (low reader trust, doctrinal edit wars, LLM copyright-memorization risk), apply the **AI-draft + human GitHub PR review** model to high-value, open-licensed `graphe` resource packs compiled into `.db` releases:

1. **Modernized, Verse-Linked Public-Domain Classics:** Clean OCR, standardize canonical verse IDs, and add optional side-by-side modern-English readability passes for Calvin, Chrysostom, Augustine, Spurgeon, Matthew Henry, JFB, Easton's/ISBE.
2. **Open NET-Style Translation & Study Notes Pack (CC0 / CC BY):** Attach GitHub-reviewed notes to BSB + STEPBible/MACULA word IDs explaining textual variants, lexical range, and translation divergences.
3. **Open Factbook Pack:** Unify STEPBible/MACULA entity data with public-domain Bible dictionaries (people, places, events, timelines) into one linked `pack.db`.

## 5. Planned Codebase Layout

```text
graphe/
  PLAN.md
  LICENSE              # MITNC-1.0
  core/                # headless Blood engine: ref parser, Library/pack loader, FTS5 search, interlinear resolver
  pack-builder/        # reproducible ingest scripts -> manifest.toml + pack.db
  app-gui/             # pkg/ui native GPU desktop app
  app-tui/             # (v0.2) pkg/tui terminal app sharing core/
  resources/           # drop-in resource packs (gitignored prebuilt .db; scripts tracked)
  user/                # local user notes/highlights/layouts
```

## 6. Tuesday Workshop Stream Roadmap (Desktop — `omarchy-desktop`)

- **Pre-Stream (off-stream):** Install Blood toolchain + verify `pkg/ui`, Greek/Hebrew glyph rendering, and `pkg/bsqlite` FTS5 on both `omarchy` (laptop) and `omarchy-desktop` (stream machine).
- **Stream 1 — Vertical Slice #1:** Scaffold `graphe`, build passage parser (with Blood `verify` property tests), ingest BSB into the first resource pack, and render a readable, FTS5-searchable chapter in `pkg/ui`.
- **Stream 2 — Linked Multi-Pane Study:** Add multi-pack `Library` mounting, build KJV + TSK + commentary packs, and wire verse-synced split panes ("Link Set A").
- **Stream 3 — Click-a-Word Reverse Interlinear:** Ingest Berean/STEPBible word alignment + lexicons, add clickable word tokens in `pkg/ui`, and build the Greek/Hebrew word-study inspector + lemma occurrence search.
- **Stream 4 — Polish & v0.1 Public Launch:** UI polish, pack license/attribution viewer, honest Blood stress-test verdict (ownership, `needs`, `verify`, `bsqlite`, `pkg/ui`), cut offline starter pack release, push public GitHub repo.

### Backlog / Fun Extras
- **Easter Egg Theme — *"Written in Blood"* mode:** Hidden/toggleable meme theme that literally looks written in blood (aged parchment or dark obsidian background + deep crimson ink/accents + gothic/calligraphic vibe) as a nod to the tagline.

## 7. Pre-Stream Blood Smoke Test Results (Dec 28, 2026)

### Laptop (`omarchy` — Verified Complete)
- **Toolchain:** `blood 0.0.26 (#9278c48e, store vintage #33f2e756)` installed at `~/.blood/toolchains/v0.0.26`, symlinked to `~/.local/bin/blood`.
- **Native UI Renderer (`wgpu-native v29.0.1.1`):** Installed `include/webgpu/{webgpu.h,wgpu.h}` to `/usr/local/include/webgpu/` and `libwgpu_native.so` to `/usr/local/lib/` + `ldconfig`. `pkg/ui` links `/usr/local/lib/libwgpu_native.so` natively with **zero `BLOOD_CC` wrapper** and compiler caches enabled.
- **`blood check` & `blood test`:** Passed (`ok: check`, `2 passed, 0 failed`).
- **`pkg/bsqlite` + FTS5:** Passed simultaneous dual-handle pack DBs (`pack_bible.db` + `pack_lex.db`) and Unicode FTS5 `MATCH` queries: `bsqlite dual-handle OK | FTS5 hits: en=1, grc=1, he=1 | G3056=word, speech, divine reason`.
- **Live `pkg/ui` Wayland/Vulkan Window + Glyphs:** Opened cleanly on Hyprland (`621x750`); screenshot verified in `smoke-laptop.png`. English, polytonic Greek (breathings, circumflexes, iota subscripts), and pointed RTL Hebrew (`direction: .RightToLeft`, all niqqud/dagesh/shin-dot marks) all rendered cleanly via HarfBuzz + FreeType.

### Desktop (`omarchy-desktop` — Stream Machine)
- **Toolchain & Core Engine (Verified):** `blood 0.0.26` installed and symlinked to `~/.local/bin/blood`; `blood check`, `blood test` (`2 passed`), `blood build`, and dual-handle `bsqlite` + Unicode FTS5 (`en=1, grc=1, he=1`) all passed.
- **Native UI Renderer (`wgpu-native v29.0.1.1` — Verified):** Installed `include/webgpu/{webgpu.h,wgpu.h}` to `/usr/local/include/webgpu/` and `libwgpu_native.so` to `/usr/local/lib/` + `ldconfig`. `blood build blood_smoke.main -o /tmp/blood-smoke/smoke-bin` succeeded and `ldd` confirmed `libwgpu_native.so => /usr/local/lib/libwgpu_native.so`.
- **Live `pkg/ui` Wayland/Vulkan Window (Launch Verified; Visual Screenshot Pending Unlock):** `/tmp/blood-smoke/smoke-bin` launched cleanly on Hyprland (printed `bsqlite dual-handle OK | FTS5 hits: en=1, grc=1, he=1 | G3056=word, speech, divine reason` and mapped `"Graphe Smoke Test"`, `1896x1032` on workspace 1). `grim` visual glyph capture (`smoke-desktop.png`) is blocked while `omarchy-desktop` is on the lockscreen; re-run capture once unlocked.

### Gotchas Caught Off-Stream (Saved Stream 1)
1. **Linux `pkg/ui` requires `wgpu-native v29` in `/usr/local`:** Without `webgpu/webgpu.h` + `wgpu.h` + `libwgpu_native.so`, builds succeed for headless tests only and `ui.app.run` exits `2` at runtime. Installing into `/usr/local/{include/webgpu,lib}` matches `pkg/ui/package.blood` directly—no wrapper needed (note: `$HOME/.local/...` headers are rejected by Blood's external-package FFI path check).
2. **Clang `23.1.5` warning on Arch/Omarchy:** Blood warns `Clang 23.1.5 has a known loop-vectorization miscompile at -O2/-O3; upgrade to Clang 23.1.8+ or set BLOOD_CC to another Clang 16+ driver`. Fine for dev builds during Streams 1–3; upgrade Clang before cutting `--release` v0.1 binaries.
3. **Blood `v0.0.26` syntax notes:** `ui.Direction.RightToLeft` (not `.Rtl`); `test "..."` blocks take no `needs`/`fails` clause (use `provide { std.sys.Host } { ... }` and `?` directly inside); `bsqlite.Database` is a `linear struct` (pair `open_rw` with `defer db.close()`).
