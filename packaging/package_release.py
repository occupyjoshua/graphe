#!/usr/bin/env python3
"""Package self-contained portable Graphe release archives (Windows and Linux).

Stdlib-only. Bundles the binary, fonts, and all 28 open-licensed resource packs
into one plug-and-play archive per OS under dist/.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import stat
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BUNDLE_PACKS = [
    # Bibles (8)
    "bsb",
    "kjv",
    "web",
    "asv",
    "lsv",
    "sblgnt",
    "gnt",
    "wlc",
    # Languages & Cross-References (3)
    "berean-interlinear",
    "stepbible-lexicon",
    "tsk",
    # Commentaries & Study Notes (14)
    "tyndale-notes",
    "calvin",
    "chrysostom",
    "church-fathers",
    "aquinas",
    "theophylact",
    "keil-delitzsch",
    "matthew-henry",
    "john-gill",
    "adam-clarke",
    "barnes",
    "geneva",
    "spurgeon-psalms",
    "jfb",
    # Topical Indexes & Bible Dictionaries (3)
    "tyndale-dict",
    "eastons-dict",
    "naves-topical",
]

QUICKSTART_WINDOWS = """\
Graphe - Offline Bible Study

Quick start (Windows):
1. Extract this entire folder somewhere you can write to (for example Documents\\Graphe).
2. Double-click graphe.exe.
   Note: Because this build is not code-signed yet, Windows Defender SmartScreen
   may show "Windows protected your PC". Click "More info", then "Run anyway".
3. Everything is already included offline: 8 Bibles (BSB, KJV, WEB, ASV, LSV,
   SBLGNT, Nestle 1904 GNT, WLC Hebrew), Greek/Hebrew interlinear & lexicon,
   TSK cross-references, 14 commentaries & study notes, and 3 Bible dictionaries
   & topical indexes.
4. Your notes, highlights, and bookmarks are stored in user\\notes.db inside
   this folder (portable mode via the graphe.portable marker file).

Shortcuts:
  Ctrl+K or /        Command palette (passage, Strong's, topics, or search)
  Ctrl+G             Book picker
  Ctrl+L             Pack library (enable/disable or import custom packs)
  Ctrl+,             Preferences (tabs, reading layout, resource order)
  Ctrl+I             Toggle study inspector
  Ctrl+\\             Toggle 3-pane workbench
  [ / ]              Previous / next chapter
  Ctrl+Shift+T       Toggle theme (Obsidian / Linen)
  Esc                Close overlay or step back a layout
"""

QUICKSTART_LINUX = """\
Graphe - Offline Bible Study

Quick start (Linux x86-64):
1. Extract this archive anywhere you can write to.
2. Run ./graphe (or ./graphe.sh to load the bundled libwgpu_native.so).
3. Requires a Vulkan driver plus system Wayland/XCB, FreeType, HarfBuzz, and Fontconfig.
4. All 28 resource packs (8 Bibles, interlinear, lexicon, cross-references,
   14 commentaries/study notes, and 3 dictionaries/topical indexes) are included.
5. Notes, highlights, and bookmarks are stored in user/notes.db inside this
   folder (portable mode via the graphe.portable marker file).
"""

LINUX_LAUNCHER = """\
#!/usr/bin/env sh
set -eu
DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
export LD_LIBRARY_PATH="$DIR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$DIR/graphe" "$@"
"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def copy_pack(pack_id: str, dst_resources: Path) -> None:
    src = ROOT / "resources" / pack_id
    manifest = src / "manifest.toml"
    db = src / "pack.db"
    if not manifest.is_file() or not db.is_file():
        raise FileNotFoundError(
            f"Missing built pack '{pack_id}' at {src} (expected manifest.toml and pack.db)"
        )
    dst = dst_resources / pack_id
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(manifest, dst / "manifest.toml")
    shutil.copy2(db, dst / "pack.db")


def copy_fonts(dst_resources: Path) -> None:
    src_fonts = ROOT / "resources" / "fonts"
    if not src_fonts.is_dir():
        raise FileNotFoundError(f"Missing bundled fonts directory: {src_fonts}")
    dst_fonts = dst_resources / "fonts"
    dst_fonts.mkdir(parents=True, exist_ok=True)
    for item in sorted(src_fonts.iterdir()):
        if item.is_file() and item.suffix.lower() in {".ttf", ".otf", ".txt"}:
            shutil.copy2(item, dst_fonts / item.name)


def make_zip(src_root: Path, out_zip: Path, prefix: str | None) -> None:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(src_root.rglob("*")):
            if path.is_dir():
                continue
            rel = path.relative_to(src_root)
            arc = Path(prefix) / rel if prefix else rel
            zf.write(path, arc.as_posix())


def make_targz(src_root: Path, out_tar: Path, prefix: str) -> None:
    out_tar.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_tar, "w:gz", compresslevel=6) as tf:
        for path in sorted(src_root.rglob("*")):
            rel = path.relative_to(src_root)
            arc = (Path(prefix) / rel).as_posix()
            tf.add(path, arcname=arc, recursive=False)


def package_windows(version: str, binary: Path, out_dir: Path) -> Path:
    if not binary.is_file():
        raise FileNotFoundError(f"Windows binary not found: {binary}")
    bundle_name = f"graphe-{version}-windows-x86_64"
    out_zip = out_dir / f"{bundle_name}-portable.zip"
    with tempfile.TemporaryDirectory(prefix="graphe-pkg-win-") as td:
        stage = Path(td)
        shutil.copy2(binary, stage / "graphe.exe")
        (stage / "graphe.portable").write_text("", encoding="utf-8")
        shutil.copy2(ROOT / "LICENSE", stage / "LICENSE")
        (stage / "QUICKSTART.txt").write_text(QUICKSTART_WINDOWS, encoding="utf-8")
        res = stage / "resources"
        copy_fonts(res)
        for pid in BUNDLE_PACKS:
            copy_pack(pid, res)
        make_zip(stage, out_zip, prefix=bundle_name)
    return out_zip


def package_linux(version: str, binary: Path, wgpu_lib: Path, out_dir: Path) -> Path:
    if not binary.is_file():
        raise FileNotFoundError(f"Linux binary not found: {binary}")
    bundle_name = f"graphe-{version}-linux-x86_64"
    out_tar = out_dir / f"{bundle_name}-portable.tar.gz"
    with tempfile.TemporaryDirectory(prefix="graphe-pkg-lin-") as td:
        stage = Path(td)
        dst_bin = stage / "graphe"
        shutil.copy2(binary, dst_bin)
        dst_bin.chmod(dst_bin.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        if wgpu_lib.is_file():
            lib_dir = stage / "lib"
            lib_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(wgpu_lib, lib_dir / "libwgpu_native.so")
            patchelf = shutil.which("patchelf")
            if patchelf:
                subprocess.run(
                    [patchelf, "--set-rpath", "$ORIGIN/lib:/usr/local/lib", str(dst_bin)],
                    check=False,
                )

        launcher = stage / "graphe.sh"
        launcher.write_text(LINUX_LAUNCHER, encoding="utf-8")
        launcher.chmod(0o755)
        (stage / "graphe.portable").write_text("", encoding="utf-8")
        shutil.copy2(ROOT / "LICENSE", stage / "LICENSE")
        (stage / "QUICKSTART.txt").write_text(QUICKSTART_LINUX, encoding="utf-8")
        if (ROOT / "packaging" / "graphe.desktop").is_file():
            shutil.copy2(ROOT / "packaging" / "graphe.desktop", stage / "graphe.desktop")

        icons_dir = stage / "icons"
        icons_dir.mkdir(parents=True, exist_ok=True)
        for src_name, dst_name in [
            ("graphe.svg", "graphe.svg"),
            ("graphe-256.png", "graphe-256.png"),
        ]:
            src_ic = ROOT / "assets" / "icons" / src_name
            if src_ic.is_file():
                shutil.copy2(src_ic, icons_dir / dst_name)

        res = stage / "resources"
        copy_fonts(res)
        for pid in BUNDLE_PACKS:
            copy_pack(pid, res)
        make_targz(stage, out_tar, prefix=bundle_name)
    return out_tar


def package_packs_cache(out_dir: Path) -> Path:
    """Create a CI transfer archive containing all 28 built packs (for sharing across OS jobs)."""
    out_zip = out_dir / "graphe-all-packs.zip"
    with tempfile.TemporaryDirectory(prefix="graphe-pkg-packs-") as td:
        stage = Path(td)
        res = stage / "resources"
        for pid in BUNDLE_PACKS:
            copy_pack(pid, res)
        make_zip(stage, out_zip, prefix=None)
    return out_zip


def main() -> int:
    ap = argparse.ArgumentParser(description="Package portable Graphe release bundles.")
    ap.add_argument(
        "--target",
        required=True,
        choices=["windows-x86_64", "linux-x86_64", "packs-cache"],
    )
    ap.add_argument("--version", default="v0.1.0")
    ap.add_argument("--binary", default="")
    ap.add_argument("--wgpu-lib", default="/usr/local/lib/libwgpu_native.so")
    ap.add_argument("--out-dir", default=str(ROOT / "dist"))
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    if args.target == "windows-x86_64":
        bin_path = Path(args.binary) if args.binary else ROOT / "graphe.exe"
        archive = package_windows(args.version, bin_path, out_dir)
    elif args.target == "linux-x86_64":
        bin_path = Path(args.binary) if args.binary else ROOT / "graphe"
        archive = package_linux(args.version, bin_path, Path(args.wgpu_lib), out_dir)
    else:
        archive = package_packs_cache(out_dir)

    digest = sha256_file(archive)
    size_mb = archive.stat().st_size / (1024 * 1024)
    print(f"Created {archive} ({size_mb:.1f} MB) sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
