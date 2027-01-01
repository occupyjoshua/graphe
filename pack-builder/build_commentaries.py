#!/usr/bin/env python3
"""Build offline historical & patristic commentary packs for Graphe.

Builds 4 dedicated BYOR commentary packs into resources/<id>/{manifest.toml,pack.db}:
  1. resources/calvin/         John Calvin's Commentaries (Public Domain / CCEL)
  2. resources/chrysostom/     St. John Chrysostom's Homilies (Public Domain / HCF)
  3. resources/church-fathers/ Early Church Fathers Catena (Augustine, Athanasius,
                               Basil, Jerome, Ambrose, Irenaeus, Cyril, Gregory,
                               Hilary, Ephrem, Cyprian, Bede, Ignatius, Justin, etc.)
  4. resources/matthew-henry/  Matthew Henry's Complete Commentary (Public Domain)

Pure Python stdlib; uses cached archives in pack-builder/.cache/.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import lzma
import os
from pathlib import Path
import re
import sqlite3
import sys
import urllib.request
import zipfile
from typing import Dict, List, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from canon import BOOKS_BY_ID, BOOKS_BY_USFM, encode_verse_id, lookup_book

CACHE_DIR = SCRIPT_DIR / ".cache"
RESOURCES_DIR = REPO_ROOT / "resources"
UA = {"User-Agent": "graphe-pack-builder/0.1"}

HCF_URL = "https://github.com/HistoricalChristianFaith/Commentaries-Database/releases/download/app-data-20261229/commentaries-20261229.sqlite.xz"
SOTW_URL = "https://github.com/SOTW-Historical-Commentaries/historical-commentary-resources/releases/download/sources-v1.0.0/helloao-historical-commentaries.zip"

# Curated roster of solid, historically orthodox Church Fathers (excluding Chrysostom,
# who has his own dedicated pack so there is zero duplication).
SOLID_CHURCH_FATHERS: Dict[str, str] = {
    "Ignatius of Antioch": "Ignatius of Antioch (AD 108)",
    "Polycarp of Smyrna": "Polycarp of Smyrna (AD 155)",
    "Justin Martyr": "Justin Martyr (AD 165)",
    "Irenaeus": "Irenaeus of Lyons (AD 202)",
    "Clement of Alexandria": "Clement of Alexandria (AD 215)",
    "Hippolytus of Rome": "Hippolytus of Rome (AD 235)",
    "Cyprian": "Cyprian of Carthage (AD 258)",
    "Athanasius of Alexandria": "Athanasius of Alexandria (AD 373)",
    "Hilary of Poitiers": "Hilary of Poitiers (AD 367)",
    "Ephrem the Syrian": "Ephrem the Syrian (AD 373)",
    "Basil of Caesarea": "Basil of Caesarea (AD 379)",
    "Cyril of Jerusalem": "Cyril of Jerusalem (AD 386)",
    "Gregory of Nazianzus": "Gregory of Nazianzus (AD 390)",
    "Gregory of Nyssa": "Gregory of Nyssa (AD 395)",
    "Ambrose of Milan": "Ambrose of Milan (AD 397)",
    "Jerome": "Jerome (AD 420)",
    "Augustine of Hippo": "Augustine of Hippo (AD 430)",
    "Cyril of Alexandria": "Cyril of Alexandria (AD 444)",
    "Theodoret of Cyrus": "Theodoret of Cyrus (AD 458)",
    "Leo the Great": "Leo the Great (AD 461)",
    "Gregory the Dialogist": "Gregory the Great (AD 604)",
    "Bede": "Venerable Bede (AD 735)",
    "John Damascene": "John of Damascus (AD 749)",
    "John of Damascus": "John of Damascus (AD 749)",
}


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(131072), b""):
            h.update(chunk)
    return h.hexdigest()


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


def ensure_hcf_db(download: bool) -> Path:
    db_path = CACHE_DIR / "hcf-commentaries.sqlite"
    if db_path.is_file():
        return db_path
    xz_path = CACHE_DIR / "hcf-commentaries.sqlite.xz"
    if not xz_path.is_file():
        if not download:
            raise FileNotFoundError(f"Missing {xz_path}; run with --download")
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = xz_path.with_suffix(".xz.tmp")
        req = urllib.request.Request(HCF_URL, headers=UA)
        with urllib.request.urlopen(req, timeout=180) as r, tmp.open("wb") as out:
            while True:
                chunk = r.read(262144)
                if not chunk:
                    break
                out.write(chunk)
        os.replace(tmp, xz_path)
    tmp_db = db_path.with_suffix(".sqlite.tmp")
    with lzma.open(xz_path, "rb") as src, tmp_db.open("wb") as dst:
        while True:
            chunk = src.read(1048576)
            if not chunk:
                break
            dst.write(chunk)
    os.replace(tmp_db, db_path)
    return db_path


def ensure_sotw_zip(download: bool) -> Path:
    zip_path = CACHE_DIR / "sotw-commentaries.zip"
    if zip_path.is_file():
        return zip_path
    if not download:
        raise FileNotFoundError(f"Missing {zip_path}; run with --download")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = zip_path.with_suffix(".zip.tmp")
    req = urllib.request.Request(SOTW_URL, headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r, tmp.open("wb") as out:
        while True:
            chunk = r.read(262144)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp, zip_path)
    return zip_path


def write_commentary_pack(
    pack_id: str,
    *,
    name: str,
    short_name: str,
    license_str: str,
    license_url: str,
    attribution: str,
    source_url: str,
    source_sha256: str,
    entries: Sequence[Tuple[int, int, int, int, str, str, str]],
) -> None:
    out_dir = RESOURCES_DIR / pack_id
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_db = out_dir / "pack.db.tmp"
    if tmp_db.exists():
        tmp_db.unlink()

    built = now_utc()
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
                ref_label TEXT NOT NULL,
                author TEXT NOT NULL,
                body TEXT NOT NULL
            );
            CREATE INDEX idx_comm_lookup ON entries(book_id, chapter, start_verse_id, end_verse_id);
            """
        )
        with conn:
            conn.executemany(
                """
                INSERT INTO entries(book_id, chapter, start_verse_id, end_verse_id, ref_label, author, body)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                entries,
            )
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                [
                    ("schema_version", "1"),
                    ("pack_id", pack_id),
                    ("kind", "commentary"),
                    ("name", name),
                    ("short_name", short_name),
                    ("language", "en"),
                    ("direction", "ltr"),
                    ("license", license_str),
                    ("source_sha256", source_sha256),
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
            "id": pack_id,
            "kind": "commentary",
            "name": name,
            "short_name": short_name,
            "language": "en",
            "direction": "ltr",
            "version": "2026.1",
            "license": license_str,
            "license_url": license_url,
            "attribution": attribution,
            "source_url": source_url,
            "source_sha256": source_sha256,
            "built_at": built,
            "entry_count": len(entries),
        },
    )
    mb = (out_dir / "pack.db").stat().st_size / (1024 * 1024)
    print(f"[{pack_id}] {len(entries):,} entries ({mb:.1f} MB)")


def _clean_body(raw: str) -> str:
    s = raw.replace("\r\n", "\n").replace("\r", "\n")
    # Collapse excessive blank lines while preserving clean paragraph breaks
    paras = [re.sub(r"[ \t]+", " ", p).strip() for p in re.split(r"\n\s*\n", s)]
    paras = [p for p in paras if p]
    return "\n\n".join(paras)


def _format_ref(book_name: str, ch: int, sv: int, ev: int) -> str:
    return f"{book_name} {ch}:{sv}" if sv == ev else f"{book_name} {ch}:{sv}-{ev}"


def _extract_helloao_commentary(
    zip_path: Path,
    folder_slug: str,
    author_name: str,
) -> List[Tuple[int, int, int, int, str, str, str]]:
    prefix = f"helloao-historical-commentaries/{folder_slug}/"
    entries: List[Tuple[int, int, int, int, str, str, str]] = []
    range_re = re.compile(r"^\s*[1-3]?\s*[A-Za-z][A-Za-z\s]+\s+\d+:(\d+)(?:\s*[-–—]\s*(\d+))?")

    with zipfile.ZipFile(zip_path) as zf:
        files = sorted(
            n for n in zf.namelist()
            if n.startswith(prefix) and n.endswith(".json") and not n.endswith("books.json")
        )
        for name in files:
            parts = Path(name).parts
            if len(parts) < 4:
                continue
            usfm = parts[-2].upper()
            book = BOOKS_BY_USFM.get(usfm)
            if book is None:
                continue
            try:
                ch = int(Path(parts[-1]).stem)
            except ValueError:
                continue
            if ch < 1 or ch > book.chapters:
                continue

            data = json.loads(zf.read(name).decode("utf-8", errors="replace"))
            chapter_obj = data.get("chapter") or {}
            items = [it for it in (chapter_obj.get("content") or []) if isinstance(it, dict) and it.get("type") == "verse"]
            for idx, item in enumerate(items):
                try:
                    sv = int(item.get("number", 0))
                except (TypeError, ValueError):
                    continue
                if sv < 1 or sv > 200:
                    continue
                parts_txt: List[str] = []
                for elem in item.get("content") or []:
                    if isinstance(elem, str):
                        parts_txt.append(elem)
                    elif isinstance(elem, dict) and isinstance(elem.get("text"), str):
                        parts_txt.append(elem["text"])
                raw_text = "\n\n".join(parts_txt).strip()
                if not raw_text:
                    continue

                # Determine end verse: prefer explicit heading range (e.g. "John 1:1-5"), else next item - 1
                ev = sv
                m_rng = range_re.match(raw_text)
                if m_rng and m_rng.group(2):
                    cand = int(m_rng.group(2))
                    if sv <= cand <= 200:
                        ev = cand
                elif idx + 1 < len(items):
                    try:
                        nxt = int(items[idx + 1].get("number", sv))
                        if nxt > sv + 1 and (nxt - sv) <= 25:
                            ev = nxt - 1
                    except (TypeError, ValueError):
                        pass

                body = _clean_body(raw_text)
                if not body:
                    continue
                s_vid = encode_verse_id(book.book_id, ch, sv)
                e_vid = encode_verse_id(book.book_id, ch, ev)
                ref_label = _format_ref(book.name, ch, sv, ev)
                entries.append((book.book_id, ch, s_vid, e_vid, ref_label, author_name, body))

    entries.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
    return entries


def _build_hcf_subset(
    hcf_db: Path,
    allowed_fathers: Dict[str, str],
) -> List[Tuple[int, int, int, int, str, str, str]]:
    conn = sqlite3.connect(f"file:{hcf_db.resolve()}?mode=ro", uri=True)
    entries: List[Tuple[int, int, int, int, str, str, str]] = []
    try:
        # Map HCF book.id -> canonical Graphe Book (66 canonical books)
        hcf_books: Dict[int, int] = {}
        for bid, bkey, bname, testament in conn.execute("SELECT id, key, name, testament FROM book"):
            if testament == "deutero":
                continue
            b = lookup_book(bname) or lookup_book(bkey)
            if b is not None:
                hcf_books[bid] = b.book_id

        placeholders = ",".join("?" for _ in allowed_fathers)
        sql = f"""
            SELECT cm.book_id, cm.location_start, cm.location_end, cm.year,
                   f.name, COALESCE(s.title, ''), cm.text
            FROM commentary cm
            JOIN father f ON f.id = cm.father_id
            LEFT JOIN source s ON s.id = cm.source_id
            WHERE f.condemned = 0 AND f.name IN ({placeholders})
            ORDER BY cm.book_id ASC, cm.location_start ASC, cm.year ASC, cm.id ASC
        """
        for hcf_bid, loc_s, loc_e, year, fname, src_title, raw_text in conn.execute(
            sql, list(allowed_fathers.keys())
        ):
            canon_bid = hcf_books.get(hcf_bid)
            if canon_bid is None:
                continue
            book = BOOKS_BY_ID[canon_bid]
            ch_s = loc_s // 1_000_000
            v_s = loc_s % 1_000_000
            ch_e = loc_e // 1_000_000
            v_e = loc_e % 1_000_000
            if ch_s < 1 or ch_s > book.chapters or v_s < 1 or v_s > 200:
                continue
            if ch_e != ch_s or v_e < v_s or v_e > 200:
                v_e = v_s
            body = _clean_body(raw_text)
            if not body:
                continue
            display_author = allowed_fathers[fname]
            if src_title:
                # Keep source work attribution crisp alongside author
                short_src = re.sub(r"\s+", " ", src_title).strip()
                if len(short_src) > 64:
                    short_src = short_src[:61].rstrip() + "…"
                author_str = f"{display_author} — {short_src}"
            else:
                author_str = display_author
            s_vid = encode_verse_id(canon_bid, ch_s, v_s)
            e_vid = encode_verse_id(canon_bid, ch_s, v_e)
            ref_label = _format_ref(book.name, ch_s, v_s, v_e)
            entries.append((canon_bid, ch_s, s_vid, e_vid, ref_label, author_str, body))
    finally:
        conn.close()
    return entries


def build_all_commentaries(download: bool, only: Optional[Sequence[str]] = None) -> None:
    wanted = set(only) if only else None
    sotw_zip = ensure_sotw_zip(download)
    hcf_db = ensure_hcf_db(download)
    sotw_sha = sha256_file(sotw_zip)
    hcf_sha = sha256_file(CACHE_DIR / "hcf-commentaries.sqlite.xz") if (CACHE_DIR / "hcf-commentaries.sqlite.xz").is_file() else sha256_file(hcf_db)

    def want(pid: str) -> bool:
        return wanted is None or pid in wanted

    # 1. John Calvin's Commentaries
    if want("calvin"):
        calvin_entries = _extract_helloao_commentary(sotw_zip, "john-calvin", "John Calvin")
        write_commentary_pack(
            "calvin",
            name="John Calvin's Commentaries",
            short_name="CALVIN",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="John Calvin's Commentaries (Calvin Translation Society, CCEL / HelloAO public-domain edition).",
            source_url=SOTW_URL,
            source_sha256=sotw_sha,
            entries=calvin_entries,
        )

    # 2. St. John Chrysostom's Homilies
    if want("chrysostom"):
        chry_entries = _build_hcf_subset(hcf_db, {"John Chrysostom": "John Chrysostom (AD 407)"})
        write_commentary_pack(
            "chrysostom",
            name="St. John Chrysostom's Homilies",
            short_name="CHRY",
            license_str="Public Domain",
            license_url="https://github.com/HistoricalChristianFaith/Commentaries-Database",
            attribution="St. John Chrysostom (AD 347–407), Nicene & Post-Nicene Fathers via HistoricalChristianFaith Commentaries-Database.",
            source_url=HCF_URL,
            source_sha256=hcf_sha,
            entries=chry_entries,
        )

    # 3. Early Church Fathers Patristic Catena (Augustine, Athanasius, Basil, Jerome, Ambrose, Irenaeus, Cyril, Gregory, Hilary, Bede, etc.)
    if want("church-fathers"):
        fathers_entries = _build_hcf_subset(hcf_db, SOLID_CHURCH_FATHERS)
        write_commentary_pack(
            "church-fathers",
            name="Early Church Fathers (Patristic Catena)",
            short_name="FATHERS",
            license_str="Public Domain",
            license_url="https://github.com/HistoricalChristianFaith/Commentaries-Database",
            attribution="Curated orthodox Early Church Fathers (Ignatius, Irenaeus, Athanasius, Basil, Gregory, Ambrose, Jerome, Augustine, Cyril, Leo, Bede) via HistoricalChristianFaith.",
            source_url=HCF_URL,
            source_sha256=hcf_sha,
            entries=fathers_entries,
        )

    # 4. Matthew Henry's Complete Commentary
    if want("matthew-henry"):
        mh_entries = _extract_helloao_commentary(sotw_zip, "matthew-henry", "Matthew Henry")
        write_commentary_pack(
            "matthew-henry",
            name="Matthew Henry's Complete Commentary",
            short_name="MHCC",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="Matthew Henry's Commentary on the Whole Bible (1706, Public Domain via HelloAO / CCEL).",
            source_url=SOTW_URL,
            source_sha256=sotw_sha,
            entries=mh_entries,
        )

    # 5. Keil & Delitzsch Commentary on the Old Testament (cached in SOTW archive)
    if want("keil-delitzsch"):
        kd_entries = _extract_helloao_commentary(sotw_zip, "keil-delitzsch", "Keil & Delitzsch")
        write_commentary_pack(
            "keil-delitzsch",
            name="Keil & Delitzsch Old Testament Commentary",
            short_name="K&D",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="Biblical Commentary on the Old Testament (1857–1878) by C. F. Keil and F. Delitzsch — Public Domain via HelloAO.",
            source_url=SOTW_URL,
            source_sha256=sotw_sha,
            entries=kd_entries,
        )

    # 6. John Gill's Exposition of the Entire Bible (cached in SOTW archive)
    if want("john-gill"):
        gill_entries = _extract_helloao_commentary(sotw_zip, "john-gill", "John Gill")
        write_commentary_pack(
            "john-gill",
            name="John Gill's Exposition of the Entire Bible",
            short_name="GILL",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="Exposition of the Old and New Testaments (1746–1766) by John Gill — Public Domain via HelloAO.",
            source_url=SOTW_URL,
            source_sha256=sotw_sha,
            entries=gill_entries,
        )

    # 7. Adam Clarke's Commentary on the Bible (cached in SOTW archive)
    if want("adam-clarke"):
        clarke_entries = _extract_helloao_commentary(sotw_zip, "adam-clarke", "Adam Clarke")
        write_commentary_pack(
            "adam-clarke",
            name="Adam Clarke's Commentary on the Bible",
            short_name="CLARKE",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="The Holy Bible with a Commentary and Critical Notes (1810–1826) by Adam Clarke — Public Domain via HelloAO.",
            source_url=SOTW_URL,
            source_sha256=sotw_sha,
            entries=clarke_entries,
        )

    # 8. St. Thomas Aquinas — Catena Aurea & Biblical Commentaries (cached in HCF archive)
    if want("aquinas"):
        aq_entries = _build_hcf_subset(hcf_db, {"Thomas Aquinas": "Thomas Aquinas (AD 1274)"})
        write_commentary_pack(
            "aquinas",
            name="St. Thomas Aquinas Commentaries",
            short_name="AQUINAS",
            license_str="Public Domain",
            license_url="https://github.com/HistoricalChristianFaith/Commentaries-Database",
            attribution="St. Thomas Aquinas (AD 1225–1274), Biblical Commentaries & Catena Aurea via HistoricalChristianFaith.",
            source_url=HCF_URL,
            source_sha256=hcf_sha,
            entries=aq_entries,
        )

    # 9. Blessed Theophylact of Ohrid (cached in HCF archive)
    if want("theophylact"):
        theo_entries = _build_hcf_subset(hcf_db, {"Theophylact of Ohrid": "Theophylact of Ohrid (AD 1107)"})
        write_commentary_pack(
            "theophylact",
            name="Theophylact of Ohrid Commentaries",
            short_name="THEO",
            license_str="Public Domain",
            license_url="https://github.com/HistoricalChristianFaith/Commentaries-Database",
            attribution="Blessed Theophylact of Ohrid (AD 1055–1107) via HistoricalChristianFaith.",
            source_url=HCF_URL,
            source_sha256=hcf_sha,
            entries=theo_entries,
        )


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build historical & patristic commentary packs from SOTW & HCF archives.")
    parser.add_argument("--download", action="store_true", help="Download upstream archives if not cached")
    parser.add_argument("--only", nargs="*", help="Build only specific pack IDs")
    args = parser.parse_args(argv)
    build_all_commentaries(download=args.download, only=args.only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
