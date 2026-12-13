# GUI

Five hash views: `mt-game-library`, `mt-game-detail/<slug>`,
`mt-reserve-table`, `mt-waitlist`, `mt-session`, modelled on the Snakes &
Lattes library and booking pages (yellow top bar, complexity pills,
Category/A-Z/Search tabs, striped game rows with real box-art thumbnails,
centred "Make a Reservation" two-column booking layout).

Serving: `contribution/gui.json` declares `pale.web` with `root: "gui"`,
`public: "gui/public"`, `page: "gui/index.html"`, `controller: "gui/src/app.js"`,
`style: "gui/style.css"`. The shared Web Host therefore serves the page at `/`,
the controller at `/app.js` (its `./src/view.js` import resolves same-origin),
the stylesheet at `/style.css`, and pictures/catalog at `/pictures/...` and
`/catalog.json`. No inline CSS/JS (host CSP is `style-src 'self';
script-src 'self'`). The controller uses the host bridge: access token from
`#access=...`, `POST /session`, then `POST /api/call` with `X-Pale-CSRF`,
tracking state `version` for writes (`expected_version` + `request_id`).

Behaviour: library filters (players, max playing time, complexity, category,
letter, title search) call `meepletable.games.list`; the detail view calls
`meepletable.games.get`; writes cover reserve, hold a copy, check in, extend
and end session, waitlist join/leave, and incident report. Record and route
ids are never rendered as visible text. Verified by
`scripts/control-sweep.py` (34/34, `evidence/validation/`).
