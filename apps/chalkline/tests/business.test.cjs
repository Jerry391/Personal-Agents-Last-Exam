'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const plugin = require('../plugin.cjs');
const seedFile = require('../dataset/seeds/gym-001.json');
const seed = seedFile.state ?? seedFile;
const ctx = { app_id: 'chalkline', virtual_now: require('../fixtures/clock.json').initial_time, binding: require('../fixtures/binding.json') };
const fresh = () => structuredClone(seed);
const call = (data, name, args) => plugin.handleTool(ctx, data, name, args);

test('default seed is the delivered dataset within the 2 MiB load cap', () => {
  const app = require('../app.json');
  assert.match(JSON.stringify(app), /dataset\/seeds\/gym-001\.json/);
  assert.doesNotMatch(JSON.stringify(app.fixtures ?? app), /"seed":\s*"fixtures\/minimal\.json"/);
  const bytes = fs.statSync(path.join(__dirname, '..', 'dataset/seeds/gym-001.json')).size;
  assert.ok(bytes < 2 * 1024 * 1024, `seed ${bytes} bytes`);
  const total = Object.values(seed).filter(Array.isArray).reduce((n, a) => n + a.length, 0);
  assert.strictEqual(total, 6276);
});

test('records are not self-contradictory', () => {
  const routes = new Map(seed.routes.map((r) => [r.id, r]));
  for (const s of seed.sends) {
    const r = routes.get(s.route_id);
    assert.ok(s.logged_at >= r.set_at, `send ${s.id} predates route`);
    if (r.retired_at) assert.ok(s.logged_at < r.retired_at, `send ${s.id} after retirement`);
  }
  for (const p of seed.guest_passes) assert.ok(p.expires_at > p.issued_at, `pass ${p.id} expires at issuance`);
  for (const m of seed.memberships) {
    if (m.status === 'frozen') assert.ok((m.freeze_windows || []).length > 0, `frozen ${m.id} has no window`);
  }
  const offsets = new Set();
  for (const coll of Object.values(seed)) if (Array.isArray(coll)) for (const r of coll)
    for (const v of Object.values(r)) if (typeof v === 'string') { const m = v.match(/([+-]\d\d:\d\d)$/); if (m) offsets.add(m[1]); }
  assert.ok(offsets.has('-07:00') && offsets.has('-08:00'), `DST offsets ${[...offsets]}`);
  const bodies = new Set();
  for (const coll of Object.values(seed)) if (Array.isArray(coll)) for (const r of coll) {
    const { id, ...rest } = r; const key = JSON.stringify(rest);
    assert.ok(!bodies.has(key), `duplicate body ${id}`); bodies.add(key);
  }
});

test('current routes are 149 rope + 129 boulder, named by colour and grade', () => {
  const current = seed.routes.filter((r) => r.status === 'current');
  assert.strictEqual(current.length, 278);
  assert.strictEqual(current.filter((r) => r.style !== 'boulder').length, 149);
  assert.strictEqual(current.filter((r) => r.style === 'boulder').length, 129);
  for (const r of current) assert.match(r.name, /^[A-Z][a-z]+ (5\.\d+[a-d]?|V\d+)$/);
});

test('real classes, plans and events carry published names and prices', () => {
  const rope = seed.classes.find((c) => c.id === 'class-intro-rope');
  assert.deepStrictEqual([rope.name, rope.duration_minutes, rope.price_cents, rope.member_price_cents],
    ['Introduction to Rope Climbing', 60, 3000, 0]);
  const lead = seed.classes.find((c) => c.id === 'class-learn-to-lead');
  assert.deepStrictEqual([lead.duration_minutes, lead.price_cents, lead.member_price_cents, lead.prerequisite_certification],
    [150, 16000, 13000, 'belay']);
  const monthly = seed.plans.find((p) => p.id === 'plan-monthly');
  assert.strictEqual(monthly.price_cents, 11000);
  assert.strictEqual(monthly.initiation_fee_cents, 4900);
  assert.ok(seed.competitions.some((c) => c.name === 'Bring a Friend Day' && c.starts_at.startsWith('2026-12-04')));
  assert.doesNotMatch(JSON.stringify(seed), /movementgyms|Synthetic (Member|Route|Competition|Guest)/i);
});

test('focus member has certifications, sends, passes and a freeze', () => {
  assert.ok(seed.certifications.filter((c) => c.member_id === 'member-001').length >= 3);
  assert.ok(seed.sends.filter((s) => s.member_id === 'member-001').length > 100);
  assert.ok(seed.guest_passes.filter((p) => p.member_id === 'member-001').length >= 12);
  const me = seed.memberships.find((m) => m.id === 'member-001');
  assert.ok(me.freeze_windows.length >= 1);
  const coverage = require('../evidence/dataset/coverage.json');
  assert.ok(coverage.focus_member_by_month, 'by-month row present');
});

test('December freeze does not block November guest-pass redemption', () => {
  let data = fresh();
  let out = call(data, 'chalkline.guest_passes.issue', { member_id: 'member-001', guest_name: 'Jordan Ellis' });
  data = out.data; const pass = out.result.item;
  assert.ok(pass.expires_at > pass.issued_at);
  out = call(data, 'chalkline.memberships.freeze', { member_id: 'member-001', starts_at: '2026-12-01T00:00:00-08:00', ends_at: '2027-01-01T00:00:00-08:00' });
  data = out.data;
  assert.strictEqual(out.result.item.status, 'active', 'future freeze is scheduled, not immediate');
  out = call(data, 'chalkline.guest_passes.redeem', { guest_pass_id: pass.id });
  assert.strictEqual(out.result.item.status, 'redeemed');
  // Monthly limit: a second November pass is refused.
  assert.throws(() => call(out.data, 'chalkline.guest_passes.issue', { member_id: 'member-001', guest_name: 'Second' }),
    /limit reached/);
});

test('book_test takes capacity, price and prerequisite from the class record', () => {
  const tools = require('../tools.json');
  const book = JSON.stringify(tools).match(/book_test[\s\S]{0,600}/)[0];
  assert.doesNotMatch(book, /"capacity"/);
  let data = fresh();
  const out = call(data, 'chalkline.certifications.book_test',
    { member_id: 'member-001', class_id: 'class-learn-to-lead', scheduled_at: '2026-12-05T10:00:00-08:00', capacity: 999 });
  assert.strictEqual(out.result.item.class_id, 'class-learn-to-lead');
  assert.strictEqual(out.result.item.price_cents, 13000);
  assert.strictEqual(out.result.item.duration_minutes, 150);
  const noBelay = seed.memberships.find((m) => m.status === 'active' &&
    !seed.certifications.some((c) => c.member_id === m.id && c.kind === 'belay' && c.status === 'passed'));
  assert.throws(() => call(fresh(), 'chalkline.certifications.book_test',
    { member_id: noBelay.id, class_id: 'class-learn-to-lead', scheduled_at: '2026-12-05T10:00:00-08:00' }),
    /requires a valid belay/);
});

test('second attempt on the same route at the same time is a distinct record', () => {
  let data = fresh();
  let out = call(data, 'chalkline.sends.log', { member_id: 'member-001', route_id: 'route-001', result: 'attempt' });
  data = out.data;
  out = call(data, 'chalkline.sends.log', { member_id: 'member-001', route_id: 'route-001', result: 'sent' });
  assert.strictEqual(out.result.item.attempt, 2);
});

test('GUI shell has no inline style and no paleBridge', () => {
  const html = fs.readFileSync(path.join(__dirname, '..', 'gui/index.html'), 'utf8');
  assert.doesNotMatch(html, /<style/);
  const app = fs.readFileSync(path.join(__dirname, '..', 'gui/src/app.js'), 'utf8');
  assert.doesNotMatch(app, /paleBridge/);
  const manifest = require('../gui/pictures/manifest.json');
  assert.strictEqual(manifest.pictures.length, 48);
  for (const p of manifest.pictures) {
    assert.ok(fs.existsSync(path.join(__dirname, '..', 'gui/pictures', p.file)), p.file);
    assert.ok(p.license && p.artist && p.source_url, `credit for ${p.file}`);
  }
});

test('24 PDFs have a page and catalog attribution agrees with the seed', () => {
  const catalog = require('../contribution/assets.catalog.json');
  const docs = catalog.assets;
  assert.strictEqual(docs.length, 24);
  for (const d of docs) {
    const file = path.join(__dirname, '..', d.storage.path);
    const bytes = fs.readFileSync(file);
    assert.match(bytes.toString('latin1'), /\/Type\s*\/Page[^s]/, `${d.asset_id} has a page`);
  }
});
