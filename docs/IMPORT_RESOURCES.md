# Importing & Building Custom Resource Packs (BYOR Guide)

Graphe is **Bring Your Own Resource (BYOR)**. Every Bible, commentary, cross-reference set, interlinear alignment, lexicon, and topical/Bible dictionary is a folder under `resources/<pack-id>/` containing exactly two files:

```text
resources/<pack-id>/
  manifest.toml   # Pack metadata, kind, language, direction, license, attribution
  pack.db         # Read-only SQLite 3 database (pkg/bsqlite compatible)
```

Personal notes, highlights, bookmarks, and preferences live separately in `user/notes.db` and are never touched when adding, updating, or removing resource packs.

---

## 1. Quickstart for Humans

### Option A: Import from the app (`Ctrl+L`)
1. Open Graphe and press `Ctrl+L` (or click the `BSB` badge → **Pack library…**).
2. Click **+ Import pack**.
3. Enter the **absolute path** to a folder that contains both `manifest.toml` and `pack.db`, then press `Enter` (or click **Import**).
4. Graphe copies the folder into `resources/<folder-name>/` (refusing to overwrite an existing pack with the same folder name) and immediately mounts it.

### Option B: Drop a folder in manually
1. Copy your pack folder into `resources/<pack-id>/`.
2. In Graphe, press `Ctrl+L` and click **Rescan** (or restart Graphe).
3. Toggle packs on/off with the switch on each row. For `bible` packs, click **Set primary** or **Set pane 2** (or use the top-bar `[BSB]` translation popover).

### Rebuilding the bundled open-licensed packs
```sh
# 8 starter packs: BSB, KJV, GNT, WLC, TSK, Berean Interlinear, STEPBible Lexicon, JFB
python3 pack-builder/build_starter_packs.py --download

# 9 historical commentary packs: Calvin, Chrysostom, Early Church Fathers, Matthew Henry,
# Keil & Delitzsch, John Gill, Adam Clarke, Thomas Aquinas, Theophylact
python3 pack-builder/build_commentaries.py --download

# 11 extra packs: SBLGNT, WEB, ASV, LSV, Tyndale Open Study Notes, Barnes, Geneva,
# Spurgeon's Treasury of David, Tyndale Open Bible Dictionary, Easton's, Nave's Topical
python3 pack-builder/build_extra_packs.py --download
```

---

## 2. Quickstart for AI Agents (Complete Contract)

When converting a user's source data (USFM, CSV, TSV, JSON, Markdown, EPUB, SQLite, or SWORD export) into a Graphe pack, follow this contract exactly. Uses only Python's standard library (`sqlite3`) and helpers from [`pack-builder/canon.py`](../pack-builder/canon.py).

### Critical `pkg/bsqlite` v0.0.26 Hard Rules
Violating any of these will cause Graphe's pure-Blood SQLite engine to fail or misread the pack:

1. **Database PRAGMAs:** Always set:
   ```sql
   PRAGMA page_size = 4096;
   PRAGMA journal_mode = DELETE;
   ```
   Never ship `-wal` or `-shm` files.
2. **Standalone FTS5 only (Bible packs):**
   ```sql
   CREATE VIRTUAL TABLE verses_fts USING fts5(text);
   ```
   - **Do NOT** use `UNINDEXED` column modifiers (`bsqlite` v0.0.26 rejects them in FTS5 DDL).
   - **Do NOT** use `content=...` external-content tables or triggers.
   - Insert rows with explicit `rowid = verse_id`.
3. **Optimize and replace atomically:** Build into `pack.db.tmp`, run `ANALYZE;` then `VACUUM;`, close the connection, verify it, and move it into place with `os.replace(tmp_db, pack_db)`.
4. **Mixed-BiDi safety for LTR English text:** Do not leave a leading Hebrew/Arabic character at the start of an English verse (e.g., Psalm 119 acrostic letters). Keep Latin labels (`NUN. Thy word...`) or put the RTL text in its own `direction = "rtl"` pack.
5. **Single-line TOML values:** Graphe's parser in [`core/src/library.blood`](../core/src/library.blood) parses `key = "value"` and integer `key = 1` lines. Escape `\` as `\\` and `"` as `\"`; avoid multiline TOML strings and nested `[tables]`.

### Canonical `verse_id` Encoding (`BBCCCVVV`)
Every table across every pack kind keys verses by the same sortable 32-bit integer:

```text
verse_id = book_id * 1_000_000 + chapter * 1_000 + verse
```

- `book_id`: `1..66` (standard Protestant canon; import `BOOKS`, `BOOKS_BY_ID`, `BOOKS_BY_USFM`, `lookup_book`, `encode_verse_id`, and `parse_ref` from `pack-builder/canon.py`).
- `chapter`: `1..150`
- `verse`: `1..176` (max `999`)
- Examples: `Genesis 1:1` = `1001001`, `Psalms 119:105` = `19119105`, `John 1:1` = `43001001`, `Revelation 22:21` = `66022021`.
- For single-chapter books (`Obadiah` 31, `Philemon` 57, `2 John` 63, `3 John` 64, `Jude` 65), `chapter` is always `1`.

### Required `manifest.toml` Format
All 6 pack kinds require these 10 keys:

```toml
schema_version = 1
id = "my-pack"                      # Lowercase kebab-case; match folder name
kind = "bible"                      # bible | commentary | xref | alignment | lexicon | dictionary
name = "My Custom Resource"         # Full display title
short_name = "MCR"                  # Short badge shown in chrome/tabs (2-6 chars)
language = "en"                     # BCP-47 code (en, grc, he, la, mul, ...)
direction = "ltr"                   # "ltr" or "rtl"
version = "1.0"
license = "Public Domain"           # Or "CC BY 4.0", "Personal Use", etc.
attribution = "Source / copyright note shown in Pack Library footer."
```

Optional keys (recommended for provenance): `license_url`, `source_url`, `source_sha256`, `built_at` (ISO-8601 UTC), `book_count`, `chapter_count`, `verse_count`, `entry_count`, `word_count`, `strongs_count`.

---

## 3. SQLite Schema for Every Supported Pack Kind

### Kind 1: `bible`
Canonical DDL lives in [`pack-builder/schema.sql`](../pack-builder/schema.sql).

```sql
PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE books (
    book_id       INTEGER PRIMARY KEY CHECK(book_id BETWEEN 1 AND 66),
    usfm          TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL UNIQUE,
    short_name    TEXT NOT NULL,
    testament     TEXT NOT NULL CHECK(testament IN ('OT', 'NT')),
    chapter_count INTEGER NOT NULL CHECK(chapter_count > 0),
    verse_count   INTEGER NOT NULL CHECK(verse_count > 0)
);

CREATE TABLE chapters (
    book_id     INTEGER NOT NULL REFERENCES books(book_id),
    chapter     INTEGER NOT NULL CHECK(chapter > 0),
    verse_count INTEGER NOT NULL CHECK(verse_count > 0),
    PRIMARY KEY (book_id, chapter)
);

CREATE TABLE verses (
    verse_id     INTEGER PRIMARY KEY,
    book_id      INTEGER NOT NULL REFERENCES books(book_id),
    chapter      INTEGER NOT NULL CHECK(chapter > 0),
    verse        INTEGER NOT NULL CHECK(verse > 0),
    ref_label    TEXT NOT NULL,
    heading      TEXT,                        -- Optional pericope heading (NULL if none)
    text         TEXT NOT NULL,               -- Empty string '' for omitted verses
    para_start   INTEGER NOT NULL DEFAULT 0,  -- 1 starts a new paragraph
    poetry_level INTEGER NOT NULL DEFAULT 0,  -- 0=prose, 1=indent, 2=deep indent
    footnotes    TEXT                         -- Optional plain-text footnote (| separated)
);

CREATE INDEX idx_verses_book_chapter ON verses(book_id, chapter, verse);
CREATE VIRTUAL TABLE verses_fts USING fts5(text);
```

- `meta` must include `("schema_version", "1")` plus `pack_id`, `kind`, `name`, `short_name`, `language`, `direction`, `license`, `book_count`, `chapter_count`, `verse_count`.
- `verses_fts` rowid must match `verses.verse_id`.

### Kind 2: `commentary`
```sql
PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE entries (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id        INTEGER NOT NULL,
    chapter        INTEGER NOT NULL,
    start_verse_id INTEGER NOT NULL,
    end_verse_id   INTEGER NOT NULL,
    author         TEXT NOT NULL,
    ref_label      TEXT NOT NULL,
    body           TEXT NOT NULL
);

CREATE INDEX idx_comm_range ON entries(book_id, chapter, start_verse_id, end_verse_id);
```

- Graphe matches any row where `book_id = ? AND chapter = ? AND start_verse_id <= ? AND end_verse_id >= ?`.
- For verse-range comments (e.g., John 1:1–5), set `start_verse_id = 43001001`, `end_verse_id = 43001005`, `ref_label = "John 1:1-5"`.
- Multiple commentary packs can be mounted simultaneously; Graphe aggregates them all in the **Comm** tab.

### Kind 3: `xref` (Cross-References)
```sql
PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE xrefs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    from_verse_id INTEGER NOT NULL,
    to_start_id   INTEGER NOT NULL,
    to_end_id     INTEGER NOT NULL,
    votes         INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX idx_xrefs_from ON xrefs(from_verse_id, votes DESC);
```

### Kind 4: `alignment` (Reverse Interlinear)
```sql
PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE words (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    verse_id   INTEGER NOT NULL,
    word_ord   INTEGER NOT NULL,
    lang       TEXT NOT NULL,        -- "grc" or "he"
    original   TEXT NOT NULL,        -- Greek or pointed Hebrew token
    translit   TEXT NOT NULL,
    strongs    TEXT NOT NULL,        -- Canonical without leading zeros: "G3056", "H7225"
    morph      TEXT NOT NULL,
    morph_desc TEXT NOT NULL,
    english    TEXT NOT NULL
);

CREATE INDEX idx_words_verse ON words(verse_id, word_ord);
CREATE INDEX idx_words_strongs ON words(strongs, verse_id);

CREATE TABLE strongs_totals (
    strongs     TEXT PRIMARY KEY,
    total_count INTEGER NOT NULL
);

CREATE TABLE strongs_freq (
    strongs     TEXT NOT NULL,
    gloss       TEXT NOT NULL,
    occurrences INTEGER NOT NULL,
    PRIMARY KEY (strongs, gloss)
);

CREATE INDEX idx_freq_strongs ON strongs_freq(strongs, occurrences DESC);
```

### Kind 5: `lexicon`
```sql
PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE entries (
    strongs     TEXT PRIMARY KEY,    -- Canonical without leading zeros: "G3056", "H7225"
    lang        TEXT NOT NULL,       -- "grc" or "he"
    lemma       TEXT NOT NULL,
    translit    TEXT NOT NULL,
    morph       TEXT NOT NULL,
    short_gloss TEXT NOT NULL,
    definition  TEXT NOT NULL        -- Plain text (strip HTML tags; no leading ": ")
);
```

> **Note:** Strong's IDs in both `alignment` and `lexicon` strip leading zeros (`G0746` → `G746`, `H07225` → `H7225`).

### Kind 6: `dictionary` (Topical Indexes & Bible Dictionaries)
```sql
PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE entries (
    id            INTEGER PRIMARY KEY,
    headword      TEXT NOT NULL,
    headword_norm TEXT NOT NULL,              -- lowercase ASCII trimmed for exact/prefix lookup
    category      TEXT NOT NULL DEFAULT '',   -- e.g. "Dictionary", "Topical", "Person", "Place"
    summary       TEXT NOT NULL DEFAULT '',   -- short 1-2 line blurb shown in search results
    body          TEXT NOT NULL               -- full plain-text article or topical outline
);
CREATE INDEX idx_dict_norm ON entries(headword_norm);

CREATE TABLE entry_refs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_id     INTEGER NOT NULL REFERENCES entries(id),
    verse_id     INTEGER NOT NULL,
    end_verse_id INTEGER NOT NULL,
    ref_label    TEXT NOT NULL
);
CREATE INDEX idx_dict_refs_entry ON entry_refs(entry_id, id);
CREATE INDEX idx_dict_refs_verse ON entry_refs(verse_id, end_verse_id);

CREATE VIRTUAL TABLE entries_fts USING fts5(headword, summary, body);
```

- `entries_fts` must be standalone FTS5 (no `UNINDEXED` or `content=...`) with explicit `rowid = entries.id`.
- `entry_refs` powers both clickable Scripture links inside articles and live verse-linked topics in the **Topics** tab.
- Multiple `dictionary` packs can be mounted simultaneously; Graphe searches and aggregates them in the **Topics** tab and `Ctrl+K`.

---

## 4. Minimal Python Builder Templates (Stdlib Only)

### Build a custom `bible` pack
Reuse `pack-builder/build_bsb.py` directly instead of re-implementing SQLite insertion and verification:

```python
from pathlib import Path
import sys

sys.path.insert(0, "pack-builder")
from build_bsb import VerseRecord, build_bible_pack
from canon import encode_verse_id, lookup_book

book = lookup_book("John")
records = [
    VerseRecord(
        verse_id=encode_verse_id(book.book_id, 1, 1),
        book_id=book.book_id,
        chapter=1,
        verse=1,
        ref_label=f"{book.name} 1:1",
        heading="The Beginning",   # optional
        text="In the beginning was the Word...",
        para_start=1,              # optional (0 or 1)
        poetry_level=0,            # optional (0, 1, or 2)
        footnotes=None,            # optional plain text
    ),
]

meta = {
    "schema_version": 1,
    "id": "my-bible",
    "kind": "bible",
    "name": "My Bible Translation",
    "short_name": "MYB",
    "language": "en",
    "direction": "ltr",            # use "rtl" for Hebrew/Arabic packs
    "version": "1.0",
    "license": "Personal Use",
    "license_url": "",
    "attribution": "Converted locally for personal study.",
    "source_url": "local://my-bible",
}

# Set require_complete=True for full 66-book / 1,189-chapter Bibles
build_bible_pack(
    records,
    Path("resources/my-bible"),
    metadata=meta,
    source_sha256="local",
    require_complete=False,
)
```

For existing USFM files (`.usfm`/`.sfm`, directory, or `.zip`), run:
```sh
python3 pack-builder/build_bsb.py --input /path/to/usfm.zip --output resources/my-bible --allow-partial
```
*(Update the generated `manifest.toml` metadata fields afterward if it is not BSB.)*

### Build a custom `commentary` pack
```python
import os, sqlite3, sys
from pathlib import Path

sys.path.insert(0, "pack-builder")
from canon import encode_verse_id, lookup_book

out_dir = Path("resources/my-notes-commentary")
out_dir.mkdir(parents=True, exist_ok=True)
tmp_db = out_dir / "pack.db.tmp"
if tmp_db.exists():
    tmp_db.unlink()

book = lookup_book("John")
rows = [
    (
        book.book_id,
        1,
        encode_verse_id(book.book_id, 1, 1),
        encode_verse_id(book.book_id, 1, 1),
        "My Study Notes",
        "John 1:1",
        "Plain-text commentary body. Separate paragraphs with blank lines.",
    ),
]

conn = sqlite3.connect(tmp_db)
try:
    conn.executescript("""
        PRAGMA page_size = 4096;
        PRAGMA journal_mode = DELETE;
        CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            chapter INTEGER NOT NULL,
            start_verse_id INTEGER NOT NULL,
            end_verse_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            ref_label TEXT NOT NULL,
            body TEXT NOT NULL
        );
        CREATE INDEX idx_comm_range ON entries(book_id, chapter, start_verse_id, end_verse_id);
    """)
    with conn:
        conn.executemany(
            "INSERT INTO entries(book_id, chapter, start_verse_id, end_verse_id, author, ref_label, body) VALUES (?, ?, ?, ?, ?, ?, ?)",
            rows,
        )
        conn.executemany(
            "INSERT INTO meta(key, value) VALUES (?, ?)",
            [("schema_version", "1"), ("pack_id", "my-notes-commentary"), ("kind", "commentary"), ("entry_count", str(len(rows)))],
        )
    conn.execute("ANALYZE")
    conn.execute("VACUUM")
finally:
    conn.close()

os.replace(tmp_db, out_dir / "pack.db")
(out_dir / "manifest.toml").write_text(
    'schema_version = 1\n'
    'id = "my-notes-commentary"\n'
    'kind = "commentary"\n'
    'name = "My Study Notes"\n'
    'short_name = "MSN"\n'
    'language = "en"\n'
    'direction = "ltr"\n'
    'version = "1.0"\n'
    'license = "Personal Use"\n'
    'attribution = "Personal commentary notes."\n',
    encoding="utf-8",
)
```

---

## 5. Verification Checklist

1. **Bible packs:** Run the verifier (add `--require-complete` for full 66-book Bibles):
   ```sh
   python3 pack-builder/verify_pack.py resources/<pack-id>
   python3 pack-builder/verify_pack.py --require-complete resources/<pack-id>
   ```
2. **Non-Bible packs (`commentary`, `xref`, `alignment`, `lexicon`):** Confirm SQLite integrity, row count, and `manifest.toml` keys:
   ```sh
   python3 -c '
   import sqlite3, tomllib, pathlib
   p = pathlib.Path("resources/<pack-id>")
   m = tomllib.loads((p / "manifest.toml").read_text())
   for k in ("schema_version","id","kind","name","short_name","language","direction","version","license","attribution"):
       assert k in m, f"missing {k}"
   c = sqlite3.connect(p / "pack.db")
   assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
   print(m["id"], m["kind"], c.execute("SELECT name FROM sqlite_master WHERE type=\"table\"").fetchall())
   '
   ```
3. **In-app smoke test:**
   ```sh
   blood test
   ./graphe --library
   ```
   Confirm the pack appears in **Pack library** (`Ctrl+L`) with its short badge, file size, and license/attribution footer.

---

## 6. Reference Files
- Full schema & parser contract: [`docs/PACK_SCHEMA.md`](PACK_SCHEMA.md)
- Canonical 66-book table & reference parser: [`pack-builder/canon.py`](../pack-builder/canon.py)
- Canonical Bible DDL: [`pack-builder/schema.sql`](../pack-builder/schema.sql)
- Starter pack builders: [`pack-builder/build_bsb.py`](../pack-builder/build_bsb.py), [`pack-builder/build_starter_packs.py`](../pack-builder/build_starter_packs.py)
- Multi-commentary builder: [`pack-builder/build_commentaries.py`](../pack-builder/build_commentaries.py)
- Core pack loader (ground truth for queries): [`core/src/pack.blood`](../core/src/pack.blood), [`core/src/library.blood`](../core/src/library.blood)
