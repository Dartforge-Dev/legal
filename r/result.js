/* Reads a result out of the part of the address after the #. Nothing is sent anywhere. */
(function (root) {
  function parse(hash) {
    const out = { title: '', day: '', rows: [] };
    for (const part of String(hash || '').replace(/^#/, '').split('&')) {
      const i = part.indexOf('='); if (i < 0) continue;
      const k = part.slice(0, i), v = part.slice(i + 1);
      const d = (s) => { try { return decodeURIComponent(s || ''); } catch (e) { return ''; } };
      if (k === 't') out.title = d(v).slice(0, 40);
      else if (k === 'd' && /^\d{4}-\d\d-\d\d$/.test(v)) out.day = v;
      else if (k === 'p' && out.rows.length < 16) {
        const [place, name, detail] = v.split('~');
        if (/^\d{1,2}$/.test(place) && d(name)) out.rows.push({ place: +place, name: d(name).slice(0, 24), detail: d(detail).slice(0, 60) });
      }
    }
    return out.title && out.rows.length ? out : null;
  }
  root.Result = { parse };
  if (typeof module !== 'undefined') module.exports = root.Result;
})(typeof window !== 'undefined' ? window : globalThis);
