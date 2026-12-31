# Graphe Resource Pack Schema & Core Contract (v1)

This document defines the exact contract shared between `pack-builder/` (Python pack builders) and `core/` (headless Blood engine using `pkg/bsqlite`).

## 1. Directory Layout

Every resource pack is a self-contained directory inside `resources/<pack-id>/`:

```text
resources/<pack-id>/
  manifest.toml   # Pack metadata, kind, license, attribution, build stats
  pack.db         # SQLite 3 database with FTS5 indexes
```

Personal user data lives separately in `user/notes.db` (schema in `user/schema.sql`) and is never mixed into `resources/`.

## 2. Canonical `verse_id` Encoding (`BBCCCVVV`)

Every verse across every Bible, alignment, cross-reference, commentary, and note uses the same sortable 32-bit integer key:

```text
verse_id = book_id * 1_000_000 + chapter * 1_000 + verse
```

- `book_id`: `1..66` in standard Protestant canonical order (`1` = Genesis, `19` = Psalms, `40` = Matthew, `66` = Revelation).
- `chapter`: `1..150`
- `verse`: `1..176` (max 999)
- Examples:
  - Genesis 1:1 -> `1_001_001` (`1001001`)
  - Psalms 119:176 -> `19_119_176` (`19119176`)
  - Romans 8:1 -> `45_008_001` (`45008001`)
  - Revelation 22:21 -> `66_022_021` (`66022021`)

Decoding:
- `book_id = verse_id / 1_000_000`
- `chapter = (verse_id / 1_000) % 1_000`
- `verse   = verse_id % 1_000`

Range queries for a chapter or multi-chapter passage use `WHERE verse_id BETWEEN start_id AND end_id`, where an omitted start verse maps to `1` and an omitted end verse maps to `999`.

## 3. `manifest.toml` Specification

Required keys for all packs:

| Key | Type | Example |
|---|---|---|
| `schema_version` | integer | `1` |
| `id` | string | `"bsb"` |
| `kind` | string | `"bible"` \| `"lexicon"` \| `"alignment"` \| `"xref"` \| `"commentary"` \| `"notes"` \| `"factbook"` |
| `name` | string | `"Berean Standard Bible"` |
| `short_name` | string | `"BSB"` |
| `language` | string (BCP-47) | `"en"`, `"grc"`, `"he"` |
| `direction` | string | `"ltr"` \| `"rtl"` |
| `version` | string | `"2024.1"` |
| `license` | string | `"Public Domain (CC0 1.0)"` |
| `attribution` | string | Upstream attribution text |

Optional/build-populated keys: `license_url`, `source_url`, `source_sha256`, `built_at` (ISO-8601 UTC), `book_count`, `chapter_count`, `verse_count`.

## 4. Bible Pack SQLite Schema (`pack.db`)

Defined verbatim in `pack-builder/schema.sql`. Designed for full compatibility with both standard SQLite 3 and Blood's pure-Blood `pkg/bsqlite`:

- `meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)`
- `books (book_id INTEGER PRIMARY KEY, usfm TEXT NOT NULL UNIQUE, name TEXT NOT NULL, short_name TEXT NOT NULL, testament TEXT NOT NULL, chapter_count INTEGER NOT NULL, verse_count INTEGER NOT NULL)`
- `chapters (book_id INTEGER NOT NULL, chapter INTEGER NOT NULL, verse_count INTEGER NOT NULL, PRIMARY KEY (book_id, chapter))`
- `verses (verse_id INTEGER PRIMARY KEY, book_id INTEGER NOT NULL, chapter INTEGER NOT NULL, verse INTEGER NOT NULL, ref_label TEXT NOT NULL, heading TEXT, text TEXT NOT NULL)`
- `verses_fts`: standalone FTS5 virtual table (`CREATE VIRTUAL TABLE verses_fts USING fts5(text)`), populated with explicit `rowid = verse_id` (avoids `UNINDEXED`, which `bsqlite` v0.0.26 does not parse in FTS5 DDL). Joins (`JOIN verses v ON v.verse_id = verses_fts.rowid`) and direct `SELECT rowid, text FROM verses_fts WHERE verses_fts MATCH ?` queries both work cleanly.

## 5. Passage Reference Parser Contract (`core/`)

Shared golden test vectors live in `core/tests/ref_parser_cases.json`. Both `pack-builder/canon.py` and Blood's `core/` parser must agree on every case:

- Case-insensitive, whitespace-tolerant, period-tolerant (`Rom. 8:1`, `1 Cor. 13:4-7`).
- Accepts standard abbreviations, USFM codes (`GEN`, `1CO`, `PHP`, `PHM`, `JHN`), Roman numeral prefixes (`I`, `II`, `III`), and spaced/unspaced book numbers (`1Cor`, `1 Cor`, `1st Cor`).
- Accepts `-`, `–` (en-dash), and `—` (em-dash) as range separators.
- Single-chapter books (`Obadiah`, `Philemon`, `2 John`, `3 John`, `Jude`):
  - Bare book name (`Jude`) -> full chapter 1 (`chapter_only: 1..1`).
  - `Book V` (`Jude 3`) -> `1:3`.
  - `Book V1-V2` (`Phlm 4-7`) -> `1:4-7`.
  - `Book 1:V` (`Jude 1:3`) -> `1:3`.
- Multi-chapter books:
  - `Rom 8` -> whole chapter 8.
  - `Gen 1-3` -> whole chapters 1 through 3.
  - `Rom 8:1` -> single verse `8:1`.
  - `1 Cor 13:4-7` -> verse range `13:4` to `13:7`.
  - `Gen 1:26-2:3` -> cross-chapter range `1:26` to `2:3`.
- Rejects chapter `0`, verse `0`, chapter > book's canonical `chapter_count`, inverted ranges (`Rom 8:10-5`, `Gen 3-1`, `Gen 2:1-1:5`), unknown books, and trailing garbage.

### Property Invariants for Blood `verify` / `std.Tape`

1. **No panics on arbitrary input:** `parse_ref(any_utf8)` always returns `Ok(PassageRef)` or `Err(ParseError)`.
2. **Round-trip idempotence:** For every `Ok(r)`, `parse_ref(r.format()) == Ok(r)`.
3. **Monotonic `verse_id` bounds:** For every `Ok(r)`, `1_001_001 <= r.start_verse_id() <= r.end_verse_id() <= 66_022_999`.
4. **Canonical chapter bounds:** For every `Ok(r)`, `1 <= r.start_chapter <= r.end_chapter <= book(r.book_id).chapter_count`.
