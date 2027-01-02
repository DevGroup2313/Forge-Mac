// The Forge 681 (2 January 2027): the library keeps a page larger than 64 MiB in pieces. Chromium (the Windows, Fire and Android apps)
// refuses one IndexedDB record over 133,169,152 bytes, and Ingenium 9.19's lean page is 134,404,598 bytes. It is read back whole,
// moved to the earlier copy whole, and dropped with its pieces; a smaller app is kept in one record, as before.
//   node t_681_pieces.js http://127.0.0.1:PORT/the_forge.html
const { chromium } = require('playwright');
let pass = 0, fail = 0;
function ok(c, m, x) { if (c) { pass++; console.log('  ok  ' + m); } else { fail++; console.log('FAIL ' + m + (x !== undefined ? '  ' + JSON.stringify(x).slice(0, 400) : '')); } }
(async () => {
  const url = process.argv[2];
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(5000);
  await p.click('text=Open the Editor'); await p.waitForTimeout(3000);
  let M = null;
  for (let i = 0; i < 80; i++) { M = await p.evaluate(() => window.__forgeBiLast && window.__forgeLib ? window.__forgeLib.meta() : null); if (M) break; await p.waitForTimeout(5000); }
  const ing = M && M['ingenium:newest'];
  ok(ing && ing.version === '9.19' && ing.size > 133169152, 'the library keeps Ingenium 9.19, larger than one record of Chromium can hold', ing && { version: ing.version, size: ing.size });
  const keys = await p.evaluate(() => new Promise(res => { const q = indexedDB.open('forge-applib'); q.onsuccess = () => { const t = q.result.transaction('bytes', 'readonly'), s = t.objectStore('bytes'), k = s.getAllKeys(), h = s.get('ingenium:newest'), c = s.get('clavis:newest');
    t.oncomplete = () => res({ keys: k.result, head: h.result && { parts: h.result.parts, piece: h.result.piece, size: h.result.size, bytes: !!h.result.bytes }, clavis: c.result && { parts: c.result.parts || 0, n: c.result.bytes ? c.result.bytes.byteLength : 0 } }); }; }));
  const pieces = keys.keys.filter(k => /^ingenium:newest#/.test(k));
  ok(keys.head && keys.head.parts === 3 && keys.head.piece === 67108864 && keys.head.size === ing.size && !keys.head.bytes && pieces.join() === 'ingenium:newest#001,ingenium:newest#002,ingenium:newest#003', 'it is kept in three pieces of 64 MiB at most, named by its own record', { head: keys.head, pieces });
  ok(keys.clavis && keys.clavis.parts === 0 && keys.clavis.n === M['clavis:newest'].size && !keys.keys.some(k => /^clavis:newest#/.test(k)), 'Clavis, smaller, is kept in one record, as before', keys.clavis);
  const back = await p.evaluate(() => window.__forgeLib.meta().then(M => Promise.all(['ingenium:newest', 'clavis:newest'].map(id => window.__forgeLib.bytes(id).then(b => window.__forgeLib.sha(new Uint8Array(b)).then(h => ({ id, n: b.byteLength, h, size: M[id].size, want: M[id].sha256 })))))));
  ok(back.every(x => x.n === x.size && x.h === x.want), 'each is read back whole, its fingerprint intact', back.map(x => ({ id: x.id, n: x.n, same: x.h === x.want })));
  const moved = await p.evaluate(() => window.__forgeLib.meta().then(M => { const m0 = M['ingenium:newest']; return window.__forgeLib.bytes('ingenium:newest').then(b => {
    const tail = new TextEncoder().encode('\n<!-- t_681_pieces: a changed copy -->\n'), u = new Uint8Array(b.byteLength + tail.length); u.set(new Uint8Array(b)); u.set(tail, b.byteLength);
    return window.__forgeLib.sha(u).then(h2 => window.__forgeLib.keepRaw(Object.assign({}, m0, { size: u.length, sha256: h2, source: 'made' }), u, 'newest').then(() => window.__forgeLib.meta()).then(M2 =>
      Promise.all(['ingenium:newest', 'ingenium:earlier'].map(id => window.__forgeLib.bytes(id).then(x => x ? window.__forgeLib.sha(new Uint8Array(x)) : null))).then(hs => ({ newest: hs[0] === h2, earlier: hs[1] === m0.sha256, metaEarlier: M2['ingenium:earlier'] && M2['ingenium:earlier'].sha256 === m0.sha256 })))); }); }));
  ok(moved.newest && moved.earlier && moved.metaEarlier, 'keeping a changed copy moves 9.19, in its pieces, to the earlier copy whole', moved);
  const dropped = await p.evaluate(() => window.__forgeLib.drop('ingenium', 'earlier').then(() => new Promise(res => { const q = indexedDB.open('forge-applib'); q.onsuccess = () => { const k = q.result.transaction('bytes', 'readonly').objectStore('bytes').getAllKeys(); k.onsuccess = () => res(k.result.filter(x => /^ingenium:/.test(x))); }; })));
  ok(dropped.indexOf('ingenium:earlier') < 0 && !dropped.some(x => /^ingenium:earlier#/.test(x)) && dropped.filter(x => /^ingenium:newest#/.test(x)).length === 3, 'dropping the earlier copy drops its pieces, and leaves the newest whole', dropped);
  ok(!errs.length, 'no page error', errs);
  console.log(pass + ' passed, ' + fail + ' failed'); await b.close(); process.exit(fail ? 1 : 0);
})();
