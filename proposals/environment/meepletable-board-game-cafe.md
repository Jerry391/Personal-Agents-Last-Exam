# Environment Track proposal

**PR title format:** `[Environment Proposal] [<Domain>] <App or website name>`

Example: `[Environment Proposal] [Work & business] Google Calendar`

Copy this template to `proposals/environment/<slug>.md`. Keep the overview concise. The construction plan defines the scope, deliverables, quality checks and effort that reviewers will follow through implementation and merge in this same PR.

After design approval, use the [App contribution guide](../../docs/app-contribution.md) and [public Core / Messaging runtime](../../runtime/README.md) to reproduce local integration checks. For connections to existing Apps, consult their [business and receive contracts](../../docs/app-integrations.md) before implementing the sender.

Plan the [submission evidence](../../docs/submission-evidence.md): reference/implemented GUI screenshots and ordered workflow demonstrations when GUI is in scope; real dependency demonstrations alongside business/MCP tests; historical-data loading and date coverage. Completed evidence follows implementation, not initial proposal submission.

## 1. App and domains

- **Authors / GitHub handles (required):** Chen (Xiaojian Chen) — @Jerry391. No other author.
- **Reference app or website / URL (required):** Snakes & Lattes — https://www.snakesandlattes.com/
- **Primary domain (required):** Games & play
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

**✍️ Your answer (required):** MeepleTable is a resettable board game café portal for one café, modelled on Snakes & Lattes only (other café/library products are prior art, not reference products; where Snakes & Lattes has no equivalent screen, the gap is named rather than borrowed): browse the physical game library by player count, playing time and complexity; reserve a table for a group; hold a specific game copy; check in and extend a session; join a waitlist; and report missing pieces or damage. A group chooses a game that fits its size and available time, reserves a table that can seat it, and sees the game copy, table and session state change together. Every outcome a task is likely to grade is stored state with a receipt.

Why this is useful for personal-agent tasks: the correct action depends on coupled state the agent did not create — copy availability, table capacity, session end times, waitlist order, condition flags. It exercises constraint matching (players/time/complexity), holds with expiry, waitlist promotion, session extension conflicts, and exactly-once notification when a table becomes ready.

Related work, and why this is additional value rather than a duplicate (duplicate check performed 2026-12-04):

- PR #14, BoardGameGeek: a game database/collection site; no café tables, copy holds, sessions or waitlist.
- PR #33, TableReserve / restaurant booking: restaurant tables; no game library, copy condition or session play state.
- PR #51, Library catalog: book lending; no in-café play sessions, table capacity or game-copy incidents.
- PR #60 (board-game night task): a single task, not a maintained Environment App with seeded history and evidence.

## 3. Potential app connections

- **Internal personal apps (required):** Mail 1.3.0 (`examples/apps/mail`) — required and pinned, for reservation confirmation, table-ready, waitlist offer, session-ending and incident-recorded notifications. Every run assembly, registry load and Web Host assembly carries Mail 1.3.0, and a notification is part of each workflow's expected outcome. Calendar and Contacts are optional connections demonstrated with `--with` in integration checks only (session → Calendar event, group organiser → Contacts lookup); they are not pinned dependencies.
- **Other apps and websites (required):** None. MeepleTable requires only the shared runtime and its pinned Mail 1.3.0 dependency, which every assembly carries. No external service, account or network access is needed at run time.

### Integration details

- **Operations and access (required):** Public runtime 1.6.0, Core API 1.2.0, contribution revision 2. `contribution/contribution.json` declares the six portable operations plus clock access discovered via Infra `tools/list`, with `reset_scope: app_instance`. MCP tools, all under `meepletable.*`: reads `meepletable.games.list`, `meepletable.games.get`, `meepletable.tables.list`, `meepletable.reservations.list`, `meepletable.waitlist.list`, `meepletable.sessions.list`; writes `meepletable.reservations.create`, `meepletable.reservations.update`, `meepletable.reservations.cancel`, `meepletable.games.hold`, `meepletable.games.release_hold`, `meepletable.sessions.check_in`, `meepletable.sessions.extend`, `meepletable.sessions.end`, `meepletable.waitlist.join`, `meepletable.waitlist.leave`, `meepletable.incidents.report`, `meepletable.incidents.resolve`. Every write requires `expected_version` and `request_id`, so stale-version writes are rejected and retries are idempotent. Modify/cancel paths cover every core entity: reservation update/cancel, hold release, session extend/end, waitlist leave, incident resolve. Missing-data behaviour: unknown IDs return `not_found`, holding an unavailable copy or reserving a table too small for the group is refused, empty result sets return an empty list, and a missing optional condition note is reported as absent — no silent defaults. No operation requires credentials beyond the run's own access token.
- **State and lifecycle (required):** One MeepleTable App instance holds one café's records, loaded from a seed bundle through the public `env.load_seed` path; `app.json` declares the default seed `dataset/seeds/cafe-001.json`, and `fixtures/minimal.json` is a separate smoke fixture. Pages and tools share one run state and one virtual clock: a change made through a tool is visible on the pages and vice versa. `fixtures/clock.json` sets the initial virtual now to `2026-11-15T09:00:00-08:00`, separating history from forward reservations. Per-entity states and transitions: game copy `available → held → in_session → available`, `available/held → incident_flagged → available` (on resolve); table `free → reserved → occupied → free`; reservation `confirmed → checked_in → completed`, `confirmed → cancelled`, `confirmed → no_show`; waitlist entry `waiting → offered → seated`, `waiting/offered → left`, `offered → expired` (expiry derived from the virtual clock against the offer window); session `active → extended → active`, `active → ended`; incident `open → resolved`. Pictures are static files under the App's own `web.root`/`web.public` (60 generated/licensed game, café and table images varied per view/record), outside the 64-asset cap. Documents/box-art fields on records (e.g. `game.box_art_asset_id`) use a catalog sample of 24 assets total under 1 MiB decoded, within the 64-asset cap — MeepleTable's own count and budget. State resets to the loaded seed (`reset_scope: app_instance`); no state is shared between instances.
- **Events and notifications (required):** Incoming events, each with the runtime envelope `{event_id, event_type, source, subject, time, data}`, each transition defined the same way (precondition, effect, exactly one Mail, retry with the same `event_id` returns the prior result and does not resend): `meepletable.reservation.confirmed` (payload `reservation_id`, `table_id`, `starts_at`; effect: table reserved, group notified), `meepletable.table.ready` (`reservation_id`, `table_id`, `ready_at`; precondition: reservation confirmed and table free; effect: group notified to check in), `meepletable.waitlist.offered` (`waitlist_id`, `table_id`, `offer_expires_at`; effect: entry offered, group notified), `meepletable.session.ending` (`session_id`, `ends_at`; effect: group notified before the session end), `meepletable.incident.recorded` (`incident_id`, `game_copy_id`, `kind`; effect: copy flagged, staff/group notified). Mail is pinned in `app.json.dependencies` and `contribution/contribution.json.dependencies.required_apps`, and every assembly carries Mail 1.3.0. Complete Mail wire message example (`urn:pale:email-message:2`, `event_type` `org.pale.mail.notification.v1`, `content.asset_ids` maxItems 0):

  ```json
  {"schema":"urn:pale:email-message:2","event_id":"evt-table-ready-001","event_type":"org.pale.mail.notification.v1","source":"meepletable","subject":"reservation-001","time":"2026-11-15T09:00:00-08:00","data":{"channel":"email","recipient":{"kind":"person_ref","id":"group-001"},"source_object":{"app_id":"meepletable","account_id":"group-001","object_type":"table_reservation","object_id":"reservation-001"},"content":{"title":"Your MeepleTable table is ready","body":{"format":"text/plain","text":"Table T-04 is ready for reservation reservation-001. Please check in at the café counter."},"asset_ids":[]},"extensions":[]}}
  ```

## 4. Construction plan

| # | Deliverable | Verification | Effort |
| --- | --- | --- | --- |
| 1 | App package (`app.json` declaring default seed `dataset/seeds/cafe-001.json`, `contribution/contribution.json` with six portable operations, clock via Infra `tools/list`, `reset_scope: app_instance`; `contribution/gui.json` declaring surface, audience and `state_connection` to the shared run state/clock; Mail 1.3.0 pinned in both dependency declarations) and GUI shell with five views on declared hash routes: `mt-game-library`, `mt-game-detail`, `mt-reserve-table`, `mt-waitlist`, `mt-session`. Five layout pairs against Snakes & Lattes only, one URL per pair (host https://www.snakesandlattes.com/ plus the named page where the deep path is unverified — no invented deep URLs): `mt-game-library` (game library page), `mt-game-detail` (game detail page), `mt-reserve-table` (reservations page), `mt-waitlist` (waitlist page), `mt-session` (in-café session page). At least 3 of the 5 pairs must be scored for a run to count, each scored pair comparing at least 8 of 13 fact rows, both sides measured with `--shots`, reference captured full-page. Control sweep as its own deliverable. | Layout report under `evidence/layout/` (`reference.json`, `candidate.json`, `layout-compare.txt`, `report/`, README) stating pairs scored, fact rows per pair and pass/fail (pass mark 0.5); justified sign-in/purchase-only N/A pairs omitted from both lists with the reason recorded. Control sweep pass condition: every navigation item, link, tab, button, filter, sort, pagination control, dialog and form responds, no dead controls, console free of unhandled errors and unexpected failed requests, and reload, back/forward and direct route visits return the same page and state. | 6–7 person-days (GUI earlier in sequence) |
| 2 | Reference captures of Snakes & Lattes business pages (live page or authorized live-session MHTML, or manual capture recording who captured it, when, which page and what is masked; redacted before measurement) — not help or marketing pages. Pictures: 60 generated/licensed varied images static under `web.root`/`web.public` outside the asset cap; catalog document/box-art sample 24 assets under 1 MiB. | Evidence index linking each pair to its capture with the who/when/page/masked record; asset manifest showing 24 catalog assets and 60 static pictures. | 1 person-day |
| 3 | Synthetic dataset 2025-01-01 through 2026-12-31: 300 game titles, 600 copies, 40 tables, 4,800 reservations, 3,900 sessions, 700 waitlist entries, 240 incidents, in per-café seed bundles. One authoritative date field per source: reservations `starts_at`, sessions `checked_in_at`, waitlist `joined_at`, incidents `reported_at`, games `acquired_at`. Month distribution 2025-01..2026-12 per source, reported by month and source (about 200 reservations, 162 sessions, 29 waitlist entries and 10 incidents per month, with weekend/evening weighting). Coverage reported as two labelled tables — per-bundle and union — judged on the per-bundle table; default seed `dataset/seeds/cafe-001.json` named in `app.json`, `fixtures/minimal.json` smoke-only. Generation method: seeded deterministic generator with stated parameters (title player-count/time/complexity mix, copies per title, group-size distribution, session-length distribution, waitlist join/offer rates, incident rate; dependent records postdate their dependencies). `fixtures/clock.json` initial virtual now `2026-11-15T09:00:00-08:00`. Timezone `America/Los_Angeles` throughout. | Coverage report with per-bundle and union tables by month and source on the authoritative date fields, counting only App-readable records from the seed files that actually load. | 2–2.5 person-days |
| 4 | Integrations: Mail 1.3.0 present in every assembly (pinned dependency); reservation-confirmed, table-ready, waitlist-offered, session-ending and incident-recorded notifications demonstrated as part of each workflow's expected outcome using the complete wire message in §3; Calendar/Contacts optional connections via `--with`. | Real dependency demonstration alongside business/MCP tests; exactly-once notification verified under retry. | 1.5–2 person-days |
| 5 | Validation/evidence: business/MCP tests per workflow including modify/cancel paths and missing-data behaviour; ordered workflow demonstrations; layout report and control-sweep result. | Test output and evidence index linking each claim to its capture, report or test. | 1.5–2 person-days |

Success and error examples, one per workflow:

| Workflow | Success | Error |
| --- | --- | --- |
| Reserve table / hold game | Table that seats the group reserved and a fitting copy held; confirmation Mail sent once. | Table too small or copy unavailable is refused with state unchanged. |
| Check in / extend session | Check-in starts the session; extension succeeds when the table is free afterwards. | Extension conflicting with the next reservation is refused; original end time stands. |
| Waitlist | Entry offered a freed table, seated on acceptance before offer expiry. | Offer expires on the virtual clock; next entry is offered instead. |
| Incident report | Missing-pieces report flags the copy and records the incident; resolve returns it to available. | Report for an unknown copy returns `not_found`; duplicate report retry is idempotent. |

Milestones, dependencies and effort:

- **Sequence (GUI earlier):** (1) proposal approval; (2) App package skeleton, `contribution/gui.json`, hash-routing GUI shell wired to shared run state/clock; (3) business operations and events; (4) GUI views completed, control sweep; (5) dataset generator and coverage; (6) Mail integration; (7) reference captures, layout measurement and evidence.
- **Dependencies:** Snakes & Lattes demo/test access for reference captures (owner: Chen @Jerry391); Mail 1.3.0 pinned dependency present in every assembly.
- **Effort:** 12–14.5 person-days total (rows above sum to the total: min 6+1+2+1.5+1.5=12; max 7+1+2.5+2+2=14.5).
- **Scope boundary:** No real payments, food/drink ordering, retail sales or multi-café instance. Resolved: game substitution is chosen by the agent from available fitting copies; waitlist offer expiry is derived from the virtual clock against the offer window.
