// node tests/t_681_carry.js <url of a 681 page> <label> : The Forge 681 keeps the apps it carries at their newest builds,
// Ingenium 9.19 (larger than one IndexedDB record of Chromium can hold, so kept in pieces) in place of 680's Ingenium 9.18
// The page is given as a device opens it: the quick page served with its parts beside it (the Mac, Fire, iPhone and iPad), the
// Windows quick page opened from the disk with its parts as scripts, or the full page. Whichever way, the library must keep Ingenium,
// Carpe Diem, Inkwell, Clavis and The Forge's own copy at the versions the page names, each by its size and fingerprint, none refused.
const pw = require('playwright');
const [U, LABEL] = process.argv.slice(2);
const WANT = { ingenium: '9.19', cd: '1123', inkwell: '7.58', clavis: '224', forge: '681' };
const NOT_ING = '8debeeae102bafcc';  // the fingerprint's start of 680's copy of Ingenium (9.18 as released)
let pass = 0, fail = 0;
const ok = (c, m, d) => { console.log((c ? 'PASS ' : 'FAIL ') + '[' + LABEL + '] ' + m + (d !== undefined && !c ? '  ' + JSON.stringify(d).slice(0, 700) : '')); c ? pass++ : fail++; };
async function ready(p) {
  await p.waitForFunction(() => { const b = document.getElementById('forge-boot'); return !b || b.classList.contains('fb-gone'); }, null, { timeout: 300000 });
  await p.waitForTimeout(1500);
}
const lib = p => p.evaluate(() => new Promise(res => { const r = indexedDB.open('forge-applib', 1); r.onsuccess = () => { const d = r.result; if (!d.objectStoreNames.contains('meta')) return res({});
  const out = {}, c = d.transaction('meta', 'readonly').objectStore('meta').openCursor(); c.onsuccess = () => { const k = c.result; if (k) { out[k.value.id] = { version: k.value.version, sha256: k.value.sha256, size: k.value.size }; k.continue(); } else res(out); }; c.onerror = () => res(out); };
  r.onerror = () => res({}); }));
(async () => {
  const b = await pw.chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--allow-file-access-from-files'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(U, { timeout: 300000 }); await ready(p);
  const M = await p.evaluate(() => JSON.parse(document.getElementById('forge-bi-meta').textContent).apps);
  const V = Object.fromEntries(M.map(a => [a.key, String(a.version)]));
  ok(JSON.stringify(V) === JSON.stringify(Object.fromEntries(Object.keys(V).map(k => [k, WANT[k]]))) && Object.keys(V).length === 5, 'the page names the newest builds: ' + JSON.stringify(V), V);
  const ING = M.find(a => a.key === 'ingenium');
  ok(ING && !String(ING.sha256).startsWith(NOT_ING), 'its Ingenium is not the copy 680 carried (9.18)', ING && ING.sha256);
  const deferred = await p.evaluate(() => [...document.querySelectorAll('script[data-defer]')].map(e => e.id + ' ' + e.getAttribute('data-defer')));
  console.log('  parts still beside the page at the start: ' + (deferred.join('; ') || 'none (the full page)'));
  await p.evaluate(() => { try { const k = [...document.querySelectorAll('[data-lib="seed"]')][0]; if (k) k.click(); else seed(true); } catch (e) { try { seed(true); } catch (x) {} } });
  let L = {};
  for (let i = 0; i < 360; i++) { L = await lib(p); if (Object.keys(L).filter(k => /:newest$/.test(k)).length >= 5 && await p.evaluate(() => !!window.__forgeBiLast)) break; await p.waitForTimeout(1000); }
  const last = await p.evaluate(() => window.__forgeBiLast);
  ok(last && !last.failed, 'the library keeps the apps the Forge carries, none refused', last);
  for (const a of M) ok(L[a.key + ':newest'] && L[a.key + ':newest'].sha256 === a.sha256 && L[a.key + ':newest'].size === a.size && L[a.key + ':newest'].version === String(a.version),
    a.title + ' ' + a.version + ' kept by its size and fingerprint', L[a.key + ':newest']);
  const left = await p.evaluate(() => document.querySelectorAll('script[data-defer]').length);
  ok(left === 0, 'every part was read from beside the page when wanted', left);
  ok(errs.length === 0, 'no page error', errs);
  await b.close(); console.log((fail ? 'FAILED ' : 'PASSED ') + '[' + LABEL + '] ' + pass + '/' + (pass + fail)); process.exit(fail ? 1 : 0);
})();
