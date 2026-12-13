# VowPlan wedding planning portal

Resettable one-wedding Environment app (approved proposal #345): venue/vendor
hold and prepared-confirmation booking, guests/RSVPs with dietary needs,
budget ledger, timeline. The agent may hold and prepare terms; `*.book` is
refused unless it carries the GUI confirm control's `user_confirmation`
attestation acknowledging the exact prepared amount and date, so an agent
call with only the prepared-confirmation id/version cannot book. Vendor
cancellation releases its budget commitment and marks the vendor-linked
timeline item needs-review. Mail 1.3.0 pinned; complete
urn:pale:email-message:2 wire messages, no internal ids in message text.

Data: 20 fictional one-wedding seed bundles (`dataset/seeds/`). Per bundle,
8/12 venues and 18/30 vendors are `mixed` anchors: real public Zola listing
facts (name, location, starting price, capacity, rating, reviews, source URL)
collected 2026-12-12, with invented planning state; the rest are invented
listings with realistic names/values. Couples and guests are fictional.
48 licensed Wikimedia Commons wedding photographs (CC0/CC BY/CC BY-SA/public
domain) live in `gui/pictures/` with `gui/pictures/manifest.json`; they are
illustrative, not photographs of the named Zola listings. 24 contract PDFs
in `assets/` carry the actual record terms.

Run: `npm test`, `npm run test:mcp`, `node examples/run.cjs`,
`node scripts/coverage.cjs`, `node examples/mail-demo.cjs`. GUI evidence:
`node scripts/serve-gui.cjs <run-name> <state-dir>` then
`python3 scripts/control-sweep.py '<access-url>'`. In a PALE checkout:
`npm run app:verify -- --app apps/vowplan --with examples/apps/mail`.
