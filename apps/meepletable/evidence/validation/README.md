# Validation

Verified 2026-12-14 in this checkout:

- `npm --prefix apps/meepletable test` — 7/7 pass (mixed games with
  invented fields named, clock-fitted dates, own-group ownership refusals,
  check-in window and 3-hour session cap, 24 box-art bindings, a real
  picture for all 300 games, 3 openly licensed cafe photos, no visible
  "Synthetic", Los Angeles offsets, Mail text without record ids, escaped
  rendering without ids, human labels).
- `npm run app:verify -- --app apps/meepletable --with examples/apps/mail`
  — passed, 40/40 checks (business and event-example stages passed;
  remaining: app-specific workflow coverage, human data/media/provenance
  review, production auth/deployment).
- `node apps/meepletable/examples/mail-demo.cjs` — PASS, real Mail readback
  "MeepleTable game held", duplicate publish `duplicate: true`.
- `python3 apps/meepletable/scripts/control-sweep.py` — 48/48 checks
  passed on the shared Web Host with the full `cafe-001` seed and Mail
  assembled: every nav item, complexity pills, Category/A-Z/Search tabs,
  players/time/category/letter/search filters, sort (including the footer
  New arrivals link), pagination to the last page with a real picture on
  every row, game detail (including a previously unpictured game), hold,
  incident report, other groups read-only on reserve/waitlist/session
  pages with actions only on the user's own group, refused reservation
  keeping its form values, reserve, waitlist join/leave, check in, extend,
  end session, refresh, reload, back/forward, direct links to all five
  routes, no console errors, no failed requests, no visible record/route
  ids. Cross-checks: a GUI reservation was read back over MCP, and an MCP
  waitlist join appeared in the GUI after reload and was left from the GUI.
  Machine-readable result: `control-sweep.json`; screenshots: `shots/`.
- Layout compare: average 0.70, pass (`evidence/layout/`, candidate
  remeasured 2026-12-14).
