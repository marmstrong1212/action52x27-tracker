(() => {
const D = window.DATA, app = document.getElementById('app');
if (!D) { app.textContent = 'The tracker has no data yet. Check back soon.'; return; }
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const one = (n, w) => `${n.toLocaleString()} ${w}${n === 1 ? '' : 's'}`;
const day = (s, o = { month: 'short', day: 'numeric' }) => new Date(s + 'T12:00:00').toLocaleDateString('en-US', o);
const stars = r => r ? '★'.repeat(Math.floor(r)) + (r % 1 ? '½' : '') : '';
const film = k => D.films[k]?.title || 'Unknown film', filmY = k => `${film(k)}${D.films[k]?.year ? ` (${D.films[k].year})` : ''}`;
const safe = u => /^https:\/\/(letterboxd\.com|boxd\.it|discord\.gg|discord\.com)\//.test(u) ? esc(u) : '#';
const hours = m => Math.round(m / 60).toLocaleString();
const P = Object.fromEntries(D.prompts), who = u => `<a href="#c-${encodeURIComponent(u)}">${esc(D.names[u] || u)}</a>`;
const E = Object.entries(D.entries).map(([id, [user, f, date, rating, prompt, link]]) => ({ id, user, film: f, date, rating, prompt, link }));
const byId = Object.fromEntries(E.map(e => [e.id, e])), total = D.prompts.length;
const seal = `<svg class="seal" viewBox="0 0 40 40" role="img" aria-label="Certified Action Legend"><circle cx="20" cy="20" r="19" fill="#c4372f"/><circle cx="20" cy="20" r="15" fill="none" stroke="#f7c469" stroke-width="2"/><text x="20" y="26" text-anchor="middle" font-size="16" font-weight="700" fill="#f7c469">75</text></svg>`;
const press = (box, b) => { box.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); };
const empty = t => `<p class="dim" style="margin-top:12px">${t}</p>`;
const list = rows => `<ul class="list">${rows.map(([a, b]) => `<li><span>${a}</span><span>${b}</span></li>`).join('')}</ul>`;

function ranks(box) {
  const names = { directors: 'Directors', actors: 'Actors', countries: 'Countries', films: 'Films', decades: 'Decades', cinematographers: 'Cinematographers', stunts: 'Stunt coordinators' };
  let kind = 'directors', own = false, all = false;
  box.innerHTML = `<h2>Most watched</h2><div class="pills">${Object.entries(names).map(([k, n]) => `<button data-k="${k}" aria-pressed="${k === kind}">${n}</button>`).join('')}</div><label class="sw"><span>Hide prompt picks</span><input type="checkbox" role="switch"></label><p class="info sm" style="min-height:0" aria-live="polite"></p><div class="out"></div>`;
  const out = box.querySelector('.out'), sw = box.querySelector('.sw'), info = box.querySelector('.info');
  const label = r => kind === 'films' ? filmY(r[0]) : kind === 'countries' ? D.countryNames[r[0]] || r[0] : r[0];
  const draw = () => {
    const can = !['films', 'stunts'].includes(kind), i = own && can ? 2 : 1, src = D.ranks[kind];
    sw.hidden = !can; sw.style.display = can ? '' : 'none';
    info.textContent = !can ? '' : own ? 'Leaves out films watched because a prompt asked for that name.' : 'Counts every film once per person.';
    const s = [...src].filter(r => r[i]).sort((a, b) => b[i] - a[i] || label(a).localeCompare(label(b))), pos = (r, j) => src.filter(x => x[j] > r[j]).length + 1;
    out.innerHTML = s.length ? s.slice(0, all ? 50 : 10).map((r, n) => `<button class="row" aria-expanded="false" data-n="${n}"><span class="no">${pos(r, i)}</span><span>${esc(label(r))}</span><span class="sm dim">${i === 2 ? (pos(r, 1) === pos(r, 2) ? '' : 'was ' + pos(r, 1)) : ''}</span><span class="v">${r[i]}</span><i style="width:${Math.max(2, r[i] / s[0][i] * 100)}%"></i></button>`).join('') + (s.length > 10 ? `<button class="all" style="margin-top:10px">${all ? 'Show top 10' : 'See all'}</button>` : '') : empty('Nothing here yet.');
    out.querySelectorAll('.row').forEach(b => b.onclick = () => {
      const open = b.getAttribute('aria-expanded') === 'true', r = s[b.dataset.n]; b.setAttribute('aria-expanded', !open);
      if (open) return b.nextElementSibling.remove();
      const t = kind === 'films' ? 'Watched by ' + [...new Set(E.filter(e => e.film === r[0]).map(e => D.names[e.user]))].join(', ') : r[3].map(film).join(', ') + (r[3].length === 12 ? ' and more' : '');
      b.insertAdjacentHTML('afterend', `<div class="more">${esc(t)}</div>`);
    });
    const a = out.querySelector('.all'); if (a) a.onclick = () => { all = !all; draw(); };
  };
  box.querySelectorAll('.pills button').forEach(b => b.onclick = () => { kind = b.dataset.k; all = false; press(box.querySelector('.pills'), b); draw(); });
  box.querySelector('input').onchange = e => { own = e.target.checked; draw(); };
  draw();
}

function calendar(box, entries, names = true) {
  const days = {}; entries.forEach(e => (days[e.date] ??= []).push(e));
  const max = Math.max(1, ...Object.values(days).map(d => d.length)), first = D.start.slice(0, 7), last = D.end.slice(0, 7);
  let m = D.today.slice(0, 7); if (m < first) m = first; if (m > last) m = last;
  box.innerHTML = `<div class="head mon"><button class="pv" aria-label="Previous month">‹</button><h2></h2><button class="nx" aria-label="Next month">›</button></div><div class="cal"></div><div class="info" aria-live="polite"></div>`;
  const cal = box.querySelector('.cal'), info = box.querySelector('.info');
  const draw = () => {
    const [y, mo] = m.split('-').map(Number), n = new Date(y, mo, 0).getDate(), off = new Date(y, mo - 1, 1).getDay();
    box.querySelector('h2').textContent = day(m + '-01', { month: 'long', year: 'numeric' });
    box.querySelector('.pv').disabled = m === first; box.querySelector('.nx').disabled = m === last;
    box.querySelectorAll('.pv,.nx').forEach(b => b.style.visibility = b.disabled ? 'hidden' : '');
    cal.innerHTML = 'SMTWTFS'.split('').map(x => `<span class="dim" aria-hidden="true">${x}</span>`).join('') + '<span></span>'.repeat(off) + Array.from({ length: n }, (_, i) => {
      const k = `${m}-${String(i + 1).padStart(2, '0')}`, c = days[k]?.length || 0;
      return `<button data-k="${k}" class="l${c ? Math.min(3, Math.ceil(c / max * 3)) : 0}${k > D.today ? ' off' : ''}" aria-pressed="false" aria-label="${day(k, { month: 'long', day: 'numeric' })}, ${one(c, 'film')}">${i + 1}</button>`; }).join('');
    const best = Object.entries(days).filter(([k]) => k.startsWith(m)).sort((a, b) => b[1].length - a[1].length)[0];
    info.textContent = best ? `Busiest day: ${day(best[0], { month: 'long', day: 'numeric' })}, with ${one(best[1].length, 'film')}. Tap a day to see what was watched.` : 'No films logged this month.';
    cal.querySelectorAll('button').forEach(b => b.onclick = () => { press(cal, b); const d = days[b.dataset.k] || [];
      info.innerHTML = `<b>${day(b.dataset.k, { weekday: 'long', month: 'long', day: 'numeric' })}: ${one(d.length, 'film')}</b>` + d.map(e => `<br><a href="${safe(e.link)}">${esc(filmY(e.film))}</a>${names ? ', ' + esc(D.names[e.user]) : ''} ${stars(e.rating)}`).join(''); });
  };
  const step = n => { const [y, mo] = m.split('-').map(Number), d = new Date(y, mo - 1 + n, 1); m = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`; draw(); };
  box.querySelector('.pv').onclick = () => step(-1); box.querySelector('.nx').onclick = () => step(1); draw();
}

function map(box) {
  const old = { SU: 'RU', YU: 'RS', XC: 'CZ', CS: 'RS', XG: 'DE' }, seen = {};
  D.ranks.countries.forEach(r => { const c = old[r[0]] || r[0]; seen[c] = { n: (seen[c]?.n || 0) + r[1], name: D.countryNames[c] || D.countryNames[r[0]] || c }; });
  const max = Math.max(1, ...Object.values(seen).map(x => x.n)), col = n => { const t = Math.log(n + 1) / Math.log(max + 1); return t < .4 ? '#93302a' : t < .75 ? '#d8453b' : '#f7c469'; };
  const at = (c, x) => x ? ` class="on" style="--c:${col(x.n)}" tabindex="0" role="button" data-c="${esc(c)}" aria-label="${esc(x.name)}, ${one(x.n, 'film')}"` : ' aria-hidden="true"';
  box.innerHTML = `<div class="head"><h2>Around the world</h2><span class="dim">${D.totals.countries === 1 ? '1 country' : D.totals.countries + ' countries'}</span></div><svg class="map" viewBox="0 0 800 400" role="group" aria-label="World map of countries watched">${Object.entries(WORLD.shapes).map(([c, d]) => `<path d="${d}"${at(c, seen[c])}/>`).join('')}${Object.entries(WORLD.pts).filter(([c]) => seen[c]).map(([c, p]) => `<circle cx="${p[0]}" cy="${p[1]}" r="5"${at(c, seen[c])}/>`).join('')}</svg><p class="info" style="min-height:0" aria-live="polite">Tap a country to see its count. Gold means the most films.</p>`;
  const show = e => { const c = e.target.dataset?.c; if (c) box.querySelector('.info').innerHTML = `<b>${esc(seen[c].name)}</b>: ${one(seen[c].n, 'film')}`; };
  const svg = box.querySelector('svg'); svg.onclick = show; svg.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(e); } };
}

function leaders(box) {
  const opts = [{ id: 'all', name: `All ${total}`, size: total }, ...D.boards.map(b => ({ ...b, size: b.to - b.from + 1 }))];
  let cur = opts[0]; const val = p => cur.id === 'all' ? p.total : p.count[cur.id];
  box.innerHTML = `<h2>Leaderboard</h2><div class="pills">${opts.map((o, i) => `<button data-i="${i}" aria-pressed="${!i}">${esc(o.name)}</button>`).join('')}</div><div class="out"></div>`;
  const draw = () => { box.querySelector('.out').innerHTML = [...D.people].sort((a, b) => val(b) - val(a) || a.name.localeCompare(b.name)).map(p => `<a class="lead" href="#c-${encodeURIComponent(p.user)}"><span class="dim">${D.people.filter(x => val(x) > val(p)).length + 1}</span><span>${esc(p.name)} ${p.legend ? seal : ''}</span><span>${val(p)} of ${cur.size}</span><span class="bar">${D.boards.filter(b => cur.id === 'all' || b.id === cur.id).map(b => `<i class="c-${b.id}" style="width:${p.count[b.id] / cur.size * 100}%"></i>`).join('')}</span></a>`).join('') || empty('Challengers will show up here once they sign up.'); };
  box.querySelectorAll('.pills button').forEach(b => b.onclick = () => { cur = opts[b.dataset.i]; press(box.querySelector('.pills'), b); draw(); }); draw();
}

const people = (title, note, rows, none) => `<section class="card w4"><h3>${title}</h3><p class="dim sm">${note}</p>${rows.length ? list(rows) : empty(none)}</section>`;
function group() {
  const T = D.totals, top = (k, n = 5) => [...D.people].filter(p => p[k]).sort((a, b) => b[k] - a[k]).slice(0, n);
  const crit = D.people.filter(p => p.ratings >= D.minCritic).sort((a, b) => a.avg - b.avg), deep = D.people.filter(p => p.deep != null).sort((a, b) => a.deep - b.deep).slice(0, 5);
  app.innerHTML = `<h1>${esc(D.title)}</h1><p class="dim">${one(D.people.length, 'challenger')}. ${D.today < D.start ? `Starts ${day(D.start, { month: 'long', day: 'numeric', year: 'numeric' })}.` : `Ends ${day(D.end, { month: 'long', day: 'numeric', year: 'numeric' })}.`} ${D.discord ? `<a href="${safe(D.discord)}">Join the Discord</a>. ` : ''}${D.post ? `<a href="${safe(D.post)}">Read the challenge post</a>.` : ''}</p>
  <div class="nums">${[[T.films.toLocaleString(), 'films watched'], [hours(T.minutes), 'hours of action'], [T.countries, 'countries'], [T.avg?.toFixed(1) ?? '0', 'average rating']].map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join('')}</div>
  <div class="grid"><section class="card w7" id="rk"></section><section class="card w5" id="ld"></section><section class="card w5" id="cl"></section><section class="card w7" id="mp"></section>
  ${people('Streaks', 'Most weeks in a row with a film', top('best').map(p => [who(p.user), one(p.best, 'week')]), 'No streaks yet.')}
  ${people('Deep cuts', 'Whose films have the fewest votes on TMDB', deep.map(p => [who(p.user), `${p.deep.toLocaleString()} typical votes`]), 'Needs a few more films.')}
  ${people('Watch-along regulars', 'Most nights joined', top('nights').map(p => [who(p.user), one(p.nights, 'night')]), 'No watch-alongs yet.')}
  ${people('Critics', `Average rating, after ${D.minCritic} films`, crit.length > 1 ? [[`Toughest: ${who(crit[0].user)}`, crit[0].avg.toFixed(1)], [`Softest: ${who(crit.at(-1).user)}`, crit.at(-1).avg.toFixed(1)]] : [], 'Needs a few more ratings.')}
  ${people('Taste twins', 'Most films in common', D.twins.slice(0, 4).map(([a, b, f]) => [`${who(a)} and ${who(b)}`, one(f.length, 'film')]), 'No matches yet.')}
  ${people('Longest and shortest', 'By running time', D.longest ? [[esc(filmY(D.longest)), D.films[D.longest].runtime + ' min'], [esc(filmY(D.shortest)), D.films[D.shortest].runtime + ' min']] : [], 'No films yet.')}
  <section class="card w6"><h3>Split decisions</h3><p class="dim sm">The films we disagree on most</p>${D.split.length ? list(D.split.slice(0, 5).map(([f, , , a, hi, b, lo]) => [esc(filmY(f)), `${esc(D.names[a])} ${stars(hi)}<br>${esc(D.names[b])} ${stars(lo)}`])) : empty('Needs two people to rate the same film.')}</section>
  <section class="card w6"><h3>Hidden gems</h3><p class="dim sm">The least-seen films anyone has logged</p>${D.deepFilms.length ? list(D.deepFilms.slice(0, 5).map(f => [esc(filmY(f)), one(D.films[f].votes, 'TMDB vote')])) : empty('No films yet.')}</section></div>`;
  const $ = i => document.getElementById(i); ranks($('rk')); leaders($('ld')); calendar($('cl'), E); map($('mp'));
}

function challenger(u) {
  const p = D.people.find(x => x.user === u); if (!p) { app.innerHTML = '<h1>Not found</h1><p><a href="#challengers">See all challengers</a></p>'; return; }
  let posters = false; const mine = E.filter(e => e.user === u).sort((a, b) => b.date.localeCompare(a.date));
  const pace = D.today < D.start ? 'Not started' : p.finished.main ? 'Main challenge done' : p.pace > 0 ? `${one(p.pace, 'film')} ahead` : p.pace < 0 ? `${one(-p.pace, 'film')} behind` : 'Right on pace';
  app.innerHTML = `<h1>${esc(p.name)}</h1><p class="dim">${p.total} of ${total} prompts. ${pace}. <a href="https://letterboxd.com/${encodeURIComponent(u)}/">Letterboxd profile</a></p>
  ${p.legend ? `<div class="legend"><div><small>CERTIFIED</small>ACTION LEGEND<small>No. ${p.legend} of ${esc(D.start.slice(0, 4))}</small></div></div>` : ''}
  <div class="nums">${[[p.films, 'films'], [hours(p.minutes), 'hours'], [p.avg?.toFixed(1) ?? '0', 'average rating'], [p.streak, 'week streak'], [p.nights, 'watch-alongs']].map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join('')}</div>
  ${p.issues.length ? `<section class="card warn" style="margin-top:22px"><h3>Needs a look</h3>${list(p.issues.map(([id, t]) => [`<a href="${safe(byId[id].link)}">${esc(filmY(byId[id].film))}</a>`, esc(t)]))}<p class="dim sm" style="margin-top:8px">Edit the review so it ends with #${esc(D.tag)} and the prompt number.</p></section>` : ''}
  <div class="head" style="margin-top:28px"><h2>Boards</h2><button id="pt">Show posters</button></div><div id="bd"></div>
  <div class="grid">${[['directors', 'Top directors'], ['actors', 'Top actors'], ['countries', 'Top countries']].map(([k, t]) => `<section class="card w4"><h3>${t}</h3>${p.top[k].length ? list(p.top[k].map(([n, c]) => [esc(k === 'countries' ? D.countryNames[n] : n), c])) : empty('Nothing yet.')}</section>`).join('')}<section class="card w5" id="cl"></section><section class="card w7"><h3>Latest films</h3>${mine.length ? list(mine.slice(0, 8).map(e => [`<a href="${safe(e.link)}">${esc(filmY(e.film))}</a><br><span class="dim sm">${day(e.date)}${e.prompt ? `, #${e.prompt} ${esc(P[e.prompt])}` : ''}</span>`, stars(e.rating)])) : empty('No films yet.')}</section></div>`;
  const bd = document.getElementById('bd');
  const draw = () => { bd.className = posters ? 'posters' : ''; bd.innerHTML = D.boards.map(b => { const n = b.to - b.from + 1, c = p.count[b.id], done = c === n;
    return `<section class="card board ${b.id}${done ? ' done' : ''}" style="margin-top:14px"><div class="head"><h3>${esc(b.name)}</h3><span class="dim"${posters && done ? ' style="margin-right:auto"' : ''}>${c} of ${n}</span></div><div class="prog"><i style="width:${c / n * 100}%"></i></div><div class="hold"><div class="sq${posters ? ' post' : ''}">${Array.from({ length: n }, (_, i) => { const k = b.from + i, e = byId[p.squares[k]], t = b.letters ? b.letters[i] : k, f = e && D.films[e.film];
      return `<button data-k="${k}" class="${e ? 'on' : ''}${posters && f?.poster ? ' pic' : ''}" aria-pressed="false" aria-label="#${k} ${esc(P[k])}: ${e ? esc(filmY(e.film)) : 'not watched yet'}">${posters && e ? (f.poster ? `<img loading="lazy" alt="" src="https://image.tmdb.org/t/p/w185${esc(f.poster)}">` : esc(f.title)) : t}</button>`; }).join('')}</div>${done ? `<div class="stamp">${esc(b.stamp)}</div>` : ''}</div><div class="info" aria-live="polite">Tap a square to see its film.</div></section>`; }).join('');
    bd.querySelectorAll('.board').forEach(s => s.querySelectorAll('.sq button').forEach(b => b.onclick = () => { press(s.querySelector('.sq'), b); const k = b.dataset.k, e = byId[p.squares[k]];
      s.querySelector('.info').innerHTML = `#${k} ${esc(P[k])}<br>` + (e ? `<b><a href="${safe(e.link)}">${esc(filmY(e.film))}</a></b> ${stars(e.rating)}, ${day(e.date)}` : 'Not watched yet'); })); };
  document.getElementById('pt').onclick = e => { posters = !posters; e.target.textContent = posters ? 'Show numbers' : 'Show posters'; draw(); };
  draw(); calendar(document.getElementById('cl'), mine, false);
}

function challengers() {
  app.innerHTML = `<h1>Challengers</h1><div class="people">${[...D.people].sort((a, b) => a.name.localeCompare(b.name)).map(p => `<a class="card" href="#c-${encodeURIComponent(p.user)}"><h3>${esc(p.name)} ${p.legend ? seal : ''}</h3>${D.boards.map(b => { const n = b.to - b.from + 1; return `<div class="head sm" style="margin-top:10px"><span class="dim">${esc(b.name)}</span><span>${p.count[b.id]} of ${n}</span></div><div class="bar" style="margin-top:4px"><i class="c-${b.id}" style="width:${p.count[b.id] / n * 100}%"></i></div>`; }).join('')}</a>`).join('') || empty('Nobody has signed up yet.')}</div>`;
}

function prompts() {
  const n = D.people.length, rows = D.promptStats, some = rows.some(r => r[1]), s = [...rows].sort((a, b) => b[1] - a[1]), nm = r => `#${r[0]} ${esc(P[r[0]])}`;
  app.innerHTML = `<h1>Prompts</h1><p class="dim">What everyone is picking, and which prompts are proving tough.</p>${some ? `<div class="grid"><section class="card w6"><h3>Most finished</h3>${list(s.slice(0, 5).map(r => [nm(r), `${r[1]} of ${n}`]))}</section><section class="card w6"><h3>Least finished</h3>${list(s.slice(-5).reverse().map(r => [nm(r), `${r[1]} of ${n}`]))}</section></div>` : ''}
  <div class="wide"><table><thead><tr><th>Prompt</th><th>Finished</th><th>Most popular pick</th></tr></thead><tbody>${rows.map(r => `<tr><td>${nm(r)}</td><td class="n">${r[1]} of ${n}</td><td>${r[2].length ? `${esc(filmY(r[2][0][0]))}${r[2][0][1] > 1 ? ` <span class="dim">(${r[2][0][1]} people)</span>` : ''}` : '<span class="dim">None yet</span>'}</td></tr>`).join('')}</tbody></table></div>`;
}

if (D.demo) document.querySelector('header').insertAdjacentHTML('afterend', '<p class="demo">Preview with made-up challengers, ratings and dates</p>');
document.title = D.title + ' tracker'; document.getElementById('logo').textContent = D.title;
document.getElementById('when').textContent = 'Updated ' + day(D.today, { month: 'long', day: 'numeric', year: 'numeric' }) + '. New reviews are picked up about once an hour.';
function route(e) {
  const h = decodeURIComponent(location.hash.slice(1)) || 'group';
  h.startsWith('c-') ? challenger(h.slice(2)) : h === 'challengers' ? challengers() : h === 'prompts' ? prompts() : group();
  document.querySelectorAll('nav a').forEach(a => { const t = a.getAttribute('href').slice(1); (t === h || (t === 'challengers' && h.startsWith('c-'))) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  if (e) { scrollTo(0, 0); app.focus({ preventScroll: true }); }
}
addEventListener('hashchange', route); route();
})();
