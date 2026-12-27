// The Forge 672 against 671 in Chromium: serve the 671 page (in/the_forge_671_full.html), the 672 page (out/the_forge.html) and an empty
// page (blank.html) from one folder on port 8792, then run: node t_672_names.js
// The Forge 672: its own names, the work saved by 671 carried across, the two apps kept apart, its own theme channel, the same looks
const { chromium } = require('playwright');
const B = 'http://127.0.0.1:8792/', SH = '/tmp/claude-0/s/683911714923/scratchpad/forge672/';
const P671 = B + 'in/the_forge_671_full.html', P672 = B + 'out/the_forge.html';
const R = {};
async function open(ctx, url, errs, tag) {
  const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(tag + ' pageerror: ' + String(e.message).slice(0, 150)));
  p.on('console', m => { if (m.type() === 'error') errs.push(tag + ' console: ' + m.text().slice(0, 150)); });
  const t0 = Date.now(); await p.goto(url, { timeout: 240000 });
  try { await p.waitForFunction(() => document.body && document.body.getAttribute('data-forge-ready') === '1', null, { timeout: 180000 }); } catch (e) { errs.push(tag + ' not ready'); }
  await p.waitForTimeout(2500); p.__secs = Math.round((Date.now() - t0) / 1000); return p;
}
const raw = async (ctx) => { const q = await ctx.newPage(); await q.goto(B + 'blank.html'); const o = await q.evaluate(() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; }); await q.close(); return o; };
const theme = p => p.evaluate(() => (typeof state === 'object' && state) ? state.theme : null);
const setTheme = (p, dark) => p.evaluate(d => { cdApplyThemeExternal(d); saveState(); }, dark);
(async () => {
  const b = await chromium.launch();
  // A. a fresh start of 672
  { const errs = []; const ctx = await b.newContext({ viewport: { width: 1366, height: 860 } });
    const p = await open(ctx, P672, errs, '672'); await setTheme(p, false);
    await p.evaluate(() => { try { openExt('tabula'); } catch (e) {} }); await p.waitForTimeout(4000);
    R.Aframes = await p.evaluate(() => [...document.querySelectorAll('iframe[id^="frame-"]')].map(f => { let d = null, sig = null; try { d = f.contentDocument; sig = f.contentWindow.localStorage.getItem('cd_signatures_v1'); } catch (e) {}
      return { id: f.id, loaded: f.getAttribute('data-loaded'), layer: !!(d && d.getElementById('forge-own-names')), sameSig: sig === localStorage.getItem('cd_signatures_v1'), sig: sig ? sig.length : null }; }).filter(x => x.loaded || x.layer));
    const k = Object.keys(await raw(ctx));
    R.A = { secs: p.__secs, keys: k.length, own: k.filter(x => x === 'the_forge_v1' || x.indexOf('the_forge.') === 0).length,
            carpeNamed: k.filter(x => x === 'carpe_diem_offline_v1' || /^(cd[_-]|cdx_|carpe_diem_)/.test(x)), errors: errs };
    await ctx.close(); }
  // B. the work 671 saved, carried across; the two kept apart afterwards
  { const errs = []; const ctx = await b.newContext({ viewport: { width: 1366, height: 860 } });
    const p1 = await open(ctx, P671, errs, '671'); await setTheme(p1, true);
    await p1.evaluate(() => { localStorage.setItem('cd_dock_hidden', '1'); localStorage.setItem('cd_signatures_v1', '{"test":"kept by 671"}'); });
    await p1.waitForTimeout(800); await p1.close();
    const before = await raw(ctx);
    const p2 = await open(ctx, P672, errs, '672');
    const after = await raw(ctx);
    const st = JSON.parse(after['the_forge_v1'] || 'null') || {};
    R.B = { themeIn672: await theme(p2), stateTheme: st.theme, dock: after['the_forge.cd_dock_hidden'], sig: after['the_forge.cd_signatures_v1'], moved: after['the_forge.moved'],
            oldKept: ['carpe_diem_offline_v1', 'cd_dock_hidden', 'cd_signatures_v1'].every(k => after[k] === before[k]) };
    await setTheme(p2, false); await p2.waitForTimeout(600);
    const later = await raw(ctx);
    R.B.afterDay = { forge: (JSON.parse(later['the_forge_v1']) || {}).theme, carpeNamed: (JSON.parse(later['carpe_diem_offline_v1']) || {}).theme };
    // C. the theme channel: Carpe Diem's no longer reaches The Forge; The Forge's own does
    const q = await ctx.newPage(); await q.goto(B + 'blank.html');
    await q.evaluate(() => new BroadcastChannel('carpe-diem-theme').postMessage({ kind: 'cd-theme', dark: true })); await p2.waitForTimeout(1500);
    const t1 = await theme(p2);
    await q.evaluate(() => new BroadcastChannel('the-forge-theme').postMessage({ kind: 'cd-theme', dark: true })); await p2.waitForTimeout(1500);
    R.C = { afterCarpeChannel: t1, afterForgeChannel: await theme(p2) };
    // D. what the backup reads: the old names, with today's values
    R.D = await p2.evaluate(() => { const d = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/carpe|^cd[-_]/i.test(k)) d[k] = localStorage.getItem(k); }
      return { names: Object.keys(d).length, hasState: 'carpe_diem_offline_v1' in d, stateTheme: (JSON.parse(d['carpe_diem_offline_v1'] || 'null') || {}).theme, dock: d['cd_dock_hidden'], anyNew: Object.keys(d).some(k => k.indexOf('the_forge') === 0) }; });
    R.B.errors = errs; await ctx.close(); }
  // E. the looks, by Day and by Night, 671 and 672
  for (const [tag, url] of [['671', P671], ['672', P672]]) {
    const errs = []; const ctx = await b.newContext({ viewport: { width: 1366, height: 860 } });
    const p = await open(ctx, url, errs, tag);
    for (const dark of [false, true]) { await setTheme(p, dark); await p.waitForTimeout(1500); await p.screenshot({ path: SH + `look_${tag}_${dark ? 'night' : 'day'}.png` }); }
    R['E' + tag] = errs; await ctx.close();
  }
  console.log(JSON.stringify(R, null, 1)); await b.close();
})();
