// THE FORGE  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved.
// NO LICENCE IS GRANTED. See LICENCE.txt.
// The Forge 681 (2 January 2027), what 679 brought, still as it was: Clavis among the apps it carries, The Offline Project carried whole, and the Editor's switch raised.
// Her words: "Carry it whole"; "I also want for Clavis to be added to the Forge in addition to the Offline Project"; of the switch's
// list, "remove the light blue shading of the selected app ... give it the animated popped out 3D raised upon hover look"; of the two
// ways shown, "B flat with a tick". Run on the app's layout, served (the quick page, the_forge_parts made whole, the_offline_project):
//   node t_681.js http://127.0.0.1:PORT/the_forge.html OUT_DIR
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const [url, out] = process.argv.slice(2);
let pass = 0, fail = 0;
const ok = (c, what, got) => { if (c) { pass++; console.log('PASS', what); } else { fail++; console.log('FAIL', what, got === undefined ? '' : JSON.stringify(got).slice(0, 300)); } };
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const errs = [];
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(5000);
  await p.click('text=Open the Editor'); await p.waitForTimeout(3000);
  ok(await p.evaluate(() => /pass:"681"/.test(document.documentElement.innerHTML.slice(0, 4000000)) || (window.CD_BUILD && window.CD_BUILD.pass === '681')), 'the page is The Forge 681');
  // the library keeps the apps it carries, Clavis among them (every part read from beside the page)
  await p.waitForFunction(() => window.__forgeLib && window.__forgeLib.meta, null, { timeout: 60000 });
  let kept = {};
  for (let i = 0; i < 60; i++) { kept = await p.evaluate(() => window.__forgeLib.meta().then(M => { const o = {}; Object.keys(M || {}).forEach(k => { if (/:newest$/.test(k)) o[k] = M[k].version || ''; }); return o; })); if (kept['clavis:newest']) break; await p.waitForTimeout(2000); }
  ok(kept['clavis:newest'] === '224' && kept['ingenium:newest'] === '9.19' && kept['cd:newest'] && kept['inkwell:newest'], 'the library keeps Ingenium 9.19 and Clavis 224 beside Carpe Diem and Inkwell', kept);
  // the switch: its rows, in order
  const openSwitch = async () => { const r = await p.evaluate(() => { const e = document.querySelector('.hd-appkey-wrap'); const q = e.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2]; }); await p.mouse.click(r[0], r[1]); await p.waitForTimeout(700); };
  await openSwitch();
  const rows = await p.evaluate(() => [...document.querySelectorAll('#edAppSeg > button')].filter(x => x.offsetParent).map(x => (x.querySelector('.edapp-n') || x).textContent.trim()));
  ok(JSON.stringify(rows) === JSON.stringify(['Carpe Diem', 'The Forge', 'Inkwell', 'Ingenium', 'Clavis', 'The Offline Project', 'Another app']), 'the switch lists Clavis and The Offline Project before Another app', rows);
  const sealed = await p.evaluate(() => ['clavis'].map(k => { const b = document.querySelector('#edAppSeg > button[data-app="' + k + '"]'); return !!(b && b.querySelector('img.edapp-seal.day') && b.querySelector('img.edapp-seal.night')); }).concat([!!document.querySelector('#edAppSeg > button[data-op] img.edapp-seal.day')]));
  ok(sealed.every(Boolean), 'Clavis and The Offline Project each have a seal by Day and by Night', sealed);
  // B: the chosen app flat, in bold ink, with a tick, no blue; the row under the pointer raised; none raised at rest
  const looks = async night => {
    await p.mouse.move(5, 890); await p.waitForTimeout(400);
    const rest = await p.evaluate(() => { const bs = [...document.querySelectorAll('#edAppSeg > button')].filter(x => x.offsetParent);
      const c = bs.find(x => x.getAttribute('aria-pressed') === 'true'); const cs = getComputedStyle(c), after = getComputedStyle(c, '::after');
      return { raised: bs.filter(x => getComputedStyle(x).transform !== 'none').length, chosenBg: cs.backgroundColor, chosenWeight: getComputedStyle(c.querySelector('.edapp-n')).fontWeight, tick: after.content, color: cs.color }; });
    const r = await p.evaluate(() => { const b = document.querySelector('#edAppSeg > button[data-app="clavis"]').getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; });
    await p.mouse.move(r[0], r[1]); await p.waitForTimeout(450);
    const hov = await p.evaluate(() => { const b = document.querySelector('#edAppSeg > button[data-app="clavis"]'); const cs = getComputedStyle(b); return { transform: cs.transform, bg: cs.backgroundColor, shadow: cs.boxShadow.slice(0, 40) }; });
    const lbl = night ? 'by Night' : 'by Day';
    ok(rest.raised === 0 && /rgba\(0, 0, 0, 0\)|transparent/.test(rest.chosenBg) && rest.chosenWeight === '700' && /\u2713/.test(rest.tick), 'at rest no row is raised, and the chosen app lies flat in bold ink with a tick, no blue fill, ' + lbl, rest);
    ok(/matrix\(1, 0, 0, 1, 0, -2\)/.test(hov.transform) && hov.bg === (night ? 'rgb(27, 33, 41)' : 'rgb(247, 248, 250)') && hov.shadow !== 'none', 'the row under the pointer rises in The Forge\'s own key face, ' + lbl, hov);
    const box = await p.evaluate(() => { const q = document.querySelector('.hd-appkey-wrap > .hd-panel').getBoundingClientRect(); return { x: q.x, y: q.y, w: q.width, h: q.height }; });
    await p.screenshot({ path: path.join(out, 'switch-' + (night ? 'night' : 'day') + '.png'), clip: { x: box.x - 10, y: box.y - 46, width: box.w + 20, height: Math.min(box.h, 470) + 52 } });
  };
  await looks(false);
  await p.evaluate(() => document.body.setAttribute('data-theme', 'night')); await p.waitForTimeout(500);
  await looks(true);
  await p.evaluate(() => document.body.removeAttribute('data-theme')); await p.waitForTimeout(300);
  // Clavis opens in the Editor
  await p.click('#edAppSeg > button[data-app="clavis"]'); await p.waitForTimeout(1500);
  let title = '';
  for (let i = 0; i < 40 && !/^Clavis/.test(title); i++) { await p.waitForTimeout(1000); title = await p.evaluate(() => { try { const f = document.getElementById('frame'); return (f && f.contentDocument && f.contentDocument.title) || ''; } catch (e) { return ''; } }); }
  ok(/^Clavis/.test(title), 'choosing Clavis opens it in the Editor\'s preview', title);
  // The Offline Project: its card in the preview, by Day and by Night, and its key opens the hall with its studio and a key back
  await openSwitch();
  await p.click('#edAppSeg > button[data-op]'); await p.waitForTimeout(600);
  const cardOn = await p.evaluate(() => { const c = document.getElementById('forgeOpCard'); return !!c && !c.hidden && /Open The Offline Project/.test(c.textContent); });
  ok(cardOn, 'choosing The Offline Project shows its card in the preview, with the key that opens it');
  const cbox = await p.evaluate(() => { const q = document.getElementById('forgeOpCard').getBoundingClientRect(); return { x: q.x, y: q.y, w: q.width, h: q.height }; });
  await p.screenshot({ path: path.join(out, 'card-day.png'), clip: { x: cbox.x, y: cbox.y, width: cbox.w, height: cbox.h } });
  await p.evaluate(() => document.body.setAttribute('data-theme', 'night')); await p.waitForTimeout(400);
  const cardNight = await p.evaluate(() => getComputedStyle(document.querySelector('#forgeOpCard .fo-card')).backgroundColor);
  ok(cardNight === 'rgb(21, 26, 32)', 'its card has its own Night look', cardNight);
  await p.screenshot({ path: path.join(out, 'card-night.png'), clip: { x: cbox.x, y: cbox.y, width: cbox.w, height: cbox.h } });
  await p.evaluate(() => document.body.removeAttribute('data-theme'));
  await p.click('#forgeOpCard .fo-key'); await p.waitForTimeout(1500);
  const fr = () => p.frames().find(f => /the_offline_project\/index\.html\?from=forge/.test(f.url()));
  let hf = null; for (let i = 0; i < 90 && !hf; i++) { hf = fr(); if (!hf) await p.waitForTimeout(1000); }
  ok(!!hf && await p.evaluate(() => { const o = document.getElementById('forgeOpView'); return !!o && !o.hidden; }), 'its key opens the Offline Project in a full view of its own inside The Forge', hf && hf.url());
  await hf.waitForFunction(() => !!window.__opHall && !!document.getElementById('authorKey') && !!document.getElementById('forgeBack'), null, { timeout: 120000 }); await p.waitForTimeout(1200);
  const hall = await hf.evaluate(() => { const k = document.getElementById('forgeBack').getBoundingClientRect(); return { back: k.width > 0 && k.left >= 0 && k.bottom <= innerHeight, author: document.querySelector('#authorKey .word').textContent.trim(), wide: document.documentElement.scrollWidth - innerWidth }; });
  ok(hall.back && hall.author === 'Author' && hall.wide <= 0, 'the hall has its Author key, a key back to The Forge, and no sideways scroll bar', hall);
  await hf.click('#authorKey'); await hf.waitForTimeout(600);
  ok(await hf.evaluate(() => !document.getElementById('opStudio').hidden && document.querySelectorAll('#opStudio .ops-mode .key').length === 2), 'its Author Studio opens, with both editing rules');
  await p.screenshot({ path: path.join(out, 'op-view-day.png') });
  await hf.click('#authorKey'); await hf.waitForTimeout(300); await hf.click('#forgeBack'); await p.waitForTimeout(700);
  ok(await p.evaluate(() => document.getElementById('forgeOpView').hidden && !document.documentElement.classList.contains('forge-op-open') && !!document.getElementById('edAppSeg')), 'its key back closes the view, and The Forge is as it was beneath');
  ok(errs.length === 0, 'no page error', errs.slice(0, 4));
  await b.close(); console.log(pass + ' passed, ' + fail + ' failed'); process.exit(fail ? 1 : 0);
})();
