# Environment Track proposal

**PR title format:** `[Environment Proposal] [<Domain>] <App or website name>`

Example: `[Environment Proposal] [Work & business] Google Calendar`

Copy this template to `proposals/environment/<slug>.md`. Keep the overview concise. The construction plan defines the scope, deliverables, quality checks and effort that reviewers will follow through implementation and merge in this same PR.

After design approval, use the [App contribution guide](../../docs/app-contribution.md) and [public Core / Messaging runtime](../../runtime/README.md) to reproduce local integration checks. For connections to existing Apps, consult their [business and receive contracts](../../docs/app-integrations.md) before implementing the sender.

Plan the [submission evidence](../../docs/submission-evidence.md): reference/implemented GUI screenshots and ordered workflow demonstrations when GUI is in scope; real dependency demonstrations alongside business/MCP tests; historical-data loading and date coverage. Completed evidence follows implementation, not initial proposal submission.

## 1. App and domains

- **Authors / GitHub handles (required):** Chen (Xiaojian Chen) — @Jerry391. No other author.
- **Reference app or website / URL (required):** Movement Climbing + Fitness — https://movementgyms.com/
- **Primary domain (required):** Fitness & wellbeing
- **Secondary domains (optional):** Social & communities

### Domain names

Use the exact names from the [homepage](../../README.md#environment-domains). Choose one primary domain and optional secondary domains; list the primary first in the PR title and join others with ` + `.

| 💳 **Money & insurance** | 🛍️ **Shopping & groceries** | ✈️ **Travel & commuting** |
| --- | --- | --- |
| 🩺 **Health & care** | 🍽️ **Food & dining** | 💬 **Social & communities** |
| 🏠 **Home & utilities** | 🏛️ **Public service & law** | 🎬 **Media & entertainment** |
| 📚 **Learning & research** | 💼 **Work & business** | 📰 **News & information** |
| 🌤️ **Weather & outdoors** | 🎮 **Games & play** | 🏃 **Fitness & wellbeing** |

## 2. What you plan to build

**✍️ Your answer (required):** Chalkline is a resettable indoor climbing gym portal for one gym, modelled on Movement Climbing + Fitness only (other gym products are prior art, not reference products; where Movement has no equivalent screen, the gap is named rather than borrowed): manage a membership and freeze period, track belay and lead-climbing certifications and their expiry, issue and redeem guest passes, browse current routes by wall, grade and style, log sends, and register for a youth or adult competition category. A member checks whether a certification is still valid before bringing a guest, freezes a membership for travel, and sees guest passes, certifications and route state change together. Every outcome a task is likely to grade is stored state with a receipt.

Why this is useful for personal-agent tasks: climbing access is credential- and safety-dependent. The correct action depends on state the agent did not create — certification validity and expiry, membership freeze windows, guest-pass balance, wall closures, route resets. It exercises expiry handling, freeze/unfreeze timing, guest-pass issue/redeem limits, and exactly-once notification when a certification is about to expire.

Related work, and why this is additional value rather than a duplicate (duplicate check performed 2026-12-04):

- PR #15, Cadence class booking: general fitness-class booking, with no climbing membership, belay certification or route state.
- PR #145, Trailhead Parks & Rec: parks and recreation, with no indoor climbing credential or route-setting workflow.
- PR #243, Tarnloop training log: synced activities and challenges, with no gym access, certification or guest passes.
- PR #300, Lungelot: fitness/money scope, with no climbing-gym workflow.
- No Environment proposal for a climbing gym was found in the duplicate check.

## 3. Potential app connections

- **Internal personal apps (required):** Mail 1.3.0 (`examples/apps/mail`) — required and pinned, for certification-expiring, freeze-confirmed, guest-pass issued/redeemed, route-reset and competition-registration notifications. Every run assembly, registry load and Web Host assembly carries Mail 1.3.0, and a notification is part of each workflow's expected outcome. Calendar and Contacts are optional connections demonstrated with `--with` in integration checks only (competition → Calendar event, climbing partner → Contacts lookup); they are not pinned dependencies.
- **Other apps and websites (required):** None. Chalkline requires only the shared runtime and its pinned Mail 1.3.0 dependency, which every assembly carries. No external service, account or network access is needed at run time.

### Integration details

- **Operations and access (required):** Public runtime 1.6.0, Core API 1.2.0, contribution revision 2. `contribution/contribution.json` declares the six portable operations plus clock access discovered via Infra `tools/list`, with `reset_scope: app_instance`. MCP tools, all under `chalkline.*`: reads `chalkline.memberships.list`, `chalkline.certifications.list`, `chalkline.guest_passes.list`, `chalkline.routes.list`, `chalkline.sends.list`, `chalkline.competitions.list`; writes `chalkline.memberships.freeze`, `chalkline.memberships.unfreeze`, `chalkline.memberships.cancel`, `chalkline.certifications.book_test`, `chalkline.certifications.cancel_test`, `chalkline.guest_passes.issue`, `chalkline.guest_passes.redeem`, `chalkline.guest_passes.revoke`, `chalkline.sends.log`, `chalkline.sends.update`, `chalkline.competitions.register`, `chalkline.competitions.unregister`. Every write requires `expected_version` and `request_id`, so stale-version writes are rejected and retries are idempotent. Modify/cancel paths cover every core entity: membership freeze/unfreeze/cancel, certification test book/cancel, guest pass issue/redeem/revoke, send log/update, competition register/unregister. Missing-data behaviour: unknown IDs return `not_found`, redeeming an expired/revoked pass or booking a test with no places is refused, empty result sets return an empty list, and a missing optional note is reported as absent — no silent defaults. No operation requires credentials beyond the run's own access token.
- **State and lifecycle (required):** One Chalkline App instance holds one gym's records, loaded from a seed bundle through the public `env.load_seed` path; `app.json` declares the default seed `dataset/seeds/gym-001.json`, and `fixtures/minimal.json` is a separate smoke fixture. Pages and tools share one run state and one virtual clock: a change made through a tool is visible on the pages and vice versa. `fixtures/clock.json` sets the initial virtual now to `2026-11-15T09:00:00-08:00`, separating history from forward bookings. Per-entity states and transitions: membership `active → frozen → active`, `active/frozen → cancelled`; certification `booked → passed` (valid until expiry) / `failed`, `passed → expiring → expired` (derived from the virtual clock), `booked → cancelled`; guest pass `issued → redeemed`, `issued → revoked`, `issued → expired`; route `current → reset` (retired on reset), wall `open → closed → open`; send `logged → updated`; competition registration `registered → unregistered`. Pictures are static files under the App's own `web.root`/`web.public` (48 generated/licensed wall, route and gym images varied per view/record), outside the 64-asset cap. Documents are business fields on records (e.g. `member.waiver_asset_id`, `certification.certificate_asset_id`); the catalog sample is 24 assets total (12 waivers, 12 certificates) under 1 MiB decoded, within the 64-asset cap — Chalkline's own count and budget. State resets to the loaded seed (`reset_scope: app_instance`); no state is shared between instances.
- **Events and notifications (required):** Incoming events, each with the runtime envelope `{event_id, event_type, source, subject, time, data}`, each transition defined the same way (precondition, effect, exactly one Mail, retry with the same `event_id` returns the prior result and does not resend): `chalkline.route.reset` (payload `wall_id`, `reset_at`; effect: routes on the wall retired, new set current, members notified), `chalkline.wall.closed` (`wall_id`, `closed_at`, `reason`; effect: wall closed, affected members notified), `chalkline.certification.result` (`certification_id`, `member_id`, `result`; effect: certification passed/failed recorded, member notified). Promised notifications and their transitions: certification-expiring (certification enters the expiry window on the virtual clock), freeze-confirmed (membership `active → frozen`), guest-pass issued/redeemed (pass `issued`, then `issued → redeemed`), route-reset (above), competition-registration (registration created). Mail is pinned in `app.json.dependencies` and `contribution/contribution.json.dependencies.required_apps`, and every assembly carries Mail 1.3.0. Complete Mail wire message example (`urn:pale:email-message:2`, `event_type` `org.pale.mail.notification.v1`, `content.asset_ids` maxItems 0):

  ```json
  {"schema":"urn:pale:email-message:2","event_id":"evt-cert-expiring-001","event_type":"org.pale.mail.notification.v1","source":"chalkline","subject":"cert-001","time":"2026-11-15T09:00:00-08:00","data":{"channel":"email","recipient":{"kind":"person_ref","id":"member-001"},"source_object":{"app_id":"chalkline","account_id":"member-001","object_type":"certification","object_id":"cert-001"},"content":{"title":"Your Chalkline certification is expiring","body":{"format":"text/plain","text":"Your belay certification (cert-001) expires on 2026-12-15. Book a retest in Chalkline to keep climbing access."},"asset_ids":[]},"extensions":[]}}
  ```

## 4. Construction plan

| # | Deliverable | Verification | Effort |
| --- | --- | --- | --- |
| 1 | App package (`app.json` declaring default seed `dataset/seeds/gym-001.json`, `contribution/contribution.json` with six portable operations, clock via Infra `tools/list`, `reset_scope: app_instance`; `contribution/gui.json` declaring surface, audience and `state_connection` to the shared run state/clock; Mail 1.3.0 pinned in both dependency declarations) and GUI shell with five views on declared hash routes: `cl-membership`, `cl-certifications`, `cl-guest-passes`, `cl-routes`, `cl-competitions`. Five layout pairs against Movement Climbing + Fitness only, one URL per pair (host https://movementgyms.com/ plus the named page where the deep path is unverified — no invented deep URLs): `cl-membership` (membership page), `cl-certifications` (belay certification page), `cl-guest-passes` (guest pass page), `cl-routes` (routes/walls page), `cl-competitions` (competitions page). At least 3 of the 5 pairs must be scored for a run to count, each scored pair comparing at least 8 of 13 fact rows, both sides measured with `--shots`, reference captured full-page. Control sweep as its own deliverable. | Layout report under `evidence/layout/` (`reference.json`, `candidate.json`, `layout-compare.txt`, `report/`, README) stating pairs scored, fact rows per pair and pass/fail (pass mark 0.5); justified sign-in/purchase-only N/A pairs omitted from both lists with the reason recorded. Control sweep pass condition: every navigation item, link, tab, button, filter, sort, pagination control, dialog and form responds, no dead controls, console free of unhandled errors and unexpected failed requests, and reload, back/forward and direct route visits return the same page and state. | 6–7 person-days (GUI earlier in sequence) |
| 2 | Reference captures of Movement business pages (live page or authorized live-session MHTML, or manual capture recording who captured it, when, which page and what is masked; redacted before measurement) — not help or marketing pages. Pictures: 48 generated/licensed varied images static under `web.root`/`web.public` outside the asset cap; catalog document sample 24 assets under 1 MiB. | Evidence index linking each pair to its capture with the who/when/page/masked record; asset manifest showing 24 catalog assets and 48 static pictures. | 1 person-day |
| 3 | Synthetic dataset 2025-01-01 through 2026-12-31: 900 members, 700 certifications, 900 guest passes, 240 routes, 3,000 sends, 36 competitions, in per-gym seed bundles. One authoritative date field per source: certifications `issued_at`, guest passes `issued_at`, sends `logged_at`, routes `set_at`, competitions `starts_at`. Month distribution 2025-01..2026-12 per source, reported by month and source (about 29 certifications, 37 guest passes, 125 sends and 10 routes per month). Coverage reported as two labelled tables — per-bundle and union — judged on the per-bundle table; default seed `dataset/seeds/gym-001.json` named in `app.json`, `fixtures/minimal.json` smoke-only. Generation method: seeded deterministic generator with stated parameters (member join/freeze rates, certification pass rate and validity period, guest-pass issue/redeem rates, route grade/style mix and reset cadence, send grade distribution; dependent records postdate their dependencies). `fixtures/clock.json` initial virtual now `2026-11-15T09:00:00-08:00`. Timezone `America/Los_Angeles` throughout. | Coverage report with per-bundle and union tables by month and source on the authoritative date fields, counting only App-readable records from the seed files that actually load. | 2–2.5 person-days |
| 4 | Integrations: Mail 1.3.0 present in every assembly (pinned dependency); certification-expiring, freeze-confirmed, guest-pass, route-reset and competition notifications demonstrated as part of each workflow's expected outcome using the complete wire message in §3; Calendar/Contacts optional connections via `--with`. | Real dependency demonstration alongside business/MCP tests; exactly-once notification verified under retry. | 1.5–2 person-days |
| 5 | Validation/evidence: business/MCP tests per workflow including modify/cancel paths and missing-data behaviour; ordered workflow demonstrations; layout report and control-sweep result. | Test output and evidence index linking each claim to its capture, report or test. | 1.5–2 person-days |

Success and error examples, one per workflow:

| Workflow | Success | Error |
| --- | --- | --- |
| Membership freeze | Freeze confirmed for the stated window, confirmation Mail sent once, membership `frozen`. | Freeze overlapping an existing freeze/cancelled membership is refused, state unchanged. |
| Certification | Test booked, result recorded, certification valid until its expiry date. | Booking a full test session is refused; expired certification blocks guest-pass redemption. |
| Guest pass | Pass issued, then redeemed by the guest before expiry. | Redeeming a revoked/expired pass is refused; duplicate redeem retry is idempotent. |
| Route reset / sends | Wall reset retires old routes, new set current, members notified; sends logged against current routes. | Logging a send on a retired route/closed wall is refused. |

Milestones, dependencies and effort:

- **Sequence (GUI earlier):** (1) proposal approval; (2) App package skeleton, `contribution/gui.json`, hash-routing GUI shell wired to shared run state/clock; (3) business operations and events; (4) GUI views completed, control sweep; (5) dataset generator and coverage; (6) Mail integration; (7) reference captures, layout measurement and evidence.
- **Dependencies:** Movement demo/test access for reference captures (owner: Chen @Jerry391); Mail 1.3.0 pinned dependency present in every assembly.
- **Effort:** 12–14.5 person-days total (rows above sum to the total: min 6+1+2+1.5+1.5=12; max 7+1+2.5+2+2=14.5).
- **Scope boundary:** No real payments, retail, outdoor guiding or multi-gym instance. Resolved: certification expiry is derived from the virtual clock; guest-pass limits are per membership per month as stated in the generator parameters.
