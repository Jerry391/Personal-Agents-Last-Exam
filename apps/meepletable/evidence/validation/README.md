# Validation

Verified 2026-12-15 in this checkout (implementation re-review fixes):

- `npm --prefix apps/meepletable test` — 8/8 pass (mixed games with
  invented fields named, clock-fitted dates, own-group ownership refusals,
  check-in window and 3-hour session cap, past/out-of-hours/over-3-hour
  and unreadable-date booking refusals in create and update, local-offset
  `ends_at`, required incident description, check-in putting the reserved
  game copy in session, no unlicensed game pictures or placeholders, 3
  openly licensed cafe photos, no visible "Synthetic", Mail text without
  record ids, escaped rendering without ids, human labels).
- `node runtime/cli.cjs verify --app apps/meepletable --with examples/apps/mail`
  — passed, 40/40 checks (business and event-example stages passed;
  remaining: app-specific workflow coverage, human data/media/provenance
  review, production auth/deployment).
- `node apps/meepletable/examples/mail-demo.cjs` — PASS, real Mail readback
  "MeepleTable game held", duplicate publish `duplicate: true`.
- `python3 apps/meepletable/scripts/control-sweep.py` — 64/64 checks
  passed on the shared Web Host with the full `cafe-001` seed and Mail
  assembled: every nav item, complexity pills, Category/A-Z/Search tabs,
  players/time/category/letter/search filters ("1 game matches"), sort
  including the footer New arrivals link applied once (pagination and the
  sort menu keep working after it), pagination to the last page with no
  game pictures, game detail, unknown/malformed game not-found page,
  best-for hidden outside the player range, hold and release hold,
  incident report with required description, other groups read-only on
  reserve/waitlist/session pages with actions only on the user's own
  group, change reservation from the GUI, past date blocked in the form,
  refused reservation keeping its form values, double-click reserve
  booking exactly once, year shown for a 2027 booking, waitlist joined
  that morning, waitlist join/leave, ready list holding only in-window
  bookings, check-in confirmation with early-start wording and the
  reserved copy put in session, extend, end session, refresh, reload,
  back/forward, direct links to all five routes, no sideways scroll at
  390 px on any view, no console errors, no failed requests, no visible
  record/route ids. Cross-checks: GUI create/change were read back over
  MCP with local-offset `ends_at`, and an MCP waitlist join appeared in
  the GUI after reload and was left from the GUI.
  Machine-readable result: `control-sweep.json`; screenshots: `shots/`
  (including `library-390.png`).
- `python3 apps/meepletable/scripts/verify-pictures.py` — 3 openly
  licensed cafe photographs match the manifest; no game pictures ship.
- Layout compare: average 0.70, pass (library 0.71, reserve 0.70;
  `evidence/layout/`, candidate remeasured 2026-12-15).
