// Outils communs de pilotage (Playwright) pour l'Étape III
const { chromium } = require('playwright');
const fs = require('fs');
const BASE = 'http://127.0.0.1:8765/';
const LEVEL = JSON.parse(fs.readFileSync('/home/user/Boardgame/levels/etape3.json', 'utf8'));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const AUTOPILOT = () => {
  window.__seen = []; window.__narr = []; window.__hold = true;
  setInterval(() => {
    const q = s => document.querySelector(s);
    const n = q('.narration.open .n-card button'); if (n && !n.dataset.k) { n.dataset.k = 1; window.__narr.push(q('.narration.open')?.innerText.slice(0, 2000)); n.click(); return; }
    const d = q('.d100.open [data-virtual]'); if (d && !d.dataset.k) { d.dataset.k = 1; d.click(); return; }
    const b = q('.turn-banner.show'); if (b) b.click();
    const m = q('.cmodal.open'); if (!m) return;
    const sig = m.innerText.slice(0, 600);
    if (window.__lastSig !== sig) { window.__lastSig = sig; window.__seen.push(sig); }
    if (m.querySelector('.ch-card')) return; // fenêtre de choix : pilotée par le script
    if (window.__hold && m.querySelector('.ps-card')) return; // choix du groupe : piloté par le script
    if (m.querySelector('.ms-card')) { setTimeout(() => m.querySelector('.ms-card [data-no]')?.click(), 400); return; }
    const y = m.querySelector('[data-go], [data-yes], [data-r="resume"]'); if (y) y.click();
  }, 100);
};
const check = (name, ok, extra = '') => { console.log(`${ok ? 'OK   ' : 'ÉCHEC'} ${name}${extra ? ' — ' + extra : ''}`); if (!ok) process.exitCode = 1; };

async function open({ party, memory = {}, difficulty = 'normal' }) {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(AUTOPILOT);
  const page = await ctx.newPage();
  const errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); if (m.type() === 'warning' && /Garde-fou|inconnu/.test(m.text())) console.log('WARN', m.text()); });
  page.on('pageerror', e => errs.push(String(e)));
  await page.goto(BASE + 'index.html');
  await page.evaluate(({ L, memory }) => { localStorage.clear(); localStorage.setItem('grimoire.editor.draft', JSON.stringify(L));
    localStorage.setItem('grimoire.settings.v1', JSON.stringify({ dice: 'virtual', tips: false, setup: true, preset: 'low' }));
    localStorage.setItem('grimoire.campaign.v1', JSON.stringify({ completed: [], memory })); }, { L: LEVEL, memory });
  await page.goto(BASE + 'play.html?e=hex&level=draft');
  await page.waitForSelector('.ps-card', { timeout: 90000 });
  await page.evaluate(({ party, difficulty }) => {
    const m = document.querySelector('.cmodal.open');
    for (const b of m.querySelectorAll('[data-h]')) { const on = b.classList.contains('on'); if (on !== party.includes(b.dataset.h)) b.click(); }
  }, { party, difficulty });
  await sleep(200);
  await page.evaluate(d => { document.querySelector(`.cmodal.open [data-d="${d}"]`)?.click(); }, difficulty);
  await sleep(200);
  await page.evaluate(() => { window.__hold = false; document.querySelector('.cmodal.open [data-go]').click(); });
  await page.waitForFunction(() => window.__game?.S?.round >= 1, null, { timeout: 90000 });
  await idle(page);
  // tests forcés : window.__force = true / false (null = dés virtuels)
  await page.evaluate(() => { const g = window.__game.g, orig = g.test.bind(g); window.__force = null; window.__tests = [];
    g.test = async (k, label, mod, diff) => { window.__tests.push(`${label} [${k}/${diff}${mod ? ' ' + mod : ''}]`); if (window.__force != null) return window.__force; return orig(k, label, mod, diff); }; });
  return { browser, page, errs };
}
async function idle(page, t = 60000) {
  const t0 = Date.now();
  while (Date.now() - t0 < t) {
    const st = await page.evaluate(() => ({ busy: window.__game?.R.busy, modal: !!document.querySelector('.cmodal.open'), ch: !!document.querySelector('.cmodal.open .ch-card'), d100: !!document.querySelector('.d100.open'), narr: !!document.querySelector('.narration.open'), dlg: !!document.querySelector('.dialogue.open') }));
    if (!st.busy && !st.modal && !st.d100 && !st.narr && !st.dlg) { await sleep(250); return; }
    if (st.ch || st.dlg) return 'interactive';
    await sleep(150);
  }
  const st = await page.evaluate(() => ({ busy: window.__game?.R.busy, modal: document.querySelector('.cmodal.open')?.innerText.slice(0, 300), dlg: document.querySelector('.dialogue.open')?.innerText.slice(0, 300) }));
  throw new Error('BLOQUÉ ' + JSON.stringify(st));
}
/** Pilote dialogues, panneaux de lieu et fenêtres de choix jusqu'au retour au calme. picks : liste d'expressions (texte des choix), consommées dans l'ordre */
async function drive(page, picks = [], { t = 90000, log = true } = {}) {
  picks = picks.map(p => (p instanceof RegExp ? p.source : p));
  const t0 = Date.now(), seen = [];
  while (Date.now() - t0 < t) {
    const st = await page.evaluate(() => {
      const dl = document.querySelector('.dialogue.open'), ch = document.querySelector('.cmodal.open .ch-card');
      const busy = window.__game?.R.busy, modal = !!document.querySelector('.cmodal.open'), d100 = !!document.querySelector('.d100.open'), narr = !!document.querySelector('.narration.open');
      if (ch) return { kind: 'choose', text: ch.innerText.slice(0, 200), choices: [...ch.querySelectorAll('[data-i]')].map(b => ({ t: b.innerText, dis: b.disabled })) };
      if (dl) { const cs = [...dl.querySelectorAll('.d-choices .choice')].map(b => ({ t: b.innerText.replace(/\s+/g, ' '), dis: b.classList.contains('locked') }));
        return { kind: dl.classList.contains('placebox') ? 'place' : 'dlg', name: dl.querySelector('.d-name')?.innerText, text: dl.querySelector('.d-text')?.innerText, choices: cs }; }
      return { kind: (!busy && !modal && !d100 && !narr) ? 'idle' : 'wait' };
    });
    if (st.kind === 'idle') { await sleep(300); const again = await page.evaluate(() => !window.__game.R.busy && !document.querySelector('.cmodal.open, .d100.open, .narration.open, .dialogue.open')); if (again) return { seen, left: picks }; continue; }
    if (st.kind === 'wait') { await sleep(150); continue; }
    if (st.kind === 'dlg' && !st.choices.length) { // avancer
      const key = st.name + '|' + (st.text || '').slice(0, 60);
      if (seen.at(-1) !== key) { seen.push(key); if (log) console.log(`  ${st.name} : ${(st.text || '').slice(0, 140).replace(/\n/g, ' ')}`); }
      await page.evaluate(() => { const b = document.querySelector('.dialogue.open'); b.dispatchEvent(new PointerEvent('pointerup', { bubbles: true })); });
      await sleep(120); continue;
    }
    // choix
    const opts = st.choices.filter(c => !c.dis);
    let idx = -1;
    if (picks.length) idx = st.choices.findIndex(c => !c.dis && new RegExp(picks[0], 'i').test(c.t));
    if (idx >= 0) { if (log) console.log(`  [${st.kind}] → ${st.choices[idx].t.slice(0, 90)}`); picks.shift(); }
    else {
      // par défaut : sortir (Partir / Terminer / dernier choix)
      idx = st.choices.findIndex(c => /Terminer l'interaction|^.?\s*Partir/.test(c.t));
      if (idx < 0) { console.log(`  !! aucun choix ne correspond à « ${picks[0]} » parmi : ${st.choices.map(c => c.t.slice(0, 50)).join(' | ')}`); idx = st.choices.length - 1; }
      else if (log) console.log(`  [${st.kind}] → (sortie) ${st.choices[idx].t.slice(0, 40)}`);
    }
    await page.evaluate(({ kind, idx }) => {
      if (kind === 'choose') document.querySelectorAll('.cmodal.open .ch-card [data-i]')[idx].click();
      else document.querySelectorAll('.dialogue.open .d-choices .choice')[idx].click();
    }, { kind: st.kind, idx });
    await sleep(250);
  }
  throw new Error('drive : délai dépassé');
}
const G = (page, fn, a) => page.evaluate(fn, a);
/** Rend la main à un héros précis (debug : l'ordre de la manche est réarrangé) */
async function as(page, id) {
  await G(page, id => { const g = window.__game, S = g.S; const i = S.order.indexOf(id); if (i >= 0) S.turn = i; S.used = { move: false, action: false, attack: false }; g.computeReach(); }, id);
}
async function teleport(page, id, place, picks = []) { await as(page, id); G(page, p => { const g = window.__game; g.act(() => g.teleport(p)); }, place); await sleep(300); return drive(page, picks); }
async function interact(page, id, picks) { await as(page, id); G(page, () => { const g = window.__game; g.act(() => g.interactPlace()); }); await sleep(300); return drive(page, picks); }
async function talk(page, id, npc, picks) { await as(page, id); G(page, n => { const g = window.__game; g.act(() => g.talk(n)); }, npc); await sleep(300); return drive(page, picks); }
async function endTurn(page, picks = []) { G(page, () => { const g = window.__game; g.act(() => g.endTurn()); }); await sleep(300); return drive(page, picks, { t: 120000 }); }
async function walk(page, id, cells, picks = []) { await as(page, id); G(page, cs => { const g = window.__game; g.act(async () => { await g.moveHero(g.active(), [g.S.figs[g.active()].tile, ...cs.map(g.keyOf)]); g.S.used.move = true; }); }, cells); await sleep(300); return drive(page, picks); }
async function attackUntil(page, id, target, max = 12) {
  for (let i = 0; i < max; i++) {
    const alive = await G(page, t => !!window.__game.S.figs[t]?.alive, target); if (!alive) return i;
    await as(page, id);
    G(page, ({ id, t }) => { const g = window.__game; g.act(() => g.attack(id, t)); }, { id, t: target }); await sleep(300); await drive(page, []);
  }
  return max;
}
const state = page => G(page, () => { const g = window.__game, S = g.S; return { round: S.round, glas: S.glas, glasMax: S.glasMax, active: g.active(), flags: S.flags, inv: S.inv, mem: S.memoryOut, quests: S.quests, wounds: S.wounds, ended: S.ended,
  figs: Object.fromEntries(Object.entries(S.figs).map(([k, f]) => [k, `${g.crOf(f.tile)}${f.alive ? '' : ' †'} ${f.hp}`])), counters: S.counters }; });
module.exports = { open, idle, drive, G, as, teleport, interact, talk, endTurn, walk, attackUntil, state, check, sleep, fs };
