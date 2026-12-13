# VowPlan GUI

Shared Web Host GUI: `index.html` loads same-origin `/style.css` (plus
`/shared/style.css`) and module `/app.js`; `contribution/gui.json` declares
`web.root: "gui"`, the picture manifest and its slots. `src/app.js` imports
`el` from `/shared/client.js` and view helpers from `/src/view.js`; writes
carry `expected_version: {epoch, revision}` and a unique `request_id`.

Five hash-routed views with human labels and no internal ids shown:
Venues (`vp-venue-list`), Vendors (`vp-vendor-list`), Guests
(`vp-guest-list`), Budget (`vp-budget`), RSVP (`vp-rsvp`, its own view with
reply stats, dietary summary, deadline and pending-reply controls).
Venue/vendor cards show picture, status, location, rating/reviews, starting
price (per-person where Zola states it), capacity and hold expiry.
Prepared terms appear on the card; the Confirm booking button stays
disabled until the user checks acknowledgement of the exact amount and
date, and only that control sends `*.book` with the `user_confirmation`
attestation.
