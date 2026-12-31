"""Unit and property tests for canonical 66-book table & passage reference parser."""

from __future__ import annotations

import json
from pathlib import Path
import random
import string
import sys
import unittest

PACK_BUILDER_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PACK_BUILDER_DIR.parent
if str(PACK_BUILDER_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_BUILDER_DIR))

from canon import (
    BOOKS,
    BOOKS_BY_ID,
    BOOK_ALIASES,
    RefParseError,
    decode_verse_id,
    encode_verse_id,
    lookup_book,
    parse_ref,
)


class CanonTableTests(unittest.TestCase):
    def test_canon_totals(self) -> None:
        self.assertEqual(len(BOOKS), 66)
        ot = [b for b in BOOKS if b.testament == "OT"]
        nt = [b for b in BOOKS if b.testament == "NT"]
        self.assertEqual(len(ot), 39)
        self.assertEqual(len(nt), 27)
        self.assertEqual(sum(b.chapters for b in ot), 929)
        self.assertEqual(sum(b.chapters for b in nt), 260)
        self.assertEqual(sum(b.chapters for b in BOOKS), 1189)

    def test_ids_and_usfm_unique(self) -> None:
        self.assertEqual([b.book_id for b in BOOKS], list(range(1, 67)))
        self.assertEqual(len({b.usfm for b in BOOKS}), 66)
        self.assertEqual(len({b.name for b in BOOKS}), 66)
        # Single-chapter books are exactly Obadiah, Philemon, 2 John, 3 John, Jude
        singles = {b.name for b in BOOKS if b.is_single_chapter}
        self.assertEqual(singles, {"Obadiah", "Philemon", "2 John", "3 John", "Jude"})

    def test_verse_id_roundtrip(self) -> None:
        samples = [
            (1, 1, 1, 1_001_001),
            (19, 119, 176, 19_119_176),
            (45, 8, 1, 45_008_001),
            (66, 22, 21, 66_022_021),
        ]
        for b, c, v, expected in samples:
            vid = encode_verse_id(b, c, v)
            self.assertEqual(vid, expected)
            self.assertEqual(decode_verse_id(vid), (b, c, v))


class GoldenVectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cases_path = REPO_ROOT / "core" / "tests" / "ref_parser_cases.json"
        cls.vectors = json.loads(cases_path.read_text(encoding="utf-8"))

    def test_valid_golden_cases(self) -> None:
        self.assertGreaterEqual(len(self.vectors["valid"]), 40)
        for case in self.vectors["valid"]:
            with self.subTest(raw=case["input"]):
                ref = parse_ref(case["input"])
                self.assertEqual(ref.book_id, case["book_id"])
                self.assertEqual(ref.start_chapter, case["start_chapter"])
                self.assertEqual(ref.start_verse, case["start_verse"])
                self.assertEqual(ref.end_chapter, case["end_chapter"])
                self.assertEqual(ref.end_verse, case["end_verse"])
                self.assertEqual(ref.format(), case["canonical"])
                self.assertEqual(ref.start_verse_id(), case["start_id"])
                self.assertEqual(ref.end_verse_id(), case["end_id"])
                # Round-trip idempotence
                reparsed = parse_ref(ref.format())
                self.assertEqual(reparsed, ref)

    def test_invalid_golden_cases(self) -> None:
        self.assertGreaterEqual(len(self.vectors["invalid"]), 20)
        for bad in self.vectors["invalid"]:
            with self.subTest(raw=bad):
                with self.assertRaises(RefParseError):
                    parse_ref(bad)

    def test_every_alias_resolves(self) -> None:
        for book in BOOKS:
            for alias in (book.usfm, book.name, book.short_name) + book.aliases:
                self.assertIs(lookup_book(alias), book)
        self.assertGreater(len(BOOK_ALIASES), 200)


class PropertyTests(unittest.TestCase):
    def test_generated_valid_refs_preserve_invariants(self) -> None:
        rng = random.Random(20261231)
        for _ in range(500):
            book = rng.choice(BOOKS)
            alias = rng.choice((book.name, book.short_name, book.usfm) + book.aliases)
            c1 = rng.randint(1, book.chapters)
            c2 = rng.randint(c1, book.chapters)
            v1 = rng.randint(1, 50)
            v2_same = rng.randint(v1, 80)
            v2_cross = rng.randint(v1 if c1 == c2 else 1, 80)

            choice = rng.randint(0, 3)
            if choice == 0:
                raw = f"{alias} {c1}:{v1}"
            elif choice == 1:
                raw = f"{alias} {c1}:{v1}-{v2_same}"
            elif choice == 2:
                raw = f"{alias} {c1}:{v1}-{c2}:{v2_cross}"
            else:
                raw = alias if book.is_single_chapter else f"{alias} {c1}-{c2}"

            ref = parse_ref(raw)
            self.assertEqual(ref.book_id, book.book_id)
            self.assertLessEqual(ref.start_verse_id(), ref.end_verse_id())
            self.assertGreaterEqual(ref.start_chapter, 1)
            self.assertLessEqual(ref.end_chapter, BOOKS_BY_ID[ref.book_id].chapters)
            self.assertEqual(parse_ref(ref.format()), ref)

    def test_fuzz_arbitrary_strings_never_crash(self) -> None:
        rng = random.Random(42)
        alphabet = string.ascii_letters + string.digits + " :-.\t\n–—!@#$"
        for _ in range(500):
            s = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 24)))
            try:
                ref = parse_ref(s)
            except RefParseError:
                continue
            self.assertLessEqual(ref.start_verse_id(), ref.end_verse_id())
            self.assertEqual(parse_ref(ref.format()), ref)


if __name__ == "__main__":
    unittest.main()
