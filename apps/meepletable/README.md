# MeepleTable board game cafe portal

Resettable one-cafe Environment app modelled on Snakes & Lattes
(https://www.snakesandlattes.com/): game library/copies, table reservations,
game holds, check-in/session extension, waitlist, missing-piece/damage
incidents. Mail 1.3.0 pinned; notifications recorded in state with complete
`urn:pale:email-message:2` wire message.

Data: the 300 games are real public records collected 2026-12-12 from the
Snakes & Lattes library (title, category, complexity, optimal players, teach
time) with player counts/playing time/year from BoardGameGeek-derived details
(see `dataset/sources/snakes-and-lattes-games.json`). Copies, tables, groups,
reservations, sessions, waitlist entries and incidents are fabricated private
cafe records — real guest/booking records are not published — with fictional
people only. 24 real box-art catalog assets and 60 real pictures (48 game,
12 cafe) are bound in `assets/pictures-manifest.json` with source URL, licence
basis and collection date; no open licence was stated by the source, so rights
review is pending before wider distribution (see `assets/README.md`).

GUI: five views (`mt-game-library`, `mt-game-detail`, `mt-reserve-table`,
`mt-waitlist`, `mt-session`) served by the shared Web Host from `gui/`
(`web.root`), same-origin `/style.css`, controller at `/app.js`, host bridge
session + `/api/call`. Layout evidence in `evidence/layout/` (average 0.70,
pass); control sweep in `evidence/validation/` (34/34).

Run: `npm test`, `node examples/run.cjs`, `node scripts/coverage.cjs`,
`python3 scripts/control-sweep.py` (Playwright/Chromium). In a PALE checkout:
`npm run app:verify -- --app apps/meepletable --with examples/apps/mail`.
Regenerate data: `python3 scripts/generate-dataset.py` (paths resolve inside
this app directory).
