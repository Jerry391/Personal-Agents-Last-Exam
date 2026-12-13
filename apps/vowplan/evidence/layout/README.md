# Layout evidence

Scored pairs (public Zola pages): `vp-venue-list` =
https://www.zola.com/wedding-vendors/wedding-venues, `vp-vendor-list` =
https://www.zola.com/wedding-vendors. `vp-guest-list`, `vp-budget` and
`vp-rsvp` are justified N/A: the corresponding Zola pages are
couple-account/sign-in pages with no public equivalent.

Measured 2026-12-12, Chromium (Playwright), viewport 1440x1000, settle
2500 ms, `--shots` (full-page captures clipped to the first 2400 px).
Candidate served by the shared Web Host from run `gui-evidence-3`
(default seed `dataset/seeds/wedding-001.json`).

Honest capture note: Chromium in this VM cannot tunnel through the egress
proxy (`ERR_TUNNEL_CONNECTION_FAILED`), so the two Zola pages were fetched
with curl on 2026-12-12 and mirrored locally (HTML + CSS/JS/images, scripts
stripped) for measurement; `reference.json` therefore records `file://`
mirror URLs, not the live URLs above. No personal data is in the captures
(signed-out public pages).

Commands (from repo root):

    python3 skills/env/skills/gui-layout-compare/scripts/layout_facts.py \
      apps/vowplan/evidence/layout/reference.json --width 1440 --height 1000 \
      --browser chromium --settle-ms 2500 \
      --shots apps/vowplan/evidence/layout/shots-ref \
      venue-list=<mirror>/venue-list-local.html \
      vendor-list=<mirror>/vendor-list-local.html
    node apps/vowplan/scripts/serve-gui.cjs gui-evidence-3 .vowplan-state
    python3 skills/env/skills/gui-layout-compare/scripts/layout_facts.py \
      apps/vowplan/evidence/layout/candidate.json --width 1440 --height 1000 \
      --browser chromium --settle-ms 2500 \
      --shots apps/vowplan/evidence/layout/shots-app \
      --first '<access-url>' \
      venue-list='http://127.0.0.1:<port>/#/vp-venue-list' \
      vendor-list='http://127.0.0.1:<port>/#/vp-vendor-list'
    python3 skills/env/skills/gui-layout-compare/scripts/layout_compare.py \
      apps/vowplan/evidence/layout/reference.json \
      apps/vowplan/evidence/layout/candidate.json --title 'VowPlan and Zola'

Result (`layout-compare.txt`, report in `report/index.html`): venue-list
0.57, vendor-list 0.59, average 0.58 over 2 pages, pass mark 0.50. Eight
fact rows compared per pair. Known mismatches: Zola's top band is taller
(189-228 px vs 86 px), its cards are narrower (220-233 px vs 364 px), and
the reference facts include a 430 px side rail / negative content offset
from its carousel, which VowPlan does not reproduce.
