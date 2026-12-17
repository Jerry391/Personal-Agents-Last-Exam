# Validation

All run 2026-12-17 against this revision (Chenngzz re-review of c93cdd6,
11 small must-fix items; caller identity closed as a known limit, not
reopened):

- `npm --prefix apps/vowplan test`: 11/11 business tests pass. The confirm
  attestation value is now 32 random bytes in hex, held in
  `src/confirm-control.cjs` for the operations check and the local
  examples/tests, with the browser literal in `gui/src/app.js`; tests assert
  no tool description/schema, prepare/list result, or book error message
  prints it. Dataset test asserts no seed prepares a second venue while one
  is booked; invite without `person_id` now succeeds with a distinct
  App-generated reference per guest.
- `npm --prefix apps/vowplan run test:mcp`: 1/1 pass.
- `npm run app:verify -- --app apps/vowplan --with examples/apps/mail`:
  passed:true (business and event-example stages).
- `node apps/vowplan/examples/mail-demo.cjs`: PASS, real Mail readback,
  duplicate publish `duplicate:true`.
- `node apps/vowplan/scripts/coverage.cjs`: venues 0.833, vendors 0.800,
  1,160 guests, 782 RSVPs (unchanged).
- Control sweep (Playwright/Chromium, 1440x1000 + 390x844 checks): 71/71
  passed, including no Prepare/Confirm and the plain cancel-your-booking
  line while a venue is booked, favicon served 200, inline-confirm focus /
  Escape / refocus for Cancel booking and Remove, double Enter on Add guest
  adds once with no stale error and focus back in the name field, budget
  Enter saves 1234.50 exactly, licence names link to licence pages, 390px
  logo one line with no sideways scroll on Venues/Guests/Budget, no console
  errors or failed requests.
- Layout compare: candidate re-measured 2026-12-17 against the 2026-12-14
  live reference measurement (reference unreachable from this run, kept);
  vendor-list 0.56, venue-list 0.54, average 0.55, pass (see evidence/layout).

## Previous run (2026-12-16, Copilot re-review of 67daf0a)
All run 2026-12-16 (Copilot re-review of 67daf0a, 11 fixable items):

- `npm --prefix apps/vowplan test`: 11/11 business tests pass, including a
  dedicated Copilot-fixes test: proposal envelope accepted + idempotent retry,
  same event_id/different content conflict, early/malformed hold-expiry
  rejected with hold intact, $0.01 amount_cents rejected for a $3,500 listing
  and terms cannot override derived amount/date, second venue prepare
  rejected while another venue is booked, capacity checked against the
  current guest list with guest_count omitted or understated, invite without
  person_id rejected and RSVP-deadline event naming an unresolved legacy
  guest with no Mail sent, available venue cannot skip the hold, over-ceiling
  booking preserves planned_cents and reports overrun, vendor expiry wording
  names the vendor. Vendor-cancel event retry now returns the prior result
  (persisted event_id receipt) instead of throwing precondition_failed.
- `npm --prefix apps/vowplan run test:mcp`: 1/1 pass (seeded booked venue
  cancelled first, per one-booked-venue rule; GUI invite carries person_id).
- `npm run app:verify -- --app apps/vowplan --with examples/apps/mail`:
  passed:true (business and event-example stages). Remaining generic items:
  app-specific workflow coverage, human data/media/provenance review,
  production auth/deployment.
- `node apps/vowplan/examples/mail-demo.cjs`: PASS, real Mail readback,
  duplicate publish `duplicate:true`.
- `node apps/vowplan/scripts/coverage.cjs`: evaluation window
  2025-01-01..2026-12-31 per bundle; outside_window only timeline_items 93
  (future planning horizon), venues/vendors/guests/budget 0 outside;
  1,160 guests, 782 RSVPs, real share venues 0.833, vendors 0.800.
- Control sweep (Playwright/Chromium, 1440x1000): 59/59 passed, including
  seeded booking cancelled before rebooking, available venue offers Hold not
  Prepare, hold -> prepare -> decline -> prepare -> confirm, guest invite
  (GUI generates person_id), budget negative/empty refused, no console
  errors or failed requests.
- Layout compare: candidate re-measured 2026-12-16 against the 2026-12-14
  live reference measurement; average 0.55 over the two pairs, pass mark
  0.50 (see evidence/layout).
- Caller-source limitation, not hidden and not fixed here: the handler
  receives no caller identity, so a caller that fabricates the user
  confirmation cannot be told apart from the Web Host inside the app. A hard
  guarantee needs a runtime/Infra caller signal (see app README). Likewise
  `env.apply_event` in the current runtime transports the runtime envelope
  spelling; the proposal spelling is accepted by the app schema/handler.

## Previous run (2026-12-15, Chenngzz re-review of e8f1a68)


- `npm --prefix apps/vowplan test`: 10/10 business tests pass (confirm/agent
  refusal without a user confirmation, superseded preparation, vendor-cancel
  timeline/budget, events + Mail without internal ids, guests/budget, tool
  schemas with no attestation recipe in the agent-facing book schemas,
  anonymised anchors/one region/dates after the clock/picture hashes and
  credits/plain agreements, seeded-booking cancellation releasing its budget
  line and per-person prepare totals, budget/dietary validation and
  per-person totals following the current guest list, GUI shell). Dataset
  test also asserts: checklist/timeline created_at on/before the clock in
  all 20 bundles, each wedding's local timezone (incl. 2027-03-06 Denver
  standard time, before the 14 March DST start), agreement links only in
  the default bundle and each PDF naming its own business/couple, clean
  picture author strings.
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
- Control sweep: `node apps/vowplan/scripts/serve-gui.cjs gui-sweep-345
  <state-dir>`, then `python3 apps/vowplan/scripts/control-sweep.py
  '<access-url>'` (Playwright/Chromium, 1440x1000): 57/57 passed — every
  nav item, search, sort, status filter and its reset between Venues and
  Vendors, vendor category chips, refresh, hold/release, prepare,
  acknowledgement enable/disable, confirm booking, decline, cancel, guest
  invite/RSVP/remove with dietary labels, budget save, RSVP reply, photo
  credits on cards and the 48-entry footer credits list (picture named, licence
  once, no file names/raw author strings), singular count line, capacity
  thousands separator, Enter-to-add guest, cancel/remove asking first,
  negative/empty budget saves refused with nothing saved, no duplicated
  "Planned · planned" wording, no repeated venue
  picture, reload and back/forward; no internal ids, "Synthetic", listing-site
  wording or "illustrative" visible; no console errors or failed requests.
- Stale version: two-tab check 2026-12-15 — a write in the second tab, then
  an action in the first, shows "This page was out of date and has been
  refreshed", the new guest appears, and no runtime stale text is shown.
- Layout compare: candidate re-measured 2026-12-15 against the 2026-12-14
  live reference measurement (live reference unreachable from that run);
  average 0.56 over the two pairs, pass mark 0.50 (see evidence/layout).
