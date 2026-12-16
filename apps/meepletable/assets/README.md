# Assets

- `pictures-manifest.json` — every shipped picture: the 3 cafe
  photographs under `gui/public/pictures/cafe/` and 75 game photographs
  under `gui/public/pictures/games/`. Each entry records file, source
  URL, source page, author, licence, licence basis, collection date,
  dimensions, bytes, SHA-256 and the credit shown on the page. Verify
  with `scripts/verify-pictures.py` (it checks CC0/CC BY/CC BY-SA
  licensing, credits, bytes/SHA-256, manifest/catalog agreement and
  orphan files).
- `ui/logo.png` — authored dice logo, the one `header.logo` route binding
  the contribution validator permits (every GUI route asset slot must be
  `header.logo`, reviewer-only audience, `#example` entrypoint); it is the
  only asset in `contribution/assets.catalog.json`. `gui/public/favicon.ico`
  is the same logo at icon sizes.

Licence status:

- **Cafe photographs (3): openly licensed.** Wikimedia Commons photographs
  of Snakes & Lattes under CC BY 2.0 / CC BY-SA 4.0, with author, licence
  URL and source page in the manifest and a credit line shown in the GUI.
- **Game photographs (75 of 300): openly licensed.** Photos of the same
  games (box, components or play) from Wikimedia Commons and Openverse
  under CC0 / CC BY / CC BY-SA, collected 2026-12-16, each visually
  checked against the game, with source, author and licence in the
  manifest and a credit on the library row (image title) and detail
  page (caption). A coverage check of all 300 catalogue titles found
  title-matched Commons candidates for 170 games and Openverse
  candidates for 63, but for most of the remaining 225 games the only
  candidates show a different subject with the same name (the city of
  Carcassonne, a cruise ship named Splendor, a temple in Jaipur), an
  unidentifiable table, or a drawn diagram, so those games show no
  picture rather than a wrong or drawn one. The unlicensed box art
  removed on 2026-12-15 does not ship in any form.
- No generated pictures are shipped.
