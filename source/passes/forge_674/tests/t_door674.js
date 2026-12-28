// The Forge 674: the introduction door in The Forge's own colours, type and top bar, with its own 3D anvil restored (door674.css).
// usage: node t_door674.js URL_OF_THE_FORGE_HTML
// Checks, by Day and by Night, on a 16-inch screen (1728 x 1117) and a phone (390 x 844): the anvil and its dial are on the door; the
// ground and the dial's colour change at once with the theme; the top bar is The Forge's own and, on the phone, in its own row; no errors.
const { chromium, devices } = require('playwright');
(async () => {
  const url = process.argv[2]; let bad = 0; const say = (ok, what) => { if (!ok) bad++; console.log((ok ? 'right' : 'WRONG') + ': ' + what); };
  const b = await chromium.launch();
  for (const [name, ctx] of [['16-inch', { viewport: { width: 1728, height: 1117 } }], ['phone', devices['iPhone 13']]]) {
    const p = await (await b.newContext(ctx)).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(url, { waitUntil: 'load', timeout: 300000 }); await p.waitForTimeout(6000);
    const set = t => p.evaluate(t => { state.themeAuto = false; state.theme = t; saveState(); applyTheme(); }, t);
    const look = () => p.evaluate(() => { const g = s => document.querySelector(s); const cs = s => g(s) ? getComputedStyle(g(s)) : null;
      const o1 = cs('#cd-door .cdx-o1'), pl = cs('#cd-door .cdx-plate'), d = cs('#cd-door'), k = cs('#cd-door .cdx-top .cl-icon');
      return { anvil: !!(o1 && o1.display !== 'none' && o1.backgroundImage.length > 100), plate: pl ? pl.display + ' ' + pl.color : 'none', ground: d ? d.getPropertyValue('--cdx-ground').trim() : '',
        pill: k ? k.backgroundColor : '', top: g('#cd-door .cdx-top').getBoundingClientRect().bottom, obj: g('#cd-door .cdx-obj').getBoundingClientRect().top }; });
    await set('light'); await p.waitForTimeout(500); const d = await look();
    await set('night'); await p.waitForTimeout(500); const n = await look();
    say(d.anvil && n.anvil, name + ': the 3D anvil is on the door by Day and by Night');
    say(d.ground === '#E9ECEF' && n.ground === '#0A0C0F', name + ': The Forge\'s own ground (' + d.ground + ' / ' + n.ground + ')');
    say(d.pill === 'rgb(247, 248, 250)' && n.pill === 'rgb(21, 26, 32)', name + ': The Forge\'s own top bar keys (' + d.pill + ' / ' + n.pill + ')');
    if (name === '16-inch') say(/rgb\(23, 87, 122\)/.test(d.plate) && /rgb\(79, 156, 200\)/.test(n.plate), '16-inch: the dial in The Forge\'s own blue (' + d.plate + ' / ' + n.plate + ')');
    if (name === 'phone') say(d.top <= d.obj + 1, 'phone: the top bar in its own row above the anvil (' + Math.round(d.top) + ' / ' + Math.round(d.obj) + ')');
    say(errs.length === 0, name + ': no errors' + (errs.length ? ' (' + errs[0] + ')' : ''));
    await p.close();
  }
  await b.close(); console.log(bad ? bad + ' wrong' : 'all right'); process.exit(bad ? 1 : 0);
})();
