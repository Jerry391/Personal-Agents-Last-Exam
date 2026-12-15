// Pure presentation helpers shared by the controller and the unit tests.
// All record text is escaped before it reaches innerHTML; record ids are
// never rendered as visible text.
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
export const slugify = s => String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const VIEWS = ['mt-game-library', 'mt-game-detail', 'mt-reserve-table', 'mt-waitlist', 'mt-session'];
const BADGE = { light: ['E', 'badge-easy', 'Easy'], medium: ['M', 'badge-medium', 'Medium'], heavy: ['H', 'badge-hard', 'Hard'] };
export function complexityBadge(complexity) {
  const b = BADGE[complexity] || BADGE.light;
  return `<span class="badge ${b[1]}" title="${b[2]}">${b[0]}</span>`;
}
export function playersText(g) {
  if (g.min_players === g.max_players) return g.min_players === 1 ? '1 player' : `${g.min_players} players`;
  return `${g.min_players}–${g.max_players} players`;
}
export const playerCountText = n => (Number(n) === 1 ? '1 player' : `${n} players`);
const COMPLEXITY_LABELS = { light: 'Easy', medium: 'Medium', heavy: 'Hard' };
export const complexityLabel = c => COMPLEXITY_LABELS[c] || String(c || '');
const STATUS_LABELS = {
  available: 'Available', held: 'On hold', in_session: 'In session',
  incident_flagged: 'Flagged for staff', confirmed: 'Confirmed',
  checked_in: 'Checked in', completed: 'Completed', cancelled: 'Cancelled',
  no_show: 'No show', waiting: 'Waiting', offered: 'Offered', seated: 'Seated',
  left: 'Left', expired: 'Expired', active: 'Active', ended: 'Ended',
  free: 'Available', reserved: 'Reserved', occupied: 'Occupied',
  in_library: 'In library', open: 'Open', resolved: 'Resolved',
};
export function statusLabel(status) {
  return STATUS_LABELS[status] ||
    String(status || '').replace(/_/g, ' ').replace(/^./, ch => ch.toUpperCase());
}
const laYear = d => Number(new Intl.DateTimeFormat('en-US', { timeZone: 'America/Los_Angeles', year: 'numeric' }).format(d));
export function fmtWhen(iso, nowIso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (!Number.isFinite(d.getTime())) return String(iso);
  const now = nowIso ? new Date(nowIso) : new Date();
  // Show the year whenever it is not the café clock's current year, so a
  // booking months or years away never reads like this month's.
  const withYear = laYear(d) !== laYear(now);
  return new Intl.DateTimeFormat('en-US', { timeZone: 'America/Los_Angeles', weekday: 'short', month: 'short', day: 'numeric', ...(withYear ? { year: 'numeric' } : {}), hour: 'numeric', minute: '2-digit' }).format(d);
}
export const matchesText = n => (n === 1 ? '1 game matches' : `${n} games match`);
// Upcoming = not yet ended at the café clock; ready = inside the check-in
// window (opens 30 minutes before the booking, closes at its end).
export const isUpcoming = (r, nowIso) => !nowIso || Date.parse(r.ends_at) > Date.parse(nowIso);
export const isReadyToCheckIn = (r, nowIso) => !nowIso ||
  (Date.parse(r.starts_at) - 30 * 60e3 <= Date.parse(nowIso) && Date.parse(nowIso) <= Date.parse(r.ends_at));
// "Best for" comes from the source catalogue and occasionally contradicts
// the player range (e.g. Avalon "Best for: 8 players" for a 2-player game);
// hide it then instead of printing both.
export function bestForBadge(game) {
  const n = game.optimal_players;
  if (!n || n < game.min_players || n > game.max_players) return '';
  return `<span class="badge badge-best">Best for: ${esc(playerCountText(n))}</span>`;
}
export function gamePicture(game, catalog) {
  const entry = catalog && catalog.games ? catalog.games[slugify(game.title)] : null;
  return entry ? entry.picture : null;
}
export function thumbHtml(game, catalog) {
  // Game box art carried no open licence and was removed; a game with no
  // licensed picture shows no picture, never a drawn placeholder.
  const pic = gamePicture(game, catalog);
  if (pic) return `<img class="thumb" src="${esc(pic)}" alt="${esc(game.title)} box art" loading="lazy">`;
  return '';
}
export function gameRow(game, catalog, copiesAvailable, ownHold = false) {
  const cats = (game.categories || []).join(' · ');
  const copies = copiesAvailable == null ? '' : (copiesAvailable > 0 ? `${copiesAvailable} on the shelf` : 'All copies out');
  const thumb = thumbHtml(game, catalog);
  const action = ownHold
    ? `<button type="button" class="btn btn-ghost btn-small" data-release-hold="${esc(slugify(game.title))}">Release hold</button>`
    : `<button type="button" class="btn btn-small" data-hold="${esc(slugify(game.title))}" ${copiesAvailable === 0 ? 'disabled title="No copy on the shelf"' : ''}>Hold a copy</button>`;
  return `<tr class="game-row">
    ${thumb ? `<td class="cell-thumb">${thumb}</td>` : ''}
    <td class="cell-game"><a class="game-title" href="#/mt-game-detail/${esc(slugify(game.title))}">${esc(game.title)}</a>
      <div class="game-meta">${esc(cats)}</div>
      <div class="game-badges">${complexityBadge(game.complexity)} ${bestForBadge(game)}<span class="badge badge-plain">${esc(playersText(game))}</span><span class="badge badge-plain">${esc(game.playing_time_minutes)} min</span></div></td>
    <td class="cell-side">${esc(copies)}</td>
    <td class="cell-action">${action}</td>
  </tr>`;
}
export function render(view, items = [], catalog = null) {
  const rows = items.map(g => gameRow(g, catalog, null)).join('');
  return `<main class="container"><h1>Game Library</h1><table class="library-table"><tbody>${rows}</tbody></table></main>`;
}
