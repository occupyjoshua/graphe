#!/usr/bin/env python3
"""Reproducible starter pack builder for Graphe (all open-licensed datasets).

Builds all 8 offline starter packs into resources/<pack-id>/{manifest.toml,pack.db}:
  1. resources/bsb/                  Berean Standard Bible (CC0/PD, with USFM pericope headings)
  2. resources/kjv/                  King James Version 1769 (Public Domain)
  3. resources/gnt/                  Nestle 1904 Greek New Testament (Public Domain / CC0)
  4. resources/wlc/                  Westminster Leningrad Codex Hebrew OT (Public Domain / CC0)
  5. resources/tsk/                  Treasury of Scripture Knowledge cross-refs (CC BY / PD)
  6. resources/berean-interlinear/   Berean Hebrew/Greek reverse interlinear + BSB freq tables (PD)
  7. resources/stepbible-lexicon/    STEPBible TBESG + TBESH concise lexicons (CC BY 4.0)
  8. resources/jfb/                  Jamieson-Fausset-Brown Commentary (Public Domain)

Pure Python stdlib; zero external dependencies.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import hashlib
import html
import os
from pathlib import Path
import re
import sqlite3
import sys
import urllib.request
import zipfile
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_bsb
from canon import BOOKS_BY_ID, RefParseError, encode_verse_id, lookup_book, parse_ref

CACHE_DIR = SCRIPT_DIR / ".cache"
RESOURCES_DIR = REPO_ROOT / "resources"
UA = {"User-Agent": "graphe-pack-builder/0.1"}

SOURCES = {
    "bsb_usfm.zip": "https://bereanbible.com/bsb_usfm.zip",
    "bsb_tables.tsv": "https://bereanbible.com/bsb_tables.tsv",
    "KJV.csv": "https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/csv/KJV.csv",
    "cross-references.zip": "https://a.openbible.info/data/cross-references.zip",
    "TBESG.txt": "https://raw.githubusercontent.com/STEPBible/STEPBible-Data/master/Lexicons/TBESG%20-%20Translators%20Brief%20lexicon%20of%20Extended%20Strongs%20for%20Greek%20-%20STEPBible.org%20CC%20BY.txt",
    "TBESH.txt": "https://raw.githubusercontent.com/STEPBible/STEPBible-Data/master/Lexicons/TBESH%20-%20Translators%20Brief%20lexicon%20of%20Extended%20Strongs%20for%20Hebrew%20-%20STEPBible.org%20CC%20BY.txt",
    "jfb-commentary.zip": "https://github.com/lyteword/jfb-commentary/archive/refs/heads/main.zip",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ensure_file(name: str, *, download: bool) -> Path:
    path = CACHE_DIR / name
    if path.is_file():
        return path
    if not download:
        raise FileNotFoundError(
            f"Missing cached file {path}. Run with --download to fetch upstream datasets."
        )
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    req = urllib.request.Request(SOURCES[name], headers=UA)
    with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
        while True:
            chunk = resp.read(131072)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp, path)
    return path


def toml_escape(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def write_manifest(out_dir: Path, fields: Dict[str, object]) -> None:
    lines: List[str] = []
    for k, v in fields.items():
        if isinstance(v, bool):
            lines.append(f"{k} = {'true' if v else 'false'}")
        elif isinstance(v, int):
            lines.append(f"{k} = {v}")
        else:
            lines.append(f"{k} = {toml_escape(str(v))}")
    tmp = out_dir / "manifest.toml.tmp"
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.replace(tmp, out_dir / "manifest.toml")


def norm_strongs(prefix: str, raw_num: str) -> str:
    digits = re.sub(r"[^0-9]", "", raw_num)
    if not digits:
        return ""
    num = int(digits)
    if num <= 0:
        return ""
    return f"{prefix}{num}"


def norm_strongs_token(raw: str) -> str:
    m = re.match(r"^([GHgh])0*(\d+)", raw.strip())
    if not m:
        return ""
    return f"{m.group(1).upper()}{int(m.group(2))}"


# ---------------------------------------------------------------------------
# 1. BSB (Full 31,102 verses from bsb.txt + pericope headings from bsb_tables.tsv)
# ---------------------------------------------------------------------------
def _extract_bsb_headings(tsv_path: Path) -> Dict[int, str]:
    headings: Dict[int, str] = {}
    with tsv_path.open("r", encoding="utf-8-sig", errors="replace") as fh:
        fh.readline()
        for raw_line in fh:
            cols = raw_line.rstrip("\r\n").split("\t")
            if len(cols) < 14:
                continue
            vref = cols[12].strip()
            hdg_raw = cols[13].strip()
            if not vref or not hdg_raw:
                continue
            hdg = html.unescape(re.sub(r"<[^>]+>", "", hdg_raw)).strip()
            if not hdg:
                continue
            try:
                parsed = parse_ref(vref)
                if parsed.start_verse is not None:
                    vid = encode_verse_id(
                        parsed.book_id, parsed.start_chapter, parsed.start_verse
                    )
                    headings[vid] = hdg
            except RefParseError:
                continue
    return headings


_USFM_REF_RE = re.compile(r"\\ref\s+([^|\\]+)(?:\|[^\\]*)?\\ref\*")
_USFM_FN_RE = re.compile(r"\\f\s+\S+\s*(.*?)\\f\*", re.DOTALL)
_USFM_TAG_RE = re.compile(r"\\[+a-zA-Z0-9]+\*?\s*")


def _clean_footnote_body(raw: str) -> str:
    s = _USFM_REF_RE.sub(r"\1", raw)
    # Remove \fr 1:14 prefix cleanly while keeping text and quoted alternatives
    s = re.sub(r"\\fr\s+[\d:\-–a-zA-Z]+\s*", "", s)
    s = _USFM_TAG_RE.sub(" ", s)
    s = re.sub(r"\s+([,.;:?!])", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def _extract_bsb_usfm_formatting(
    usfm_zip_path: Path,
) -> Dict[int, Tuple[int, int, Optional[str]]]:
    """Extract (para_start, poetry_level, footnotes) per verse_id from bsb_usfm.zip.

    Handles multiple inline \\v N markers on a single USFM paragraph line.
    """
    out: Dict[int, Tuple[int, int, Optional[str]]] = {}
    if not usfm_zip_path.is_file():
        return out

    with zipfile.ZipFile(usfm_zip_path, "r") as zf:
        names = sorted(
            n for n in zf.namelist() if Path(n).suffix.lower() in (".usfm", ".sfm")
        )
        for name in names:
            content = zf.read(name).decode("utf-8-sig", errors="replace")
            book_id: Optional[int] = None
            chapter: Optional[int] = None
            pending_para = False
            cur_poetry = 0
            cur_vid: Optional[int] = None
            fn_map: Dict[int, List[str]] = defaultdict(list)

            for raw_line in content.splitlines():
                line = raw_line.strip()
                if not line:
                    continue
                if line.startswith("\\id "):
                    code = line.split()[1].upper()
                    book = build_bsb.BOOKS_BY_USFM.get(code)
                    if book is None:
                        book_id = None
                        break
                    book_id = book.book_id
                    chapter = None
                    pending_para = False
                    cur_poetry = 0
                    cur_vid = None
                    continue
                if book_id is None:
                    continue
                if line.startswith("\\c "):
                    parts = line.split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        chapter = int(parts[1])
                        pending_para = True
                        cur_poetry = 0
                        cur_vid = None
                    continue
                if chapter is None:
                    continue

                # Blank stanza line or section heading starts a new paragraph/stanza
                if line == "\\b" or re.match(r"^\\(?:s\d?|ms\d?|d)\b", line):
                    pending_para = True
                    continue

                # Detect leading paragraph/poetry tag
                m_tag = re.match(r"^\\(p|m|mi|pi\d?|nb|pc|q\d?|li\d?)\b\s*(.*)$", line)
                line_para = False
                line_poetry = cur_poetry
                body = line
                if m_tag:
                    tag = m_tag.group(1)
                    body = m_tag.group(2)
                    if tag in ("p", "pi", "pi1", "pi2", "pc", "mi"):
                        line_para = True
                        line_poetry = 0
                    elif tag in ("m", "nb"):
                        line_poetry = 0
                    elif tag in ("q", "q1", "li", "li1"):
                        line_poetry = 1
                    elif tag.startswith("q") or tag.startswith("li"):
                        line_poetry = 2
                    cur_poetry = line_poetry

                # Split inline \v N segments on this line
                segs = re.split(r"(?=\\v\s+\d+)", body)
                for seg_idx, seg in enumerate(segs):
                    seg = seg.strip()
                    if not seg:
                        continue
                    mv = re.match(r"^\\v\s+(\d+)(?:-\d+)?\s*(.*)$", seg)
                    if mv:
                        vnum = int(mv.group(1))
                        rest = mv.group(2)
                        vid = encode_verse_id(book_id, chapter, vnum)
                        cur_vid = vid
                        is_para = 1 if (pending_para or (seg_idx == 0 and line_para)) else 0
                        pending_para = False
                        prev = out.get(vid)
                        if prev is None:
                            out[vid] = (is_para, line_poetry, None)
                        else:
                            out[vid] = (max(prev[0], is_para), prev[1] or line_poetry, prev[2])
                        for fm in _USFM_FN_RE.finditer(rest):
                            cleaned = _clean_footnote_body(fm.group(1))
                            if cleaned:
                                fn_map[vid].append(cleaned)
                    elif cur_vid is not None:
                        for fm in _USFM_FN_RE.finditer(seg):
                            cleaned = _clean_footnote_body(fm.group(1))
                            if cleaned:
                                fn_map[cur_vid].append(cleaned)

            for vid, notes in fn_map.items():
                if vid in out:
                    p_flag, p_lvl, _ = out[vid]
                    out[vid] = (p_flag, p_lvl, " | ".join(notes))
    return out


def build_bsb_with_headings(download: bool) -> None:
    bsb_txt = CACHE_DIR / "bsb.txt"
    if not bsb_txt.is_file():
        if not download:
            raise FileNotFoundError(f"Missing {bsb_txt}; run build_bsb.py first")
        build_bsb.download_bsb(build_bsb.BSB_DEFAULT_URL, bsb_txt)
    tsv_path = ensure_file("bsb_tables.tsv", download=download)
    usfm_path = ensure_file("bsb_usfm.zip", download=download)
    headings = _extract_bsb_headings(tsv_path)
    usfm_fmt = _extract_bsb_usfm_formatting(usfm_path)
    base_records = build_bsb.parse_bsb_tsv(bsb_txt)
    records = [
        build_bsb.VerseRecord(
            verse_id=r.verse_id,
            book_id=r.book_id,
            chapter=r.chapter,
            verse=r.verse,
            ref_label=r.ref_label,
            heading=headings.get(r.verse_id),
            text=r.text,
            para_start=usfm_fmt.get(r.verse_id, (0, 0, None))[0],
            poetry_level=usfm_fmt.get(r.verse_id, (0, 0, None))[1],
            footnotes=usfm_fmt.get(r.verse_id, (0, 0, None))[2],
        )
        for r in base_records
    ]
    digest = build_bsb.sha256_file(bsb_txt)
    meta = dict(build_bsb.BSB_METADATA)
    stats = build_bsb.build_bible_pack(
        records,
        RESOURCES_DIR / "bsb",
        metadata=meta,
        source_sha256=digest,
        require_complete=True,
    )
    hdg_count = sum(1 for r in records if r.heading)
    para_count = sum(1 for r in records if r.para_start)
    poet_count = sum(1 for r in records if r.poetry_level > 0)
    fn_count = sum(1 for r in records if r.footnotes)
    print(
        f"[bsb] {stats['books']} books, {stats['chapters']} chapters, {stats['verses']} verses "
        f"({hdg_count} headings, {para_count} para starts, {poet_count} poetry verses, {fn_count} footnotes)"
    )


# ---------------------------------------------------------------------------
# 2. KJV (1769 Public Domain)
# ---------------------------------------------------------------------------
def build_kjv(download: bool) -> None:
    csv_path = ensure_file("KJV.csv", download=download)
    records: List[build_bsb.VerseRecord] = []
    seen: set[int] = set()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            book_name = (row.get("Book") or "").strip()
            book = lookup_book(book_name)
            if book is None:
                # Handle "Revelation of John" or Roman-numeral book names in scrollmapper CSV
                cleaned = re.sub(r"\s+of\s+John$", "", book_name, flags=re.I)
                book = lookup_book(cleaned)
            if book is None:
                raise ValueError(f"KJV.csv: unknown book {book_name!r}")
            ch = int(row["Chapter"])
            vs = int(row["Verse"])
            text = re.sub(r"\s+", " ", (row.get("Text") or "")).strip()
            # Keep Latin acrostic stanza labels (e.g. "NUN. Thy word...") without leading raw Hebrew glyph
            # which causes mixed-BiDi shapers to reverse the entire English verse.
            text = re.sub(r"^[\u0590-\u05ff]+\s+(?=[A-Z]{2,}\.)", "", text)
            vid = encode_verse_id(book.book_id, ch, vs)
            if vid in seen:
                continue
            seen.add(vid)
            records.append(
                build_bsb.VerseRecord(
                    verse_id=vid,
                    book_id=book.book_id,
                    chapter=ch,
                    verse=vs,
                    ref_label=f"{book.name} {ch}:{vs}",
                    heading=None,
                    text=text,
                )
            )

    digest = build_bsb.sha256_file(csv_path)
    meta = {
        "schema_version": 1,
        "id": "kjv",
        "kind": "bible",
        "name": "King James Version (1769)",
        "short_name": "KJV",
        "language": "en",
        "direction": "ltr",
        "version": "1769",
        "license": "Public Domain",
        "license_url": "https://creativecommons.org/publicdomain/mark/1.0/",
        "attribution": "Authorized King James Version (1769 Blayney standard text) — Public Domain.",
        "source_url": SOURCES["KJV.csv"],
    }
    stats = build_bsb.build_bible_pack(
        records,
        RESOURCES_DIR / "kjv",
        metadata=meta,
        source_sha256=digest,
        require_complete=True,
    )
    print(f"[kjv] {stats['books']} books, {stats['chapters']} chapters, {stats['verses']} verses")


# ---------------------------------------------------------------------------
# 3. TSK Cross-References (OpenBible.info / Treasury of Scripture Knowledge)
# ---------------------------------------------------------------------------
def _parse_openbible_ref(token: str) -> Optional[Tuple[int, int]]:
    # Format: "Gen.1.1" or "Rom.1.19-Rom.1.20"
    parts = token.strip().split("-")
    def one(p: str) -> Optional[int]:
        bits = p.strip().split(".")
        if len(bits) != 3:
            return None
        book = lookup_book(bits[0])
        if book is None:
            return None
        return encode_verse_id(book.book_id, int(bits[1]), int(bits[2]))

    if len(parts) == 1:
        v = one(parts[0])
        return (v, v) if v is not None else None
    if len(parts) == 2:
        a = one(parts[0])
        b = one(parts[1])
        if a is not None and b is not None:
            return (a, max(a, b))
    return None


def build_tsk(download: bool) -> None:
    zip_path = ensure_file("cross-references.zip", download=download)
    out_dir = RESOURCES_DIR / "tsk"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_db = out_dir / "pack.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    rows: List[Tuple[int, int, int, int]] = []
    with zipfile.ZipFile(zip_path) as zf:
        txt_name = zf.namelist()[0]
        with zf.open(txt_name) as raw:
            for idx, b_line in enumerate(raw):
                line = b_line.decode("utf-8-sig", errors="replace").strip()
                if idx == 0 or not line or line.startswith("#"):
                    continue
                cols = line.split("\t")
                if len(cols) < 3:
                    continue
                src = _parse_openbible_ref(cols[0])
                dst = _parse_openbible_ref(cols[1])
                if src is None or dst is None:
                    continue
                try:
                    votes = int(cols[2])
                except ValueError:
                    votes = 0
                rows.append((src[0], dst[0], dst[1], votes))

    conn = sqlite3.connect(tmp_db)
    try:
        conn.executescript(
            """
            PRAGMA page_size = 4096;
            PRAGMA journal_mode = DELETE;
            CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE xrefs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_verse_id INTEGER NOT NULL,
                to_start_id INTEGER NOT NULL,
                to_end_id INTEGER NOT NULL,
                votes INTEGER NOT NULL DEFAULT 0
            );
            CREATE INDEX idx_xrefs_from ON xrefs(from_verse_id, votes DESC);
            """
        )
        with conn:
            conn.executemany(
                "INSERT INTO xrefs(from_verse_id, to_start_id, to_end_id, votes) VALUES (?, ?, ?, ?)",
                rows,
            )
            built = now_utc()
            digest = build_bsb.sha256_file(zip_path)
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                [
                    ("schema_version", "1"),
                    ("pack_id", "tsk"),
                    ("kind", "xref"),
                    ("name", "Treasury of Scripture Knowledge"),
                    ("short_name", "TSK"),
                    ("license", "CC BY 4.0 / Public Domain"),
                    ("source_sha256", digest),
                    ("built_at", built),
                    ("entry_count", str(len(rows))),
                ],
            )
        conn.execute("ANALYZE")
        conn.execute("VACUUM")
    finally:
        conn.close()

    os.replace(tmp_db, out_dir / "pack.db")
    write_manifest(
        out_dir,
        {
            "schema_version": 1,
            "id": "tsk",
            "kind": "xref",
            "name": "Treasury of Scripture Knowledge",
            "short_name": "TSK",
            "language": "en",
            "direction": "ltr",
            "version": "2026.1",
            "license": "CC BY 4.0 / Public Domain",
            "license_url": "https://www.openbible.info/labs/cross-references/",
            "attribution": "Cross-reference dataset compiled by OpenBible.info from the public-domain Treasury of Scripture Knowledge (CC BY 4.0).",
            "source_url": SOURCES["cross-references.zip"],
            "source_sha256": digest,
            "built_at": built,
            "entry_count": len(rows),
        },
    )
    print(f"[tsk] {len(rows):,} cross-reference links")


# ---------------------------------------------------------------------------
# 4. Berean Reverse Interlinear (bsb_tables.tsv — Full Hebrew OT + Greek NT!)
# ---------------------------------------------------------------------------
def _clean_english_gloss(raw: str) -> str:
    s = re.sub(r"\s+", " ", raw).strip()
    if s in ("-", "—", "–", "."):
        return ""
    return s


def _norm_gloss_bucket(english: str) -> str:
    # Normalize English rendering for clean BSB translation-frequency bars
    s = english.lower().strip()
    s = re.sub(r'^[\s"\'“”‘’.,;:!?()\[\]—–-]+|[\s"\'“”‘’.,;:!?()\[\]—–-]+$', "", s)
    # Strip common leading articles/prepositions for cleaner buckets when multi-word
    s = re.sub(r"^(?:the|a|an|of|to|in|and|for)\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def build_interlinear(download: bool) -> None:
    tsv_path = ensure_file("bsb_tables.tsv", download=download)
    out_dir = RESOURCES_DIR / "berean-interlinear"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_db = out_dir / "pack.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    word_rows: List[Tuple[int, int, str, str, str, str, str, str, str]] = []
    strongs_totals: Counter[str] = Counter()
    strongs_glosses: Dict[str, Counter[str]] = defaultdict(Counter)

    cur_verse_id: Optional[int] = None
    word_ord = 0

    with tsv_path.open("r", encoding="utf-8-sig", errors="replace") as fh:
        header = fh.readline()
        _ = header
        for raw_line in fh:
            cols = raw_line.rstrip("\r\n").split("\t")
            if len(cols) < 13:
                continue

            vref = cols[12].strip() if len(cols) > 12 else ""
            if vref:
                try:
                    parsed = parse_ref(vref)
                    if parsed.start_verse is not None:
                        cur_verse_id = encode_verse_id(
                            parsed.book_id, parsed.start_chapter, parsed.start_verse
                        )
                        word_ord = 0
                except RefParseError:
                    pass

            if cur_verse_id is None:
                continue

            lang = cols[4].strip() if len(cols) > 4 else ""
            original = cols[5].strip() if len(cols) > 5 else ""
            translit = cols[7].strip() if len(cols) > 7 else ""
            morph = cols[8].strip() if len(cols) > 8 else ""
            morph_desc = cols[9].strip() if len(cols) > 9 else ""
            str_heb = cols[10].strip() if len(cols) > 10 else ""
            str_grk = cols[11].strip() if len(cols) > 11 else ""
            english = _clean_english_gloss(cols[18] if len(cols) > 18 else "")

            strongs = ""
            if str_grk:
                strongs = norm_strongs("G", str_grk)
            elif str_heb:
                strongs = norm_strongs("H", str_heb)

            if not original and not strongs:
                continue

            word_ord += 1
            lang_code = "grc" if lang.lower().startswith("gr") else "he"
            word_rows.append(
                (
                    cur_verse_id,
                    word_ord,
                    lang_code,
                    original,
                    translit,
                    strongs,
                    morph,
                    morph_desc,
                    english,
                )
            )
            if strongs:
                strongs_totals[strongs] += 1
                bucket = _norm_gloss_bucket(english)
                if bucket:
                    strongs_glosses[strongs][bucket] += 1

    freq_rows: List[Tuple[str, str, int]] = []
    for s_id, counter in strongs_glosses.items():
        for gloss, cnt in counter.most_common(8):
            freq_rows.append((s_id, gloss, cnt))

    total_rows = list(strongs_totals.items())

    conn = sqlite3.connect(tmp_db)
    try:
        conn.executescript(
            """
            PRAGMA page_size = 4096;
            PRAGMA journal_mode = DELETE;
            CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                verse_id INTEGER NOT NULL,
                word_ord INTEGER NOT NULL,
                lang TEXT NOT NULL,
                original TEXT NOT NULL,
                translit TEXT NOT NULL,
                strongs TEXT NOT NULL,
                morph TEXT NOT NULL,
                morph_desc TEXT NOT NULL,
                english TEXT NOT NULL
            );
            CREATE INDEX idx_words_verse ON words(verse_id, word_ord);
            CREATE INDEX idx_words_strongs ON words(strongs, verse_id);
            CREATE TABLE strongs_totals (
                strongs TEXT PRIMARY KEY,
                total_count INTEGER NOT NULL
            );
            CREATE TABLE strongs_freq (
                strongs TEXT NOT NULL,
                gloss TEXT NOT NULL,
                occurrences INTEGER NOT NULL,
                PRIMARY KEY (strongs, gloss)
            );
            CREATE INDEX idx_freq_strongs ON strongs_freq(strongs, occurrences DESC);
            """
        )
        with conn:
            conn.executemany(
                """
                INSERT INTO words(verse_id, word_ord, lang, original, translit, strongs, morph, morph_desc, english)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                word_rows,
            )
            conn.executemany(
                "INSERT INTO strongs_totals(strongs, total_count) VALUES (?, ?)",
                total_rows,
            )
            conn.executemany(
                "INSERT INTO strongs_freq(strongs, gloss, occurrences) VALUES (?, ?, ?)",
                freq_rows,
            )
            built = now_utc()
            digest = build_bsb.sha256_file(tsv_path)
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                [
                    ("schema_version", "1"),
                    ("pack_id", "berean-interlinear"),
                    ("kind", "alignment"),
                    ("name", "Berean Interlinear (OT Hebrew + NT Greek)"),
                    ("short_name", "INT"),
                    ("license", "Public Domain (CC0 1.0)"),
                    ("source_sha256", digest),
                    ("built_at", built),
                    ("word_count", str(len(word_rows))),
                    ("strongs_count", str(len(total_rows))),
                ],
            )
        conn.execute("ANALYZE")
        conn.execute("VACUUM")
    finally:
        conn.close()

    os.replace(tmp_db, out_dir / "pack.db")
    write_manifest(
        out_dir,
        {
            "schema_version": 1,
            "id": "berean-interlinear",
            "kind": "alignment",
            "name": "Berean Interlinear (OT Hebrew + NT Greek)",
            "short_name": "INT",
            "language": "mul",
            "direction": "ltr",
            "version": "2024.1",
            "license": "Public Domain (CC0 1.0)",
            "license_url": "https://berean.bible/terms.htm",
            "attribution": "Berean Standard Bible Translation Tables (WLC Hebrew OT + Nestle Greek NT aligned to BSB) — Public Domain.",
            "source_url": SOURCES["bsb_tables.tsv"],
            "source_sha256": digest,
            "built_at": built,
            "word_count": len(word_rows),
            "strongs_count": len(total_rows),
        },
    )
    print(f"[berean-interlinear] {len(word_rows):,} aligned words, {len(total_rows):,} Strong's lemmas")


# ---------------------------------------------------------------------------
# 5. STEPBible Concise Greek & Hebrew Lexicons (TBESG + TBESH, CC BY 4.0)
# ---------------------------------------------------------------------------
def _strip_html(raw: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in s.splitlines()]
    cleaned = "\n".join(ln for ln in lines if ln)
    if cleaned.startswith(": "):
        cleaned = cleaned[2:].lstrip()
    return cleaned


def _parse_stepbible_lex(path: Path, lang: str) -> Dict[str, Tuple[str, str, str, str, str, str]]:
    entries: Dict[str, Tuple[str, str, str, str, str, str]] = {}
    with path.open("r", encoding="utf-8-sig", errors="replace") as fh:
        for raw_line in fh:
            line = raw_line.rstrip("\r\n")
            if not line or line.startswith("#") or line.startswith("\t") or "\t" not in line:
                continue
            cols = line.split("\t")
            if len(cols) < 7:
                continue
            sid = norm_strongs_token(cols[0])
            if not sid:
                continue
            if sid in entries:
                # Keep primary canonical entry (first row for base Strong's ID)
                continue
            lemma = cols[3].strip()
            translit = cols[4].strip()
            morph = cols[5].strip()
            short_gloss = cols[6].strip()
            definition = _strip_html(cols[7]) if len(cols) > 7 else short_gloss
            entries[sid] = (lang, lemma, translit, morph, short_gloss, definition)
    return entries


def build_lexicon(download: bool) -> None:
    grc_path = ensure_file("TBESG.txt", download=download)
    heb_path = ensure_file("TBESH.txt", download=download)
    out_dir = RESOURCES_DIR / "stepbible-lexicon"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_db = out_dir / "pack.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    entries = _parse_stepbible_lex(grc_path, "grc")
    entries.update(_parse_stepbible_lex(heb_path, "he"))

    conn = sqlite3.connect(tmp_db)
    try:
        conn.executescript(
            """
            PRAGMA page_size = 4096;
            PRAGMA journal_mode = DELETE;
            CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE entries (
                strongs TEXT PRIMARY KEY,
                lang TEXT NOT NULL,
                lemma TEXT NOT NULL,
                translit TEXT NOT NULL,
                morph TEXT NOT NULL,
                short_gloss TEXT NOT NULL,
                definition TEXT NOT NULL
            );
            """
        )
        with conn:
            conn.executemany(
                """
                INSERT INTO entries(strongs, lang, lemma, translit, morph, short_gloss, definition)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                [(sid, *vals) for sid, vals in sorted(entries.items())],
            )
            built = now_utc()
            h = hashlib.sha256()
            h.update(grc_path.read_bytes())
            h.update(heb_path.read_bytes())
            digest = h.hexdigest()
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                [
                    ("schema_version", "1"),
                    ("pack_id", "stepbible-lexicon"),
                    ("kind", "lexicon"),
                    ("name", "STEPBible Greek & Hebrew Lexicons"),
                    ("short_name", "LEX"),
                    ("license", "CC BY 4.0"),
                    ("source_sha256", digest),
                    ("built_at", built),
                    ("entry_count", str(len(entries))),
                ],
            )
        conn.execute("ANALYZE")
        conn.execute("VACUUM")
    finally:
        conn.close()

    os.replace(tmp_db, out_dir / "pack.db")
    write_manifest(
        out_dir,
        {
            "schema_version": 1,
            "id": "stepbible-lexicon",
            "kind": "lexicon",
            "name": "STEPBible Greek & Hebrew Lexicons",
            "short_name": "LEX",
            "language": "mul",
            "direction": "ltr",
            "version": "2024.1",
            "license": "CC BY 4.0",
            "license_url": "https://github.com/STEPBible/STEPBible-Data",
            "attribution": "TBESG & TBESH Concise Lexicons created by www.STEPBible.org based on work at Tyndale House, Cambridge (CC BY 4.0).",
            "source_url": "https://github.com/STEPBible/STEPBible-Data",
            "source_sha256": digest,
            "built_at": built,
            "entry_count": len(entries),
        },
    )
    print(f"[stepbible-lexicon] {len(entries):,} Greek & Hebrew lexicon entries")


# ---------------------------------------------------------------------------
# 6. Jamieson-Fausset-Brown Commentary (Public Domain)
# ---------------------------------------------------------------------------
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_JFB_VERSE_RE = re.compile(r"^\*\*(\d+)(?:\s*[-–—]\s*(\d+))?\.?\s*(.*)$")


def _clean_md(text: str) -> str:
    s = _MD_LINK_RE.sub(r"\1", text)
    s = s.replace("**", "").replace("*", "")
    return re.sub(r"\s+", " ", s).strip()


def build_jfb(download: bool) -> None:
    zip_path = ensure_file("jfb-commentary.zip", download=download)
    out_dir = RESOURCES_DIR / "jfb"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_db = out_dir / "pack.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    entries: List[Tuple[int, int, int, int, str, str, str]] = []

    with zipfile.ZipFile(zip_path) as zf:
        chapter_files = sorted(
            n for n in zf.namelist()
            if n.endswith(".md") and ("/chapter-" in n or "/psalm-" in n)
        )
        for name in chapter_files:
            parts = Path(name).parts
            # Expect: jfb-commentary-main/<testament>/<book-slug>/chapter-N.md
            if len(parts) < 4:
                continue
            book_slug = parts[-2].replace("-", " ")
            book = lookup_book(book_slug)
            if book is None:
                continue
            m_ch = re.search(r"(\d+)\.md$", parts[-1])
            if not m_ch:
                continue
            ch = int(m_ch.group(1))
            if ch < 1 or ch > book.chapters:
                continue

            raw = zf.read(name).decode("utf-8-sig", errors="replace")
            author = "Jamieson, Fausset & Brown"
            body = raw
            if raw.startswith("---"):
                fm_parts = raw.split("---", 2)
                if len(fm_parts) == 3:
                    fm, body = fm_parts[1], fm_parts[2]
                    am = re.search(r'^author:\s*"?([^"\n]+)"?', fm, re.M)
                    if am:
                        author = am.group(1).strip()

            cur_v1: Optional[int] = None
            cur_v2: Optional[int] = None
            buf: List[str] = []

            def flush() -> None:
                nonlocal cur_v1, cur_v2, buf
                if cur_v1 is not None and buf:
                    v2 = cur_v2 if cur_v2 is not None and cur_v2 >= cur_v1 else cur_v1
                    v1_clamped = min(max(cur_v1, 1), 999)
                    v2_clamped = min(max(v2, v1_clamped), 999)
                    ref_lbl = (
                        f"{book.name} {ch}:{v1_clamped}"
                        if v1_clamped == v2_clamped
                        else f"{book.name} {ch}:{v1_clamped}-{v2_clamped}"
                    )
                    entries.append(
                        (
                            book.book_id,
                            ch,
                            encode_verse_id(book.book_id, ch, v1_clamped),
                            encode_verse_id(book.book_id, ch, v2_clamped),
                            author,
                            ref_lbl,
                            "\n\n".join(buf),
                        )
                    )
                cur_v1 = None
                cur_v2 = None
                buf = []

            for para in body.split("\n\n"):
                p = para.strip()
                if not p or p.startswith("#"):
                    continue
                vm = _JFB_VERSE_RE.match(p)
                if vm:
                    flush()
                    cur_v1 = int(vm.group(1))
                    cur_v2 = int(vm.group(2)) if vm.group(2) else cur_v1
                    cleaned = _clean_md(p)
                    if cleaned:
                        buf.append(cleaned)
                elif cur_v1 is not None:
                    cleaned = _clean_md(p)
                    if cleaned:
                        buf.append(cleaned)
            flush()

    conn = sqlite3.connect(tmp_db)
    try:
        conn.executescript(
            """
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
            """
        )
        with conn:
            conn.executemany(
                """
                INSERT INTO entries(book_id, chapter, start_verse_id, end_verse_id, author, ref_label, body)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                entries,
            )
            built = now_utc()
            digest = build_bsb.sha256_file(zip_path)
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                [
                    ("schema_version", "1"),
                    ("pack_id", "jfb"),
                    ("kind", "commentary"),
                    ("name", "Jamieson-Fausset-Brown Commentary"),
                    ("short_name", "JFB"),
                    ("license", "Public Domain"),
                    ("source_sha256", digest),
                    ("built_at", built),
                    ("entry_count", str(len(entries))),
                ],
            )
        conn.execute("ANALYZE")
        conn.execute("VACUUM")
    finally:
        conn.close()

    os.replace(tmp_db, out_dir / "pack.db")
    write_manifest(
        out_dir,
        {
            "schema_version": 1,
            "id": "jfb",
            "kind": "commentary",
            "name": "Jamieson-Fausset-Brown Commentary",
            "short_name": "JFB",
            "language": "en",
            "direction": "ltr",
            "version": "1871",
            "license": "Public Domain",
            "license_url": "https://github.com/lyteword/jfb-commentary",
            "attribution": "Commentary Critical and Explanatory on the Whole Bible (1871) by Robert Jamieson, A. R. Fausset, and David Brown — Public Domain.",
            "source_url": SOURCES["jfb-commentary.zip"],
            "source_sha256": digest,
            "built_at": built,
            "entry_count": len(entries),
        },
    )
    print(f"[jfb] {len(entries):,} verse commentary entries")


def build_original_bibles(download: bool) -> None:
    """Build standalone readable & Strong's-linkable GNT (Greek NT) and WLC (Hebrew OT) Bible packs
    in canonical manuscript word order (`Greek Sort` / `Heb Sort`) from bsb_tables.tsv.
    """
    tsv_path = ensure_file("bsb_tables.tsv", download=download)
    usfm_zip = ensure_file("bsb_usfm.zip", download=download)
    usfm_fmt = _extract_bsb_usfm_formatting(usfm_zip)

    ot_words: Dict[int, List[Tuple[int, int, str]]] = defaultdict(list)
    nt_words: Dict[int, List[Tuple[int, int, str]]] = defaultdict(list)
    verse_meta: Dict[int, Tuple[int, int, int, str]] = {}

    cur_vid: Optional[int] = None
    cur_book: Optional[int] = None
    seq = 0

    with tsv_path.open("r", encoding="utf-8-sig", errors="replace") as fh:
        fh.readline()
        for raw_line in fh:
            cols = raw_line.rstrip("\r\n").split("\t")
            if len(cols) < 13:
                continue
            vref = cols[12].strip()
            if vref:
                try:
                    parsed = parse_ref(vref)
                    if parsed.start_verse is not None:
                        cur_vid = encode_verse_id(
                            parsed.book_id, parsed.start_chapter, parsed.start_verse
                        )
                        cur_book = parsed.book_id
                        b = BOOKS_BY_ID[parsed.book_id]
                        verse_meta[cur_vid] = (
                            parsed.book_id,
                            parsed.start_chapter,
                            parsed.start_verse,
                            f"{b.name} {parsed.start_chapter}:{parsed.start_verse}",
                        )
                except RefParseError:
                    pass
            if cur_vid is None or cur_book is None:
                continue

            orig = cols[5].strip()
            if not orig:
                continue
            seq += 1
            if cur_book <= 39:
                try:
                    sort_key = int(cols[0].strip())
                except ValueError:
                    sort_key = seq
                ot_words[cur_vid].append((sort_key, seq, orig))
            else:
                try:
                    sort_key = int(cols[1].strip())
                except ValueError:
                    sort_key = seq
                nt_words[cur_vid].append((sort_key, seq, orig))

    digest = build_bsb.sha256_file(tsv_path)

    # 1. Westminster Leningrad Codex (Hebrew & Aramaic OT, RTL)
    wlc_records: List[build_bsb.VerseRecord] = []
    for vid in sorted(ot_words.keys()):
        book_id, ch, vs, ref_lbl = verse_meta[vid]
        words_sorted = [w for _, _, w in sorted(ot_words[vid], key=lambda t: (t[0], t[1]))]
        para_start, poetry_level, _ = usfm_fmt.get(vid, (1 if vs == 1 else 0, 0, None))
        wlc_records.append(
            build_bsb.VerseRecord(
                verse_id=vid,
                book_id=book_id,
                chapter=ch,
                verse=vs,
                ref_label=ref_lbl,
                heading=None,
                text=" ".join(words_sorted),
                para_start=para_start,
                poetry_level=poetry_level,
                footnotes=None,
            )
        )
    wlc_meta = {
        "schema_version": 1,
        "id": "wlc",
        "kind": "bible",
        "name": "Hebrew Old Testament (WLC)",
        "short_name": "WLC",
        "language": "he",
        "direction": "rtl",
        "version": "4.20",
        "license": "Public Domain / CC0",
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "attribution": "Westminster Leningrad Codex (WLC) pointed Hebrew & Aramaic Old Testament compiled via Berean Bible Tables (CC0 / Public Domain).",
        "source_url": SOURCES["bsb_tables.tsv"],
    }
    wlc_stats = build_bsb.build_bible_pack(
        wlc_records,
        RESOURCES_DIR / "wlc",
        metadata=wlc_meta,
        source_sha256=digest,
        require_complete=False,
    )
    print(f"[wlc] {wlc_stats['books']} books, {wlc_stats['chapters']} chapters, {wlc_stats['verses']} verses (RTL Hebrew OT)")

    # 2. Nestle 1904 Greek New Testament (LTR)
    gnt_records: List[build_bsb.VerseRecord] = []
    for vid in sorted(nt_words.keys()):
        book_id, ch, vs, ref_lbl = verse_meta[vid]
        words_sorted = [w for _, _, w in sorted(nt_words[vid], key=lambda t: (t[0], t[1]))]
        para_start, poetry_level, _ = usfm_fmt.get(vid, (1 if vs == 1 else 0, 0, None))
        gnt_records.append(
            build_bsb.VerseRecord(
                verse_id=vid,
                book_id=book_id,
                chapter=ch,
                verse=vs,
                ref_label=ref_lbl,
                heading=None,
                text=" ".join(words_sorted),
                para_start=para_start,
                poetry_level=poetry_level,
                footnotes=None,
            )
        )
    gnt_meta = {
        "schema_version": 1,
        "id": "gnt",
        "kind": "bible",
        "name": "Greek New Testament (Nestle 1904)",
        "short_name": "GNT",
        "language": "grc",
        "direction": "ltr",
        "version": "1904",
        "license": "Public Domain / CC0",
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "attribution": "Nestle 1904 Greek New Testament compiled via Berean Bible Tables (CC0 / Public Domain).",
        "source_url": SOURCES["bsb_tables.tsv"],
    }
    gnt_stats = build_bsb.build_bible_pack(
        gnt_records,
        RESOURCES_DIR / "gnt",
        metadata=gnt_meta,
        source_sha256=digest,
        require_complete=False,
    )
    print(f"[gnt] {gnt_stats['books']} books, {gnt_stats['chapters']} chapters, {gnt_stats['verses']} verses (Greek NT)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build all 8 offline Graphe starter packs.")
    parser.add_argument("--download", action="store_true", help="Download missing upstream files into pack-builder/.cache/")
    parser.add_argument("--only", choices=["all", "orig"], default="all", help="Build all packs or only original-language packs (wlc, gnt)")
    args = parser.parse_args()

    if args.only == "orig":
        build_original_bibles(args.download)
        return 0

    build_bsb_with_headings(args.download)
    build_kjv(args.download)
    build_original_bibles(args.download)
    build_tsk(args.download)
    build_interlinear(args.download)
    build_lexicon(args.download)
    build_jfb(args.download)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
