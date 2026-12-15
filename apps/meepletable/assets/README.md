# Assets

- `pictures-manifest.json` — the 3 openly licensed cafe photographs under
  `gui/public/pictures/cafe/`. Each entry records file, source URL, source
  page, author, licence basis, collection date, dimensions, bytes and
  SHA-256. Verify with `scripts/verify-pictures.py`.
- `ui/logo.png` — authored dice logo, the one `header.logo` route binding
  the contribution validator permits (every GUI route asset slot must be
  `header.logo`, reviewer-only audience, `#example` entrypoint); it is the
  only asset in `contribution/assets.catalog.json`.

Licence status:

- **Cafe photographs (3): openly licensed.** Wikimedia Commons photographs
  of Snakes & Lattes under CC BY 2.0 / CC BY-SA 4.0, with author, licence
  URL and source page in the manifest and a credit line shown in the GUI.
- **Game box art: removed.** The 300 GUI game pictures and 24 catalog
  box-art assets collected earlier stated no open licence on their source
  pages and no permission allowing redistribution was obtained, so they
  were removed on 2026-12-15 (implementation re-review, must-fix 1),
  together with their `assets/pictures-manifest.json` entries,
  `contribution/assets.catalog.json` descriptors, `gui/public/catalog.json`
  game entries and every game's `box_art_asset_id`. Game rows and detail
  pages show no picture rather than a drawn placeholder. The catalogue
  facts (titles, players, time, complexity) are unaffected.
- No generated pictures are shipped.
