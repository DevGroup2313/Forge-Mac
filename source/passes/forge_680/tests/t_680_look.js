// THE FORGE  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved.
// NO LICENCE IS GRANTED. See LICENCE.txt.
// The Forge 680, as 679: the Offline Project opened from The Forge wears The Forge's look, Day or Night, whatever the device's, and turns
// with it at once; a look she chooses in the hall still wins. Run with the device at Night and The Forge by Day, on a desktop (the
// full view inside The Forge) and on a phone (the hall in place of The Forge, with its key back).
//   node t_680_look.js URL OUT_DIR
const { chromium, devices } = require('playwright');
const fs = require('fs'); const path = require('path');
const [url, out] = process.argv.slice(2);
let pass = 0, fail = 0;
const ok = (c, what, got) => { if (c) { pass++; console.log('PASS', what); } else { fail++; console.log('FAIL', what, got === undefined ? '' : JSON.stringify(got).slice(0, 300)); } };
async function toCard(p) {
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(5000);
  await p.click('text=Open the Editor'); await p.waitForTimeout(3000);
  const r = await p.evaluate(() => { const e = document.querySelector('.hd-appkey-wrap'); const q = e.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2]; });
  await p.mouse.click(r[0], r[1]); await p.waitForTimeout(700);
  await p.click('#edAppSeg > button[data-op]'); await p.waitForTimeout(500);
}
const hallLook = f => f.evaluate(() => document.documentElement.getAttribute('data-theme'));
// The Forge's look turned as her own key turns it (cdToggleTheme)
const forgeLook = (p, night) => p.evaluate(n => { if ((document.body.getAttribute('data-theme') === 'night') !== n) window.cdToggleTheme(); }, night);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const errs = [];
  // the desktop: the full view inside The Forge
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: 'dark' })).newPage();
  p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await toCard(p);
  ok(await p.evaluate(() => document.body.getAttribute('data-theme')) !== 'night', 'The Forge is by Day while the device is at Night');
  await p.click('#forgeOpCard .fo-key');
  let hf = null; for (let i = 0; i < 90 && !hf; i++) { hf = p.frames().find(f => /the_offline_project\/index\.html/.test(f.url())); if (!hf) await p.waitForTimeout(1000); }
  await hf.waitForFunction(() => !!document.getElementById('forgeBack'), null, { timeout: 120000 }); await p.waitForTimeout(1500);
  ok(/[?&]look=day(&|$)/.test(hf.url()) && await hallLook(hf) === 'light', 'the hall opens by Day, as The Forge is, not at Night as the device is', [hf.url(), await hallLook(hf)]);
  const dayKey = await hf.evaluate(() => getComputedStyle(document.getElementById('forgeBack')).backgroundColor);
  await forgeLook(p, true); await p.waitForTimeout(900);
  const nightKey = await hf.evaluate(() => getComputedStyle(document.getElementById('forgeBack')).backgroundColor);
  ok(await hallLook(hf) === 'dark' && dayKey !== nightKey, 'when The Forge turns to Night, the hall and its key back turn with it at once', [await hallLook(hf), dayKey, nightKey]);
  ok(await p.evaluate(() => getComputedStyle(document.getElementById('forgeOpView')).backgroundColor) === 'rgb(18, 16, 26)', 'the view\'s own ground is the Night one');
  await p.screenshot({ path: path.join(out, 'op-view-night.png') });
  await forgeLook(p, false); await p.waitForTimeout(900);
  ok(await hallLook(hf) === 'light', 'and back to Day with The Forge');
  await hf.click('#themeKey'); await p.waitForTimeout(500);
  const chosen = await hf.evaluate(() => [document.documentElement.getAttribute('data-theme'), localStorage.getItem('op:theme')]);
  await forgeLook(p, true); await p.waitForTimeout(500);
  await forgeLook(p, false); await p.waitForTimeout(900);
  ok(chosen[0] === 'dark' && chosen[1] === 'dark' && await hallLook(hf) === 'dark', 'a look she chooses in the hall still wins over The Forge\'s', [chosen, await hallLook(hf)]);
  await hf.evaluate(() => localStorage.removeItem('op:theme'));
  await hf.click('#forgeBack'); await p.waitForTimeout(600);
  await forgeLook(p, true); await p.waitForTimeout(300);
  await p.click('#edAppSeg > button[data-op]').catch(() => {}); await p.waitForTimeout(300);
  await p.evaluate(() => window.__forgeOP.open()); await p.waitForTimeout(1500);
  ok(await hallLook(hf) === 'dark' && await p.evaluate(() => !document.getElementById('forgeOpView').hidden), 'opened again after The Forge turned to Night, the same hall (not loaded again) wears Night', await hallLook(hf));
  await forgeLook(p, false); await p.waitForTimeout(700);
  await p.evaluate(() => window.cdThemeAuto(true)); await p.waitForTimeout(1200);
  ok(await p.evaluate(() => document.body.getAttribute('data-theme')) === 'night' && await hallLook(hf) === 'dark', 'with The Forge on Auto, it turns to Night by itself with the device, and the hall with it', await hallLook(hf));
  await p.evaluate(() => window.cdThemeAuto(false)); await forgeLook(p, false); await p.waitForTimeout(300);
  // a phone: the hall in place of The Forge
  const ph = await (await b.newContext({ ...devices['iPhone 13'], colorScheme: 'dark' })).newPage();
  ph.on('pageerror', e => errs.push('phone: ' + String(e).slice(0, 200)));
  await ph.goto(url, { waitUntil: 'load' }); await ph.waitForTimeout(5000);
  await forgeLook(ph, false); await ph.waitForTimeout(300);
  await ph.evaluate(() => window.__forgeOP.open());
  await ph.waitForURL(/the_offline_project\/index\.html\?from=forge&look=day/, { timeout: 60000 });
  await ph.waitForFunction(() => !!document.getElementById('forgeBack'), null, { timeout: 120000 }); await ph.waitForTimeout(1500);
  ok(await ph.evaluate(() => document.documentElement.getAttribute('data-theme')) === 'light', 'on a phone, the hall in place of The Forge opens by Day, as The Forge was');
  await ph.screenshot({ path: path.join(out, 'phone-hall-day.png') });
  await ph.click('#forgeBack'); await ph.waitForURL(/the_forge\.html/, { timeout: 60000 }); await ph.waitForTimeout(1500);
  ok(/the_forge\.html/.test(ph.url()), 'its key back brings The Forge back', ph.url());
  ok(errs.length === 0, 'no page error', errs.slice(0, 4));
  await b.close(); console.log(pass + ' passed, ' + fail + ' failed'); process.exit(fail ? 1 : 0);
})();
