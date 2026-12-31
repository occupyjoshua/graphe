#!/usr/bin/env python3
"""Reproducible Berean Standard Bible (BSB) resource pack builder for Graphe.

Ingests either:
  1. Official public-domain BSB tab-separated text (`bsb.txt` from bereanbible.com)
  2. USFM files (loose directory or `.zip` archive, e.g. BSB-publishing/bsb2usfm)

Outputs `manifest.toml` and `pack.db` (SQLite 3 + FTS5) into `resources/bsb/`
(or `--output <dir>`), then verifies the generated database before atomically
replacing the target file. Pure Python stdlib; zero third-party dependencies.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import sqlite3
import sys
import urllib.request
import zipfile
from typing import Dict, Iterable, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from canon import BOOKS_BY_ID, BOOKS_BY_USFM, encode_verse_id, parse_ref
from verify_pack import verify_pack_db

BSB_DEFAULT_URL = "https://bereanbible.com/bsb.txt"
SCHEMA_PATH = SCRIPT_DIR / "schema.sql"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "resources" / "bsb"
DEFAULT_CACHE_PATH = SCRIPT_DIR / ".cache" / "bsb.txt"
FIXTURE_PATH = SCRIPT_DIR / "fixtures" / "bsb_sample.txt"

BSB_METADATA = {
    "schema_version": 1,
    "id": "bsb",
    "kind": "bible",
    "name": "Berean Standard Bible",
    "short_name": "BSB",
    "language": "en",
    "direction": "ltr",
    "version": "2024.1",
    "license": "Public Domain (CC0 1.0)",
    "license_url": "https://berean.bible/terms.htm",
    "attribution": (
        "The Holy Bible, Berean Standard Bible, BSB is produced in cooperation "
        "with Bible Hub, Discovery Bible, OpenBible.com, and the Berean Bible "
        "Translation Committee. This text of God's Word has been dedicated to "
        "the public domain."
    ),
    "source_url": BSB_DEFAULT_URL,
}


@dataclass(frozen=True)
class VerseRecord:
    verse_id: int
    book_id: int
    chapter: int
    verse: int
    ref_label: str
    heading: Optional[str]
    text: str
    para_start: int = 0
    poetry_level: int = 0
    footnotes: Optional[str] = None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_bsb(url: str, dest: Path, *, force: bool = False) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and not force:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".tmp")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "graphe-pack-builder/0.1 (+offline-pack-ingest)"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as out:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp, dest)
    return dest


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parse_bsb_tsv(path: Path) -> List[VerseRecord]:
    """Parse official Berean Standard Bible TSV (`Ref\\tText`)."""
    records: List[VerseRecord] = []
    seen: set[int] = set()

    with path.open("r", encoding="utf-8-sig") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            line = raw_line.rstrip("\r\n")
            if not line.strip():
                continue
            if "\t" not in line:
                # Skip top title/license lines in official bsb.txt
                continue
            ref_str, text_raw = line.split("\t", 1)
            ref_str = ref_str.strip()
            if not records and (
                not text_raw.strip()
                or ref_str.lower() in ("verse", "ref", "reference")
            ):
                # Skip official bsb.txt title/attribution/column-header lines
                continue

            parsed = parse_ref(ref_str)
            if (
                parsed.start_verse is None
                or parsed.start_chapter != parsed.end_chapter
                or parsed.start_verse != parsed.end_verse
            ):
                raise ValueError(
                    f"{path}:{line_no}: expected single-verse ref, got {ref_str!r}"
                )

            text = _clean_text(text_raw)
            vid = encode_verse_id(
                parsed.book_id, parsed.start_chapter, parsed.start_verse
            )
            if vid in seen:
                raise ValueError(f"{path}:{line_no}: duplicate verse_id {vid} ({ref_str})")
            seen.add(vid)

            records.append(
                VerseRecord(
                    verse_id=vid,
                    book_id=parsed.book_id,
                    chapter=parsed.start_chapter,
                    verse=parsed.start_verse,
                    ref_label=parsed.format(),
                    heading=None,
                    text=text,
                )
            )

    records.sort(key=lambda r: r.verse_id)
    return records


# USFM inline cleanup patterns
_USFM_FOOTNOTE_RE = re.compile(r"\\(?:f|fe|x)\b.*?\\(?:f|fe|x)\*", re.DOTALL)
_USFM_WORD_RE = re.compile(r"\\w\s+([^|\\]+)(?:\|[^\\]*)?\\w\*")
_USFM_PAIRED_TAG_RE = re.compile(r"\\([+a-zA-Z0-9]+)\*?")


def _clean_usfm_inline(raw: str) -> str:
    s = _USFM_FOOTNOTE_RE.sub("", raw)
    s = _USFM_WORD_RE.sub(r"\1", s)
    # Remove remaining USFM inline markers (e.g. \wj, \wj*, \add, \add*, \nd, \nd*)
    s = _USFM_PAIRED_TAG_RE.sub("", s)
    return _clean_text(s)


def _parse_usfm_text(content: str, source_name: str) -> List[VerseRecord]:
    book_id: Optional[int] = None
    chapter: Optional[int] = None
    pending_heading: Optional[str] = None
    current_verse: Optional[int] = None
    current_heading: Optional[str] = None
    buf: List[str] = []
    records: List[VerseRecord] = []

    def flush() -> None:
        nonlocal current_verse, current_heading, buf
        if book_id is not None and chapter is not None and current_verse is not None:
            text = _clean_usfm_inline(" ".join(buf))
            if text:
                book = BOOKS_BY_ID[book_id]
                vid = encode_verse_id(book_id, chapter, current_verse)
                records.append(
                    VerseRecord(
                        verse_id=vid,
                        book_id=book_id,
                        chapter=chapter,
                        verse=current_verse,
                        ref_label=f"{book.name} {chapter}:{current_verse}",
                        heading=current_heading,
                        text=text,
                    )
                )
        current_verse = None
        current_heading = None
        buf = []

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("\\id "):
            flush()
            code = line.split()[1].upper()
            book = BOOKS_BY_USFM.get(code)
            if book is None:
                # Ignore non-canonical / front-matter USFM files (e.g. FRT, INT)
                return []
            book_id = book.book_id
            chapter = None
            pending_heading = None
            continue

        if book_id is None:
            continue

        if line.startswith("\\c "):
            flush()
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                chapter = int(parts[1])
            continue

        if re.match(r"^\\(?:s\d?|ms\d?)\s+", line):
            flush()
            heading_text = _clean_usfm_inline(re.sub(r"^\\\S+\s+", "", line))
            if heading_text:
                pending_heading = heading_text
            continue

        # Strip leading paragraph/poetry marker if \v follows on the same line (e.g. "\p \v 1 ...")
        line_for_v = re.sub(r"^\\(?:p|q\d?|m|mi|pi\d?|nb|pc|b|li\d?)\s+(?=\\v\s)", "", line)
        if line_for_v.startswith("\\v "):
            flush()
            m = re.match(r"^\\v\s+(\d+)(?:-\d+)?\s*(.*)$", line_for_v)
            if not m or chapter is None:
                raise ValueError(f"{source_name}: malformed \\v line: {line!r}")
            current_verse = int(m.group(1))
            current_heading = pending_heading
            pending_heading = None
            if m.group(2):
                buf.append(m.group(2))
            continue

        # Continuation lines for poetry/paragraphs (\p, \q1, \q2, \m, \pi, etc.)
        if current_verse is not None:
            if re.match(r"^\\(?:p|q\d?|m|mi|pi\d?|nb|pc|b|li\d?)\b", line):
                rest = re.sub(r"^\\\S+\s*", "", line)
                if rest:
                    buf.append(rest)
            elif not line.startswith("\\"):
                buf.append(line)

    flush()
    return records


def parse_usfm_source(path: Path) -> List[VerseRecord]:
    """Parse USFM from a single `.usfm`/`.SFM` file, directory, or `.zip`."""
    all_records: List[VerseRecord] = []
    if path.is_dir():
        files = sorted(
            p for p in path.rglob("*") if p.suffix.lower() in (".usfm", ".sfm")
        )
        for p in files:
            all_records.extend(
                _parse_usfm_text(p.read_text(encoding="utf-8-sig"), str(p))
            )
    elif path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path, "r") as zf:
            names = sorted(
                n for n in zf.namelist() if Path(n).suffix.lower() in (".usfm", ".sfm")
            )
            for name in names:
                content = zf.read(name).decode("utf-8-sig")
                all_records.extend(_parse_usfm_text(content, f"{path}!{name}"))
    else:
        all_records.extend(
            _parse_usfm_text(path.read_text(encoding="utf-8-sig"), str(path))
        )

    # Ensure unique verse_ids and canonical order
    dedup: Dict[int, VerseRecord] = {}
    for rec in all_records:
        if rec.verse_id in dedup:
            raise ValueError(f"duplicate verse_id {rec.verse_id} ({rec.ref_label})")
        dedup[rec.verse_id] = rec
    return [dedup[k] for k in sorted(dedup)]


def _toml_escape(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{escaped}"'


def render_manifest_toml(meta: Dict[str, object]) -> str:
    lines = [
        f"schema_version = {meta['schema_version']}",
        f"id = {_toml_escape(str(meta['id']))}",
        f"kind = {_toml_escape(str(meta['kind']))}",
        f"name = {_toml_escape(str(meta['name']))}",
        f"short_name = {_toml_escape(str(meta['short_name']))}",
        f"language = {_toml_escape(str(meta['language']))}",
        f"direction = {_toml_escape(str(meta['direction']))}",
        f"version = {_toml_escape(str(meta['version']))}",
        f"license = {_toml_escape(str(meta['license']))}",
        f"license_url = {_toml_escape(str(meta['license_url']))}",
        f"attribution = {_toml_escape(str(meta['attribution']))}",
        f"source_url = {_toml_escape(str(meta['source_url']))}",
        f"source_sha256 = {_toml_escape(str(meta['source_sha256']))}",
        f"built_at = {_toml_escape(str(meta['built_at']))}",
        f"book_count = {int(meta['book_count'])}",
        f"chapter_count = {int(meta['chapter_count'])}",
        f"verse_count = {int(meta['verse_count'])}",
    ]
    return "\n".join(lines) + "\n"


def build_bible_pack(
    records: Iterable[VerseRecord],
    output_dir: Path,
    *,
    metadata: Dict[str, object],
    source_sha256: str,
    require_complete: bool = False,
) -> Dict[str, int]:
    verse_list = sorted(records, key=lambda r: r.verse_id)
    if not verse_list:
        raise ValueError("cannot build pack from zero verses")

    output_dir.mkdir(parents=True, exist_ok=True)
    db_path = output_dir / "pack.db"
    tmp_db = output_dir / "pack.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Compute per-book and per-chapter aggregates
    book_chapters: Dict[int, set[int]] = defaultdict(set)
    book_verses: Dict[int, int] = defaultdict(int)
    chapter_verses: Dict[Tuple[int, int], int] = defaultdict(int)
    for rec in verse_list:
        book_chapters[rec.book_id].add(rec.chapter)
        book_verses[rec.book_id] += 1
        chapter_verses[(rec.book_id, rec.chapter)] += 1

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    conn = sqlite3.connect(tmp_db)
    try:
        conn.executescript(schema_sql)

        with conn:
            book_rows = []
            for bid in sorted(book_verses):
                book = BOOKS_BY_ID[bid]
                book_rows.append(
                    (
                        book.book_id,
                        book.usfm,
                        book.name,
                        book.short_name,
                        book.testament,
                        len(book_chapters[bid]),
                        book_verses[bid],
                    )
                )
            conn.executemany(
                """
                INSERT INTO books(book_id, usfm, name, short_name, testament, chapter_count, verse_count)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                book_rows,
            )

            chapter_rows = [
                (bid, ch, count)
                for (bid, ch), count in sorted(chapter_verses.items())
            ]
            conn.executemany(
                "INSERT INTO chapters(book_id, chapter, verse_count) VALUES (?, ?, ?)",
                chapter_rows,
            )

            conn.executemany(
                """
                INSERT INTO verses(verse_id, book_id, chapter, verse, ref_label, heading, text, para_start, poetry_level, footnotes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        r.verse_id,
                        r.book_id,
                        r.chapter,
                        r.verse,
                        r.ref_label,
                        r.heading,
                        r.text,
                        r.para_start,
                        r.poetry_level,
                        r.footnotes,
                    )
                    for r in verse_list
                ],
            )

            conn.executemany(
                "INSERT INTO verses_fts(rowid, text) VALUES (?, ?)",
                [(r.verse_id, r.text) for r in verse_list],
            )

            meta_entries = {
                "schema_version": str(metadata["schema_version"]),
                "pack_id": str(metadata["id"]),
                "kind": str(metadata["kind"]),
                "name": str(metadata["name"]),
                "short_name": str(metadata["short_name"]),
                "language": str(metadata["language"]),
                "direction": str(metadata["direction"]),
                "version": str(metadata["version"]),
                "license": str(metadata["license"]),
                "source_url": str(metadata["source_url"]),
                "source_sha256": source_sha256,
                "built_at": built_at,
                "book_count": str(len(book_rows)),
                "chapter_count": str(len(chapter_rows)),
                "verse_count": str(len(verse_list)),
            }
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                list(meta_entries.items()),
            )

        conn.execute("ANALYZE")
        conn.execute("VACUUM")
    finally:
        conn.close()

    stats = verify_pack_db(tmp_db, require_complete=require_complete)
    os.replace(tmp_db, db_path)

    full_manifest = dict(metadata)
    full_manifest.update(
        {
            "source_sha256": source_sha256,
            "built_at": built_at,
            "book_count": stats["books"],
            "chapter_count": stats["chapters"],
            "verse_count": stats["verses"],
        }
    )
    manifest_path = output_dir / "manifest.toml"
    tmp_manifest = output_dir / "manifest.toml.tmp"
    tmp_manifest.write_text(render_manifest_toml(full_manifest), encoding="utf-8")
    os.replace(tmp_manifest, manifest_path)

    return stats


def _detect_and_parse(input_path: Path) -> Tuple[List[VerseRecord], str]:
    if input_path.is_dir():
        # Hash all USFM filenames + bytes deterministically
        h = hashlib.sha256()
        for p in sorted(
            x for x in input_path.rglob("*") if x.suffix.lower() in (".usfm", ".sfm")
        ):
            h.update(p.relative_to(input_path).as_posix().encode("utf-8"))
            h.update(p.read_bytes())
        return parse_usfm_source(input_path), h.hexdigest()

    digest = sha256_file(input_path)
    if input_path.suffix.lower() in (".zip", ".usfm", ".sfm"):
        return parse_usfm_source(input_path), digest
    return parse_bsb_tsv(input_path), digest


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the Berean Standard Bible (BSB) Graphe resource pack."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Local bsb.txt (TSV), USFM file, USFM directory, or USFM .zip archive",
    )
    parser.add_argument(
        "--fixture",
        action="store_true",
        help="Build from the small offline test fixture (requires --output)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help=f"Output pack directory (default: {DEFAULT_OUTPUT_DIR})",
    )
    parser.add_argument(
        "--url",
        default=BSB_DEFAULT_URL,
        help=f"Upstream BSB download URL (default: {BSB_DEFAULT_URL})",
    )
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Re-download bsb.txt even if cached in pack-builder/.cache/",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Allow building packs with fewer than all 66 books / 1,189 chapters",
    )
    args = parser.parse_args(argv)

    if args.fixture:
        if args.output is None:
            parser.error("--fixture requires an explicit --output directory")
        input_path = FIXTURE_PATH
        require_complete = False
    elif args.input is not None:
        input_path = args.input
        require_complete = not args.allow_partial
    else:
        input_path = download_bsb(
            args.url, DEFAULT_CACHE_PATH, force=args.force_download
        )
        require_complete = not args.allow_partial

    output_dir = args.output or DEFAULT_OUTPUT_DIR
    records, digest = _detect_and_parse(input_path)
    meta = dict(BSB_METADATA)
    if args.fixture:
        meta["source_url"] = "fixture://bsb_sample.txt"
    elif args.url != BSB_DEFAULT_URL:
        meta["source_url"] = args.url

    stats = build_bible_pack(
        records,
        output_dir,
        metadata=meta,
        source_sha256=digest,
        require_complete=require_complete,
    )
    print(
        f"Built {output_dir / 'pack.db'}: "
        f"{stats['books']} books, {stats['chapters']} chapters, "
        f"{stats['verses']} verses (sha256={digest[:12]}...)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
