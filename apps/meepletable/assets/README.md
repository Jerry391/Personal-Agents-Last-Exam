# Assets

- `box-art/` — 24 real game box-art images (max 220 px JPEG, 266,684 bytes
  total), catalogued in `contribution/assets.catalog.json` as
  `document.box_art` assets whose subjects point at the matching game record;
  each matching game in the seed carries `box_art_asset_id`.
- `pictures-manifest.json` — 24 box-art entries plus 303 GUI pictures under
  `gui/public/pictures/`: one real box-art picture for **every one of the
  300 games** (collected 2026-12-12 for the first 48, 2026-12-14 for the
  remaining 252, from the per-game thumbnail URL recorded in
  `dataset/sources/snakes-and-lattes-games.json`), and 3 cafe photographs.
  Each entry records file, source URL, source page, licence basis,
  collection date, dimensions, bytes and SHA-256. Regenerate/extend with
  `scripts/collect-pictures.py`.
- `ui/logo.png` — authored dice logo, the one `header.logo` route binding the
  contribution validator permits (every GUI route asset slot must be
  `header.logo`, reviewer-only audience, `#example` entrypoint); box art is
  therefore bound through the catalog subjects, `box_art_asset_id`, the
  manifest and `gui/public/catalog.json` instead of route slots.

Licence status, honestly split:

- **Cafe photographs (3): openly licensed.** Wikimedia Commons photographs
  of Snakes & Lattes under CC BY 2.0 / CC BY-SA 4.0, with author, licence
  URL and source page in the manifest and a credit line shown in the GUI.
  The 12 earlier cafe/menu photos from the Snakes & Lattes site (no open
  licence stated) were removed and replaced by these.
- **Game box art (300 GUI pictures + 24 catalog assets): rights review
  pending.** The Snakes & Lattes pages state no open licence. The art is
  copyright the game publisher and/or Snakes & Lattes as applicable;
  reduced-size copies (max 300 px) are kept locally for non-commercial
  academic evaluation of this replica. No licence or permission allowing
  redistribution has been obtained, and none is claimed: the dataset
  picture source stays `review_required`, and whether low-resolution box
  art may ship in this repository is a maintainer rights decision. The
  alternatives if it may not are openly licensed non-box imagery (which
  would no longer show each game's actual box) or a smaller catalogue
  limited to openly licensed art (which would break the approved
  300-title scope).
- No generated pictures are shipped.
