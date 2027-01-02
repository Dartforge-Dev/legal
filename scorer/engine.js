/* X01 rules, no page. Three-dart totals, double out. Same rules as the DartForge app. */
(function (root) {
  const IMPOSSIBLE = new Set([163, 166, 169, 172, 173, 175, 176, 178, 179]);
  const BOGEY = new Set([159, 162, 163, 165, 166, 168, 169]);
  const possible = (n) => Number.isInteger(n) && n >= 0 && n <= 180 && !IMPOSSIBLE.has(n);
  const canFinish = (n) => n >= 2 && n <= 170 && !BOGEY.has(n);

  function newMatch(names, start, legsToWin) {
    return { start, legsToWin, turn: 0, starter: 0, leg: 1, winner: null,
      players: names.map((name) => ({ name, left: start, legs: 0, visits: [], points: 0, darts: 0, best: 0, out: 0 })) };
  }

  /* One visit. dartsUsed only matters on a finish. Returns { match, event } or { error }. */
  function visit(m, total, dartsUsed) {
    if (m.winner !== null) return { error: 'The match is over' };
    if (!possible(total)) return { error: total + ' is not possible with three darts' };
    const n = JSON.parse(JSON.stringify(m));
    const p = n.players[n.turn];
    const after = p.left - total;
    const bust = after < 0 || after === 1 || (after === 0 && !canFinish(total));
    p.darts += after === 0 && !bust ? (dartsUsed || 3) : 3;
    if (bust) { p.visits.push('BUST'); n.turn = (n.turn + 1) % n.players.length; return { match: n, event: 'bust' }; }
    p.points += total; p.best = Math.max(p.best, total); p.visits.push(total); p.left = after;
    if (after > 0) { n.turn = (n.turn + 1) % n.players.length; return { match: n, event: 'score' }; }
    p.legs += 1; p.out = Math.max(p.out, total);
    if (p.legs >= n.legsToWin) { n.winner = n.turn; return { match: n, event: 'match' }; }
    n.leg += 1; n.starter = (n.starter + 1) % n.players.length; n.turn = n.starter;
    n.players.forEach((q) => { q.left = n.start; q.visits = []; });
    return { match: n, event: 'leg' };
  }

  /* Fewest darts a finish can take, so the page only offers what is possible. */
  function minDarts(total) {
    if ((total <= 40 && total % 2 === 0) || total === 50) return 1;
    const first = []; for (let i = 1; i <= 20; i++) first.push(i, 2 * i, 3 * i); first.push(25, 50);
    return first.some((a) => { const r = total - a; return (r >= 2 && r <= 40 && r % 2 === 0) || r === 50; }) ? 2 : 3;
  }

  const average = (p) => (p.darts ? (p.points / p.darts) * 3 : 0);

  /* Result page link: everything after the # stays in the browser. */
  function resultLink(m, day) {
    const e = (s) => encodeURIComponent(String(s).replace(/~/g, '-'));
    const rows = m.players.slice().sort((a, b) => b.legs - a.legs);
    return '../r/#t=' + e('X01 DARTS') + '&d=' + day + rows.map((p) =>
      '&p=' + (1 + rows.filter((q) => q.legs > p.legs).length) + '~' + e(p.name.slice(0, 18)) + '~' +
      e(p.legs + (p.legs === 1 ? ' leg, ' : ' legs, ') + average(p).toFixed(1) + ' average')).join('');
  }
  root.X01 = { newMatch, visit, possible, canFinish, minDarts, average, resultLink };
  if (typeof module !== 'undefined') module.exports = root.X01;
})(typeof window !== 'undefined' ? window : globalThis);
