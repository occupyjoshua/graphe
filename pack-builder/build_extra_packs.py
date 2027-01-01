#!/usr/bin/env python3
"""Build additional open-licensed Bibles, commentaries, and topical/Bible dictionaries.

Packs built into resources/<id>/{manifest.toml,pack.db}:
  Bibles:
    - sblgnt          SBL Greek New Testament (CC BY 4.0, Faithlife/SBLGNT)
    - web             World English Bible (Public Domain, eBible.org USFM)
    - asv             American Standard Version 1901 (Public Domain, eBible.org USFM)
    - lsv             Literal Standard Version (CC BY-SA 4.0, eBible.org USFM)
  Commentaries & Study Notes:
    - tyndale-notes   Tyndale Open Study Notes (CC BY-SA 4.0, HelloAO / Tyndale)
    - barnes          Albert Barnes' New Testament Notes (Public Domain, HelloAO)
    - geneva          Geneva Bible Translation Notes 1599 (Public Domain, HelloAO)
    - spurgeon-psalms Spurgeon's Treasury of David (Public Domain, LyteWord)
  Dictionaries & Topical Indexes (kind = "dictionary"):
    - tyndale-dict    Tyndale Open Bible Dictionary (CC BY-SA 4.0, BibleAquifer)
    - eastons-dict    Easton's Bible Dictionary (Public Domain, Theographic)
    - naves-topical   Nave's Topical Bible (Public Domain, BradyStephenson/bible-data)

Pure Python stdlib; zero external dependencies.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
from datetime import datetime, timezone
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import urllib.request
import zipfile
from typing import Dict, List, Optional, Sequence, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import build_bsb
import build_commentaries
from canon import BOOKS_BY_ID, BOOKS_BY_USFM, RefParseError, encode_verse_id, lookup_book, parse_ref

CACHE_DIR = SCRIPT_DIR / ".cache"
RESOURCES_DIR = REPO_ROOT / "resources"
UA = {"User-Agent": "graphe-pack-builder/0.1"}

DIRECT_URLS: Dict[str, str] = {
    "sblgnt.zip": "https://github.com/Faithlife/SBLGNT/archive/refs/heads/master.zip",
    "eng-web_usfm.zip": "https://ebible.org/Scriptures/eng-web_usfm.zip",
    "eng-asv_usfm.zip": "https://ebible.org/Scriptures/eng-asv_usfm.zip",
    "englsv_usfm.zip": "https://ebible.org/Scriptures/englsv_usfm.zip",
    "spurgeon-tod.zip": "https://github.com/lyteword/chspurgeon-tod/archive/refs/heads/main.zip",
    "NavesTopicalDictionary.csv": "https://raw.githubusercontent.com/BradyStephenson/bible-data/main/NavesTopicalDictionary.csv",
    "easton.json": "https://raw.githubusercontent.com/robertrouse/theographic-bible-metadata/master/json/easton.json",
}

_HEBREW_CHARS_RE = re.compile(r"[\u0590-\u05FF\uFB1D-\uFB4F]+")
_USFM_FOOTNOTE_RE = re.compile(r"\\(?:f|fe)\b(.*?)\\(?:f|fe)\*", re.DOTALL)
_USFM_XREF_RE = re.compile(r"\\x\b.*?\\x\*", re.DOTALL)
_USFM_WORD_RE = re.compile(r"\\\+?w\s+([^|\\]+)(?:\|[^\\]*)?\\\+?w\*")
_USFM_TAG_RE = re.compile(r"\\\+?[a-zA-Z0-9]+\*?")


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


def ensure_cached(name: str, *, download: bool) -> Path:
    path = CACHE_DIR / name
    if path.is_file() and path.stat().st_size > 0:
        return path
    if not download or name not in DIRECT_URLS:
        raise FileNotFoundError(f"Missing cached file {path}; run with --download")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    req = urllib.request.Request(DIRECT_URLS[name], headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r, tmp.open("wb") as out:
        while True:
            chunk = r.read(262144)
            if not chunk:
                break
            out.write(chunk)
    os.replace(tmp, path)
    return path


def _fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def ensure_helloao_comm_zip(cid: str, *, download: bool) -> Path:
    out_zip = CACHE_DIR / f"helloao-{cid}.zip"
    if out_zip.is_file() and out_zip.stat().st_size > 10000:
        return out_zip
    if not download:
        raise FileNotFoundError(f"Missing cached {out_zip}; run with --download")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    books_raw = _fetch_bytes(f"https://bible.helloao.org/api/c/{cid}/books.json")
    books_data = json.loads(books_raw.decode("utf-8"))
    tasks = []
    for bk in books_data.get("books", []):
        bid = bk["id"]
        nch = int(bk.get("numberOfChapters", 0))
        first = int(bk.get("firstChapterNumber", 1))
        for ch in range(first, first + nch):
            tasks.append((bid, ch, f"https://bible.helloao.org/api/c/{cid}/{bid}/{ch}.json"))
    results: Dict[str, bytes] = {}

    def work(t: Tuple[str, int, str]) -> Tuple[str, Optional[bytes]]:
        bid, ch, url = t
        try:
            return (f"{bid}/{ch}.json", _fetch_bytes(url))
        except Exception:
            return (f"{bid}/{ch}.json", None)

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        for k, data in ex.map(work, tasks):
            if data is not None:
                results[k] = data
    tmp = out_zip.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("books.json", books_raw)
        for k in sorted(results):
            zf.writestr(k, results[k])
    os.replace(tmp, out_zip)
    return out_zip


def ensure_tyndale_dict_zip(*, download: bool) -> Path:
    out_zip = CACHE_DIR / "tyndale-dict-eng.zip"
    if out_zip.is_file() and out_zip.stat().st_size > 10000:
        return out_zip
    if not download:
        raise FileNotFoundError(f"Missing cached {out_zip}; run with --download")
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    base = "https://raw.githubusercontent.com/BibleAquifer/AquiferOpenBibleDictionary/main/eng/json"
    names = [f"{i:03d}.content.json" for i in range(1, 26)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        td_files = list(ex.map(lambda fn: (fn, _fetch_bytes(f"{base}/{fn}")), names))
    tmp = out_zip.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fn, data in td_files:
            zf.writestr(fn, data)
    os.replace(tmp, out_zip)
    return out_zip


# ---------------------------------------------------------------------------
# 1. Rich USFM Bible Builder (WEB, ASV, LSV)
# ---------------------------------------------------------------------------
def _clean_usfm_text(raw: str, *, strip_hebrew: bool = True) -> Tuple[str, Optional[str]]:
    notes: List[str] = []

    def _cap_fn(m: re.Match[str]) -> str:
        inner = m.group(1)
        # Drop \fr 1:1 prefix if present and extract readable note text
        inner = re.sub(r"\\fr\s+[^\s\\]+(?:\s+[^\s\\]+)?\s*", "", inner)
        inner = _USFM_WORD_RE.sub(r"\1", inner)
        inner = _USFM_TAG_RE.sub(" ", inner)
        if strip_hebrew:
            inner = _HEBREW_CHARS_RE.sub("", inner)
        inner = html.unescape(re.sub(r"\s+", " ", inner)).strip()
        if inner.startswith("+"):
            inner = inner[1:].strip()
        if inner:
            notes.append(inner)
        return ""

    s = _USFM_FOOTNOTE_RE.sub(_cap_fn, raw)
    s = _USFM_XREF_RE.sub("", s)
    s = _USFM_WORD_RE.sub(r"\1", s)
    s = _USFM_TAG_RE.sub("", s)
    s = html.unescape(s)
    if strip_hebrew:
        # Prevent leading RTL Hebrew letters inside LTR English verses (e.g., Psalm 119)
        s = _HEBREW_CHARS_RE.sub("", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    fn_str = " | ".join(notes) if notes else None
    return s, fn_str


def parse_rich_usfm_zip(zip_path: Path, *, strip_hebrew: bool = True) -> List[build_bsb.VerseRecord]:
    dedup: Dict[int, build_bsb.VerseRecord] = {}
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = sorted(n for n in zf.namelist() if Path(n).suffix.lower() in (".usfm", ".sfm"))
        for name in names:
            content = zf.read(name).decode("utf-8-sig", errors="replace")
            book_id: Optional[int] = None
            chapter: Optional[int] = None
            pending_heading: Optional[str] = None
            pending_para = 0
            pending_poetry = 0
            cur_v: Optional[int] = None
            cur_heading: Optional[str] = None
            cur_para = 0
            cur_poetry = 0
            buf: List[str] = []

            def flush() -> None:
                nonlocal cur_v, cur_heading, cur_para, cur_poetry, buf
                if book_id is not None and chapter is not None and cur_v is not None:
                    text, fnotes = _clean_usfm_text(" ".join(buf), strip_hebrew=strip_hebrew)
                    if text:
                        book = BOOKS_BY_ID[book_id]
                        vid = encode_verse_id(book_id, chapter, cur_v)
                        if vid not in dedup:
                            dedup[vid] = build_bsb.VerseRecord(
                                verse_id=vid,
                                book_id=book_id,
                                chapter=chapter,
                                verse=cur_v,
                                ref_label=f"{book.name} {chapter}:{cur_v}",
                                heading=cur_heading,
                                text=text,
                                para_start=cur_para,
                                poetry_level=cur_poetry,
                                footnotes=fnotes,
                            )
                cur_v = None
                cur_heading = None
                cur_para = 0
                cur_poetry = 0
                buf = []

            for raw_line in content.splitlines():
                line = raw_line.strip()
                if not line:
                    continue
                if line.startswith("\\id "):
                    flush()
                    parts = line.split()
                    if len(parts) < 2:
                        book_id = None
                        break
                    book = BOOKS_BY_USFM.get(parts[1].upper())
                    if book is None:
                        book_id = None
                        break
                    book_id = book.book_id
                    chapter = None
                    pending_heading = None
                    pending_para = 0
                    pending_poetry = 0
                    continue
                if book_id is None:
                    continue
                if line.startswith("\\c "):
                    flush()
                    parts = line.split()
                    if len(parts) >= 2 and parts[1].isdigit():
                        chapter = int(parts[1])
                    pending_para = 1
                    pending_poetry = 0
                    continue
                if re.match(r"^\\(?:s\d?|ms\d?)\s+", line):
                    flush()
                    htxt, _ = _clean_usfm_text(re.sub(r"^\\\S+\s+", "", line), strip_hebrew=strip_hebrew)
                    if htxt:
                        pending_heading = htxt
                    continue
                if re.match(r"^\\(?:d|qa)\s+", line):
                    # Psalm superscription (\d) or acrostic stanza label (\qa): attach as heading if before v1
                    htxt, _ = _clean_usfm_text(re.sub(r"^\\\S+\s+", "", line), strip_hebrew=strip_hebrew)
                    if htxt and cur_v is None and not pending_heading:
                        pending_heading = htxt
                    continue

                # Track paragraph / poetry markers before \v
                m_lead = re.match(r"^\\(p|m|mi|pi\d?|nb|pc|q(\d?))\b\s*(.*)$", line)
                if m_lead:
                    tag = m_lead.group(1)
                    rest = m_lead.group(3)
                    if tag.startswith("q"):
                        q_lvl = int(m_lead.group(2)) if m_lead.group(2) else 1
                        lvl = 2 if q_lvl >= 2 else 1
                        if rest.startswith("\\v "):
                            pending_poetry = lvl
                            line = rest
                        elif cur_v is None:
                            pending_poetry = lvl
                            continue
                        else:
                            if rest:
                                buf.append(rest)
                            continue
                    else:
                        if rest.startswith("\\v "):
                            pending_para = 1
                            pending_poetry = 0
                            line = rest
                        elif cur_v is None:
                            pending_para = 1
                            pending_poetry = 0
                            continue
                        else:
                            if rest:
                                buf.append(rest)
                            continue

                if line.startswith("\\v "):
                    flush()
                    mv = re.match(r"^\\v\s+(\d+)(?:-\d+)?\s*(.*)$", line)
                    if not mv or chapter is None:
                        continue
                    vnum = int(mv.group(1))
                    if vnum < 1 or vnum > 200:
                        continue
                    cur_v = vnum
                    cur_heading = pending_heading
                    cur_para = pending_para
                    cur_poetry = pending_poetry
                    pending_heading = None
                    pending_para = 0
                    if mv.group(2):
                        buf.append(mv.group(2))
                    continue

                if cur_v is not None and not line.startswith("\\"):
                    buf.append(line)

            flush()

    return [dedup[k] for k in sorted(dedup)]


def build_usfm_bible(
    pack_id: str,
    zip_name: str,
    *,
    name: str,
    short_name: str,
    version: str,
    license_str: str,
    license_url: str,
    attribution: str,
    download: bool,
) -> None:
    zip_path = ensure_cached(zip_name, download=download)
    records = parse_rich_usfm_zip(zip_path, strip_hebrew=True)
    digest = sha256_file(zip_path)
    meta = {
        "schema_version": 1,
        "id": pack_id,
        "kind": "bible",
        "name": name,
        "short_name": short_name,
        "language": "en",
        "direction": "ltr",
        "version": version,
        "license": license_str,
        "license_url": license_url,
        "attribution": attribution,
        "source_url": DIRECT_URLS[zip_name],
    }
    build_bsb.build_bible_pack(
        records,
        RESOURCES_DIR / pack_id,
        metadata=meta,
        source_sha256=digest,
        require_complete=True,
    )
    mb = (RESOURCES_DIR / pack_id / "pack.db").stat().st_size / (1024 * 1024)
    print(f"[{pack_id}] {len(records):,} verses ({mb:.1f} MB)")


# ---------------------------------------------------------------------------
# 2. SBL Greek New Testament (CC BY 4.0)
# ---------------------------------------------------------------------------
def build_sblgnt(*, download: bool) -> None:
    zip_path = ensure_cached("sblgnt.zip", download=download)
    dedup: Dict[int, build_bsb.VerseRecord] = {}
    with zipfile.ZipFile(zip_path, "r") as zf:
        txt_files = sorted(
            n for n in zf.namelist()
            if "/data/sblgnt/text/" in n and n.endswith(".txt")
        )
        for fname in txt_files:
            raw = zf.read(fname).decode("utf-8-sig")
            for line in raw.splitlines():
                if "\t" not in line:
                    continue
                ref_s, text_raw = line.split("\t", 1)
                ref_s = ref_s.strip()
                text = re.sub(r"\s+", " ", text_raw).strip()
                if not ref_s or not text:
                    continue
                try:
                    parsed = parse_ref(ref_s)
                except RefParseError:
                    continue
                if parsed.start_verse is None:
                    continue
                vid = encode_verse_id(parsed.book_id, parsed.start_chapter, parsed.start_verse)
                if vid in dedup:
                    continue
                book = BOOKS_BY_ID[parsed.book_id]
                dedup[vid] = build_bsb.VerseRecord(
                    verse_id=vid,
                    book_id=parsed.book_id,
                    chapter=parsed.start_chapter,
                    verse=parsed.start_verse,
                    ref_label=f"{book.name} {parsed.start_chapter}:{parsed.start_verse}",
                    heading=None,
                    text=text,
                    para_start=1 if parsed.start_verse == 1 else 0,
                    poetry_level=0,
                    footnotes=None,
                )

    records = [dedup[k] for k in sorted(dedup)]
    digest = sha256_file(zip_path)
    meta = {
        "schema_version": 1,
        "id": "sblgnt",
        "kind": "bible",
        "name": "SBL Greek New Testament",
        "short_name": "SBLGNT",
        "language": "grc",
        "direction": "ltr",
        "version": "2010",
        "license": "CC BY 4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "attribution": "The Greek New Testament: SBL Edition (2010), edited by Michael W. Holmes, Society of Biblical Literature & Logos Bible Software (CC BY 4.0).",
        "source_url": DIRECT_URLS["sblgnt.zip"],
    }
    build_bsb.build_bible_pack(
        records,
        RESOURCES_DIR / "sblgnt",
        metadata=meta,
        source_sha256=digest,
        require_complete=False,
    )
    mb = (RESOURCES_DIR / "sblgnt" / "pack.db").stat().st_size / (1024 * 1024)
    print(f"[sblgnt] {len(records):,} NT Greek verses ({mb:.1f} MB)")


# ---------------------------------------------------------------------------
# 3. HelloAO Commentaries (Tyndale Open Study Notes, Barnes, Geneva)
# ---------------------------------------------------------------------------
def _flatten_helloao_content(elems: object) -> str:
    if not isinstance(elems, list):
        return ""
    parts: List[str] = []
    for elem in elems:
        if isinstance(elem, str):
            t = elem.strip()
            if t:
                parts.append(t)
        elif isinstance(elem, dict):
            if isinstance(elem.get("text"), str):
                t = elem["text"].strip()
                if t:
                    parts.append(t)
            elif isinstance(elem.get("content"), list):
                sub = _flatten_helloao_content(elem["content"])
                if sub:
                    parts.append(sub)
    return "\n\n".join(parts)


def build_helloao_commentary(
    pack_id: str,
    cid: str,
    *,
    name: str,
    short_name: str,
    author_name: str,
    license_str: str,
    license_url: str,
    attribution: str,
    download: bool,
) -> None:
    zip_path = ensure_helloao_comm_zip(cid, download=download)
    entries: List[Tuple[int, int, int, int, str, str, str]] = []
    range_re = re.compile(r"^\s*(?:[1-3]?\s*[A-Za-z][A-Za-z\s]+\s+)?\d+:(\d+)(?:\s*[-–—]\s*(\d+))?")

    with zipfile.ZipFile(zip_path, "r") as zf:
        files = sorted(n for n in zf.namelist() if n.endswith(".json") and n != "books.json")
        for fname in files:
            parts = Path(fname).parts
            if len(parts) < 2:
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

            data = json.loads(zf.read(fname).decode("utf-8", errors="replace"))
            chapter_obj = data.get("chapter") or {}
            items = [it for it in (chapter_obj.get("content") or []) if isinstance(it, dict) and it.get("type") == "verse"]
            for idx, item in enumerate(items):
                try:
                    sv = int(item.get("number", 0))
                except (TypeError, ValueError):
                    continue
                if sv < 1 or sv > 200:
                    continue
                raw_text = _flatten_helloao_content(item.get("content") or [])
                if not raw_text:
                    continue
                ev = sv
                m_rng = range_re.match(raw_text)
                if m_rng and m_rng.group(2):
                    cand = int(m_rng.group(2))
                    if sv <= cand <= 200:
                        ev = cand
                elif idx + 1 < len(items):
                    try:
                        nxt = int(items[idx + 1].get("number", sv))
                        if nxt > sv + 1 and (nxt - sv) <= 20:
                            ev = nxt - 1
                    except (TypeError, ValueError):
                        pass

                body = build_commentaries._clean_body(html.unescape(raw_text))
                if not body:
                    continue
                s_vid = encode_verse_id(book.book_id, ch, sv)
                e_vid = encode_verse_id(book.book_id, ch, ev)
                ref_label = build_commentaries._format_ref(book.name, ch, sv, ev)
                entries.append((book.book_id, ch, s_vid, e_vid, ref_label, author_name, body))

    entries.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
    build_commentaries.write_commentary_pack(
        pack_id,
        name=name,
        short_name=short_name,
        license_str=license_str,
        license_url=license_url,
        attribution=attribution,
        source_url=f"https://bible.helloao.org/api/c/{cid}/books.json",
        source_sha256=sha256_file(zip_path),
        entries=entries,
    )


# ---------------------------------------------------------------------------
# 4. Spurgeon's Treasury of David (Psalms, Public Domain)
# ---------------------------------------------------------------------------
def _clean_md(raw: str) -> str:
    s = html.unescape(raw)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = s.replace("\\.", ".").replace("\\-", "-")
    return build_commentaries._clean_body(s)


def build_spurgeon(*, download: bool) -> None:
    zip_path = ensure_cached("spurgeon-tod.zip", download=download)
    book = BOOKS_BY_ID[19]  # Psalms
    entries: List[Tuple[int, int, int, int, str, str, str]] = []
    ps_re = re.compile(r"psalm-(\d+)\.md$", re.I)
    hdr_v_re = re.compile(r"^###\s+Verses?\s+(\d+)(?:\s*(?:[-–—&]|and|to)\s*(\d+))?", re.I)
    bold_v_re = re.compile(r"^\*\*Verses?\s+(\d+)(?:\s*(?:[-–—&]|and|to)\s*(\d+))?[^*]*\*\*\s*(.*)$", re.I)

    with zipfile.ZipFile(zip_path, "r") as zf:
        files = sorted(n for n in zf.namelist() if ps_re.search(n))
        for fname in files:
            mp = ps_re.search(fname)
            if not mp:
                continue
            ch = int(mp.group(1))
            if ch < 1 or ch > 150:
                continue
            raw = zf.read(fname).decode("utf-8-sig", errors="replace")
            if raw.startswith("---"):
                parts = raw.split("---", 2)
                if len(parts) == 3:
                    raw = parts[2]

            section = "intro"
            cur_range: Optional[Tuple[int, int]] = None
            buf: List[str] = []
            # Merge paragraphs per (sv, ev) within this Psalm
            by_range: Dict[Tuple[int, int], List[str]] = {}

            def flush() -> None:
                nonlocal cur_range, buf
                if cur_range is not None and buf:
                    cleaned = _clean_md("\n\n".join(buf))
                    if cleaned:
                        by_range.setdefault(cur_range, []).append(cleaned)
                cur_range = None
                buf = []

            for line in raw.splitlines():
                ls = line.strip()
                if not ls:
                    continue
                if ls.startswith("## "):
                    flush()
                    low = ls.lower()
                    if "exposition" in low:
                        section = "exposition"
                    elif "explanatory" in low or "quaint" in low:
                        section = "notes"
                    elif "hints" in low:
                        section = "hints"
                    else:
                        section = "other"
                    continue
                if section not in ("exposition", "notes"):
                    continue
                if section == "exposition":
                    mh = hdr_v_re.match(ls)
                    if mh:
                        flush()
                        sv = int(mh.group(1))
                        ev = int(mh.group(2)) if mh.group(2) else sv
                        sv = min(max(sv, 1), 176)
                        ev = min(max(ev, sv), 176)
                        cur_range = (sv, ev)
                        continue
                    if cur_range is not None and not ls.startswith("#"):
                        buf.append(ls)
                elif section == "notes":
                    mb = bold_v_re.match(ls)
                    if mb:
                        sv = int(mb.group(1))
                        ev = int(mb.group(2)) if mb.group(2) else sv
                        sv = min(max(sv, 1), 176)
                        ev = min(max(ev, sv), 176)
                        txt = _clean_md(mb.group(3))
                        if txt:
                            key = (sv, ev)
                            existing = by_range.setdefault(key, [])
                            # Keep up to 2 concise quaint sayings after Spurgeon's exposition
                            if len(existing) < 4:
                                existing.append(txt)
            flush()

            for (sv, ev), paras in sorted(by_range.items()):
                body = "\n\n".join(paras)
                s_vid = encode_verse_id(19, ch, sv)
                e_vid = encode_verse_id(19, ch, ev)
                ref_label = build_commentaries._format_ref(book.name, ch, sv, ev)
                entries.append((19, ch, s_vid, e_vid, ref_label, "Charles H. Spurgeon", body))

    entries.sort(key=lambda r: (r[0], r[1], r[2], r[3]))
    build_commentaries.write_commentary_pack(
        "spurgeon-psalms",
        name="Spurgeon's Treasury of David (Psalms)",
        short_name="SPURGEON",
        license_str="Public Domain",
        license_url="https://github.com/lyteword/chspurgeon-tod",
        attribution="The Treasury of David (1869–1885) by Charles H. Spurgeon — Public Domain via LyteWord.",
        source_url=DIRECT_URLS["spurgeon-tod.zip"],
        source_sha256=sha256_file(zip_path),
        entries=entries,
    )


# ---------------------------------------------------------------------------
# 5. Unified Dictionary & Topical Pack Writer (kind = "dictionary")
# ---------------------------------------------------------------------------
def _norm_headword(raw: str) -> str:
    return re.sub(r"\s+", " ", raw.strip()).lower()


def _make_summary(body: str, max_len: int = 165) -> str:
    flat = re.sub(r"\s+", " ", body).strip()
    if len(flat) <= max_len:
        return flat
    cut = flat.rfind(". ", 60, max_len)
    if cut > 0:
        return flat[: cut + 1]
    cut = flat.rfind(" ", 60, max_len)
    if cut > 0:
        return flat[:cut].rstrip(",;:") + "…"
    return flat[: max_len - 1] + "…"


def write_dictionary_pack(
    pack_id: str,
    *,
    name: str,
    short_name: str,
    version: str,
    license_str: str,
    license_url: str,
    attribution: str,
    source_url: str,
    source_sha256: str,
    entries: Sequence[Tuple[int, str, str, str, str, str]],
    refs: Sequence[Tuple[int, int, int, str]],
) -> None:
    """Write a pkg/bsqlite-compatible `kind = "dictionary"` pack.

    entries: (id, headword, headword_norm, category, summary, body)
    refs:    (entry_id, verse_id, end_verse_id, ref_label)
    """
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
                id            INTEGER PRIMARY KEY,
                headword      TEXT NOT NULL,
                headword_norm TEXT NOT NULL,
                category      TEXT NOT NULL DEFAULT '',
                summary       TEXT NOT NULL DEFAULT '',
                body          TEXT NOT NULL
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
            """
        )
        with conn:
            conn.executemany(
                "INSERT INTO entries(id, headword, headword_norm, category, summary, body) VALUES (?, ?, ?, ?, ?, ?)",
                entries,
            )
            conn.executemany(
                "INSERT INTO entries_fts(rowid, headword, summary, body) VALUES (?, ?, ?, ?)",
                [(e[0], e[1], e[4], e[5]) for e in entries],
            )
            conn.executemany(
                "INSERT INTO entry_refs(entry_id, verse_id, end_verse_id, ref_label) VALUES (?, ?, ?, ?)",
                refs,
            )
            conn.executemany(
                "INSERT INTO meta(key, value) VALUES (?, ?)",
                [
                    ("schema_version", "1"),
                    ("pack_id", pack_id),
                    ("kind", "dictionary"),
                    ("name", name),
                    ("short_name", short_name),
                    ("language", "en"),
                    ("direction", "ltr"),
                    ("license", license_str),
                    ("source_sha256", source_sha256),
                    ("built_at", built),
                    ("entry_count", str(len(entries))),
                    ("ref_count", str(len(refs))),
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
            "kind": "dictionary",
            "name": name,
            "short_name": short_name,
            "language": "en",
            "direction": "ltr",
            "version": version,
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
    print(f"[{pack_id}] {len(entries):,} entries, {len(refs):,} verse refs ({mb:.1f} MB)")


# ---------------------------------------------------------------------------
# 6. Easton's Bible Dictionary (Public Domain)
# ---------------------------------------------------------------------------
_EASTON_LINK_RE = re.compile(r"\[([^\]]+)\]\((/[^)]+)\)")
_EASTON_HASH_RE = re.compile(r"#([1-3]?[A-Za-z]+)\.(\d+)(?:\.(\d+))?")


def build_eastons(*, download: bool) -> None:
    json_path = ensure_cached("easton.json", download=download)
    raw_items = json.loads(json_path.read_text(encoding="utf-8"))

    # Merge any duplicate headwords cleanly while keeping first occurrence order
    merged: Dict[str, Tuple[str, List[str], List[Tuple[int, int, str]]]] = {}
    order: List[str] = []

    for item in raw_items:
        fields = item.get("fields") or {}
        head = (fields.get("termLabel") or fields.get("dictLookup") or "").strip()
        raw_txt = (fields.get("dictText") or "").strip()
        if not head or not raw_txt:
            continue

        refs_found: List[Tuple[int, int, str]] = []
        seen_vids: Set[int] = set()

        def _replace_link(m: re.Match[str]) -> str:
            label = m.group(1).strip()
            href = m.group(2).strip()
            hm = _EASTON_HASH_RE.search(href)
            if hm:
                bk = lookup_book(hm.group(1))
                if bk is not None:
                    ch = int(hm.group(2))
                    vs = int(hm.group(3)) if hm.group(3) else 1
                    if 1 <= ch <= bk.chapters and 1 <= vs <= 200:
                        vid = encode_verse_id(bk.book_id, ch, vs)
                        if vid not in seen_vids:
                            seen_vids.add(vid)
                            refs_found.append((vid, vid, f"{bk.name} {ch}:{vs}"))
            return label

        body_clean = _EASTON_LINK_RE.sub(_replace_link, raw_txt)
        body_clean = html.unescape(body_clean)
        body_clean = re.sub(r"\*\*([^*]+)\*\*", r"\1", body_clean)
        body_clean = re.sub(r"\*([^*]+)\*", r"\1", body_clean)
        body_clean = build_commentaries._clean_body(body_clean)
        if not body_clean:
            continue

        key = _norm_headword(head)
        if key not in merged:
            merged[key] = (head, [body_clean], refs_found)
            order.append(key)
        else:
            prev_head, prev_bodies, prev_refs = merged[key]
            if body_clean not in prev_bodies:
                prev_bodies.append(body_clean)
            existing_vids = {r[0] for r in prev_refs}
            for r in refs_found:
                if r[0] not in existing_vids:
                    prev_refs.append(r)
                    existing_vids.add(r[0])

    entries: List[Tuple[int, str, str, str, str, str]] = []
    all_refs: List[Tuple[int, int, int, str]] = []
    for idx, key in enumerate(order, start=1):
        head, bodies, refs_found = merged[key]
        body = "\n\n".join(bodies)
        summary = _make_summary(body)
        entries.append((idx, head, key, "Dictionary", summary, body))
        for vid, evid, rlbl in refs_found:
            all_refs.append((idx, vid, evid, rlbl))

    write_dictionary_pack(
        "eastons-dict",
        name="Easton's Bible Dictionary",
        short_name="EASTON",
        version="1897",
        license_str="Public Domain",
        license_url="https://creativecommons.org/publicdomain/mark/1.0/",
        attribution="Illustrated Bible Dictionary (1897) by Matthew George Easton — Public Domain via Theographic Bible Metadata.",
        source_url=DIRECT_URLS["easton.json"],
        source_sha256=sha256_file(json_path),
        entries=entries,
        refs=all_refs,
    )


# ---------------------------------------------------------------------------
# 7. Nave's Topical Bible (Public Domain)
# ---------------------------------------------------------------------------
_NAVE_USFM_EXTRA = {
    "SOL": "SNG",
    "SOS": "SNG",
    "SON": "SNG",
    "PHI": "PHP",
    "PHM": "PHM",
    "JAM": "JAS",
    "JOH": "JHN",
    "1JO": "1JN",
    "2JO": "2JN",
    "3JO": "3JN",
    "JUD": "JUD",
    "JDG": "JDG",
    "EZE": "EZK",
    "NAU": "NAM",
    "JOE": "JOL",
    "NAH": "NAM",
    "MAR": "MRK",
}
_NAVE_BOOK_RE = re.compile(r"\b([1-3]?[A-Z]{2,3})\s+(\d+(?:[:]\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)?(?:\s*;\s*\d+(?:[:]\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)?)*)")


def _title_case_nave(subject: str) -> str:
    minor = {"of", "the", "and", "in", "to", "for", "a", "an", "on", "at", "by", "from", "with", "as", "or"}
    words = subject.strip().lower().split()
    out: List[str] = []
    for i, w in enumerate(words):
        if i > 0 and w in minor:
            out.append(w)
        else:
            out.append(w.capitalize())
    return " ".join(out)


def _extract_nave_refs(text: str) -> List[Tuple[int, int, str]]:
    refs: List[Tuple[int, int, str]] = []
    seen: Set[Tuple[int, int]] = set()
    for m in _NAVE_BOOK_RE.finditer(text):
        code = m.group(1).upper()
        usfm = _NAVE_USFM_EXTRA.get(code, code)
        bk = BOOKS_BY_USFM.get(usfm)
        if bk is None:
            continue
        spec = m.group(2)
        for seg in spec.split(";"):
            seg = seg.strip()
            if not seg:
                continue
            if ":" in seg:
                ch_s, vs_part = seg.split(":", 1)
                if not ch_s.strip().isdigit():
                    continue
                ch = int(ch_s.strip())
                if ch < 1 or ch > bk.chapters:
                    continue
                for vtok in vs_part.split(","):
                    vtok = vtok.strip()
                    mv = re.match(r"^(\d+)(?:-(\d+))?$", vtok)
                    if not mv:
                        continue
                    sv = int(mv.group(1))
                    ev = int(mv.group(2)) if mv.group(2) else sv
                    if sv < 1 or sv > 200:
                        continue
                    ev = min(max(ev, sv), 200)
                    s_vid = encode_verse_id(bk.book_id, ch, sv)
                    e_vid = encode_verse_id(bk.book_id, ch, ev)
                    if (s_vid, e_vid) not in seen:
                        seen.add((s_vid, e_vid))
                        lbl = f"{bk.name} {ch}:{sv}" if sv == ev else f"{bk.name} {ch}:{sv}-{ev}"
                        refs.append((s_vid, e_vid, lbl))
            else:
                # Chapter-only citation (e.g., "EXO 32" or "LEV 8") -> link to chapter verse 1
                mc = re.match(r"^(\d+)", seg)
                if not mc:
                    continue
                ch = int(mc.group(1))
                if ch < 1 or ch > bk.chapters:
                    continue
                s_vid = encode_verse_id(bk.book_id, ch, 1)
                if (s_vid, s_vid) not in seen:
                    seen.add((s_vid, s_vid))
                    refs.append((s_vid, s_vid, f"{bk.name} {ch}:1"))
    return refs


def build_naves(*, download: bool) -> None:
    csv_path = ensure_cached("NavesTopicalDictionary.csv", download=download)
    entries: List[Tuple[int, str, str, str, str, str]] = []
    all_refs: List[Tuple[int, int, int, str]] = []
    seen_heads: Set[str] = set()
    eid = 0

    with csv_path.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            subj = (row.get("subject") or "").strip()
            raw_entry = (row.get("entry") or "").strip()
            if not subj or not raw_entry:
                continue
            head = _title_case_nave(subj)
            hnorm = _norm_headword(head)
            if hnorm in seen_heads:
                continue
            seen_heads.add(hnorm)

            lines: List[str] = []
            for ln in raw_entry.splitlines():
                t = ln.strip()
                if not t:
                    continue
                if t.startswith("-"):
                    t = "• " + t[1:].strip()
                lines.append(t)
            body = "\n".join(lines)
            refs = _extract_nave_refs(raw_entry)

            # Build crisp topical summary from first 2 sub-items
            preview_bits = [ln.lstrip("• ").strip() for ln in lines[:2]]
            summary = _make_summary("; ".join(preview_bits))
            if refs and len(summary) < 135:
                summary = f"{summary} ({len(refs)} refs)"

            eid += 1
            entries.append((eid, head, hnorm, "Topical", summary, body))
            for s_vid, e_vid, rlbl in refs:
                all_refs.append((eid, s_vid, e_vid, rlbl))

    write_dictionary_pack(
        "naves-topical",
        name="Nave's Topical Bible",
        short_name="NAVE",
        version="1897",
        license_str="Public Domain",
        license_url="https://creativecommons.org/publicdomain/mark/1.0/",
        attribution="Nave's Topical Bible (1897) by Orville J. Nave — Public Domain via BradyStephenson/bible-data.",
        source_url=DIRECT_URLS["NavesTopicalDictionary.csv"],
        source_sha256=sha256_file(csv_path),
        entries=entries,
        refs=all_refs,
    )


# ---------------------------------------------------------------------------
# 8. Tyndale Open Bible Dictionary (CC BY-SA 4.0, BibleAquifer)
# ---------------------------------------------------------------------------
def _html_to_text(raw: str) -> str:
    s = re.sub(r"</(?:p|div|li|h[1-6]|tr)>", "\n\n", raw, flags=re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    return build_commentaries._clean_body(html.unescape(s))


def _decode_aquifer_ref(raw_ref: object) -> Optional[Tuple[int, int, str]]:
    """Decode Aquifer 8-digit BBCCCVVV integer (e.g. 01001001 or 43001001)."""
    if isinstance(raw_ref, dict):
        s_val = raw_ref.get("start_ref") or raw_ref.get("start") or raw_ref.get("start_verse")
        e_val = raw_ref.get("end_ref") or raw_ref.get("end") or raw_ref.get("end_verse") or s_val
    else:
        s_val = raw_ref
        e_val = raw_ref
    try:
        s_int = int(str(s_val).strip())
        e_int = int(str(e_val).strip())
    except (TypeError, ValueError):
        return None
    sb = s_int // 1_000_000
    sc = (s_int // 1_000) % 1_000
    sv = s_int % 1_000
    eb = e_int // 1_000_000
    ec = (e_int // 1_000) % 1_000
    ev = e_int % 1_000
    bk = BOOKS_BY_ID.get(sb)
    if bk is None or sc < 1 or sc > bk.chapters or sv < 1 or sv > 200:
        return None
    if eb != sb or ec != sc or ev < sv or ev > 200:
        ev = sv
    s_vid = encode_verse_id(sb, sc, sv)
    e_vid = encode_verse_id(sb, sc, ev)
    lbl = f"{bk.name} {sc}:{sv}" if sv == ev else f"{bk.name} {sc}:{sv}-{ev}"
    return (s_vid, e_vid, lbl)


def build_tyndale_dict(*, download: bool) -> None:
    zip_path = ensure_tyndale_dict_zip(download=download)
    entries: List[Tuple[int, str, str, str, str, str]] = []
    all_refs: List[Tuple[int, int, int, str]] = []
    seen_heads: Set[str] = set()
    eid = 0

    with zipfile.ZipFile(zip_path, "r") as zf:
        for fname in sorted(n for n in zf.namelist() if n.endswith(".json")):
            items = json.loads(zf.read(fname).decode("utf-8", errors="replace"))
            if not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict):
                    continue
                head = (item.get("title") or item.get("index_reference") or "").strip()
                raw_html = (item.get("content") or "").strip()
                if not head or not raw_html:
                    continue
                hnorm = _norm_headword(head)
                if hnorm in seen_heads:
                    continue
                seen_heads.add(hnorm)

                # Strip duplicate leading <h1>HEADWORD</h1> from HTML body
                body_html = re.sub(r"^\s*<h1[^>]*>.*?</h1>\s*", "", raw_html, count=1, flags=re.I | re.S)
                body = _html_to_text(body_html)
                if not body:
                    continue
                summary = _make_summary(body)

                refs: List[Tuple[int, int, str]] = []
                seen_r: Set[Tuple[int, int]] = set()
                # Extract explicit verse refs from associations or <data data-start-ref="..." data-end-ref="...">
                assoc = item.get("associations") or {}
                if isinstance(assoc, dict):
                    for pr in assoc.get("passage") or []:
                        dec = _decode_aquifer_ref(pr)
                        if dec and (dec[0], dec[1]) not in seen_r:
                            seen_r.add((dec[0], dec[1]))
                            refs.append(dec)
                for m_ref in re.finditer(
                    r'data-start-ref="(\d{8})"(?:\s+data-end-ref="(\d{8})")?',
                    raw_html,
                ):
                    dec = _decode_aquifer_ref({"start": m_ref.group(1), "end": m_ref.group(2) or m_ref.group(1)})
                    if dec and (dec[0], dec[1]) not in seen_r:
                        seen_r.add((dec[0], dec[1]))
                        refs.append(dec)

                eid += 1
                entries.append((eid, head, hnorm, "Dictionary", summary, body))
                for s_vid, e_vid, rlbl in refs:
                    all_refs.append((eid, s_vid, e_vid, rlbl))

    write_dictionary_pack(
        "tyndale-dict",
        name="Tyndale Open Bible Dictionary",
        short_name="TYNDALE",
        version="2025.1",
        license_str="CC BY-SA 4.0",
        license_url="https://creativecommons.org/licenses/by-sa/4.0/",
        attribution="Tyndale Open Bible Dictionary, Tyndale House Publishers (CC BY-SA 4.0 via BibleAquifer).",
        source_url="https://github.com/BibleAquifer/AquiferOpenBibleDictionary",
        source_sha256=sha256_file(zip_path),
        entries=entries,
        refs=all_refs,
    )


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build additional Bibles, commentaries, and dictionaries for Graphe.")
    parser.add_argument("--download", action="store_true", help="Download upstream datasets if not cached")
    parser.add_argument("--only", nargs="*", help="Build only specific pack IDs")
    args = parser.parse_args(argv)
    wanted = set(args.only) if args.only else None

    def want(pid: str) -> bool:
        return wanted is None or pid in wanted

    if want("sblgnt"):
        build_sblgnt(download=args.download)
    if want("web"):
        build_usfm_bible(
            "web",
            "eng-web_usfm.zip",
            name="World English Bible",
            short_name="WEB",
            version="2024",
            license_str="Public Domain",
            license_url="https://ebible.org/web/",
            attribution="World English Bible (WEB) — Public Domain via eBible.org.",
            download=args.download,
        )
    if want("asv"):
        build_usfm_bible(
            "asv",
            "eng-asv_usfm.zip",
            name="American Standard Version (1901)",
            short_name="ASV",
            version="1901",
            license_str="Public Domain",
            license_url="https://ebible.org/asv/",
            attribution="American Standard Version (1901) — Public Domain via eBible.org.",
            download=args.download,
        )
    if want("lsv"):
        build_usfm_bible(
            "lsv",
            "englsv_usfm.zip",
            name="Literal Standard Version",
            short_name="LSV",
            version="2020",
            license_str="CC BY-SA 4.0",
            license_url="https://creativecommons.org/licenses/by-sa/4.0/",
            attribution="The Holy Bible, Literal Standard Version (LSV), Covenant Press (CC BY-SA 4.0 via eBible.org).",
            download=args.download,
        )
    if want("tyndale-notes"):
        build_helloao_commentary(
            "tyndale-notes",
            "tyndale",
            name="Tyndale Open Study Notes",
            short_name="TYNDALE",
            author_name="Tyndale Study Notes",
            license_str="CC BY-SA 4.0",
            license_url="https://creativecommons.org/licenses/by-sa/4.0/",
            attribution="Tyndale Open Study Notes, Tyndale House Publishers (CC BY-SA 4.0 via HelloAO Free Use Bible API).",
            download=args.download,
        )
    if want("barnes"):
        build_helloao_commentary(
            "barnes",
            "barnes",
            name="Albert Barnes' New Testament Notes",
            short_name="BARNES",
            author_name="Albert Barnes",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="Notes, Explanatory and Practical, on the New Testament (1832–1853) by Albert Barnes — Public Domain via HelloAO.",
            download=args.download,
        )
    if want("geneva"):
        build_helloao_commentary(
            "geneva",
            "geneva",
            name="Geneva Bible Study Notes (1599)",
            short_name="GENEVA",
            author_name="Geneva Bible Notes",
            license_str="Public Domain",
            license_url="https://creativecommons.org/publicdomain/mark/1.0/",
            attribution="1599 Geneva Bible Translation & Study Notes — Public Domain via HelloAO.",
            download=args.download,
        )
    if want("spurgeon-psalms"):
        build_spurgeon(download=args.download)
    if want("tyndale-dict"):
        build_tyndale_dict(download=args.download)
    if want("eastons-dict"):
        build_eastons(download=args.download)
    if want("naves-topical"):
        build_naves(download=args.download)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
