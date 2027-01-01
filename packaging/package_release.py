#!/usr/bin/env python3
"""Package self-contained Graphe release bundles (Windows, macOS, and Linux).

Stdlib-only. Bundles the binary, fonts, icons, and all 28 open-licensed resource
packs into plug-and-play OS release artifacts under dist/.

By default, user data (notes, highlights, bookmarks, workspaces) is stored in the
OS app-data directory (%APPDATA%/Graphe, ~/Library/Application Support/Graphe,
or ~/.local/share/graphe) so upgrades never overwrite or hide user notes. Pass
--portable to include a graphe.portable marker for USB-drive mode.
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
1. Extract this entire folder somewhere permanent (for example Documents\\Graphe).
   Do not run graphe.exe from inside the zip preview.
2. Double-click graphe.exe.
   Note: Unsigned builds trigger Windows Defender SmartScreen on first launch.
   Click "More info", then "Run anyway".
3. All 28 offline packs are already included: 8 Bibles (BSB, KJV, WEB, ASV, LSV,
   SBLGNT, Nestle 1904 GNT, WLC Hebrew), Greek/Hebrew interlinear & lexicon,
   TSK cross-references, 14 commentaries & study notes, and 3 Bible dictionaries
   & topical indexes.
4. Your notes, highlights, and bookmarks are stored in %APPDATA%\\Graphe\\notes.db
   so upgrading to a newer version keeps your data intact.
   (For USB portable mode, create an empty file named graphe.portable beside
   graphe.exe.)

Shortcuts:
  Ctrl+K or /        Command palette (passage, Strong's, topics, or search)
  Ctrl+G             Book picker
  Ctrl+L             Pack library (enable/disable or import custom packs)
  Ctrl+,             Preferences (tabs, reading layout, resource order)
  Ctrl+I             Toggle study inspector
  Ctrl+\\             Toggle 3-pane workbench
  ?                  Keyboard shortcuts and quick guide
  [ / ]              Previous / next chapter
  Ctrl+Shift+T       Toggle theme (Linen / Obsidian)
  Esc                Close overlay or step back a layout
"""

QUICKSTART_MACOS = """\
Graphe - Offline Bible Study

Quick start (macOS Apple Silicon):
1. Drag Graphe.app into your Applications folder.
2. First launch (unsigned build): right-click Graphe.app and choose Open, then
   click Open. If macOS still blocks it, open System Settings -> Privacy &
   Security and click "Open Anyway" next to Graphe.
3. All 28 offline packs are bundled inside Graphe.app.
4. Your notes, highlights, and bookmarks are stored in
   ~/Library/Application Support/Graphe/notes.db so upgrading to a newer version
   keeps your data intact.

Shortcuts:
  Cmd+K or /         Command palette (passage, Strong's, topics, or search)
  Cmd+G              Book picker
  Cmd+L              Pack library (enable/disable or import custom packs)
  Cmd+,              Preferences (tabs, reading layout, resource order)
  Cmd+I              Toggle study inspector
  Cmd+\\              Toggle 3-pane workbench
  ?                  Keyboard shortcuts and quick guide
  [ / ]              Previous / next chapter
  Cmd+Shift+T        Toggle theme (Linen / Obsidian)
  Esc                Close overlay or step back a layout
"""

QUICKSTART_LINUX = """\
Graphe - Offline Bible Study

Quick start (Linux x86-64):
1. Extract this archive anywhere.
2. Run ./graphe (or ./graphe.sh to load the bundled libwgpu_native.so).
   Optional: run ./install.sh to install to ~/.local/opt/graphe and add Graphe
   to your application launcher.
3. Requires a Vulkan driver plus system Wayland/XCB, FreeType, HarfBuzz, and Fontconfig.
4. All 28 resource packs (8 Bibles, interlinear, lexicon, cross-references,
   14 commentaries/study notes, and 3 dictionaries/topical indexes) are included.
5. Notes, highlights, and bookmarks are stored in ~/.local/share/graphe/notes.db
   so upgrading to a newer version keeps your data intact.
   (For USB portable mode, create an empty file named graphe.portable beside
   the graphe binary.)
"""

LINUX_LAUNCHER = """\
#!/usr/bin/env sh
set -eu
DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
export LD_LIBRARY_PATH="$DIR/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$DIR/graphe" "$@"
"""

LINUX_INSTALLER = """\
#!/usr/bin/env sh
set -eu
SRC="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/graphe-app"
BIN_DIR="$HOME/.local/bin"
APP_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
ICON_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor"

mkdir -p "$DEST" "$BIN_DIR" "$APP_DIR" "$ICON_DIR/scalable/apps" "$ICON_DIR/256x256/apps"
rm -rf "$DEST/resources" "$DEST/lib"
cp -a "$SRC/graphe" "$SRC/graphe.sh" "$SRC/LICENSE" "$SRC/QUICKSTART.txt" "$DEST/"
[ -d "$SRC/lib" ] && cp -a "$SRC/lib" "$DEST/"
cp -a "$SRC/resources" "$DEST/"
ln -sf "$DEST/graphe.sh" "$BIN_DIR/graphe"

[ -f "$SRC/icons/graphe.svg" ] && cp -f "$SRC/icons/graphe.svg" "$ICON_DIR/scalable/apps/graphe.svg"
[ -f "$SRC/icons/graphe-256.png" ] && cp -f "$SRC/icons/graphe-256.png" "$ICON_DIR/256x256/apps/graphe.png"

cat > "$APP_DIR/graphe.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Graphe
GenericName=Bible Study
Comment=Offline Bible study app written in Blood
Exec=$DEST/graphe.sh
Icon=graphe
Terminal=false
Categories=Education;Literature;Office;
Keywords=bible;scripture;greek;hebrew;interlinear;study;graphe;
StartupNotify=true
EOF

echo "Installed Graphe to $DEST"
echo "Launcher added to $APP_DIR/graphe.desktop and $BIN_DIR/graphe"
"""


def macos_info_plist(version: str) -> str:
    short_ver = version.lstrip("v") or "0.2.0"
    return f"""\
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleDisplayName</key>
    <string>Graphe</string>
    <key>CFBundleExecutable</key>
    <string>graphe</string>
    <key>CFBundleIconFile</key>
    <string>Graphe.icns</string>
    <key>CFBundleIdentifier</key>
    <string>com.occupyjoshua.graphe</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>Graphe</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>{short_ver}</string>
    <key>CFBundleVersion</key>
    <string>{short_ver}</string>
    <key>LSMinimumSystemVersion</key>
    <string>14.0</string>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>NSHumanReadableCopyright</key>
    <string>Copyright (c) 2026 occupyjoshua. MITNC-1.0.</string>
</dict>
</plist>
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


def populate_resources(dst_resources: Path) -> None:
    copy_fonts(dst_resources)
    for pid in BUNDLE_PACKS:
        copy_pack(pid, dst_resources)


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


def populate_windows_stage(stage: Path, binary: Path, portable: bool) -> None:
    shutil.copy2(binary, stage / "graphe.exe")
    ico = ROOT / "assets" / "icons" / "graphe.ico"
    if ico.is_file():
        shutil.copy2(ico, stage / "graphe.ico")
    if portable:
        (stage / "graphe.portable").write_text("", encoding="utf-8")
    shutil.copy2(ROOT / "LICENSE", stage / "LICENSE")
    (stage / "QUICKSTART.txt").write_text(QUICKSTART_WINDOWS, encoding="utf-8")
    populate_resources(stage / "resources")


def package_windows(
    version: str,
    binary: Path,
    out_dir: Path,
    portable: bool = False,
    stage_dir: Path | None = None,
) -> Path:
    if not binary.is_file():
        raise FileNotFoundError(f"Windows binary not found: {binary}")
    bundle_name = f"graphe-{version}-windows-x86_64"
    suffix = "-portable.zip" if portable else ".zip"
    out_zip = out_dir / f"{bundle_name}{suffix}"
    if stage_dir is not None:
        if stage_dir.exists():
            shutil.rmtree(stage_dir)
        stage_dir.mkdir(parents=True, exist_ok=True)
        populate_windows_stage(stage_dir, binary, portable=portable)
        make_zip(stage_dir, out_zip, prefix=bundle_name)
    else:
        with tempfile.TemporaryDirectory(prefix="graphe-pkg-win-") as td:
            stage = Path(td)
            populate_windows_stage(stage, binary, portable=portable)
            make_zip(stage, out_zip, prefix=bundle_name)
    return out_zip


def build_macos_icns(dst_icns: Path) -> bool:
    iconutil = shutil.which("iconutil")
    if not iconutil:
        return False
    icon_dir = ROOT / "assets" / "icons"
    mapping = [
        ("icon_32x32.png", "graphe-32.png"),
        ("icon_32x32@2x.png", "graphe-64.png"),
        ("icon_128x128.png", "graphe-128.png"),
        ("icon_128x128@2x.png", "graphe-256.png"),
        ("icon_256x256.png", "graphe-256.png"),
        ("icon_256x256@2x.png", "graphe-512.png"),
        ("icon_512x512.png", "graphe-512.png"),
    ]
    with tempfile.TemporaryDirectory(prefix="graphe-iconset-") as td:
        iset = Path(td) / "Graphe.iconset"
        iset.mkdir()
        for out_name, src_name in mapping:
            src = icon_dir / src_name
            if src.is_file():
                shutil.copy2(src, iset / out_name)
        res = subprocess.run(
            [iconutil, "-c", "icns", str(iset), "-o", str(dst_icns)],
            check=False,
        )
        return res.returncode == 0 and dst_icns.is_file()


def package_macos(version: str, binary: Path, out_dir: Path, make_dmg: bool = True) -> Path:
    if not binary.is_file():
        raise FileNotFoundError(f"macOS binary not found: {binary}")
    out_dir.mkdir(parents=True, exist_ok=True)
    bundle_base = f"graphe-{version}-macos-arm64"
    with tempfile.TemporaryDirectory(prefix="graphe-pkg-mac-") as td:
        stage = Path(td)
        app = stage / "Graphe.app"
        contents = app / "Contents"
        macos_dir = contents / "MacOS"
        res_dir = contents / "Resources"
        macos_dir.mkdir(parents=True, exist_ok=True)
        res_dir.mkdir(parents=True, exist_ok=True)

        dst_bin = macos_dir / "graphe"
        shutil.copy2(binary, dst_bin)
        dst_bin.chmod(dst_bin.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        (contents / "Info.plist").write_text(macos_info_plist(version), encoding="utf-8")
        build_macos_icns(res_dir / "Graphe.icns")
        shutil.copy2(ROOT / "LICENSE", res_dir / "LICENSE")
        (stage / "QUICKSTART.txt").write_text(QUICKSTART_MACOS, encoding="utf-8")

        # Put resources in Contents/Resources/resources and also symlink from Contents/MacOS/resources
        # so both standard macOS bundle lookup and exe-relative lookup resolve cleanly.
        populate_resources(res_dir / "resources")
        (macos_dir / "resources").symlink_to("../Resources/resources")

        # Ad-hoc sign on macOS so Apple Silicon allows execution after user approves Gatekeeper
        codesign = shutil.which("codesign")
        if codesign:
            subprocess.run(
                [codesign, "--force", "--deep", "--sign", "-", str(app)],
                check=False,
            )

        hdiutil = shutil.which("hdiutil")
        if make_dmg and hdiutil:
            (stage / "Applications").symlink_to("/Applications")
            out_dmg = out_dir / f"{bundle_base}.dmg"
            if out_dmg.exists():
                out_dmg.unlink()
            subprocess.run(
                [
                    hdiutil,
                    "create",
                    "-volname",
                    "Graphe",
                    "-srcfolder",
                    str(stage),
                    "-ov",
                    "-format",
                    "UDZO",
                    str(out_dmg),
                ],
                check=True,
            )
            return out_dmg

        out_tar = out_dir / f"{bundle_base}.tar.gz"
        make_targz(stage, out_tar, prefix=bundle_base)
        return out_tar


def package_linux(
    version: str,
    binary: Path,
    wgpu_lib: Path,
    out_dir: Path,
    portable: bool = False,
) -> Path:
    if not binary.is_file():
        raise FileNotFoundError(f"Linux binary not found: {binary}")
    bundle_name = f"graphe-{version}-linux-x86_64"
    suffix = "-portable.tar.gz" if portable else ".tar.gz"
    out_tar = out_dir / f"{bundle_name}{suffix}"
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
        installer = stage / "install.sh"
        installer.write_text(LINUX_INSTALLER, encoding="utf-8")
        installer.chmod(0o755)
        if portable:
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

        populate_resources(stage / "resources")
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
    ap = argparse.ArgumentParser(description="Package Graphe release bundles.")
    ap.add_argument(
        "--target",
        required=True,
        choices=["windows-x86_64", "macos-arm64", "linux-x86_64", "packs-cache"],
    )
    ap.add_argument("--version", default="v0.2.0")
    ap.add_argument("--binary", default="")
    ap.add_argument("--wgpu-lib", default="/usr/local/lib/libwgpu_native.so")
    ap.add_argument("--out-dir", default=str(ROOT / "dist"))
    ap.add_argument("--stage-dir", default="", help="Optional persistent stage dir (Windows installer)")
    ap.add_argument("--portable", action="store_true", help="Include graphe.portable USB-mode marker")
    ap.add_argument("--no-dmg", action="store_true", help="Package macOS as .tar.gz instead of .dmg")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    if args.target == "windows-x86_64":
        bin_path = Path(args.binary) if args.binary else ROOT / "graphe.exe"
        stage_dir = Path(args.stage_dir) if args.stage_dir else None
        archive = package_windows(
            args.version,
            bin_path,
            out_dir,
            portable=args.portable,
            stage_dir=stage_dir,
        )
    elif args.target == "macos-arm64":
        bin_path = Path(args.binary) if args.binary else ROOT / "graphe"
        archive = package_macos(args.version, bin_path, out_dir, make_dmg=not args.no_dmg)
    elif args.target == "linux-x86_64":
        bin_path = Path(args.binary) if args.binary else ROOT / "graphe"
        archive = package_linux(
            args.version,
            bin_path,
            Path(args.wgpu_lib),
            out_dir,
            portable=args.portable,
        )
    else:
        archive = package_packs_cache(out_dir)

    digest = sha256_file(archive)
    size_mb = archive.stat().st_size / (1024 * 1024)
    print(f"Created {archive} ({size_mb:.1f} MB) sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
