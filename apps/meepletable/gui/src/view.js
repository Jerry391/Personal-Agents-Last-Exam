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
  return g.min_players === g.max_players ? `${g.min_players} players` : `${g.min_players}–${g.max_players} players`;
}
export function fmtWhen(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (!Number.isFinite(d.getTime())) return String(iso);
  return new Intl.DateTimeFormat('en-US', { timeZone: 'America/Los_Angeles', weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }).format(d);
}
export function gamePicture(game, catalog) {
  const entry = catalog && catalog.games ? catalog.games[slugify(game.title)] : null;
  return entry ? entry.picture : null;
}
export function thumbHtml(game, catalog) {
  const pic = gamePicture(game, catalog);
  if (pic) return `<img class="thumb" src="${esc(pic)}" alt="${esc(game.title)} box art" loading="lazy">`;
  const initials = game.title.split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0]).join('').toUpperCase();
  let hash = 0; for (const ch of game.title) hash = (hash * 31 + ch.charCodeAt(0)) % 360;
  return `<span class="thumb thumb-spine spine-${hash % 8}" aria-hidden="true">${esc(initials)}</span>`;
}
export function gameRow(game, catalog, copiesAvailable) {
  const cats = (game.categories || []).join(' · ');
  const best = game.optimal_players ? `<span class="badge badge-best">Best for: ${esc(game.optimal_players)} players</span>` : '';
  const copies = copiesAvailable == null ? '' : (copiesAvailable > 0 ? `${copiesAvailable} on the shelf` : 'All copies out');
  return `<tr class="game-row">
    <td class="cell-thumb">${thumbHtml(game, catalog)}</td>
    <td class="cell-game"><a class="game-title" href="#/mt-game-detail/${esc(slugify(game.title))}">${esc(game.title)}</a>
      <div class="game-meta">${esc(cats)}</div>
      <div class="game-badges">${complexityBadge(game.complexity)} ${best}<span class="badge badge-plain">${esc(playersText(game))}</span><span class="badge badge-plain">${esc(game.playing_time_minutes)} min</span></div></td>
    <td class="cell-side">${esc(copies)}</td>
    <td class="cell-action"><button type="button" class="btn btn-small" data-hold="${esc(slugify(game.title))}" ${copiesAvailable === 0 ? 'disabled title="No copy on the shelf"' : ''}>Hold a copy</button></td>
  </tr>`;
}
export function render(view, items = [], catalog = null) {
  const rows = items.map(g => gameRow(g, catalog, null)).join('');
  return `<main class="container"><h1>Game Library</h1><table class="library-table"><tbody>${rows}</tbody></table></main>`;
}
