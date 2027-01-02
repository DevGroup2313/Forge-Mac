// THE FORGE  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved.
// NO LICENCE IS GRANTED. See LICENCE.txt.
// The Forge 681, as 679: the Offline Project's row shows in the Editor's switch only where The Forge carries the hall: in the app's page
// (which carries its apps), not in its lean copy (the one Ingenium's library carries, with no apps and no hall beside it).
//   node t_681_lean.js FULL_URL LEAN_URL
const { chromium } = require('playwright');
const [full, lean] = process.argv.slice(2);
let pass = 0, fail = 0;
const ok = (c, what, got) => { if (c) { pass++; console.log('PASS', what); } else { fail++; console.log('FAIL', what, got === undefined ? '' : JSON.stringify(got).slice(0, 300)); } };
async function rows(b, url) {
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 160)));
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(5000);
  await p.click('text=Open the Editor'); await p.waitForTimeout(3000);
  const r = await p.evaluate(() => ({ op: !!document.querySelector('#edAppSeg > button[data-op]'), clavis: !!document.querySelector('#edAppSeg > button[data-app="clavis"]'), meta: !!document.getElementById('forge-bi-meta') }));
  await p.waitForTimeout(1500);
  r.opLater = await p.evaluate(() => !!document.querySelector('#edAppSeg > button[data-op]'));
  r.errs = errs; await p.context().close(); return r;
}
(async () => {
  const b = await chromium.launch();
  const f = await rows(b, full), l = await rows(b, lean);
  ok(f.meta && f.op && f.opLater && f.clavis, 'the app\'s page shows the Offline Project\'s row, and Clavis\'s', f);
  ok(!l.meta && !l.op && !l.opLater && l.clavis, 'its lean copy shows Clavis\'s row but not the Offline Project\'s, which it does not carry', l);
  ok(f.errs.length === 0 && l.errs.length === 0, 'no page error', f.errs.concat(l.errs).slice(0, 4));
  await b.close(); console.log(pass + ' passed, ' + fail + ' failed'); process.exit(fail ? 1 : 0);
})();
