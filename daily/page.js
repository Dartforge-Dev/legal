(function () {
  const $ = (id) => document.getElementById(id), KEY = 'dartforge_daily', URL_ = 'https://dartforge-dev.github.io/legal/daily/';
  const el = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s !== undefined) e.textContent = s; return e; };
  let kept = { results: {}, thrown: {}, now: null }; // now = { day, darts } while playing
  try { const k = JSON.parse(localStorage.getItem(KEY)); if (k && k.results) kept = Object.assign(kept, k); } catch (e) { /* first visit, or storage is off */ }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(kept)); } catch (e) { /* still works until the page closes */ } };
  let day = Daily.dayOf(new Date()), ring = 1, lock = null, justDone = false;
  const playing = () => kept.now && !(kept.now.day in kept.results);
  const awake = async () => { try { if (navigator.wakeLock && !lock && playing()) { lock = await navigator.wakeLock.request('screen'); lock.onrelease = () => { lock = null; }; } } catch (e) { /* not allowed */ } };

  function draw() {
    const on = playing(); if (on) day = kept.now.day;
    const done = day in kept.results;
    document.body.classList.toggle('playing', !!on);
    $('game').hidden = !on; $('intro').hidden = on || done; $('over').hidden = on || !done; $('more').hidden = !!on;
    const n = Daily.target(day), st = Daily.stats(kept.results, day);
    for (const e of document.querySelectorAll('[data-n]')) e.textContent = n;
    for (const e of document.querySelectorAll('[data-no]')) e.textContent = Daily.number(day);
    $('streak').textContent = st.streak; $('best').textContent = st.best; $('pct').textContent = st.pct === null ? '-' : st.pct + '%'; $('few').textContent = st.fewest === null ? '-' : st.fewest;
    if (on) return board();
    if (!done) return;
    const r = kept.results[day];
    $('how').textContent = r ? 'Out in ' + r + (r === 1 ? ' dart' : ' darts') : 'Not today'; $('over').className = r ? 'good' : 'bad';
    $('list').textContent = kept.thrown[day] || ''; $('undoLast').hidden = !justDone;
  }

  function board() {
    const s = Daily.play(day, kept.now.darts), fresh = s.visit.length >= 3 ? [] : s.visit, inVisit = 3 - fresh.length;
    $('left').textContent = s.left; $('visit').textContent = 'Visit ' + (Math.floor(s.used / 3) + 1) + ' of 3, ' + (9 - s.used) + ' darts left';
    const route = CHECKOUTS[s.left];
    $('route').textContent = s.bust ? 'Bust. Back to ' + s.left : route && route.split(' ').length <= inVisit ? route : '';
    $('route').className = s.bust ? 'bust' : '';
    const show = s.bust ? s.visit : fresh;
    $('slots').replaceChildren(...[0, 1, 2].map((i) => el('span', show[i] ? 'in' : '', show[i] ? Daily.label(show[i]) : 'Dart ' + (i + 1))));
    ['rs', 'rd', 'rt'].forEach((id, i) => $(id).setAttribute('aria-pressed', ring === i + 1));
    $('undo').disabled = !kept.now.darts.length;
  }

  function throwDart(d) {
    if (!playing()) return;
    kept.now.darts.push(d); ring = 1;
    const s = Daily.play(day, kept.now.darts);
    if (s.over) { kept.results[day] = s.result; kept.thrown[day] = kept.now.darts.map(Daily.label).join('  '); justDone = true; if (lock) lock.release(); scrollTo(0, 0); }
    keep(); draw();
  }
  function undo() {
    if (!kept.now || !kept.now.darts.length) return;
    delete kept.results[kept.now.day]; delete kept.thrown[kept.now.day];
    kept.now.darts.pop(); keep(); draw(); awake();
  }

  const key = (text, name, go) => { const b = el('button', '', text); b.type = 'button'; b.setAttribute('aria-label', name); b.onclick = (e) => { if (e.detail) b.blur(); go(); }; return b; };
  for (let i = 1; i <= 20; i++) $('pad').append(key(i, i, () => throwDart([i, ring])));
  $('pad').append(key('25', 'Outer bull', () => throwDart([25, 1])), key('Bull', 'Bullseye', () => throwDart([25, 2])), key('Miss', 'Miss', () => throwDart([0, 0])));
  ['rs', 'rd', 'rt'].forEach((id, i) => { $(id).onclick = () => { ring = i + 1; board(); }; });
  $('undo').onclick = undo; $('undoLast').onclick = undo;
  $('start').onclick = () => { kept.now = { day, darts: [] }; keep(); draw(); scrollTo(0, 0); awake(); };
  $('share').onclick = async () => {
    const text = Daily.shareText(day, kept.results[day], Daily.stats(kept.results, day).streak, URL_);
    if (navigator.share) try { return await navigator.share({ text }); } catch (e) { if (e.name === 'AbortError') return; /* not allowed here: copy it */ }
    try { await navigator.clipboard.writeText(text); $('share').textContent = 'Copied. Paste it anywhere'; } catch (e) { $('copy').hidden = false; $('copy').value = text; $('copy').select(); }
  };
  /* Left open overnight: show the new number, unless yesterday's is half played. */
  document.addEventListener('visibilitychange', () => { if (document.hidden) return; const t = Daily.dayOf(new Date()); if (t !== day && !playing()) { day = t; justDone = false; draw(); } awake(); });
  if (kept.now && (kept.now.day !== day || day in kept.results)) { kept.now = null; keep(); }
  draw(); awake();
})();
