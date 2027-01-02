# Sofer Resource Packs

Each resource pack (Bible, lexicon, word alignment, cross-references, commentary, or dictionary/topical index) is a folder under `resources/<pack-id>/` with two files:

```text
resources/<pack-id>/
  manifest.toml   # pack metadata, kind, version, license, attribution, build stats
  pack.db         # SQLite 3 + FTS5 database (gitignored; built via pack-builder/)
```

See **[docs/IMPORT_RESOURCES.md](../docs/IMPORT_RESOURCES.md)** for the full step-by-step guide (for both humans and AI agents) to build, verify, and import custom packs of any kind (`bible`, `commentary`, `xref`, `alignment`, `lexicon`, `dictionary`). See [docs/PACK_SCHEMA.md](../docs/PACK_SCHEMA.md) for the Bible schema and canonical passage parser contract.

## Importing a Pack
- **In-app:** Press `Ctrl+L` → **+ Import pack**, enter the absolute path to a folder containing `manifest.toml` and `pack.db`, and click **Import**.
- **Manual:** Drop the folder into `resources/<pack-id>/`, then press `Ctrl+L` → **Rescan**.

## Building Starter, Commentary & Extra Packs

```sh
python3 pack-builder/build_starter_packs.py --download
python3 pack-builder/build_commentaries.py --download
python3 pack-builder/build_extra_packs.py --download
```

Built `.db` files are ignored by git; run `pack-builder/` to reproduce them locally from upstream public-domain, CC BY 4.0, and CC BY-SA 4.0 sources.
