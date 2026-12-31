"""Canonical 66-book Protestant Bible canon and passage reference parser.

Shared reference implementation for Graphe's pack-builder and oracle for
core/tests/ref_parser_cases.json. Pure Python stdlib, zero external deps.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Dict, Optional, Tuple


@dataclass(frozen=True)
class Book:
    book_id: int
    usfm: str
    name: str
    short_name: str
    testament: str  # "OT" or "NT"
    chapters: int
    aliases: Tuple[str, ...]

    @property
    def is_single_chapter(self) -> bool:
        return self.chapters == 1


@dataclass(frozen=True)
class PassageRef:
    book_id: int
    start_chapter: int
    start_verse: Optional[int]
    end_chapter: int
    end_verse: Optional[int]

    @property
    def book(self) -> Book:
        return BOOKS_BY_ID[self.book_id]

    def start_verse_id(self) -> int:
        return encode_verse_id(self.book_id, self.start_chapter, self.start_verse or 1)

    def end_verse_id(self) -> int:
        return encode_verse_id(self.book_id, self.end_chapter, self.end_verse or 999)

    def format(self) -> str:
        name = self.book.name
        # Chapter-only (single chapter or chapter range)
        if self.start_verse is None and self.end_verse is None:
            if self.book.is_single_chapter:
                return name
            if self.start_chapter == self.end_chapter:
                return f"{name} {self.start_chapter}"
            return f"{name} {self.start_chapter}-{self.end_chapter}"

        sv = self.start_verse if self.start_verse is not None else 1
        ev = self.end_verse if self.end_verse is not None else sv

        if self.start_chapter == self.end_chapter:
            if sv == ev:
                return f"{name} {self.start_chapter}:{sv}"
            return f"{name} {self.start_chapter}:{sv}-{ev}"
        return f"{name} {self.start_chapter}:{sv}-{self.end_chapter}:{ev}"


class RefParseError(ValueError):
    """Raised when a passage reference string cannot be parsed or is out of bounds."""


def encode_verse_id(book_id: int, chapter: int, verse: int) -> int:
    if not (1 <= book_id <= 66):
        raise ValueError(f"book_id out of range: {book_id}")
    if not (1 <= chapter <= 999):
        raise ValueError(f"chapter out of range: {chapter}")
    if not (1 <= verse <= 999):
        raise ValueError(f"verse out of range: {verse}")
    return book_id * 1_000_000 + chapter * 1_000 + verse


def decode_verse_id(verse_id: int) -> Tuple[int, int, int]:
    book_id = verse_id // 1_000_000
    chapter = (verse_id // 1_000) % 1_000
    verse = verse_id % 1_000
    return book_id, chapter, verse


# Standard 66-book Protestant canon (39 OT = 929 chapters, 27 NT = 260 chapters; total = 1,189).
BOOKS: Tuple[Book, ...] = (
    # Old Testament
    Book(1, "GEN", "Genesis", "Gen", "OT", 50, ("gen", "ge", "gn", "genesis")),
    Book(2, "EXO", "Exodus", "Exod", "OT", 40, ("exo", "exod", "ex", "exodus")),
    Book(3, "LEV", "Leviticus", "Lev", "OT", 27, ("lev", "le", "lv", "leviticus")),
    Book(4, "NUM", "Numbers", "Num", "OT", 36, ("num", "nu", "nm", "nb", "numbers")),
    Book(5, "DEU", "Deuteronomy", "Deut", "OT", 34, ("deu", "deut", "dt", "deuteronomy")),
    Book(6, "JOS", "Joshua", "Josh", "OT", 24, ("jos", "josh", "jsh", "joshua")),
    Book(7, "JDG", "Judges", "Judg", "OT", 21, ("jdg", "judg", "jg", "jdgs", "judges")),
    Book(8, "RUT", "Ruth", "Ruth", "OT", 4, ("rut", "rth", "ru", "ruth")),
    Book(9, "1SA", "1 Samuel", "1 Sam", "OT", 31, ("1sa", "1sam", "1sm", "1samuel", "isam", "isamuel", "firstsamuel")),
    Book(10, "2SA", "2 Samuel", "2 Sam", "OT", 24, ("2sa", "2sam", "2sm", "2samuel", "iisam", "iisamuel", "secondsamuel")),
    Book(11, "1KI", "1 Kings", "1 Kgs", "OT", 22, ("1ki", "1kgs", "1kg", "1k", "1kings", "ikgs", "ikings", "firstkings")),
    Book(12, "2KI", "2 Kings", "2 Kgs", "OT", 25, ("2ki", "2kgs", "2kg", "2k", "2kings", "iikgs", "iikings", "secondkings")),
    Book(13, "1CH", "1 Chronicles", "1 Chr", "OT", 29, ("1ch", "1chr", "1chron", "1chronicles", "ichr", "ichronicles", "firstchronicles")),
    Book(14, "2CH", "2 Chronicles", "2 Chr", "OT", 36, ("2ch", "2chr", "2chron", "2chronicles", "iichr", "iichronicles", "secondchronicles")),
    Book(15, "EZR", "Ezra", "Ezra", "OT", 10, ("ezr", "ezra")),
    Book(16, "NEH", "Nehemiah", "Neh", "OT", 13, ("neh", "ne", "nehemiah")),
    Book(17, "EST", "Esther", "Esth", "OT", 10, ("est", "esth", "es", "esther")),
    Book(18, "JOB", "Job", "Job", "OT", 42, ("job", "jb")),
    Book(19, "PSA", "Psalms", "Ps", "OT", 150, ("psa", "ps", "psalm", "psalms", "pss", "psm")),
    Book(20, "PRO", "Proverbs", "Prov", "OT", 31, ("pro", "prov", "pr", "prv", "proverbs")),
    Book(21, "ECC", "Ecclesiastes", "Eccl", "OT", 12, ("ecc", "eccl", "eccles", "ec", "qoh", "qoheleth", "ecclesiastes")),
    Book(22, "SNG", "Song of Solomon", "Song", "OT", 8, ("sng", "song", "sos", "sg", "cant", "canticles", "songofsolomon", "songofsongs")),
    Book(23, "ISA", "Isaiah", "Isa", "OT", 66, ("isa", "is", "isaiah")),
    Book(24, "JER", "Jeremiah", "Jer", "OT", 52, ("jer", "je", "jr", "jeremiah")),
    Book(25, "LAM", "Lamentations", "Lam", "OT", 5, ("lam", "la", "lamentations")),
    Book(26, "EZK", "Ezekiel", "Ezek", "OT", 48, ("ezk", "ezek", "eze", "ez", "ezekiel")),
    Book(27, "DAN", "Daniel", "Dan", "OT", 12, ("dan", "da", "dn", "daniel")),
    Book(28, "HOS", "Hosea", "Hos", "OT", 14, ("hos", "ho", "hosea")),
    Book(29, "JOL", "Joel", "Joel", "OT", 3, ("jol", "jl", "joe", "joel")),
    Book(30, "AMO", "Amos", "Amos", "OT", 9, ("amo", "am", "amos")),
    Book(31, "OBA", "Obadiah", "Obad", "OT", 1, ("oba", "obad", "ob", "obadiah")),
    Book(32, "JON", "Jonah", "Jonah", "OT", 4, ("jon", "jnh", "jonah")),
    Book(33, "MIC", "Micah", "Mic", "OT", 7, ("mic", "mc", "micah")),
    Book(34, "NAM", "Nahum", "Nah", "OT", 3, ("nam", "nah", "na", "nahum")),
    Book(35, "HAB", "Habakkuk", "Hab", "OT", 3, ("hab", "hb", "habakkuk")),
    Book(36, "ZEP", "Zephaniah", "Zeph", "OT", 3, ("zep", "zeph", "zp", "zephaniah")),
    Book(37, "HAG", "Haggai", "Hag", "OT", 2, ("hag", "hg", "haggai")),
    Book(38, "ZEC", "Zechariah", "Zech", "OT", 14, ("zec", "zech", "zc", "zechariah")),
    Book(39, "MAL", "Malachi", "Mal", "OT", 4, ("mal", "ml", "malachi")),
    # New Testament
    Book(40, "MAT", "Matthew", "Matt", "NT", 28, ("mat", "matt", "mt", "matthew")),
    Book(41, "MRK", "Mark", "Mark", "NT", 16, ("mrk", "mk", "mr", "mar", "mark")),
    Book(42, "LUK", "Luke", "Luke", "NT", 24, ("luk", "lk", "lu", "luke")),
    Book(43, "JHN", "John", "John", "NT", 21, ("jhn", "jn", "joh", "john")),
    Book(44, "ACT", "Acts", "Acts", "NT", 28, ("act", "ac", "acts")),
    Book(45, "ROM", "Romans", "Rom", "NT", 16, ("rom", "ro", "rm", "romans")),
    Book(46, "1CO", "1 Corinthians", "1 Cor", "NT", 16, ("1co", "1cor", "1corinthians", "icor", "icorinthians", "firstcorinthians")),
    Book(47, "2CO", "2 Corinthians", "2 Cor", "NT", 13, ("2co", "2cor", "2corinthians", "iicor", "iicorinthians", "secondcorinthians")),
    Book(48, "GAL", "Galatians", "Gal", "NT", 6, ("gal", "ga", "galatians")),
    Book(49, "EPH", "Ephesians", "Eph", "NT", 6, ("eph", "ephes", "ephesians")),
    Book(50, "PHP", "Philippians", "Phil", "NT", 4, ("php", "phil", "pp", "philippians")),
    Book(51, "COL", "Colossians", "Col", "NT", 4, ("col", "cl", "colossians")),
    Book(52, "1TH", "1 Thessalonians", "1 Thess", "NT", 5, ("1th", "1thess", "1thes", "1thessalonians", "ithess", "ithessalonians", "firstthessalonians")),
    Book(53, "2TH", "2 Thessalonians", "2 Thess", "NT", 3, ("2th", "2thess", "2thes", "2thessalonians", "iithess", "iithessalonians", "secondthessalonians")),
    Book(54, "1TI", "1 Timothy", "1 Tim", "NT", 6, ("1ti", "1tim", "1tm", "1timothy", "itim", "itimothy", "firsttimothy")),
    Book(55, "2TI", "2 Timothy", "2 Tim", "NT", 4, ("2ti", "2tim", "2tm", "2timothy", "iitim", "iitimothy", "secondtimothy")),
    Book(56, "TIT", "Titus", "Titus", "NT", 3, ("tit", "ti", "titus")),
    Book(57, "PHM", "Philemon", "Phlm", "NT", 1, ("phm", "phlm", "philem", "pm", "philemon")),
    Book(58, "HEB", "Hebrews", "Heb", "NT", 13, ("heb", "he", "hebrews")),
    Book(59, "JAS", "James", "Jas", "NT", 5, ("jas", "jm", "jam", "james")),
    Book(60, "1PE", "1 Peter", "1 Pet", "NT", 5, ("1pe", "1pet", "1pt", "1p", "1peter", "ipet", "ipeter", "firstpeter")),
    Book(61, "2PE", "2 Peter", "2 Pet", "NT", 3, ("2pe", "2pet", "2pt", "2p", "2peter", "iipet", "iipeter", "secondpeter")),
    Book(62, "1JN", "1 John", "1 John", "NT", 5, ("1jn", "1jhn", "1joh", "1jo", "1john", "ijohn", "ijn", "firstjohn")),
    Book(63, "2JN", "2 John", "2 John", "NT", 1, ("2jn", "2jhn", "2joh", "2jo", "2john", "iijohn", "iijn", "secondjohn")),
    Book(64, "3JN", "3 John", "3 John", "NT", 1, ("3jn", "3jhn", "3joh", "3jo", "3john", "iiijohn", "iiijn", "thirdjohn")),
    Book(65, "JUD", "Jude", "Jude", "NT", 1, ("jud", "jde", "jude")),
    Book(66, "REV", "Revelation", "Rev", "NT", 22, ("rev", "re", "rv", "apoc", "revelation", "revelations")),
)

BOOKS_BY_ID: Dict[int, Book] = {b.book_id: b for b in BOOKS}
BOOKS_BY_USFM: Dict[str, Book] = {b.usfm: b for b in BOOKS}


def _normalize_book_key(raw: str) -> str:
    s = raw.strip().lower()
    # Replace ordinal words / numeric ordinals at start: "1st ", "2nd ", "3rd "
    s = re.sub(r"^1st\b", "1", s)
    s = re.sub(r"^2nd\b", "2", s)
    s = re.sub(r"^3rd\b", "3", s)
    # Strip periods and internal whitespace
    return re.sub(r"[\s.]+", "", s)


def _build_alias_map() -> Dict[str, Book]:
    mapping: Dict[str, Book] = {}
    for book in BOOKS:
        candidates = (book.usfm, book.name, book.short_name) + book.aliases
        for alias in candidates:
            key = _normalize_book_key(alias)
            if key in mapping and mapping[key].book_id != book.book_id:
                raise RuntimeError(
                    f"Ambiguous alias {key!r}: {mapping[key].name} vs {book.name}"
                )
            mapping[key] = book
    return mapping


BOOK_ALIASES: Dict[str, Book] = _build_alias_map()


def lookup_book(name_or_alias: str) -> Optional[Book]:
    key = _normalize_book_key(name_or_alias)
    if not key:
        return None
    return BOOK_ALIASES.get(key)


# Split leading book part from optional trailing numeric reference specification.
# Book part may start with a leading ordinal (1/2/3, 1st/2nd/3rd, I/II/III) followed
# by letters/spaces/periods. The numeric spec starts at the first standalone digit block
# after the book letters (or after optional whitespace/dot).
_REF_SPLIT_RE = re.compile(
    r"^\s*"
    r"(?P<book>(?:(?:[123](?:st|nd|rd)?|I{1,3})\s*)?[A-Za-z][A-Za-z.\s]*?)"
    r"(?:\s*(?P<spec>\d.*))?"
    r"\s*$"
)

# Normalize en-dash / em-dash to ASCII hyphen
_DASH_RE = re.compile(r"[\u2013\u2014]")

# Numeric spec forms:
# 1) C:V - C2:V2  (cross-chapter verse range)
# 2) C:V - V2     (same-chapter verse range)
# 3) C:V          (single verse)
# 4) A - B        (chapter range for multi-chapter book; verse range 1:A-B for single-chapter book)
# 5) A            (chapter for multi-chapter book; verse 1:A for single-chapter book)
_SPEC_PATTERNS = (
    ("cross_chapter", re.compile(r"^(\d+)\s*:\s*(\d+)\s*-\s*(\d+)\s*:\s*(\d+)$")),
    ("verse_range", re.compile(r"^(\d+)\s*:\s*(\d+)\s*-\s*(\d+)$")),
    ("single_verse", re.compile(r"^(\d+)\s*:\s*(\d+)$")),
    ("num_range", re.compile(r"^(\d+)\s*-\s*(\d+)$")),
    ("single_num", re.compile(r"^(\d+)$")),
)


def _check_positive(val: int, label: str) -> None:
    if val <= 0:
        raise RefParseError(f"{label} must be >= 1, got {val}")
    if val > 999:
        raise RefParseError(f"{label} exceeds maximum (999), got {val}")


def _check_chapter(book: Book, ch: int) -> None:
    _check_positive(ch, "chapter")
    if ch > book.chapters:
        raise RefParseError(
            f"{book.name} has only {book.chapters} chapter(s), got chapter {ch}"
        )


def parse_ref(raw: str) -> PassageRef:
    """Parse a canonical Bible passage reference string into a PassageRef."""
    if not isinstance(raw, str) or not raw.strip():
        raise RefParseError("empty passage reference")

    cleaned = _DASH_RE.sub("-", raw.strip())
    m = _REF_SPLIT_RE.match(cleaned)
    if not m:
        raise RefParseError(f"cannot parse reference: {raw!r}")

    book_part = m.group("book")
    spec = m.group("spec")

    book = lookup_book(book_part)
    if book is None:
        raise RefParseError(f"unknown book: {book_part!r}")

    # Bare book name: allowed for single-chapter books (e.g., "Jude") -> chapter 1.
    if spec is None:
        if book.is_single_chapter:
            return PassageRef(book.book_id, 1, None, 1, None)
        raise RefParseError(f"missing chapter or verse for {book.name!r}")

    spec = spec.strip()
    for kind, pattern in _SPEC_PATTERNS:
        sm = pattern.match(spec)
        if not sm:
            continue

        if kind == "cross_chapter":
            c1, v1, c2, v2 = (int(g) for g in sm.groups())
            _check_chapter(book, c1)
            _check_chapter(book, c2)
            _check_positive(v1, "start verse")
            _check_positive(v2, "end verse")
            if (c2, v2) < (c1, v1):
                raise RefParseError(f"inverted range: {c1}:{v1}-{c2}:{v2}")
            return PassageRef(book.book_id, c1, v1, c2, v2)

        if kind == "verse_range":
            c1, v1, v2 = (int(g) for g in sm.groups())
            _check_chapter(book, c1)
            _check_positive(v1, "start verse")
            _check_positive(v2, "end verse")
            if v2 < v1:
                raise RefParseError(f"inverted verse range: {c1}:{v1}-{v2}")
            return PassageRef(book.book_id, c1, v1, c1, v2)

        if kind == "single_verse":
            c1, v1 = (int(g) for g in sm.groups())
            _check_chapter(book, c1)
            _check_positive(v1, "verse")
            return PassageRef(book.book_id, c1, v1, c1, v1)

        if kind == "num_range":
            a, b = (int(g) for g in sm.groups())
            if book.is_single_chapter:
                _check_positive(a, "start verse")
                _check_positive(b, "end verse")
                if b < a:
                    raise RefParseError(f"inverted verse range: {a}-{b}")
                return PassageRef(book.book_id, 1, a, 1, b)
            _check_chapter(book, a)
            _check_chapter(book, b)
            if b < a:
                raise RefParseError(f"inverted chapter range: {a}-{b}")
            return PassageRef(book.book_id, a, None, b, None)

        if kind == "single_num":
            a = int(sm.group(1))
            if book.is_single_chapter:
                _check_positive(a, "verse")
                return PassageRef(book.book_id, 1, a, 1, a)
            _check_chapter(book, a)
            return PassageRef(book.book_id, a, None, a, None)

    raise RefParseError(f"invalid chapter/verse specification: {spec!r}")
