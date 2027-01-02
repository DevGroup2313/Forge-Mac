// node tests/t_680_over_680.js <url of a 679 page> <url of a 680 page> <label> : a device that kept The Forge 679's apps, then opens 680
// Both pages must be on one origin (one library). The Forge 679 is opened first and its library kept, as on a device that had 679;
// then 680 is opened. Its library must then keep the released Ingenium 9.18 as the newest copy, and 679's copy of 9.18 (made before
// that release) beside it as the earlier one, as the library's rule says (decide: the same build from the Forge itself moves the copy
// kept so far to the earlier place); Carpe Diem and Inkwell, unchanged, are already kept; none refused, no page error.
const pw = require('playwright');
const [U679, U680, LABEL] = process.argv.slice(2);
const OLD_ING = '17d01d231c2671de';  // the fingerprint's start of 679's copy of Ingenium, made before 9.18 was released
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
  // 1. The Forge 679, as on a device that had it
  await p.goto(U679, { timeout: 300000 }); await ready(p);
  const A = await keep(p);
  ok(A.last && !A.last.failed && A.L['ingenium:newest'] && String(A.L['ingenium:newest'].sha256).startsWith(OLD_ING),
    '679 kept its apps, its own copy of Ingenium 9.18 the newest', { last: A.last, ing: A.L['ingenium:newest'] });
  // 2. The Forge 680 on the same device
  await p.goto(U680, { timeout: 300000 }); await ready(p);
  const M = await p.evaluate(() => JSON.parse(document.getElementById('forge-bi-meta').textContent).apps);
  const ING = M.find(a => a.key === 'ingenium'), SELF = M.find(a => a.key === 'forge');
  const Z = await keep(p);
  ok(Z.last && !Z.last.failed, '680 keeps the apps it carries, none refused', Z.last);
  ok(Z.L['ingenium:newest'] && Z.L['ingenium:newest'].sha256 === ING.sha256 && Z.L['ingenium:newest'].size === ING.size,
    'the released Ingenium 9.18 is now the newest copy', Z.L['ingenium:newest']);
  ok(Z.L['ingenium:earlier'] && String(Z.L['ingenium:earlier'].sha256).startsWith(OLD_ING), '679\'s copy of Ingenium 9.18 is kept beside it, as the earlier one', Z.L['ingenium:earlier']);
  ok(Z.L['forge:newest'] && Z.L['forge:newest'].sha256 === SELF.sha256 && Z.L['forge:earlier'] && Z.L['forge:earlier'].version === '679',
    'The Forge\'s own copy: 680 the newest, 679 the earlier', { n: Z.L['forge:newest'], e: Z.L['forge:earlier'] });
  for (const k of ['cd', 'inkwell', 'clavis']) { const a = M.find(x => x.key === k);
    ok(Z.L[k + ':newest'] && Z.L[k + ':newest'].sha256 === a.sha256 && !Z.L[k + ':earlier'], a.title + ' ' + a.version + ' already kept, unchanged', { n: Z.L[k + ':newest'], e: Z.L[k + ':earlier'] }); }
  ok(errs.length === 0, 'no page error', errs);
  await b.close(); console.log((fail ? 'FAILED ' : 'PASSED ') + '[' + LABEL + '] ' + pass + '/' + (pass + fail)); process.exit(fail ? 1 : 0);
})();
