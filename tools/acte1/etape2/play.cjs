// Partie test de levels/etape2.json (mode test de l'éditeur) : node tools/acte1/etape2/play.cjs <vie|cartes|main|abandon|defaite>
const { chromium } = require('playwright');
const fs = require('fs');
const BASE = 'http://127.0.0.1:8765/';
const LEVEL = JSON.parse(fs.readFileSync('/home/user/Boardgame/levels/etape2.json', 'utf8'));
const MODE = process.argv[2] || 'main';
const errs = [];
const AUTOPILOT = () => {
  window.__hold = !!localStorage.getItem('__hold'); window.__seen = []; window.__narr = []; window.__dlg = []; window.__pick = []; window.__roll = null; window.__eroll = 99;
  const q = s => document.querySelector(s);
  setInterval(() => {
    const n = q('.narration.open .n-card button'); if (n && !n.dataset.k) { n.dataset.k = 1; window.__narr.push(q('.narration.open')?.innerText.slice(0, 120)); setTimeout(() => n.click(), 50); return; }
    const d = q('.d100.open'); if (d && !d.dataset.k && !d.classList.contains('resolved')) {
      const v = d.classList.contains('enemy') ? window.__eroll : window.__roll;
      if (v == null) { const b = d.querySelector('[data-virtual]'); if (b) { d.dataset.k = 1; b.click(); setTimeout(() => delete d.dataset.k, 2500); } return; }
      d.dataset.k = 1; const t = Math.floor((v % 100) / 10), u = v % 10;
      d.querySelector(`[data-t="${t}"]`)?.click(); d.querySelector(`[data-u="${u}"]`)?.click(); setTimeout(() => { d.querySelector('[data-ok]')?.click(); setTimeout(() => delete d.dataset.k, 2000); }, 80); return; }
    const dl = q('.dialogue.open');
    if (dl && !q('.cmodal.open')) {
      const txt = dl.querySelector('.d-name')?.innerText + ': ' + dl.querySelector('.d-text')?.innerText;
      if (window.__lastD !== txt) { window.__lastD = txt; window.__dlg.push(txt.slice(0, 160)); }
      const btns = [...dl.querySelectorAll('.d-choices button.choice:not(.locked)')];
      if (btns.length) {
        if (btns.some(b => b.dataset.used) || !dl.classList.contains('has-choices') || q('.d100.open')) return;
        if (Date.now() < (window.__lock || 0)) return; window.__lock = Date.now() + 500;
        let pick = null;
        for (let i = 0; i < window.__pick.length && !pick; i++) { const re = new RegExp(window.__pick[i]); pick = btns.find(b => re.test(b.innerText)); if (pick) window.__pick.splice(i, 1); }
        if (!pick) window.__dlg.push('!! aucun choix voulu parmi : ' + btns.map(b => b.innerText.replace(/\n/g, ' ').slice(0, 30)).join(' / '));
        pick ||= btns[btns.length - 1];
        window.__dlg.push('  > ' + pick.innerText.replace(/\n/g, ' ').slice(0, 100));
        btns.forEach(b => b.dataset.used = 1); setTimeout(() => pick.click(), 120); return;
      }
      const hint = dl.querySelector('.d-hint'); if (hint && getComputedStyle(hint).opacity === '1') dl.dispatchEvent(new PointerEvent('pointerup', { bubbles: true }));
      else dl.dispatchEvent(new PointerEvent('pointerup', { bubbles: true }));
      return;
    }
    const b = q('.turn-banner.show'); if (b) b.click();
    const m = q('.cmodal.open'); if (!m) return;
    const sig = m.innerText.slice(0, 400);
    if (window.__lastSig !== sig) { window.__lastSig = sig; window.__seen.push(sig); }
    if (window.__hold) return;
    if (m.querySelector('.ms-card')) { setTimeout(() => m.querySelector('.ms-card [data-no]')?.click(), 600); return; }
    if (false) { // panneau de lieu : activité ciblée puis fermer
      const re = new RegExp(window.__panel); const bt = [...m.querySelectorAll('button')].find(x => re.test(x.innerText) && !x.disabled);
      if (bt) { window.__seen.push('ACT ' + bt.innerText.slice(0, 60)); bt.click(); return; }
    }
    if (m.querySelector('.ch-card')) { // effet « choisir » : selon window.__pick, sinon la dernière option possible
      if (Date.now() < (window.__lock || 0)) return; window.__lock = Date.now() + 600;
      const bs = [...m.querySelectorAll('[data-i]:not([disabled])')]; let pick = null;
      for (let i = 0; i < window.__pick.length && !pick; i++) { const re = new RegExp(window.__pick[i]); pick = bs.find(b => re.test(b.innerText)); if (pick) window.__pick.splice(i, 1); }
      pick ||= bs[bs.length - 1]; window.__dlg.push('  » ' + pick?.innerText.replace(/\n/g, ' ').slice(0, 80)); setTimeout(() => pick?.click(), 100); return;
    }
    const y = m.querySelector('[data-go], [data-yes], [data-r="resume"]'); if (y) { y.click(); return; }
    const close = [...m.querySelectorAll('button')].find(x => /Fermer|Partir|Quitter|Terminer|Retour/.test(x.innerText)); 
  }, 120);
};
const sleep = ms => new Promise(r => setTimeout(r, ms));
let page;
async function idle(t = 60000) {
  try { await page.waitForFunction(() => window.__game && !window.__game.R.busy && !document.querySelector('.cmodal.open, .d100.open, .narration.open, .dialogue.open'), null, { timeout: t }); }
  catch (e) { const st = await page.evaluate(() => ({ busy: window.__game?.R.busy, modal: document.querySelector('.cmodal.open')?.innerText.slice(0, 400), d100: !!document.querySelector('.d100.open'), dlg: window.__dlg.slice(-4), last: window.__seen.slice(-3) })); console.log('BLOQUÉ', JSON.stringify(st)); await page.screenshot({ path: __dirname + '/stuck.png' }); throw e; }
  await sleep(300);
}
const check = (name, ok, extra = '') => { console.log(`${ok ? 'OK   ' : 'ÉCHEC'} ${name}${extra ? ' — ' + extra : ''}`); if (!ok) process.exitCode = 1; };
const E = (fn, a) => page.evaluate(fn, a);
const run = async (fn) => { console.log('» ' + fn.toString().slice(6, 110)); await page.evaluate(`void (${fn.toString()})()`); await sleep(400); await idle(); };
const dump = async () => { const d = await E(() => window.__dlg.splice(0)); for (const l of d) console.log('   | ' + l); };
const state = () => E(() => { const g = window.__game; return { round: g.S.round, glas: g.S.glas, glasMax: g.S.glasMax, active: g.active(), ended: g.S.ended, flags: Object.keys(g.S.flags).filter(k => g.S.flags[k]), inv: g.S.inv, mem: g.S.memoryOut, quests: g.S.quests, hp: Object.fromEntries(g.S.party.map(h => [h, g.S.figs[h].hp])) }; });
const at = id => E(id => { const g = window.__game, f = g.S.figs[id]; return f && f.alive ? g.crOf(f.tile) : null; }, id);
const act = async (pick, roll = 5) => { await E(([p, r]) => { window.__game.S.used.action = false; window.__pick = p; window.__roll = r; }, [pick, roll]); await run(() => window.__game.act(() => window.__game.interactPlace())); };
const talk = async (id, pick, roll = 5) => { await E(([p, r]) => { window.__game.S.used.action = false; window.__pick = p; window.__roll = r; }, [pick, roll]); await E(id => window.__talk = id, id); await run(() => window.__game.act(() => window.__game.talk(window.__talk))); await dump(); };
const tp = async place => { await E(p => window.__tp = p, place); await run(() => window.__game.act(() => window.__game.teleport(window.__tp))); };
const kill = async id => { await E(id => { window.__roll = 5; window.__foe = id; }, id); for (let i = 0; i < 12 && await at(id); i++) await run(() => { const g = window.__game; g.S.used.attack = false; return g.act(() => g.attack(g.active(), window.__foe)); }); };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(AUTOPILOT);
  page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push(String(e)));
  await page.goto(BASE + 'index.html');
  // mémoire de l'Étape I : refus fait à Hamelin (contrat rompu), Lise rentrée
  const mem = { 'prologue.liseAidee': true, 'acte1.hamelinRefuse': true, 'acte1.contratRompu': true, 'acte1.seleneRagnier': true };
  await E(([L, mem]) => { localStorage.clear(); localStorage.setItem('grimoire.editor.draft', JSON.stringify(L)); localStorage.setItem('grimoire.settings.v1', JSON.stringify({ dice: 'virtual', tips: false, setup: true, preset: 'low' }));
    localStorage.setItem('grimoire.campaign.v1', JSON.stringify({ completed: ['prologue', 'e1'], memory: mem })); localStorage.setItem('__hold', '1'); }, [LEVEL, mem]);
  await page.goto(BASE + 'play.html?e=hex&level=draft');
  await page.waitForSelector('[data-h]', { timeout: 90000 }); await sleep(500);
  const want = MODE === 'abandon' ? ['ysolde', 'brann'] : ['aldric', 'selene'];
  for (const id of ['aldric', 'ysolde', 'brann', 'selene']) {
    const on = await E(id => document.querySelector(`[data-h="${id}"]`).className, id);
    if (/\bon\b|sel|active|picked/.test(on) !== want.includes(id)) { await E(id => document.querySelector(`[data-h="${id}"]`).click(), id); await sleep(200); }
  }
  await E(() => { localStorage.removeItem('__hold'); window.__hold = false; document.querySelector('[data-go]')?.click(); });
  await page.waitForFunction(() => window.__game?.S?.round >= 1, null, { timeout: 90000 });
  await idle();
  if (MODE !== 'vie') await E(ks => { const g = window.__game; for (const k of ks) g.S.encDone[g.keyOf(k)] = true; }, Object.entries(LEVEL.tiles).filter(([, t]) => t.encounter).map(([k]) => k));
  let s = await state();
  console.log('début', JSON.stringify({ party: await E(() => window.__game.S.party), ...s }));
  check('intro lue', (await E(() => window.__narr)).some(t => /La crue/.test(t)), JSON.stringify(await E(() => window.__narr)));

  if (MODE === 'vie') {
    const tile = await E(() => { const g = window.__game, t = g.map.tiles.get(g.keyOf('3,1')); return { name: t.name, desc: t.desc, minor: t.minor }; });
    check('tuile 3,1 : nom, description, rencontre placée', tile.name === 'Les jardins de Grève-Basse' && !!tile.desc && tile.minor === 'grenier', JSON.stringify(tile));
    // rencontre placée : le grenier
    await run(() => { const g = window.__game; return g.act(async () => { const a = g.active(); await g.moveHero(a, g.pathFor(g.S.figs[a].tile, g.keyOf('3,1'))); }); });
    await act(['Prendre du foin']);
    check('grenier : fagot R-01', (await state()).inv.fagot === 1, JSON.stringify((await state()).inv));
    // jeton Rencontre sur 2,1, carte imposée « Le héron »
    await E(ids => { window.__game.S.encUsed = ids; }, LEVEL.encounters.cards.map(c => c.id).filter(id => id !== 'heron'));
    check('jeton Rencontre posé sur 2,1', await E(() => window.__game.R.poiShown.has(window.__game.keyOf('2,1'))));
    await run(() => { const g = window.__game; return g.act(async () => { const a = g.active(); g.S.used.move = false; await g.moveHero(a, g.pathFor(g.S.figs[a].tile, g.keyOf('2,1'))); }); });
    const enc = await E(() => ({ used: window.__game.S.encUsed.at(-1), seen: window.__seen.filter(x => /Rencontres de crue/.test(x)).length }));
    check('carte de crue piochée (C-14)', enc.used === 'heron' && enc.seen > 0, JSON.stringify(enc));
    // rôdeur : loup du bois du calvaire
    await run(() => { const g = window.__game; return g.act(async () => { await g.reveal(g.keyOf('2,0')); g.S.figs[g.active()].tile = g.keyOf('3,0'); await g.prowlPhase(); }); });
    check('rôdeur : le loup sort de la brume', !!(await at('loupA')), String(await at('loupA')));
    // le guetteur de la tourbière : posé en entrant sur la passerelle
    await run(() => { const g = window.__game; return g.act(async () => { for (const k of ['2,2', '2,3', '1,3', '1,4', '0,4']) await g.reveal(g.keyOf(k)); const a = g.active(); g.S.figs[a].tile = g.keyOf('1,3'); g.S.used.move = false; await g.moveHero(a, [g.keyOf('1,3'), g.keyOf('1,4')]); }); });
    check('guetteur de la tourbière posé sur 1,4', (await at('soldat5')) === '1,4', String(await at('soldat5')));
    // crue : glas 5 → 4,4 et 4,5 côté inondé
    await run(() => { const g = window.__game; g.S.glas = 4; return g.act(() => g.endTurn()); });
    if (await E(() => window.__game.active()) !== 'dark') await run(() => window.__game.act(() => window.__game.endTurn()));
    const fl = await E(() => ['5,0', '4,4', '4,5'].map(k => window.__game.blockedAt(window.__game.keyOf(k))));
    check('la crue monte (glas 5)', fl.every(Boolean), JSON.stringify({ fl, glas: (await state()).glas }));
    // corde et courant : avec la barque, une chute ne coûte pas de PV
    const hp0 = await E(() => { const g = window.__game; g.S.inv.barque = 1; g.S.inv.corde = 1; return g.S.figs[g.active()].hp; });
    await E(() => { window.__roll = 99; });
    await run(() => { const g = window.__game; return g.act(async () => { const a = g.active(); await g.reveal(g.keyOf('6,0')); g.S.figs[a].tile = g.keyOf('5,0'); g.S.used.move = false; await g.moveHero(a, [g.keyOf('5,0'), g.keyOf('6,0')]); }); });
    const hp1 = await E(() => window.__game.S.figs[window.__game.active()].hp);
    check('corde : chute dans le courant sans perte de PV', hp1 === hp0, `${hp0} → ${hp1}`);
    await run(() => { const g = window.__game; g.S.inv.corde = 0; return g.act(async () => { const a = g.active(); await g.reveal(g.keyOf('6,1')); g.S.used.move = false; await g.moveHero(a, [g.keyOf('6,0'), g.keyOf('6,1')]); }); });
    const hp2 = await E(() => window.__game.S.figs[window.__game.active()].hp);
    check('sans corde : la chute coûte 1 PV', hp2 === hp1 - 1, `${hp1} → ${hp2}`);
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  if (MODE === 'cartes') {
    // les 16 cartes de crue, une par une (jet réussi puis raté en alternance), avec un peu de tout dans la besace
    await E(() => { const g = window.__game; Object.assign(g.S.inv, { fagot: 2, pain: 2 }); });
    const cards = LEVEL.encounters.cards;
    for (const [i, c] of cards.entries()) {
      await E(([id, all, r]) => { const g = window.__game; g.S.encUsed = all.filter(x => x !== id); window.__roll = r; window.__pick = ['défaussez|votre pain|amarrer|filer|écorce']; }, [c.id, cards.map(x => x.id), i % 2 ? 99 : 5]);
      await run(() => { const g = window.__game; return g.act(() => g.drawEncounter(g.S.figs[g.active()].tile)); });
      const used = await E(() => window.__game.S.encUsed.at(-1));
      if (used !== c.id) check(`carte ${c.code}`, false, used);
    }
    check(`les ${cards.length} cartes de crue se jouent`, !errs.length, errs.join(' | '));
    // chaque rencontre placée : le héros actif sur la tuile, première activité
    const minors = Object.entries(LEVEL.tiles).filter(([, t]) => t.minor);
    for (const [k, t] of minors) {
      const m = LEVEL.minors.find(x => x.id === t.minor), lab = m.activities[0].label.replace(/[()]/g, '.');
      await E(([k, lab]) => { const g = window.__game; g.S.used.action = false; g.S.inv.barque = 1; window.__roll = 5; window.__pick = [lab]; window.__k = k; }, [k, lab]);
      await run(() => { const g = window.__game; return g.act(async () => { const key = g.keyOf(window.__k); await g.reveal(key); g.S.figs[g.active()].tile = key; await g.exploreTile(key); await g.interactPlace(); }); });
    }
    s = await state();
    check(`les ${minors.length} rencontres placées se jouent`, !errs.length, JSON.stringify(s.inv));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  if (MODE === 'defaite') {
    await run(() => { const g = window.__game; g.S.glas = g.S.glasMax - 1; return g.act(() => g.endTurn()); });
    for (let i = 0; i < 6 && !(await E(() => window.__game.S.ended)); i++) await run(() => window.__game.act(() => window.__game.endTurn()));
    s = await state();
    check('défaite au dernier glas', !!s.ended && (await E(() => window.__narr)).some(t => /Les cors/.test(t)), JSON.stringify({ glas: s.glas, ended: s.ended }));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }

  // ---- partie jusqu'à la victoire
  // 1. Ragnier : la piste du prêtre (Sainte-Aude)
  await tp('ragnier');
  await talk('ragnier', ['Rabattre le capuchon|Elle est avec nous', 'Un prêtre en soutane', 'On repart']);
  s = await state();
  check('Ragnier : piste de Sainte-Aude', s.flags.includes('pisteAubrin'), s.flags.join(','));
  await run(() => window.__game.act(() => window.__game.endTurn()));
  // 2. Mère Ide : confiance (refus fait à Hamelin à l'Étape I)
  await tp('prieure');
  await talk('ide', ['Hamelin voulait la petite Lise', 'Merci|Nous reviendrons']);
  s = await state();
  check('Mère Ide : confiance, crypte ouverte', s.flags.includes('confianceIde') && s.flags.includes('cryptOuverte'), s.flags.join(','));
  // 3. la crypte : Aubrin, le registre, puis le siège
  await act(['Descendre à la crypte', 'Montrez-nous ce registre', 'plus seul à le porter', 'Restez ici', 'Tenir le prieuré']);
  await dump();
  s = await state();
  check('Aubrin trouvé, registre lu, siège', s.flags.includes('aubrinTrouve') && s.flags.includes('registreLu') && s.flags.includes('siege') && !!(await at('hamelin')), JSON.stringify({ f: s.flags, hamelin: await at('hamelin') }));
  if (MODE === 'abandon') {
    await act(['Prendre le registre et laisser']);
    await tp('bac');
    await act(['Fuir par le bac']);
    await dump();
    s = await state();
    check('Abandon : fuite par le bac, victoire', !!s.ended && s.mem['acte1.aubrinAbandonne'] === true && s.inv.registre === 1, JSON.stringify({ ended: s.ended, mem: s.mem }));
  } else {
    // 4. Hamelin (6 PV, déf 20) : abattu, ses hommes se retirent
    await kill('hamelin');
    s = await state();
    check('Hamelin vaincu', s.flags.includes('hamelinVaincu') && !(await at('soldat3')), s.flags.join(','));
    // 5. le sort d'Aubrin : le ramener à Berthe
    await talk('aubrin', ['Vous ramener à Berthe', '.*'], 5);
    await sleep(1500); await idle();
    s = await state();
    check('Aubrin jugé par Berthe, victoire', !!s.ended && s.mem['acte1.aubrinJuge'] === true && s.mem['acte1.nomJosse'] === 'Josse', JSON.stringify({ ended: s.ended, mem: s.mem }));
  }
  console.log('narrations', JSON.stringify(await E(() => window.__narr.slice(-4).map(t => t.slice(0, 40)))));
  console.log('mémoire finale', JSON.stringify(s.mem), 'glas', s.glas, '/', s.glasMax);
  check('aucune erreur console', !errs.length, errs.join(' | '));
  await browser.close();
})();
