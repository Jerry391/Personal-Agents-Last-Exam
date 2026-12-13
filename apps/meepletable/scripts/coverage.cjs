'use strict';
// Coverage by month and source for the delivered seed bundle, with the real share
// of each record kind. One bundle is delivered, so the per-bundle table and the
// union table are the same numbers, labelled as such.
// Authoritative date fields: games acquired_at, reservations starts_at,
// sessions checked_in_at, waitlist joined_at, incidents reported_at.
// Time zone America/Los_Angeles (timestamps carry their local offset).
const seed = require('../dataset/seeds/cafe-001.json');
const fields = { games: 'acquired_at', reservations: 'starts_at', sessions: 'checked_in_at', waitlist: 'joined_at', incidents: 'reported_at' };
const months = [];
for (let i = 0; i < 24; i++) months.push(`${2025 + Math.floor(i / 12)}-${String(i % 12 + 1).padStart(2, '0')}`);
function table() {
  const out = {};
  for (const [coll, field] of Object.entries(fields)) {
    out[coll] = {};
    for (const month of months) {
      const rows = seed[coll].filter(r => String(r[field]).startsWith(month));
      const real = rows.filter(r => r.provenance === 'real').length;
      out[coll][month] = { total: rows.length, real, synthetic: rows.length - real,
        real_share: rows.length ? Math.round(1000 * real / rows.length) / 10 : 0 };
    }
  }
  return out;
}
const counts = {}, totals = {};
for (const coll of ['games', 'copies', 'tables', 'groups', 'reservations', 'sessions', 'waitlist', 'incidents']) {
  counts[coll] = seed[coll].length;
  const real = seed[coll].filter(r => r.provenance === 'real').length;
  totals[coll] = { total: seed[coll].length, real, synthetic: seed[coll].length - real,
    real_share: seed[coll].length ? Math.round(1000 * real / seed[coll].length) / 10 : 0 };
}
const all = Object.values(totals).reduce((a, t) => ({ total: a.total + t.total, real: a.real + t.real }), { total: 0, real: 0 });
console.log(JSON.stringify({
  bundle: 'dataset/seeds/cafe-001.json', timezone: 'America/Los_Angeles',
  authoritative_date_fields: fields, counts, totals_by_kind: totals,
  overall: { ...all, real_share: Math.round(1000 * all.real / all.total) / 10 },
  per_bundle_monthly: table(),
  union_monthly: table(),
  note: 'One delivered bundle, so per-bundle and union are identical. Games are real public ' +
    'library records; copies/tables/groups/reservations/sessions/waitlist/incidents are ' +
    'fabricated private cafe records (guest and booking records are not published).'
}, null, 2));
