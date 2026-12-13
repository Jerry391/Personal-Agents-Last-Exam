# Dataset coverage

Run `node scripts/coverage.cjs` for per-bundle and union monthly counts
(one delivered bundle, so they are identical), totals by kind, and the
real/synthetic split with real-share by kind and by month.

Seed `cafe-001`: 300 games, 600 copies, 40 tables, 600 groups, 4,800
reservations, 3,900 sessions, 700 waitlist, 240 incidents (11,180 records),
2025-01 through 2026-12. Games are 100% real public records (Snakes &
Lattes library + BoardGameGeek-derived player/time facts, collected
2026-12-12; selection in `dataset/sources/snakes-and-lattes-games.json`).
Private kinds are 0% real because guest/booking/session records are not
published; overall real share is 300/11,180 ≈ 2.7%. Timestamps use
America/Los_Angeles offsets (`-07:00` in summer, `-08:00` in winter).
`scripts/generate-dataset.py` resolves all paths inside the app directory
and regenerates the seed, fixtures, manifest, asset catalog and GUI catalog
from the committed source selection; the seed is written compact and trimmed
of derivable fields so the full bundle loads through the MCP request limit.
