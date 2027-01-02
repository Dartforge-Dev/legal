(function () {
  const $ = (id) => document.getElementById(id), KEY = 'df_scorer';
  const el = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s !== undefined) e.textContent = s; return e; };
  let match = null, past = [], typed = '';
  /* People who scanned the club poster: tell Google Play, so we can see if posters work. */
  if (/[?&]at=club\b/.test(location.search)) document.querySelectorAll('a[href*="play.google.com"]').forEach((x) => { x.href = x.href.replace('utm_medium%3Dscorer', 'utm_medium%3Dclub_poster'); });
  const keep = () => { try { match ? localStorage.setItem(KEY, JSON.stringify({ match, past: past.slice(-60) })) : localStorage.removeItem(KEY); } catch (e) { /* private window */ } };
  /* Keep the screen on during a match. Browsers drop it when the page is hidden, so ask again. */
  let lock = null;
  const awake = async () => {
    try {
      if ($('game').hidden) { if (lock) { await lock.release(); lock = null; } }
      else if (navigator.wakeLock && document.visibilityState === 'visible' && (!lock || lock.released)) lock = await navigator.wakeLock.request('screen');
    } catch (e) { /* not allowed, e.g. low battery */ }
  };
  document.addEventListener('visibilitychange', awake);
  const show = (id) => { ['setup', 'game', 'over'].forEach((x) => { $(x).hidden = x !== id; }); document.body.classList.toggle('playing', id === 'game'); awake(); };
  const avg = (p) => X01.average(p).toFixed(1);

  for (let i = 1; i <= 4; i++) { const x = el('input'); x.maxLength = 18; x.placeholder = 'Player ' + i + (i > 1 ? ' (optional)' : ''); x.setAttribute('aria-label', 'Player ' + i); x.autocomplete = 'off'; $('names').append(x); }
  try { const n = JSON.parse(localStorage.getItem(KEY + '_names') || '[]'); [...$('names').children].forEach((x, i) => { x.value = n[i] || ''; }); } catch (e) { /* first visit */ }

  function begin(names, start, legs) { match = X01.newMatch(names, start, legs); past = []; typed = ''; keep(); draw(''); show('game'); scrollTo(0, 0); }
  $('form').onsubmit = (e) => {
    e.preventDefault();
    const all = [...$('names').children].map((x) => x.value.trim());
    try { localStorage.setItem(KEY + '_names', JSON.stringify(all)); } catch (x) { /* fine */ }
    const names = all.filter(Boolean);
    begin(names.length ? names : ['Player 1', 'Player 2'], +$('start').value, +$('legs').value);
  };

  function draw(msg) {
    $('board').replaceChildren(...match.players.map((p, i) => {
      const on = i === match.turn, c = el('div', 'pl' + (on ? ' on' : ''));
      c.append(el('div', 'n', p.name + (on ? ' to throw' : '')), el('div', 's', p.left), el('div', 'r', on ? (CHECKOUTS[p.left] || (p.left <= 170 ? 'No finish' : '')) : ''),
        ...(match.players.length > 2 ? ['Legs ' + p.legs, 'Avg ' + avg(p)] : ['Legs ' + p.legs + ' · Avg ' + avg(p), p.visits.slice(-3).join('  ') || ' ']).map((x) => el('div', 'd', x)));
      return c;
    }));
    $('board').className = match.players.length > 2 ? 'many' : '';
    $('typed').textContent = typed || '0'; $('msg').textContent = msg; $('undo').disabled = !past.length;
  }

  function enter(total) {
    const p = match.players[match.turn];
    const go = (darts) => {
      const r = X01.visit(match, total, darts); typed = '';
      if (r.error) return draw(r.error);
      past.push(match); match = r.match; keep();
      if (r.event === 'match') return finish();
      draw(r.event === 'bust' ? p.name + ' bust' : r.event === 'leg' ? p.name + ' wins the leg. ' + match.players[match.turn].name + ' starts' : p.name + ' scored ' + total);
    };
    const least = X01.minDarts(total);
    if (total === p.left && X01.canFinish(total) && least < 3) {
      $('darts').replaceChildren(...[1, 2, 3].filter((d) => d >= least).map((d) => { const b = el('button', 'btn', d); b.onclick = () => { $('ask').close(); go(d); }; return b; }));
      $('ask').showModal();
    } else go(3);
  }
  $('ask').addEventListener('cancel', () => { typed = ''; draw(''); });
  $('askNo').onclick = () => { $('ask').close(); typed = ''; draw(''); };

  function finish() {
    const today = new Date(), day = today.getFullYear() + '-' + String(today.getMonth() + 1).padStart(2, '0') + '-' + String(today.getDate()).padStart(2, '0');
    const t = el('table'), b = el('tbody'); t.append(b);
    match.players.slice().sort((a, c) => c.legs - a.legs).forEach((p) => { const r = el('tr'); r.append(el('td', '', p.legs), el('td', '', p.name), el('td', '', avg(p) + ' average, best ' + p.best)); b.append(r); });
    $('result').replaceChildren(el('h2', '', match.players[match.winner].name + ' wins'), t);
    $('share').href = X01.resultLink(match, day); show('over'); scrollTo(0, 0);
  }

  const press = (k) => {
    if (k === 'OK') return typed === '' ? draw('Type the score first. For a miss, type 0') : enter(+typed);
    if (k === 'C') typed = ''; else if ((typed + k).length <= 3) typed = String(+(typed + k)); draw('');
  };
  ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'C', '0', 'OK'].forEach((k) => { const b = el('button', k === 'OK' ? 'ok' : '', k); b.type = 'button'; if (k === 'C') b.setAttribute('aria-label', 'Clear'); b.onclick = (e) => { if (e.detail) b.blur(); press(k); }; $('keys').append(b); });
  document.addEventListener('keydown', (e) => { if ($('game').hidden || $('ask').open || e.ctrlKey || e.metaKey) return; if (/^\d$/.test(e.key)) press(e.key); else if (e.key === 'Enter' && e.target.tagName !== 'BUTTON') press('OK'); else if (e.key === 'Backspace') { typed = typed.slice(0, -1); draw(''); } });
  $('undo').onclick = () => { if (past.length) { match = past.pop(); typed = ''; keep(); draw('Last score taken back'); } };
  $('undoWin').onclick = () => { $('undo').onclick(); show('game'); scrollTo(0, 0); };
  const reset = () => { match = null; past = []; keep(); show('setup'); };
  $('end').onclick = () => { if (confirm('End this match? It will not be saved.')) reset(); };
  $('setupAgain').onclick = reset;
  $('again').onclick = () => begin(match.players.map((p) => p.name), match.start, match.legsToWin);
  try { const s = JSON.parse(localStorage.getItem(KEY)); if (s && s.match && s.match.winner !== null) { match = s.match; past = s.past || []; finish(); } else if (s && s.match) { match = s.match; past = s.past || []; draw('Carrying on where you left off'); show('game'); } } catch (e) { /* nothing kept */ }
})();
