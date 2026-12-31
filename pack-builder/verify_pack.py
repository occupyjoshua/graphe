#!/usr/bin/env python3
"""Verify a Graphe Bible resource pack directory (manifest.toml + pack.db).

Checks TOML manifest keys, SQLite integrity, canonical verse_id consistency,
book/chapter/verse aggregate counts, and FTS5 index parity + query execution.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sqlite3
import sys
import tomllib
from typing import Dict, List

REQUIRED_MANIFEST_KEYS = (
    "schema_version",
    "id",
    "kind",
    "name",
    "short_name",
    "language",
    "direction",
    "version",
    "license",
    "attribution",
)


class PackVerificationError(RuntimeError):
    """Raised when a pack fails schema, integrity, or manifest verification."""


def verify_manifest(manifest_path: Path) -> Dict[str, object]:
    if not manifest_path.is_file():
        raise PackVerificationError(f"missing manifest: {manifest_path}")
    with manifest_path.open("rb") as fh:
        data = tomllib.load(fh)
    missing = [k for k in REQUIRED_MANIFEST_KEYS if k not in data]
    if missing:
        raise PackVerificationError(f"manifest missing required keys: {missing}")
    if data["schema_version"] != 1:
        raise PackVerificationError(
            f"unsupported schema_version: {data['schema_version']!r}"
        )
    if data["direction"] not in ("ltr", "rtl"):
        raise PackVerificationError(f"invalid direction: {data['direction']!r}")
    return data


def verify_pack_db(
    db_path: Path, *, require_complete: bool = False
) -> Dict[str, int]:
    if not db_path.is_file():
        raise PackVerificationError(f"missing database: {db_path}")

    uri = f"file:{db_path.resolve()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        integrity = conn.execute("PRAGMA integrity_check").fetchone()
        if not integrity or integrity[0] != "ok":
            raise PackVerificationError(f"SQLite integrity_check failed: {integrity}")

        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')"
            )
        }
        for required in ("meta", "books", "chapters", "verses", "verses_fts"):
            if required not in tables:
                raise PackVerificationError(f"missing required table: {required}")

        meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
        if meta.get("schema_version") != "1":
            raise PackVerificationError(
                f"meta.schema_version != '1': {meta.get('schema_version')!r}"
            )

        book_count = conn.execute("SELECT count(*) FROM books").fetchone()[0]
        chapter_count = conn.execute("SELECT count(*) FROM chapters").fetchone()[0]
        verse_count = conn.execute("SELECT count(*) FROM verses").fetchone()[0]
        fts_count = conn.execute("SELECT count(*) FROM verses_fts").fetchone()[0]

        if verse_count <= 0:
            raise PackVerificationError("verses table is empty")
        if fts_count != verse_count:
            raise PackVerificationError(
                f"verses_fts count ({fts_count}) != verses count ({verse_count})"
            )

        books_verse_sum = conn.execute(
            "SELECT coalesce(sum(verse_count), 0) FROM books"
        ).fetchone()[0]
        chapters_verse_sum = conn.execute(
            "SELECT coalesce(sum(verse_count), 0) FROM chapters"
        ).fetchone()[0]
        if books_verse_sum != verse_count or chapters_verse_sum != verse_count:
            raise PackVerificationError(
                f"aggregate verse mismatch: verses={verse_count}, "
                f"books_sum={books_verse_sum}, chapters_sum={chapters_verse_sum}"
            )

        bad_ids = conn.execute(
            """
            SELECT count(*) FROM verses
            WHERE verse_id != (book_id * 1000000 + chapter * 1000 + verse)
            """
        ).fetchone()[0]
        if bad_ids:
            raise PackVerificationError(
                f"{bad_ids} verse(s) have non-canonical verse_id encoding"
            )

        unmatched_fts = conn.execute(
            """
            SELECT count(*) FROM verses v
            LEFT JOIN verses_fts f ON f.rowid = v.verse_id
            WHERE f.rowid IS NULL
            """
        ).fetchone()[0]
        if unmatched_fts:
            raise PackVerificationError(
                f"{unmatched_fts} verse(s) missing matching rowid in verses_fts"
            )

        # Verify FTS5 MATCH works on an actual word from the first verse.
        sample_row = conn.execute(
            "SELECT verse_id, text FROM verses ORDER BY verse_id LIMIT 1"
        ).fetchone()
        sample_tokens = [
            tok.strip(".,;:!?\"'()[]—–-")
            for tok in sample_row[1].split()
            if len(tok.strip(".,;:!?\"'()[]—–-")) >= 3 and tok.strip(".,;:!?\"'()[]—–-").isalpha()
        ]
        if sample_tokens:
            probe = sample_tokens[0]
            hit_count = conn.execute(
                """
                SELECT count(*) FROM verses_fts f
                JOIN verses v ON v.verse_id = f.rowid
                WHERE verses_fts MATCH ?
                """,
                (probe,),
            ).fetchone()[0]
            if hit_count < 1:
                raise PackVerificationError(
                    f"FTS5 probe query for {probe!r} returned 0 hits"
                )

        if require_complete:
            if book_count != 66:
                raise PackVerificationError(
                    f"expected 66 canonical books, found {book_count}"
                )
            if chapter_count != 1189:
                raise PackVerificationError(
                    f"expected 1189 canonical chapters, found {chapter_count}"
                )

        return {
            "books": book_count,
            "chapters": chapter_count,
            "verses": verse_count,
            "fts_rows": fts_count,
        }
    finally:
        conn.close()


def verify_pack_dir(
    pack_dir: Path, *, require_complete: bool = False
) -> Dict[str, object]:
    manifest = verify_manifest(pack_dir / "manifest.toml")
    stats = verify_pack_db(pack_dir / "pack.db", require_complete=require_complete)
    return {"manifest": manifest, "stats": stats}


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify a Graphe Bible pack.")
    parser.add_argument("pack_dir", type=Path, help="Path to resources/<pack-id>")
    parser.add_argument(
        "--require-complete",
        action="store_true",
        help="Require all 66 canonical books and 1,189 chapters",
    )
    args = parser.parse_args(argv)

    try:
        result = verify_pack_dir(
            args.pack_dir, require_complete=args.require_complete
        )
    except PackVerificationError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    stats = result["stats"]
    manifest = result["manifest"]
    print(
        f"OK: {manifest['id']} ({manifest['name']}) — "
        f"{stats['books']} books, {stats['chapters']} chapters, "
        f"{stats['verses']} verses, FTS5 verified"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
