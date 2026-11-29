const { chromium } = require('playwright');
const fs = require('fs');
const BASE = 'http://127.0.0.1:8765/';
const LEVEL = JSON.parse(fs.readFileSync('/home/user/Boardgame/levels/etape5.json', 'utf8'));
const MEMO = JSON.parse(process.env.MEMO || '{}');
const STASH = JSON.parse(process.env.STASH || '{}');
const errs = [];
const AUTOPILOT = () => {
  window.__seen = []; window.__narr = []; window.__pick = []; window.__dlg = [];
  setInterval(() => {
    const q = s => document.querySelector(s);
    const n = q('.narration.open .n-card button'); if (n && !n.dataset.k) { n.dataset.k = 1; window.__narr.push(q('.narration.open h2')?.innerText + ' | ' + q('.narration.open p')?.innerText.slice(0, 60)); n.click(); return; }
    const d = q('.d100.open [data-virtual]'); if (d && !d.dataset.k) { d.dataset.k = 1; d.click(); return; }
    const b = q('.turn-banner.show'); if (b) b.click();
    const m = q('.cmodal.open');
    if (m) {
      const sig = m.innerText.slice(0, 400);
      if (window.__lastSig !== sig) { window.__lastSig = sig; window.__seen.push(sig); }
      if (window.__hold) return;
      if (m.querySelector('.ms-card')) { setTimeout(() => m.querySelector('.ms-card [data-no]')?.click(), 600); return; }
      const y = m.querySelector('[data-go], [data-yes], [data-r="resume"]'); if (y) y.click();
      const opt = m.querySelector('.ch-opt, [data-i]'); if (!y && opt) opt.click();
      return;
    }
    const box = [...document.querySelectorAll('.dialogue.open')][0];
    if (!box) return;
    if (window.__dbusy && Date.now() - window.__dbusy < 400) return; window.__dbusy = Date.now();
    const txt = box.querySelector('.d-text')?.innerText || '';
    const btns = [...box.querySelectorAll('.d-choices button.choice:not(.locked)')];
    if (btns.length) {
      const key = box.querySelector('.d-name')?.innerText + '::' + txt.slice(0, 50);
      const p = window.__pick[0];
      const hit = p && btns.find(x => new RegExp(p, 'i').test(x.innerText));
      window.__dlg.push(key + ' => ' + (hit ? hit.innerText.slice(0, 50) : '(sortie)'));
      if (hit) { window.__pick.shift(); hit.click(); return; }
      const close = box.querySelector('[data-close]'); if (close) { close.click(); return; }
      btns[btns.length - 1].click(); return;
    }
    if (box.classList.contains('placebox')) return;
    window.__dlg.push((box.querySelector('.d-name')?.innerText || '') + ': ' + txt.slice(0, 70));
    box.dispatchEvent(new PointerEvent('pointerup', { bubbles: true })); setTimeout(() => box.dispatchEvent(new PointerEvent('pointerup', { bubbles: true })), 120);
  }, 150);
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
let page;
async function idle(t = 60000) {
  try { await page.waitForFunction(() => window.__game && !window.__game.R.busy && !document.querySelector('.cmodal.open, .d100.open, .narration.open, .dialogue.open'), null, { timeout: t }); }
  catch (e) { const st = await page.evaluate(() => ({ busy: window.__game?.R.busy, modal: document.querySelector('.cmodal.open')?.innerText.slice(0, 300), dlg: document.querySelector('.dialogue.open')?.innerText.slice(0, 300), last: window.__dlg.slice(-5) })); console.log('BLOQUÉ', JSON.stringify(st)); await page.screenshot({ path: __dirname + '/stuck.png' }); throw e; }
  await sleep(250); }
const check = (name, ok, extra = '') => { console.log(`${ok ? 'OK ' : 'ÉCHEC'} ${name}${extra ? ' — ' + extra : ''}`); if (!ok) process.exitCode = 1; };
const G = (fn, a) => page.evaluate(fn, a);
const free = () => G(() => { const g = window.__game; g.S.used = { move: false, action: false, attack: false }; });
const tp = async (pl) => { await free(); await G(pl => window.__game.act(() => window.__game.teleport(pl)), pl); await idle(); };
const talk = async (id, picks) => { await free(); await G(([id, p]) => { window.__pick = p; return window.__game.act(() => window.__game.talk(id)); }, [id, picks]); await idle(); };
const place = async (picks) => { await free(); await G(p => { window.__pick = p; return window.__game.act(() => window.__game.interactPlace()); }, picks); await idle(); };
const endRound = async () => { const r = await G(() => window.__game.S.round); for (let i = 0; i < 6; i++) { if (await G(() => window.__game.S.ended)) return; await free(); await G(() => window.__game.act(() => window.__game.endTurn())); await idle(90000); if ((await G(() => window.__game.S.round)) > r) return; } };
const state = () => G(() => { const g = window.__game, S = g.S; return { round: S.round, glas: S.glas, max: S.glasMax, elan: S.counters.elan, lise: g.crOf(S.figs.lise?.tile), walk: S.walk.lise, flags: Object.keys(S.flags).filter(k => S.flags[k]), inv: S.inv, mem: S.memoryOut, ended: S.ended, tent: S.counters.tentatives }; });
module.exports = { run: async (scenario) => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(AUTOPILOT);
  page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push(String(e)));
  await page.goto(BASE + 'index.html');
  await page.evaluate(([L, mem, stash]) => { localStorage.clear(); localStorage.setItem('grimoire.editor.draft', JSON.stringify(L)); localStorage.setItem('grimoire.settings.v1', JSON.stringify({ dice: 'virtual', tips: false, setup: true, preset: 'low' }));
    localStorage.setItem('grimoire.campaign.v1', JSON.stringify({ completed: [], memory: mem, stash })); }, [LEVEL, MEMO, STASH]);
  await page.goto(BASE + 'play.html?e=hex&level=draft');
  await page.waitForFunction(() => window.__game?.S?.round >= 1, null, { timeout: 90000 });
  await idle();
  try { await scenario({ G, tp, talk, place, endRound, state, idle, check, free, sleep, page }); }
  catch (e) { console.log('ERREUR', e.message); process.exitCode = 1; }
  fs.writeFileSync(__dirname + '/seen.txt', await G(() => window.__seen.join('\n=====\n') + '\n\n#### DLG\n' + window.__dlg.join('\n') + '\n\n#### NARR\n' + window.__narr.join('\n')));
  await page.screenshot({ path: __dirname + '/fin.png' });
  check('aucune erreur console', !errs.length, errs.join(' | '));
  await browser.close();
} };
