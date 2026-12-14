# Validation

All run 2026-12-14 against this revision:

- `npm --prefix apps/vowplan test`: 9/9 business tests pass (confirm/agent
  refusal without a user confirmation, superseded preparation, vendor-cancel
  timeline/budget, events + Mail without internal ids, guests/budget, tool
  schemas with no attestation recipe in the agent-facing book schemas,
  anonymised anchors/one region/dates after the clock/picture hashes and
  credits/plain agreements, seeded-booking cancellation releasing its budget
  line and per-person prepare totals, GUI shell).
- `npm --prefix apps/vowplan run test:mcp`: 1/1 pass. Real agent MCP client
  + shared Web Host on one run: agent holds and prepares, agent `book` with
  only prepared id/version is refused, the GUI confirm path books, agent sees
  the booking; GUI invites a guest, agent sees the guest (GUI<->MCP writes
  both ways).
- Booking limitation, not hidden: the handler receives no caller identity,
  so a caller that fabricates the user confirmation cannot be told apart
  from the Web Host inside the app. The tool descriptions/schemas no longer
  publish how the confirmation is formed; a hard guarantee needs a
  runtime/Infra caller signal (see app README).
- `npm run app:verify -- --app apps/vowplan --with examples/apps/mail`:
  passed:true (business and event-example stages). Remaining generic items:
  app-specific workflow coverage, human data/media/provenance review,
  production auth/deployment.
- `node apps/vowplan/examples/mail-demo.cjs`: PASS, real Mail readback,
  duplicate publish `duplicate:true`; message names the venue, date, amount
  and location, no internal id.
- `node apps/vowplan/scripts/coverage.cjs`: 20 bundles, 1,160 guests,
  782 RSVPs, 2,865 records, 680 anchor records; real share venues 0.833,
  vendors 0.800 (see evidence/dataset).
- Control sweep: `node apps/vowplan/scripts/serve-gui.cjs gui-sweep-9
  <state-dir>`, then `python3 apps/vowplan/scripts/control-sweep.py
  '<access-url>'` (Playwright/Chromium, 1440x1000): 48/48 passed — every
  nav item, search, sort, status filter and its reset between Venues and
  Vendors, vendor category chips, refresh, hold/release, prepare,
  acknowledgement enable/disable, confirm booking, decline, cancel, guest
  invite/RSVP/remove with dietary labels, budget save, RSVP reply, photo
  credits on cards and the 48-entry footer credits list, no repeated venue
  picture, reload and back/forward; no internal ids, "Synthetic", listing-site
  wording or "illustrative" visible; no console errors or failed requests.
- Layout compare: re-measured 2026-12-14 on the live reference pages with
  scripts kept; average 0.56 over the two pairs, pass mark 0.50 (see
  evidence/layout).
