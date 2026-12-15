# GUI

Five hash views: `mt-game-library`, `mt-game-detail/<slug>`,
`mt-reserve-table`, `mt-waitlist`, `mt-session`, modelled on the Snakes &
Lattes library and booking pages (yellow top bar, complexity pills,
Category/A-Z/Search tabs, striped game rows (no game pictures: box art
carried no open licence and was removed, with no drawn placeholder),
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
`meepletable.games.get` (an unknown game link shows a not-found page);
writes cover reserve, change and cancel a reservation, hold and release a
copy, check in, extend and end session, waitlist join/leave, and incident
report (description required). Upcoming lists only bookings that have not
ended, Ready-to-check-in only bookings in their check-in window, and dates
outside the café clock's year show the year. Layout fits 390 px with no
sideways scroll. Only the user's
own group's reservations, waitlist entries and sessions have action buttons
(other groups are read-only, and the backend refuses writes to them);
check-in opens 30 minutes before the booking and the session clock starts
at the booked time; form values survive a refused request; statuses and
complexity are shown as labels ("Medium", "Available", "On hold",
"Confirmed", "Waiting"); the footer "New arrivals" link opens the New
Arrivals sort. Record and route ids are never rendered as visible text.
Verified by `scripts/control-sweep.py` (`evidence/validation/`).
