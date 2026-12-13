# Validation

Verified 2026-12-13 in this checkout:

- `npm --prefix apps/meepletable test` — 6/6 pass (real games, 24 box-art
  bindings, picture manifest, no visible "Synthetic", Los Angeles offsets,
  Mail text without record ids, escaped rendering without ids).
- `npm run app:verify -- --app apps/meepletable --with examples/apps/mail`
  — passed, 42 checks (standard notes: app-specific workflow coverage,
  human data/media/provenance review, production auth/deployment).
- `node apps/meepletable/examples/mail-demo.cjs` — PASS, real Mail readback
  "MeepleTable game held", duplicate publish `duplicate: true`.
- `python3 apps/meepletable/scripts/control-sweep.py` — 34/34 checks passed
  on the shared Web Host with the full `cafe-001` seed and Mail assembled:
  every nav item, complexity pills, Category/A-Z/Search tabs, players/time/
  category/letter/search filters, sort, pagination, game detail, hold,
  incident report, reserve, waitlist join/leave, check in, extend, end
  session, refresh, reload, back/forward, direct links to all five routes,
  no console errors, no failed requests, no visible record/route ids.
  Cross-checks: a GUI reservation was read back over MCP, and an MCP
  waitlist join appeared in the GUI after reload and was left from the GUI.
  Machine-readable result: `control-sweep.json`; screenshots: `shots/`.
- Layout compare: average 0.70, pass (`evidence/layout/`).
