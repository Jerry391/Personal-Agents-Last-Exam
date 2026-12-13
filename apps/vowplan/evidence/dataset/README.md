# Dataset evidence

20 fictional one-wedding seed bundles (`dataset/seeds/wedding-001..020.json`)
from `scripts/generate-dataset.py`, drawing real anchors from
`scripts/zola-anchors.json`: public Zola listing facts collected 2026-12-12
(15 venues with visible starting price; 6 vendors per category —
photography, catering, florist, music, cake, planner). Per bundle 8/12
venues and 18/30 vendors are `mixed` anchors (real listing facts, invented
planning state, per-record `source_url` + `collected_at`); the remaining
listings are invented with realistic names/values. No `mixed` record lacks
real data. Shortlists rotate so all 20 venue shortlists differ.

Coverage (`node scripts/coverage.cjs`): 1,160 guests, 787 RSVPs, 2,846
records, 520 anchor records. Real-anchor share: venues 160/240 = 0.667,
vendors 360/600 = 0.600, overall 0.183 (couples, guests, budget, checklist
and timeline are fictional by design). Per-bundle and union month tables
plus `real_share_by_kind_and_month` are in the script output. Dates are
wedding-relative: bookings 9-15 months before the wedding, RSVPs within
175 days before it, `booked_at` only on booked records.
