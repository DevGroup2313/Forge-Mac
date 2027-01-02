// node tests/t_681_over_680.js <url of a 680 page> <url of a 681 page> <label> : a device that kept The Forge 680's apps, then opens 681
// Both pages must be on one origin (one library). The Forge 680 is opened first and its library kept, as on a device that had 680;
// then 681 is opened. Its library must then keep Ingenium 9.19 as the newest copy, in pieces (Chromium holds at most 127 MiB in one
// record), and 680's copy, Ingenium 9.18 in one record, beside it as the earlier one, each read back whole, as the library's rule says (decide: the same build from the Forge itself moves the copy
// kept so far to the earlier place); Carpe Diem and Inkwell, unchanged, are already kept; none refused, no page error.
const pw = require('playwright');
const [U680, U681, LABEL] = process.argv.slice(2);
const OLD_ING = '8debeeae102bafcc';  // the fingerprint's start of 680's copy of Ingenium (9.18 as released)
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + '[' + LABEL + '] ' + m + (d !== undefined && !c ? '  ' + JSON.stringify(d).slice(0, 700) : '')); c ? pass++ : fail++; };
async function ready(p) {
  await p.waitForFunction(() => { const b = document.getElementById('forge-boot'); return !b || b.classList.contains('fb-gone'); }, null, { timeout: 300000 });
  await p.waitForTimeout(1500);
}
const lib = p => p.evaluate(() => new Promise(res => { const r = indexedDB.open('forge-applib', 1); r.onsuccess = () => { const d = r.result; if (!d.objectStoreNames.contains('meta')) return res({});
  const out = {}, c = d.transaction('meta', 'readonly').objectStore('meta').openCursor(); c.onsuccess = () => { const k = c.result; if (k) { out[k.value.id] = { version: k.value.version, sha256: k.value.sha256, size: k.value.size }; k.continue(); } else res(out); }; c.onerror = () => res(out); };
  r.onerror = () => res({}); }));
async function keep(p) {   // the library kept as a person's press on its key keeps it (seed), then read when it has finished
  await p.evaluate(() => { window.__forgeBiLast = null; try { const k = [...document.querySelectorAll('[data-lib="seed"]')][0]; if (k) k.click(); else seed(true); } catch (e) { try { seed(true); } catch (x) {} } });
  for (let i = 0; i < 360; i++) { if (await p.evaluate(() => !!window.__forgeBiLast)) break; await p.waitForTimeout(1000); }
  return { last: await p.evaluate(() => window.__forgeBiLast), L: await lib(p) };
}
(async () => {
  const b = await pw.chromium.launch({ args: ['--js-flags=--max-old-space-size=8192'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  // 1. The Forge 680, as on a device that had it
  await p.goto(U680, { timeout: 300000 }); await ready(p);
  const A = await keep(p);
  ok(A.last && !A.last.failed && A.L['ingenium:newest'] && String(A.L['ingenium:newest'].sha256).startsWith(OLD_ING),
    '680 kept its apps, its copy of Ingenium 9.18 the newest', { last: A.last, ing: A.L['ingenium:newest'] });
  // 2. The Forge 681 on the same device
  await p.goto(U681, { timeout: 300000 }); await ready(p);
  const M = await p.evaluate(() => JSON.parse(document.getElementById('forge-bi-meta').textContent).apps);
  const ING = M.find(a => a.key === 'ingenium'), SELF = M.find(a => a.key === 'forge');
  const Z = await keep(p);
  ok(Z.last && !Z.last.failed, '681 keeps the apps it carries, none refused', Z.last);
  ok(Z.L['ingenium:newest'] && Z.L['ingenium:newest'].sha256 === ING.sha256 && Z.L['ingenium:newest'].size === ING.size,
    'Ingenium 9.19 is now the newest copy', Z.L['ingenium:newest']);
  ok(Z.L['ingenium:earlier'] && String(Z.L['ingenium:earlier'].sha256).startsWith(OLD_ING), '680\'s copy of Ingenium 9.18 is kept beside it, as the earlier one', Z.L['ingenium:earlier']);
  ok(Z.L['forge:newest'] && Z.L['forge:newest'].sha256 === SELF.sha256 && Z.L['forge:earlier'] && Z.L['forge:earlier'].version === '680',
    'The Forge\'s own copy: 681 the newest, 680 the earlier', { n: Z.L['forge:newest'], e: Z.L['forge:earlier'] });
  for (const k of ['cd', 'inkwell', 'clavis']) { const a = M.find(x => x.key === k);
    ok(Z.L[k + ':newest'] && Z.L[k + ':newest'].sha256 === a.sha256 && !Z.L[k + ':earlier'], a.title + ' ' + a.version + ' already kept, unchanged', { n: Z.L[k + ':newest'], e: Z.L[k + ':earlier'] }); }
  const R = await p.evaluate(() => new Promise(res => { const q = indexedDB.open('forge-applib'); q.onsuccess = () => { const t = q.result.transaction('bytes', 'readonly'), s = t.objectStore('bytes'), n = s.get('ingenium:newest'), e = s.get('ingenium:earlier'), k = s.getAllKeys();
    t.oncomplete = () => res({ n: n.result && { parts: n.result.parts || 0, one: !!n.result.bytes }, e: e.result && { parts: e.result.parts || 0, one: !!e.result.bytes }, pieces: k.result.filter(x => /^ingenium:/.test(x) && /#/.test(x)) }); }; }));
  ok(R.n && R.n.parts === 3 && !R.n.one && R.e && R.e.one && !R.e.parts && R.pieces.join() === 'ingenium:newest#001,ingenium:newest#002,ingenium:newest#003', '9.19 is kept in three pieces, 9.18 in one record, as 680 kept it', R);
  const W = await p.evaluate(() => window.__forgeLib.meta().then(M => Promise.all(['ingenium:newest', 'ingenium:earlier'].map(id => window.__forgeLib.bytes(id).then(b => b ? window.__forgeLib.sha(new Uint8Array(b)).then(h => ({ id, n: b.byteLength, ok: h === M[id].sha256 && b.byteLength === M[id].size })) : { id, n: 0, ok: false })))));
  ok(W.every(x => x.ok), 'both copies of Ingenium are read back whole, each by its fingerprint', W);
  ok(errs.length === 0, 'no page error', errs);
  await b.close(); console.log((fail ? 'FAILED ' : 'PASSED ') + '[' + LABEL + '] ' + pass + '/' + (pass + fail)); process.exit(fail ? 1 : 0);
})();
