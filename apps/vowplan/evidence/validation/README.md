# Validation

All run 2026-12-12 against this revision:

- `npm --prefix apps/vowplan test`: 8/8 business tests pass (confirm/agent
  refusal, superseded preparation, vendor-cancel timeline/budget, events +
  Mail without internal ids, guests/budget, tool schemas, dataset anchors/
  dates/pictures/contracts, GUI shell).
- `node --test apps/vowplan/tests/mcp.test.cjs`: 1/1 pass. Real agent MCP
  client + shared Web Host on one run: agent holds and prepares, agent
  `book` with only prepared id/version is refused, GUI sees the prepared
  terms and confirms with the user attestation, agent sees the booking;
  GUI invites a guest, agent sees the guest (GUI<->MCP writes both ways).
- `npm run app:verify -- --app apps/vowplan --with examples/apps/mail`:
  passed:true (business and event-example stages). Remaining generic
  items: app-specific workflow coverage, human data/media/provenance
  review, production auth/deployment.
- `node apps/vowplan/examples/mail-demo.cjs`: PASS, real Mail readback,
  duplicate publish `duplicate:true`; message names the venue, date,
  amount and location, no internal id.
- `node apps/vowplan/scripts/coverage.cjs`: 20 bundles, 1,160 guests,
  787 RSVPs, real-anchor share venues 0.667 / vendors 0.600 / overall
  0.183 (see evidence/dataset).
- Control sweep: `node apps/vowplan/scripts/serve-gui.cjs gui-sweep-8
  .vowplan-state`, then `python3 apps/vowplan/scripts/control-sweep.py
  '<access-url>'` (Playwright/Chromium, 1440x1000): 42/42 passed — every
  nav item, search, sort, status filter, vendor category chips, refresh,
  hold/release, prepare, acknowledgement enable/disable, confirm booking,
  decline, cancel, guest invite/RSVP/remove, budget save, RSVP reply,
  reload and back/forward; no internal ids or "Synthetic" visible on any
  view; no console errors or failed requests.
- Layout compare: average 0.58 over the two public Zola pairs, pass mark
  0.50 (see evidence/layout, including the local-mirror capture note).
