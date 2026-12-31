-- Graphe Bible Resource Pack Schema (v1)
-- Compatible with SQLite 3 and Blood pkg/bsqlite (standalone FTS5 virtual table).

PRAGMA page_size = 4096;
PRAGMA journal_mode = DELETE;

CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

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
    heading      TEXT,
    text         TEXT NOT NULL,
    para_start   INTEGER NOT NULL DEFAULT 0,
    poetry_level INTEGER NOT NULL DEFAULT 0,
    footnotes    TEXT
);

CREATE INDEX idx_verses_book_chapter ON verses(book_id, chapter, verse);

-- Standalone FTS5 table keyed by rowid = verses.verse_id.
-- Note: bsqlite 0.0.26 does not accept column-level UNINDEXED modifiers,
-- so verses_fts indexes only `text`; ref labels derive from rowid = BBCCCVVV.
CREATE VIRTUAL TABLE verses_fts USING fts5(
    text
);
