# Assets

- `box-art/` — 24 real game box-art images (max 220 px JPEG, 266,684 bytes
  total), catalogued in `contribution/assets.catalog.json` as
  `document.box_art` assets whose subjects point at the matching game record;
  each matching game in the seed carries `box_art_asset_id`.
- `pictures-manifest.json` — 24 box-art entries plus 60 real pictures
  (48 game pictures and 12 cafe/table/menu photos under
  `gui/public/pictures/`), each with file, source URL, source page, licence
  basis, collection date (2026-12-12), dimensions, bytes and SHA-256.
- `ui/logo.png` — authored dice logo, the one `header.logo` route binding the
  contribution validator permits (every GUI route asset slot must be
  `header.logo`, reviewer-only audience, `#example` entrypoint); box art is
  therefore bound through the catalog subjects, `box_art_asset_id`, the
  manifest and `gui/public/catalog.json` instead of route slots.

Licence honesty: the Snakes & Lattes pages state no open licence for these
images. They are copyright the game publisher and/or Snakes & Lattes as
applicable; reduced-size copies are kept locally for non-commercial academic
evaluation of this replica, and rights review is pending before any wider
distribution. The dataset picture source is therefore `review_required`.
No generated pictures are shipped.
