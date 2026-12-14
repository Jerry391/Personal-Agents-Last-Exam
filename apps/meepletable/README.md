# MeepleTable board game cafe portal

Resettable one-cafe Environment app modelled on Snakes & Lattes
(https://www.snakesandlattes.com/): game library/copies, table reservations,
game holds, check-in/session extension, waitlist, missing-piece/damage
incidents. Mail 1.3.0 pinned; notifications recorded in state with complete
`urn:pale:email-message:2` wire message.

Data: the 300 games are mixed records — real public catalogue facts collected
2026-12-12 from the Snakes & Lattes library (title, category, complexity,
optimal players, teach time) with player counts/playing time/year from
BoardGameGeek-derived details (see `dataset/sources/snakes-and-lattes-games.json`),
plus invented `acquired_at`/`status` named in `invented_fields`. Copies,
tables, groups, reservations, sessions, waitlist entries and incidents are
fabricated private cafe records — real guest/booking records are not
published — with fictional people only, and all dates fit the
2026-11-15T09:00 fixture clock. Every game shows its real box-art picture
(300 GUI pictures + 24 catalog box-art assets), and the 3 cafe photographs
are openly licensed (CC BY / CC BY-SA via Wikimedia Commons, credited in
the GUI). Box art itself has no stated open licence, so its rights review
is pending a maintainer decision (see `assets/README.md`).

GUI: five views (`mt-game-library`, `mt-game-detail`, `mt-reserve-table`,
`mt-waitlist`, `mt-session`) served by the shared Web Host from `gui/`
(`web.root`), same-origin `/style.css`, controller at `/app.js`, host bridge
session + `/api/call`. Layout evidence in `evidence/layout/` (average 0.70,
pass); control sweep in `evidence/validation/`.

Run: `npm test`, `node examples/run.cjs`, `node scripts/coverage.cjs`,
`python3 scripts/control-sweep.py` (Playwright/Chromium). In a PALE checkout:
`npm run app:verify -- --app apps/meepletable --with examples/apps/mail`.
Regenerate data: `python3 scripts/generate-dataset.py` (paths resolve inside
this app directory).
