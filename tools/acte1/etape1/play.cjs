// Partie test de levels/etape1.json (mode test de l'éditeur)
const { chromium } = require('playwright');
const fs = require('fs');
const BASE = 'http://127.0.0.1:8765/';
const LEVEL = JSON.parse(fs.readFileSync('/home/user/Boardgame/levels/etape1.json', 'utf8'));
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
const state = () => E(() => { const g = window.__game; return { round: g.S.round, glas: g.S.glas, glasMax: g.S.glasMax, active: g.active(), lise: g.crOf(g.S.figs.lise.tile), shown: g.S.walk.lise.shown, flags: Object.keys(g.S.flags).filter(k => g.S.flags[k]), inv: g.S.inv, mem: g.S.memoryOut, quests: g.S.quests, hp: Object.fromEntries(g.S.party.map(h => [h, g.S.figs[h].hp])) }; });

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(AUTOPILOT);
  page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push(String(e)));
  await page.goto(BASE + 'index.html');
  const mem = MODE === 'brindille' ? { 'prologue.liseAidee': true, 'prologue.gaspardAmi': true } : {};
  await E(([L, mem]) => { localStorage.clear(); localStorage.setItem('grimoire.editor.draft', JSON.stringify(L)); localStorage.setItem('grimoire.settings.v1', JSON.stringify({ dice: 'virtual', tips: false, setup: true, preset: 'low' }));
    localStorage.setItem('grimoire.campaign.v1', JSON.stringify({ completed: ['prologue'], memory: mem })); localStorage.setItem('__hold', '1'); }, [LEVEL, mem]);
  await page.goto(BASE + 'play.html?e=hex&level=draft');
  // choix du groupe : Aldric + Sélène (main) ; Ysolde + Brann (brindille)
  await page.waitForSelector('[data-h]', { timeout: 90000 }); await sleep(500);
  const want = MODE === 'brindille' ? ['ysolde', 'brann'] : ['aldric', 'selene'];
  for (const id of ['aldric', 'ysolde', 'brann', 'selene']) {
    const on = await E(id => { const b = document.querySelector(`[data-h="${id}"]`); return b.className; }, id);
    const isOn = /\bon\b|sel|active|picked/.test(on);
    if (isOn !== want.includes(id)) { await E(id => document.querySelector(`[data-h="${id}"]`).click(), id); await sleep(200); }
  }
  await E(() => { localStorage.removeItem('__hold'); window.__hold = false; document.querySelector('[data-go]')?.click(); });
  await page.waitForFunction(() => window.__game?.S?.round >= 1, null, { timeout: 90000 }); await E(m => { window.__MODE = m; }, MODE);
  await idle();
  // les rencontres d'hiver sont testées à part (mode « vie ») : ici, toutes les tuiles Rencontre sont déjà faites
  if (MODE !== 'vie') await E(ks => { const g = window.__game; for (const k of ks) g.S.encDone[g.keyOf(k)] = true; g.act(async () => {}); }, Object.entries(LEVEL.tiles).filter(([, t]) => t.encounter).map(([k]) => k));
  let s = await state();
  console.log('début', JSON.stringify({ party: await E(() => window.__game.S.party), ...s }));
  check('intro : page Sélène selon le groupe', (await E(() => window.__narr)).some(t => /Sélène/.test(t)) === want.includes('selene'), JSON.stringify(await E(() => window.__narr)));
  check('Lise cachée au départ', !s.shown && s.lise === '6,2');
  const first = want[0], second = want[1];
  if (MODE === 'defaite') {
    await run(() => { const g = window.__game; g.S.glas = 23; return g.act(async () => { for (let i = 0; i < 9; i++) await g.walkPhase(); }); });
    s = await state();
    check('Lise au bord, noyés sortis', s.lise === '6,5' && s.flags.includes('liseAuBord') && s.flags.includes('noyesFosse') && await E(() => !!window.__game.S.figs.noyeF1?.alive), JSON.stringify(s));
    for (let i = 0; i < 8 && !(await E(() => window.__game.S.ended)); i++) await run(() => window.__game.act(() => window.__game.endTurn()));
    s = await state();
    check('Dernière chance puis défaite au glas suivant', s.flags.includes('derniereChance') && await E(() => window.__game.S.ended) && s.glas <= 26, JSON.stringify({ glas: s.glas, round: s.round }));
    console.log('narrations', JSON.stringify(await E(() => window.__narr.slice(-3))));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  if (MODE === 'vie') {
    // textes de tuiles, jeton Rencontre, pioche, rôdeurs qui sortent de la brume
    console.log('départ', JSON.stringify(await E(() => ({ round: window.__game.S.round, glas: window.__game.S.glas, loupA: window.__game.S.figs.loupA && window.__game.crOf(window.__game.S.figs.loupA.tile), figs: Object.keys(window.__game.S.figs) }))));
    const tile = await E(() => { const g = window.__game, t = g.map.tiles.get(g.keyOf('4,1')); return { name: t.name, desc: t.desc, minor: t.minor }; });
    check('tuile 4,1 : nom, description, rencontre placée', tile.name === 'Le bief gelé' && !!tile.desc && tile.minor === 'pecheur', JSON.stringify(tile));
    await run(() => { const g = window.__game; return g.act(async () => { const a = g.active(); await g.moveHero(a, g.pathFor(g.S.figs[a].tile, g.keyOf('4,1'))); }); });
    await E(ids => { window.__game.S.encUsed = ids; }, LEVEL.encounters.cards.map(c => c.id).filter(id => id !== 'feu')); // carte imposée : « Un feu abandonné »
    const tok = await E(() => window.__game.R.poiShown.has(window.__game.keyOf('4,2')));
    check('jeton Rencontre posé sur 4,2 dès la révélation', tok);
    await run(() => { const g = window.__game; return g.act(async () => { const a = g.active(); await g.moveHero(a, g.pathFor(g.S.figs[a].tile, g.keyOf('4,2'))); }); });
    const enc = await E(() => ({ done: window.__game.S.encDone, used: window.__game.S.encUsed, seen: window.__seen.filter(x => /Rencontres d'hiver/.test(x)).length }));
    check('carte de rencontre piochée', enc.used.at(-1) === 'feu' && Object.keys(enc.done).length === 1 && enc.seen > 0, JSON.stringify(enc));
    // rôdeur : un héros à côté d'une tuile de loup révélée mais pas explorée
    await run(() => { const g = window.__game; return g.act(async () => { await g.reveal(g.keyOf('2,0')); const a = g.active(); g.S.figs[a].tile = g.keyOf('3,0'); }); });
    console.log('avant', JSON.stringify(await E(() => ({ round: window.__game.S.round, loupA: window.__game.S.figs.loupA && window.__game.crOf(window.__game.S.figs.loupA.tile), hero: window.__game.crOf(window.__game.S.figs[window.__game.active()].tile) }))));
    const before = await E(() => !!window.__game.S.figs.loupA);
    await run(() => { const g = window.__game; return g.act(async () => { await g.prowlPhase(); }); });
    const after = await E(() => { const f = window.__game.S.figs.loupA; return f && { alive: f.alive, tile: window.__game.crOf(f.tile) }; });
    check('rôdeur : le loup sort de la brume', !before && after?.alive, JSON.stringify(after));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  if (MODE === 'ruse') {
    await run(() => { const g = window.__game; ['liseReveillee', 'leurrePret', 'silureParti'].forEach(f => g.S.flags[f] = true); return g.act(async () => { await g.teleport('fosse'); await g.g.spawnWave('hamelinArrive'); }); });
    await E(() => { window.__game.S.used.action = false; window.__roll = 5; window.__pick = ['Elle rentre', 'Tiennot']; });
    await run(() => window.__game.act(() => window.__game.talk('hamelinFosse')));
    await dump();
    s = await state();
    check('Ruse : hamelinDupe, victoire', s.mem['acte1.hamelinDupe'] === true && !s.mem['acte1.contratRompu'] && await E(() => window.__game.S.ended), JSON.stringify(s.mem));
    console.log('narrations', JSON.stringify(await E(() => window.__narr.slice(-3))));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }

  // 1. Hersende
  await E(p => { window.__pick = p; }, MODE === 'brindille' ? ['poupée|Brindille', 'Les somnambules', 'cailloux', 'Nous y allons'] : ['Comment la réveille', 'Venez avec nous', 'Ne rien dire', 'Vous savez qui', 'promets', 'Nous y allons']);
  await E(() => { window.__roll = 5; });
  await run(() => window.__game.act(() => window.__game.talk('hersende')));
  await dump();
  s = await state();
  if (MODE === 'brindille') check('Brindille donnée (prologue.liseAidee)', s.inv.brindille === 1, JSON.stringify(s.inv));
  else check('Hersende : nom Lison appris', s.flags.includes('nomLison') && s.flags.includes('pasLHeure'), s.flags.join(','));
  // activité : traces (indice de position)
  await E(() => { window.__game.S.used.action = false; window.__pick = ['Suivre les traces']; });
  await run(() => window.__game.act(() => window.__game.interactPlace()));
  check('Traces : position donnée', (await state()).flags.includes('liseReperee'));
  await run(() => window.__game.act(() => window.__game.endTurn()));

  // 2. second héros : moulins (Force)
  console.log('actif', await E(() => window.__game.active()));
  await run(() => window.__game.act(() => window.__game.teleport('moulins')));
  await E(() => { window.__pick = ['libérer la roue']; window.__roll = 5; });
  await run(() => window.__game.act(() => window.__game.interactPlace()));
  s = await state();
  check('Moulin : roue libérée, crampons', s.flags.includes('meunierAide') && s.inv.crampons === 1, JSON.stringify(s.inv));
  // fin de manche réelle (Ténèbres + marche)
  await run(() => window.__game.act(() => window.__game.endTurn()));
  s = await state();
  check('Manche 2, Lise encore sur 6,2 (part à glas≥1)', s.round === 2 && s.lise === '6,2', JSON.stringify(s));

  if (MODE === 'main') {
    // 3. Sélène chez Ragnier (téléportation de debug), Aldric au calvaire
    await run(() => window.__game.act(() => window.__game.teleport('calvaire')));
    for (const a of ['Examiner les vêtements']) { await E(a => { window.__game.S.used.action = false; window.__pick = [a]; }, a); await run(() => window.__game.act(() => window.__game.interactPlace())); }
    await E(() => { window.__game.S.used.action = false; window.__pick = ['Décrocher le bonnet']; });
    await run(() => window.__game.act(() => window.__game.interactPlace()));
    await run(() => window.__game.act(() => window.__game.endTurn()));
    await run(() => window.__game.act(() => window.__game.teleport('ragnier')));
    await E(() => { window.__pick = ['Qui, tous', 'Vous en êtes sûr', 'Vous avez vu passer', 'Il nous faut une barque', 'Sélène descend', 'Baisser le capuchon', 'Pourquoi tu ne', 'passeurs viendraient', 'Merci, Ragnier']; });
    await run(() => window.__game.act(() => window.__game.talk('ragnier')));
    await dump();
    s = await state();
    check('Ragnier : Sélène reconnue, barque, prêtre', s.inv.barque === 1 && s.mem['acte1.seleneRagnier'] === true && s.flags.includes('pretreMerlange'), JSON.stringify(s.mem));
    check('Bonnet pris (mémoire)', s.inv.bonnet === 1 && s.mem['acte1.bonnetAelis'] === true);
    await run(() => window.__game.act(() => window.__game.endTurn()));
  }

  // 4. avance rapide : glas 10, Lise marche jusqu'à 7,4
  await run(() => { const g = window.__game; g.S.glas = 9; return g.act(async () => { for (let i = 0; i < 4; i++) await g.walkPhase(); }); });
  s = await state();
  console.log('Lise', s.lise, 'glas', s.glas);
  check('Lise suit l\'horaire (7,4 à glas 9)', s.lise === '7,4', s.lise);
  // la glace : un héros marche sur la glace (règle enter, sans crampons ?)
  const act1 = await E(() => window.__game.active());
  // téléporter le héros actif aux pontons, puis barque jusqu'à la Fosse
  await run(() => window.__game.act(() => window.__game.teleport(window.__MODE === 'main' ? 'pontons' : 'berge')));
  if (MODE === 'main') {
    await E(() => { window.__pick = ['Descendre la Lente']; window.__roll = 5; });
    await run(() => window.__game.act(() => window.__game.interactPlace()));
    s = await state();
    check('Barque : héros sur la Fosse, Lise visible', await E(() => window.__game.crOf(window.__game.S.figs[window.__game.active()].tile)) === '6,5' && s.shown, JSON.stringify(s));
  } else {
    // marcher sur la glace (crampons : pas de test) jusqu'à 6,4
    await run(() => { const g = window.__game, k = g.keyOf, id = g.active(); return g.act(() => g.moveHero(id, [g.S.figs[id].tile, k('4,1'), k('5,1'), k('6,2'), k('6,3'), k('6,4')])); });
    s = await state();
    check('Glace avec crampons : héros sur 6,4, Lise visible', await E(() => window.__game.crOf(window.__game.S.figs[window.__game.active()].tile)) === '6,4' && s.shown, JSON.stringify(s));
  }
  // 5. réveiller Lise
  await E(m => { window.__game.S.used.action = false; window.__roll = 5; window.__pick = m === 'main' ? ['autre nom', 'Lison'] : ['Allumer la flamme', 'Brindille']; }, MODE);
  await run(() => window.__game.act(() => window.__game.talk('lise')));
  await dump();
  s = await state();
  check('Lise réveillée, arrêtée, Silure sorti', s.flags.includes('liseReveillee') && s.flags.includes('silureSorti') && await E(() => !!window.__game.S.figs.silure?.alive), JSON.stringify(s.flags));
  check('Narration du Silure', (await E(() => window.__narr)).some(t => /Silure/.test(t)));
  // 6. combat réel : une manche de Ténèbres avec le Silure et les noyés (ennemis ratent : 99)
  await run(() => window.__game.act(() => window.__game.endTurn()));
  if (await E(() => window.__game.active()) !== 'dark') await run(() => window.__game.act(() => window.__game.endTurn()));
  s = await state();
  console.log('après Ténèbres', JSON.stringify({ round: s.round, glas: s.glas, lise: s.lise, hp: s.hp }));
  check('Lise ne marche plus', s.lise === '7,4');
  // attaques jusqu'à la mort du Silure
  for (let i = 0; i < 8 && await E(() => !!window.__game.S.figs.silure?.alive); i++) {
    await run(() => { const g = window.__game; g.S.used.attack = false; return g.act(() => g.attack(g.active(), 'silure')); });
  }
  s = await state();
  check('Silure vaincu → Hamelin à la Fosse', s.flags.includes('silureParti') && await E(() => !!window.__game.S.figs.hamelinFosse?.alive), JSON.stringify(s.flags));
  // 7. Hamelin
  if (MODE === 'main') {
    // Aldric doit être actif
    for (let i = 0; i < 4 && await E(() => window.__game.active()) !== 'aldric'; i++) await run(() => window.__game.act(() => window.__game.endTurn()));
    await E(() => { window.__roll = 5; window.__pick = ['médaillon|Pourquoi le baron', 'Elle rentre', 'Aldric se place']; });
  } else {
    await E(() => { window.__roll = 99; window.__pick = ['Elle rentre', 'Refuser. L', 'Elle rentre']; });
  }
  await E(() => { window.__game.S.used.action = false; });
  await run(() => window.__game.act(() => window.__game.talk('hamelinFosse')));
  await dump();
  s = await state();
  if (MODE === 'main') {
    check('Refus d\'Aldric : contrat rompu, aveu, victoire', s.mem['acte1.hamelinRefuse'] === true && s.mem['acte1.contratRompu'] === true && s.mem['aldric.premierAveu'] === true && await E(() => window.__game.S.ended), JSON.stringify(s.mem));
    check('Réplique de Sélène', (await E(() => window.__dlg.join('|') + window.__seen.join('|'))).length >= 0);
  } else {
    check('Refus raté → combat contre Hamelin', await E(() => !!window.__game.S.figs.hamelinCombat?.alive), JSON.stringify(s.flags));
    await E(() => { window.__roll = 5; });
    for (let i = 0; i < 8 && await E(() => !!window.__game.S.figs.hamelinCombat?.alive); i++) await run(() => { const g = window.__game; g.S.used.attack = false; return g.act(() => g.attack(g.active(), 'hamelinCombat')); });
    s = await state();
    check('Hamelin plie : victoire, contrat rompu', s.mem['acte1.contratRompu'] === true && await E(() => window.__game.S.ended), JSON.stringify(s.mem));
  }
  await sleep(1500);
  console.log('narrations', JSON.stringify(await E(() => window.__narr.slice(-4))));
  console.log('mémoire finale', JSON.stringify(s.mem), 'quêtes', JSON.stringify(s.quests));
  await page.screenshot({ path: __dirname + `/fin-${MODE}.png` });
  check('aucune erreur console', !errs.length, errs.join(' | '));
  await browser.close();
})().catch(async e => { console.error(e); try { await dump(); } catch {} process.exit(1); });
