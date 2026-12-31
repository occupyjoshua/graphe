"""Integration tests for BSB pack building (TSV & USFM), FTS5 search, and user schema."""

from __future__ import annotations

from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
import zipfile

PACK_BUILDER_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PACK_BUILDER_DIR.parent
if str(PACK_BUILDER_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_BUILDER_DIR))

import build_bsb
import verify_pack


class BuildBsbIntegrationTests(unittest.TestCase):
    def test_build_from_tsv_fixture_and_fts5_queries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "bsb"
            rc = build_bsb.main(["--fixture", "--output", str(out_dir)])
            self.assertEqual(rc, 0)

            res = verify_pack.verify_pack_dir(out_dir, require_complete=False)
            self.assertEqual(res["manifest"]["id"], "bsb")
            self.assertEqual(res["stats"]["books"], 6)
            self.assertEqual(res["stats"]["chapters"], 6)
            self.assertEqual(res["stats"]["verses"], 24)

            conn = sqlite3.connect(out_dir / "pack.db")
            try:
                # Phrase search across books
                rows = conn.execute(
                    """
                    SELECT v.verse_id, v.ref_label
                    FROM verses_fts f
                    JOIN verses v ON v.verse_id = f.rowid
                    WHERE verses_fts MATCH '"In the beginning"'
                    ORDER BY v.verse_id
                    """
                ).fetchall()
                self.assertEqual(
                    rows,
                    [
                        (1001001, "Genesis 1:1"),
                        (43001001, "John 1:1"),
                        (43001002, "John 1:2"),
                    ],
                )

                # Single-term search
                condemn = conn.execute(
                    """
                    SELECT v.ref_label FROM verses_fts f
                    JOIN verses v ON v.verse_id = f.rowid
                    WHERE verses_fts MATCH 'condemnation'
                    """
                ).fetchall()
                self.assertEqual(condemn, [("Romans 8:1",)])

                # Prefix search
                shep = conn.execute(
                    """
                    SELECT v.ref_label FROM verses_fts f
                    JOIN verses v ON v.verse_id = f.rowid
                    WHERE verses_fts MATCH 'sheph*'
                    """
                ).fetchall()
                self.assertEqual(shep, [("Psalms 23:1",)])

                # Canonical verse_id range query for 1 Cor 13:4-7
                cor = conn.execute(
                    """
                    SELECT verse FROM verses
                    WHERE verse_id BETWEEN 46013004 AND 46013007
                    ORDER BY verse_id
                    """
                ).fetchall()
                self.assertEqual([r[0] for r in cor], [4, 5, 6, 7])
            finally:
                conn.close()

    def test_build_from_usfm_zip_strips_footnotes_and_keeps_headings(self) -> None:
        fixture_usfm = PACK_BUILDER_DIR / "fixtures" / "sample_43JHN.usfm"
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp) / "bsb_usfm.zip"
            with zipfile.ZipFile(zip_path, "w") as zf:
                zf.write(fixture_usfm, arcname="43JHNBSB.usfm")

            out_dir = Path(tmp) / "bsb_usfm"
            rc = build_bsb.main(
                [
                    "--input",
                    str(zip_path),
                    "--output",
                    str(out_dir),
                    "--allow-partial",
                ]
            )
            self.assertEqual(rc, 0)

            res = verify_pack.verify_pack_dir(out_dir, require_complete=False)
            self.assertEqual(res["stats"]["verses"], 5)

            conn = sqlite3.connect(out_dir / "pack.db")
            try:
                heading, text = conn.execute(
                    "SELECT heading, text FROM verses WHERE verse_id = 43001001"
                ).fetchone()
                self.assertEqual(heading, "The Beginning")
                self.assertEqual(
                    text,
                    "In the beginning was the Word, and the Word was with God, and the Word was God.",
                )
                self.assertNotIn("Logos", text)
                self.assertNotIn("G3056", text)
            finally:
                conn.close()

    def test_verify_pack_cli_fails_when_require_complete_on_partial(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "bsb"
            build_bsb.main(["--fixture", "--output", str(out_dir)])
            self.assertEqual(verify_pack.main([str(out_dir)]), 0)
            self.assertEqual(
                verify_pack.main([str(out_dir), "--require-complete"]), 1
            )

    def test_user_notes_schema_and_fts5(self) -> None:
        schema_sql = (REPO_ROOT / "user" / "schema.sql").read_text(encoding="utf-8")
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript(schema_sql)
            conn.execute(
                "INSERT INTO notes(verse_id, title, body) VALUES (?, ?, ?)",
                (45008001, "No Condemnation", "Key sermon anchor on justification."),
            )
            conn.execute(
                "INSERT INTO notes_fts(rowid, title, body) VALUES (?, ?, ?)",
                (1, "No Condemnation", "Key sermon anchor on justification."),
            )
            hits = conn.execute(
                "SELECT rowid FROM notes_fts WHERE notes_fts MATCH 'sermon'"
            ).fetchall()
            self.assertEqual(hits, [(1,)])
            conn.execute(
                "INSERT OR REPLACE INTO workspace_state(key, value) VALUES (?, ?)",
                ("theme", "linen"),
            )
            ws_val = conn.execute(
                "SELECT value FROM workspace_state WHERE key = ?",
                ("theme",),
            ).fetchone()
            self.assertEqual(ws_val, ("linen",))
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
