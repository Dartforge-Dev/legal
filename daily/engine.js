/* Daily Checkout: the same number and the same rules as the DartForge app (checkout121/DailyCheckout.kt and Checkout121Engine.kt).
   Change target() only together with the app. Darts are [segment, multiplier], a miss is [0, 0], the bullseye [25, 2]. */
(function (root) {
  const range = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
  const mod = (a, n) => ((a % n) + n) % n;
  const POOLS = [range(41, 60), range(61, 80), range(81, 100), range(101, 120), range(121, 135), range(136, 150), range(151, 158).concat(160, 161, 164, 167, 170)];
  /* Days since 1 Jan 1970, by the calendar on the wall, not UTC. */
  const dayOf = (d) => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5;
  const FIRST = Date.UTC(2027, 0, 1) / 864e5;
  const target = (day) => { const pool = POOLS[mod(day + 3, 7)]; return pool[mod(Math.floor((day + 3) / 7) * 7 + 3, pool.length)]; };
  const number = (day) => day - FIRST + 1;

  const newGame = (day) => ({ target: target(day), left: target(day), from: target(day), used: 0, visit: [], bust: false, over: false, result: 0 });
  function dart(s, d) {
    if (s.over) return s;
    const visit = s.visit.length >= 3 ? [] : s.visit, from = visit.length ? s.from : s.left;
    const used = s.used + 1, left = s.left - d[0] * d[1], dbl = d[0] > 0 && d[1] === 2;
    const now = visit.concat([d]);
    if (left === 0 && dbl) return { ...s, left: 0, from, used, visit: now, bust: false, over: true, result: used };
    if (left < 2) {
      const end = Math.ceil(used / 3) * 3;
      return { ...s, left: from, from, used: end, visit: now.concat(Array(3 - now.length).fill([0, 0])), bust: true, over: end >= 9 };
    }
    return { ...s, left, from, used, visit: now, bust: false, over: used >= 9 };
  }
  const play = (day, darts) => darts.reduce(dart, newGame(day));
  const label = (d) => (!d[0] ? 'MISS' : d[0] === 25 ? (d[1] === 2 ? 'BULL' : '25') : 'SDT'[d[1] - 1] + d[0]);

  /* results: { day: darts }, 0 = not finished. A streak is days played in a row; today not played yet does not break it. */
  function stats(results, today) {
    const days = Object.keys(results).map(Number).sort((a, b) => a - b); let run = 0, best = 0, last = null;
    for (const d of days) { run = d === last + 1 && last !== null ? run + 1 : 1; best = Math.max(best, run); last = d; }
    const outs = days.map((d) => results[d]).filter((n) => n > 0);
    return { played: days.length, streak: last === today || last === today - 1 ? run : 0, best, pct: days.length ? Math.floor(outs.length * 100 / days.length) : null, fewest: outs.length ? Math.min(...outs) : null };
  }
  const shareText = (day, darts, streak, url) => 'DartForge Daily Checkout ' + number(day) + ': ' + target(day) + '\n' + (darts ? 'Out in ' + darts + (darts === 1 ? ' dart' : ' darts') : 'Not today. Nine darts, no finish') + (streak > 1 ? '\n' + streak + ' days in a row' : '') + '\nYour turn: ' + url;
  const api = { dayOf, target, number, newGame, dart, play, label, stats, shareText };
  if (typeof module !== 'undefined') module.exports = api; else root.Daily = api;
})(this);
