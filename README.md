# NOVON knowledge-pack distribution

- `catalog.json`: the catalog bundled with NOVON. Entries without an approved URL are informative only.
- `bundled/*.zip`: small, signed packs copied into the installer and indexed at first startup.
- Remote catalog: set `NOVON_KNOWLEDGE_CATALOG_URL` to an HTTPS `catalog.json` hosted on a NOVON server or GitHub.
- If archives are hosted on a different first-party host, list it in `NOVON_KNOWLEDGE_PACK_HOSTS` (comma-separated hostnames).
- A downloadable entry becomes installable only when `availability` is `available` and both `download_url` and the final archive `sha256` are present.
- The archive itself must still pass document hashes, license gates, and the official Ed25519 signature check. Catalog metadata cannot bypass verification.

Do not place AI Hub raw archives or evaluation corpora in `bundled`.
