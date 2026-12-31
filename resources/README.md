# Graphe Resource Packs

Every resource in Graphe—Bibles, lexicons, word alignments, cross-references, and commentaries—is a self-contained directory inside `resources/<pack-id>/`:

```text
resources/<pack-id>/
  manifest.toml   # pack metadata, kind, version, license, attribution, build stats
  pack.db         # SQLite 3 + FTS5 database (gitignored; built via pack-builder/)
```

See [docs/PACK_SCHEMA.md](../docs/PACK_SCHEMA.md) for the exact SQLite table definitions, `verse_id` encoding (`BBCCCVVV`), and `manifest.toml` fields.

## Building Starter Packs

```sh
python3 pack-builder/build_bsb.py
```

Built `.db` files are ignored by git; run `pack-builder/` to reproduce them locally from upstream public-domain / CC BY 4.0 sources.
