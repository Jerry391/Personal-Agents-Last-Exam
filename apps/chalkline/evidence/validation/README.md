# Validation

- `app-verify.json`: `npm run app:verify -- --app apps/chalkline --with
  examples/apps/mail` from the repository root — passed, including the
  default-seed load within the 2 MiB cap and the bundle/catalog checks.
- `control-sweep.json`: `python3 scripts/control-sweep.py` — every route
  opens with data and every write control is exercised (23/23 steps, no
  console errors, no failed requests).
- Business tests: `npm test` — 10/10, covering record consistency, the
  December-freeze/November-pass case, class-record capacity/prerequisite,
  second attempt at the same time, real names/prices, GUI shell and PDFs.
- Ordered workflow: `node examples/run.cjs` (certifications, guest pass,
  December freeze, November redemption, Learn to Lead, event registration,
  second attempt) — output reproduced in the PR reply.
