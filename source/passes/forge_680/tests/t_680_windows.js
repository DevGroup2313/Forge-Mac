// THE FORGE  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved.
// NO LICENCE IS GRANTED. See LICENCE.txt.
// The Forge 680, as 679, on Windows' layout: The Forge opened from the disk, as its Windows app opens it, and The Offline Project served on the
// fixed local port the app gives it (offline_project_url), opened in a full view inside The Forge, its key back closing the view.
//   node t_680_windows.js file:///.../the_forge.html http://127.0.0.1:PORT/index.html?from=forge OUT_DIR
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const [url, opUrl, out] = process.argv.slice(2);
let pass = 0, fail = 0;
const ok = (c, what, got) => { if (c) { pass++; console.log('PASS', what); } else { fail++; console.log('FAIL', what, got === undefined ? '' : JSON.stringify(got).slice(0, 300)); } };
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const errs = [];
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(u => { window.pywebview = { api: { offline_project_url: () => Promise.resolve({ url: u }) } }; }, opUrl);
  const p = await ctx.newPage(); p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(5000);
  await p.click('text=Open the Editor'); await p.waitForTimeout(3000);
  await p.waitForFunction(() => window.__forgeLib && window.__forgeLib.meta, null, { timeout: 60000 }); let kept = {};
  for (let i = 0; i < 60; i++) { kept = await p.evaluate(() => window.__forgeLib.meta().then(M => { const o = {}; Object.keys(M || {}).forEach(k => { if (/:newest$/.test(k)) o[k] = M[k].version || ''; }); return o; })); if (kept['clavis:newest']) break; await p.waitForTimeout(2000); }
  ok(kept['clavis:newest'] === '224', 'from the disk, the library keeps Clavis 224 from its script part', kept);
  const r = await p.evaluate(() => { const e = document.querySelector('.hd-appkey-wrap'); const q = e.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2]; });
  await p.mouse.click(r[0], r[1]); await p.waitForTimeout(700);
  await p.click('#edAppSeg > button[data-op]'); await p.waitForTimeout(500);
  await p.click('#forgeOpCard .fo-key'); await p.waitForTimeout(1500);
  let hf = null; for (let i = 0; i < 90 && !hf; i++) { hf = p.frames().find(f => f.url().indexOf(opUrl.split('?')[0]) === 0); if (!hf) await p.waitForTimeout(1000); }
  ok(!!hf, 'from the disk, the key opens the Offline Project at the address the app gives it', hf && hf.url());
  await hf.waitForFunction(() => !!window.__opHall && !!document.getElementById('forgeBack'), null, { timeout: 120000 }); await p.waitForTimeout(1500);
  await hf.evaluate(() => { location.hash = '#inkwell'; }); let st = '';
  for (let i = 0; i < 60; i++) { await p.waitForTimeout(1000); st = await hf.evaluate(() => { const v = document.getElementById('veil'); return v ? getComputedStyle(v).opacity : '1'; }); if (st === '0') break; }
  ok(st === '0', 'served, its rooms open (Inkwell\'s room, which a page from the disk cannot open)', st);
  await hf.evaluate(() => { location.hash = ''; }); await p.waitForTimeout(800);
  await hf.click('#forgeBack'); await p.waitForTimeout(700);
  ok(await p.evaluate(() => document.getElementById('forgeOpView').hidden && !!document.getElementById('edAppSeg')), 'its key back closes the view, across the two addresses');
  ok(errs.length === 0, 'no page error', errs.slice(0, 4));
  await b.close(); console.log(pass + ' passed, ' + fail + ' failed'); process.exit(fail ? 1 : 0);
})();
