'use strict';
const test = require('node:test'), assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const plugin = require('../plugin.cjs');
function fixture() {
  let data = structuredClone(require('../fixtures/minimal.json'));
  const ctx = { app_id: 'vowplan', virtual_now: require('../fixtures/clock.json').initial_time,
    binding: structuredClone(require('../fixtures/binding.json')) };
  plugin.validateSeed(ctx, data);
  return { ctx, get data() { return structuredClone(data); },
    call(n, a = {}) { const before = structuredClone(data);
      try { const o = plugin.handleTool(ctx, structuredClone(data), n, a);
        plugin.validateSeed(ctx, o.data); data = o.data; return o.result; }
      catch (e) { data = before; throw e; } },
    event(e) { const before = structuredClone(data);
      try { const o = plugin.applyEvent(ctx, structuredClone(data), e);
        plugin.validateSeed(ctx, o); data = o; ctx.virtual_now = e.at; return o; }
      catch (err) { data = before; throw err; } } };
}
// The attestation only the GUI confirm control sends, acknowledging exact terms.
const confirm = pc => ({ source: 'vp-confirm-control', confirmed: true,
  acknowledged_amount_cents: pc.amount_cents, acknowledged_date: pc.terms.date });
const bookArgs = pc => ({ prepared_confirmation_id: pc.id,
  prepared_confirmation_version: pc.version, user_confirmation: confirm(pc) });

test('venue hold, prepare, confirm-book; agent-only/stale/mismatched refused', () => {
  const f = fixture();
  assert.throws(() => f.call('vowplan.venues.book', { venue_id: 'venue-001' }),
    /explicit user confirmation/);
  f.call('vowplan.venues.hold', { venue_id: 'venue-001', request_id: 'h1' });
  assert.equal(f.data.venues[0].status, 'held');
  const pc = f.call('vowplan.venues.prepare_confirmation', { venue_id: 'venue-001' }).item;
  assert.equal(f.data.venues[0].status, 'prepared_confirmation');
  assert.equal(f.data.venues[0].prepared_terms.amount_cents, pc.amount_cents);
  // Agent path: prepared ID + version alone must not book.
  assert.throws(() => f.call('vowplan.venues.book',
    { prepared_confirmation_id: pc.id, prepared_confirmation_version: pc.version }),
    /did not come from it/);
  assert.equal(f.data.venues[0].status, 'prepared_confirmation');
  assert.equal(f.data.bookings.length, 0);
  // Wrong acknowledged terms must not book either.
  assert.throws(() => f.call('vowplan.venues.book', { ...bookArgs(pc),
    user_confirmation: { ...confirm(pc), acknowledged_amount_cents: 1 } }), /do not match/);
  assert.throws(() => f.call('vowplan.venues.book',
    { ...bookArgs(pc), prepared_confirmation_version: 99 }), /stale or mismatched/);
  assert.throws(() => f.call('vowplan.vendors.book', bookArgs(pc)), /does not match/);
  const booking = f.call('vowplan.venues.book', bookArgs(pc)).item;
  assert.equal(booking.status, 'booked');
  assert.equal(f.data.venues[0].status, 'booked');
  assert.equal(f.data.budget_items.filter(b => b.status === 'committed').length, 1);
  const msg = f.data.notifications.at(-1).message;
  assert.equal(msg.source, 'urn:pale:app:vowplan:account:couple-001');
  assert.equal(msg.dataschema, 'urn:pale:email-payload:1');
  assert.equal(msg.data.channel, 'channel.email');
  assert.equal(msg.data.recipient.id, 'person-couple-001');
  assert.ok(!/booking-\d|venue-\d|Synthetic/.test(msg.data.content.body.text),
    'Mail body shows no internal id or environment wording: ' + msg.data.content.body.text);
  assert.throws(() => f.call('vowplan.venues.book', bookArgs(pc)), /no longer current/);
});

test('superseded preparation cannot book; vendor cancel releases budget + timeline', () => {
  const f = fixture();
  const pc1 = f.call('vowplan.vendors.prepare_confirmation', { vendor_id: 'vendor-001' }).item;
  const pc2 = f.call('vowplan.vendors.prepare_confirmation', { vendor_id: 'vendor-001' }).item;
  assert.throws(() => f.call('vowplan.vendors.book', bookArgs(pc1)), /no longer current/);
  f.call('vowplan.vendors.book', bookArgs(pc2));
  assert.equal(f.data.vendors[0].status, 'booked');
  f.call('vowplan.vendors.cancel', { vendor_id: 'vendor-001' });
  assert.equal(f.data.vendors[0].status, 'cancelled');
  assert.equal(f.data.budget_items.find(b => b.booking_id).status, 'released');
  const linked = f.data.timeline_items.filter(t => t.vendor_id === 'vendor-001');
  assert.ok(linked.length && linked.every(t => t.status === 'needs_review'));
});

test('vendor cancellation event: budget released, linked timeline, one Mail, retry-safe', () => {
  const f = fixture();
  const pc = f.call('vowplan.vendors.prepare_confirmation', { vendor_id: 'vendor-001' }).item;
  f.call('vowplan.vendors.book', bookArgs(pc));
  const ev = { event_id: 'vc1', at: '2026-11-20T09:00:00-08:00',
    operation: 'vowplan.vendor.cancelled',
    payload: { vendor_id: 'vendor-001', wedding_id: 'wedding-001', reason: 'unavailable' } };
  f.event(ev);
  assert.equal(f.data.bookings[0].status, 'cancelled');
  assert.equal(f.data.timeline_items[0].status, 'needs_review');
  assert.equal(f.data.timeline_items[0].vendor_id, 'vendor-001');
  assert.equal(f.data.notifications.filter(n => n.dedup_key.startsWith('vc1')).length, 1);
  const text = f.data.notifications.at(-1).message.data.content.body.text;
  assert.ok(!/vendor-\d|Synthetic/.test(text), text);
  assert.throws(() => f.event(ev), /precondition/);
  assert.equal(f.data.notifications.filter(n => n.dedup_key.startsWith('vc1')).length, 1);
});

test('hold expiry event and RSVP deadline event', () => {
  const f = fixture();
  f.call('vowplan.venues.hold', { venue_id: 'venue-001' });
  f.event({ event_id: 'hx1', at: '2026-11-22T09:00:00-08:00', operation: 'vowplan.venue.hold_expired',
    payload: { venue_id: 'venue-001', wedding_id: 'wedding-001', expired_at: '2026-11-22T09:00:00-08:00' } });
  assert.equal(f.data.venues[0].status, 'available');
  f.event({ event_id: 'rd1', at: '2026-11-23T09:00:00-08:00', operation: 'vowplan.rsvp.deadline',
    payload: { wedding_id: 'wedding-001', deadline: '2026-12-01' } });
  const reminders = f.data.notifications.filter(n => n.dedup_key.startsWith('rd1'));
  assert.equal(reminders.length, 1);
  assert.equal(reminders[0].recipient_person_id, 'person-guest-001');
  f.event({ event_id: 'rd1', at: '2026-11-23T09:00:00-08:00', operation: 'vowplan.rsvp.deadline',
    payload: { wedding_id: 'wedding-001', deadline: '2026-12-01' } });
  assert.equal(f.data.notifications.filter(n => n.dedup_key.startsWith('rd1')).length, 1);
});

test('guest invite/update/rsvp/remove and budget update', () => {
  const f = fixture();
  const g = f.call('vowplan.guests.invite', { name: 'Marcus Webb', person_id: 'person-guest-002' }).id;
  f.call('vowplan.guests.update', { guest_id: g, dietary_needs: 'vegan' });
  f.call('vowplan.guests.rsvp', { guest_id: g, rsvp_status: 'attending', dietary_needs: 'vegan' });
  assert.equal(f.data.guests.find(x => x.id === g).status, 'rsvp_attending');
  f.call('vowplan.guests.remove', { guest_id: g });
  assert.throws(() => f.call('vowplan.guests.rsvp', { guest_id: g, rsvp_status: 'declined' }), /removed/);
  assert.throws(() => f.call('vowplan.guests.rsvp', { guest_id: 'guest-999', rsvp_status: 'declined' }),
    /does not exist/);
  const b = f.data.budget_items[0];
  assert.throws(() => f.call('vowplan.budget.update',
    { budget_item_id: b.id, record_version: 99, status: 'committed' }), /Stale/);
  f.call('vowplan.budget.update',
    { budget_item_id: b.id, status: 'committed', committed_cents: 600000 });
  assert.equal(f.call('vowplan.budget.list', {}).items[0].overrun, true);
});

test('tools declare expected_version as {epoch, revision}; book requires confirmation', () => {
  const tools = require('../tools.json');
  assert.equal(tools.length, 17);
  for (const t of tools.filter(t => !t.read_only)) {
    const ev = t.inputSchema.properties.expected_version;
    assert.equal(ev.type, 'object', t.name);
    assert.deepEqual(Object.keys(ev.properties).sort(), ['epoch', 'revision'], t.name);
    assert.ok(t.inputSchema.required.includes('expected_version'), t.name);
    assert.ok(t.inputSchema.required.includes('request_id'), t.name);
  }
  for (const name of ['vowplan.venues.book', 'vowplan.vendors.book']) {
    const t = tools.find(x => x.name === name);
    assert.ok(t.inputSchema.required.includes('user_confirmation'), name);
  }
});

test('dataset: real anchors, realistic names, wedding-relative dates, pictures', () => {
  const manifest = require('../dataset/manifest.json');
  assert.equal(manifest.couples, 20);
  assert.ok(manifest.guests_total >= 1040 && manifest.guests_total <= 1280);
  assert.ok(manifest.rsvps_total >= 630 && manifest.rsvps_total <= 910);
  const shortlists = new Set();
  for (let b = 1; b <= 20; b++) {
    const seed = require('../dataset/seeds/wedding-' + String(b).padStart(3, '0') + '.json');
    assert.equal(seed.venues.filter(v => v.provenance === 'mixed').length, 8);
    assert.equal(seed.vendors.filter(v => v.provenance === 'mixed').length, 18);
    shortlists.add(seed.venues.map(v => v.name).sort().join('|'));
    const wdate = Date.parse(seed.weddings[0].wedding_date);
    for (const r of [...seed.venues, ...seed.vendors]) {
      assert.ok(!/Synthetic/.test(r.name), r.name);
      if (r.provenance === 'mixed') {
        assert.match(r.source_url, /^https:\/\/www\.zola\.com\/wedding-vendors\//);
        assert.ok(r.collected_at && r.real_fields.length, r.name);
      } else assert.equal(r.source_url, null, r.name);
      assert.equal(Boolean(r.booked_at), r.status === 'booked',
        r.name + ' status ' + r.status + ' booked_at ' + r.booked_at);
      if (r.booked_at) {
        const monthsBefore = (wdate - Date.parse(r.booked_at)) / 864e5 / 30.44;
        assert.ok(monthsBefore >= 5 && monthsBefore <= 16, r.name + ' booked ' + monthsBefore);
      }
    }
    for (const g of seed.guests) {
      assert.ok(!/Synthetic/.test(g.name), g.name);
      if (g.rsvp_at) {
        const daysBefore = (wdate - Date.parse(g.rsvp_at)) / 864e5;
        assert.ok(daysBefore >= 0 && daysBefore <= 183, g.name + ' rsvp ' + daysBefore);
      }
    }
    for (const t of seed.timeline_items)
      if (t.vendor_id) assert.ok(seed.vendors.some(v => v.id === t.vendor_id));
  }
  assert.equal(shortlists.size, 20, 'venue shortlists differ per bundle');
  const pics = require('../gui/pictures/manifest.json');
  assert.equal(pics.count, 48);
  for (const p of pics.pictures) {
    assert.ok(p.source_url && p.license && p.collected_at && p.route, p.slot);
    assert.ok(fs.existsSync(path.join(__dirname, '../gui/pictures', p.file)), p.file);
  }
  const contracts = fs.readdirSync(path.join(__dirname, '../assets')).filter(f => f.endsWith('.pdf'));
  assert.equal(contracts.length, 24);
  for (const f of contracts)
    assert.ok(fs.statSync(path.join(__dirname, '../assets', f)).size > 1000, f);
});

test('GUI shell: same-origin assets, shared client, five labelled views', () => {
  const html = fs.readFileSync(path.join(__dirname, '../gui/index.html'), 'utf8');
  assert.ok(html.includes('/shared/style.css') && html.includes('/style.css'));
  assert.ok(html.includes('src="/app.js"'));
  assert.ok(!html.includes('<style'), 'no inline style (CSP)');
  const app = fs.readFileSync(path.join(__dirname, '../gui/src/app.js'), 'utf8');
  assert.ok(app.includes("from '/shared/client.js'"));
  assert.ok(app.includes('vp-confirm-control'));
  const gui = require('../contribution/gui.json');
  const web = gui.extensions[0].data;
  assert.equal(web.root, 'gui');
  assert.equal(web.style, 'gui/style.css');
  assert.deepEqual(gui.routes.map(r => r.route_id),
    ['vp-venue-list', 'vp-vendor-list', 'vp-guest-list', 'vp-budget', 'vp-rsvp']);
});
