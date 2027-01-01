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

## 6. Post-v0.1 Roadmap

- **Terminal Frontend (`app-tui/`):** Shared `core/` engine rendered with `pkg/tui`.
- **Additional Importers:** USFM, Markdown/Obsidian, EPUB, and CrossWire SWORD module converters into the standard `resources/<pack-id>/` format.
- **Additional Open-Licensed Packs:** WEB, ASV, Easton's/ISBE dictionaries, and open translation/textual notes.
