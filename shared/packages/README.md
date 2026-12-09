# SkyMate destination packs

Each directory under this folder is one independently published guide pack. A pack contains its JSON manifest, compiled SQLite/FTS database, and any pack-specific photos. The mobile app downloads the pack when a traveler chooses it and keeps it available offline.

## Pack layout

```text
shared/packages/<pack-folder>/
  <package_id>.json
  <checksum_file>.sqlite
  images/
    <place-or-dish>.webp
```

Use `manifest.destination_id` as a stable lowercase identifier. Set `manifest.region` for a state, province, or other administrative region; omit it for a country-level city guide. Keep `manifest.checksum_sha256` and `manifest.size_bytes` stamped from the exact SQLite file. The build sync script generates `shared/packages/index.json` from these manifests and records SHA-256 digests for every downloadable image.

For new packs, set each `image_asset` to a pack-relative path such as `images/old-town.webp`. This keeps future guide photos out of the Flutter APK. Older packs may still point at `assets/images/...`; those are treated as bundled legacy assets until converted.

Before publishing a pack, review place names, descriptions, coordinates, food and dietary notes, translated phrases, quiz answers, and source/usage rights. Do not publish invented prices, emergency numbers, transport schedules, or claims of verification. Missing guide content should remain absent rather than being filled with generic placeholders.
