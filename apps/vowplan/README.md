# VowPlan wedding planning portal

Resettable one-wedding Environment app (approved proposal #345): venue/vendor
hold and prepared-confirmation booking, guests/RSVPs with dietary needs,
budget ledger, timeline. The agent may hold and prepare terms; `*.book`
requires the user confirmation the GUI confirm control sends after the user
acknowledges the exact prepared amount and date, and a call carrying only the
prepared-confirmation id/version is refused.

Known limitation, stated plainly: the runtime gives the app handler no caller
identity, so it cannot tell the shared Web Host (the user's confirm control)
from an agent MCP client. A caller that fabricates a user confirmation is
therefore not distinguishable inside the app, and an agent that does so can
book. The agent-facing tool descriptions and schemas do not publish how the
confirmation is formed, and they tell the agent to let the user confirm. A
hard guarantee needs a runtime/Infra caller signal (for example a Web-Host-only
role or a confirmation token the agent never sees); that is raised with Infra
in the PR #345 re-review reply. Vendor cancellation releases its budget
commitment (seeded lines are linked by `booking_id`) and marks the
vendor-linked timeline item needs-review. Mail 1.3.0 pinned; complete
urn:pale:email-message:2 wire messages, no internal ids in message text.

Data: 20 fictional one-wedding seed bundles (`dataset/seeds/`), weddings
2026-12-12 to 2027-04-24, all after the 2026-11-15 virtual clock, each
shortlist in one region near the wedding town. Per bundle 10/12 venues (83%)
and 24/30 vendors (80%) are `mixed` anchors: starting/per-person price,
capacity, rating and review count copied from public listing pages collected
2026-12-12, shown under invented display names in regional towns with no
source URL or slug; the provenance mapping is in
`evidence/dataset/provenance.json` and is not loaded into seed state. The
remaining listings are invented, each with a `reason`. Per-person catering
and cake prices are shown and prepared as totals for the guest count.
Couples and guests are fictional. 48 licensed Wikimedia Commons photographs
live in `gui/pictures/` with `gui/pictures/manifest.json`; each shows the
kind of place or service on its card, venue pictures are bound by venue type
so none repeats on a page, and author/license credits appear under each
picture and in the footer Photo credits list. 24 plain venue/vendor agreement PDFs in `assets/` carry the default
bundle's (wedding-001) record terms; the other 19 bundles carry no
`contract_asset_id` rather than pointing at another couple's agreement.

Run: `npm test`, `npm run test:mcp`, `node examples/run.cjs`,
`node scripts/coverage.cjs`, `node examples/mail-demo.cjs`. GUI evidence:
`node scripts/serve-gui.cjs <run-name> <state-dir>` then
`python3 scripts/control-sweep.py '<access-url>'`. In a PALE checkout:
`npm run app:verify -- --app apps/vowplan --with examples/apps/mail`.
