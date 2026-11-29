// Partie test de levels/etape3.json (mode test de l'éditeur) : node tools/acte1/etape3/play.cjs <vie|cartes|main|combat|dernierglas|defaite>
// Serveur : python3 -m http.server 8765 --bind 127.0.0.1 (depuis la racine du dépôt)
const { chromium } = require('playwright');
const fs = require('fs');
const BASE = 'http://127.0.0.1:8765/';
const LEVEL = JSON.parse(fs.readFileSync('/home/user/Boardgame/levels/etape3.json', 'utf8'));
const MODE = process.argv[2] || 'main';
const errs = [];
const AUTOPILOT = () => {
  window.__hold = !!localStorage.getItem('__hold'); window.__seen = []; window.__narr = []; window.__dlg = []; window.__pick = []; window.__roll = null; window.__eroll = 99;
  const q = s => document.querySelector(s);
  setInterval(() => {
    const n = q('.narration.open .n-card button'); if (n && !n.dataset.k) { n.dataset.k = 1; window.__narr.push(q('.narration.open')?.innerText.slice(0, 160)); setTimeout(() => n.click(), 50); return; }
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
      dl.dispatchEvent(new PointerEvent('pointerup', { bubbles: true }));
      return;
    }
    const b = q('.turn-banner.show'); if (b) b.click();
    const m = q('.cmodal.open'); if (!m) return;
    const sig = m.innerText.slice(0, 400);
    if (window.__lastSig !== sig) { window.__lastSig = sig; window.__seen.push(sig); }
    if (window.__hold) return;
    if (m.querySelector('.ms-card')) { setTimeout(() => m.querySelector('.ms-card [data-no]')?.click(), 600); return; }
    if (m.querySelector('.ch-card')) { // effet « choisir » : selon window.__pick, sinon la dernière option possible
      if (Date.now() < (window.__lock || 0)) return; window.__lock = Date.now() + 600;
      const bs = [...m.querySelectorAll('[data-i]:not([disabled])')]; let pick = null;
      for (let i = 0; i < window.__pick.length && !pick; i++) { const re = new RegExp(window.__pick[i]); pick = bs.find(b => re.test(b.innerText)); if (pick) window.__pick.splice(i, 1); }
      pick ||= bs[bs.length - 1]; window.__dlg.push('  » ' + pick?.innerText.replace(/\n/g, ' ').slice(0, 80)); setTimeout(() => pick?.click(), 100); return;
    }
    const y = m.querySelector('[data-go], [data-yes], [data-r="resume"]'); if (y) { y.click(); return; }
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
const state = () => E(() => { const g = window.__game; return { round: g.S.round, glas: g.S.glas, glasMax: g.S.glasMax, active: g.active(), ended: g.S.ended, flags: Object.keys(g.S.flags).filter(k => g.S.flags[k]), inv: Object.fromEntries(Object.entries(g.S.inv).filter(([, n]) => n)), mem: g.S.memoryOut, quests: g.S.quests, hp: Object.fromEntries(g.S.party.map(h => [h, g.S.figs[h].hp])), boost: { ...g.S.boost }, wounds: Object.fromEntries(g.S.party.map(h => [h, (g.S.wounds[h] || []).length])) }; });
const at = id => E(id => { const g = window.__game, f = g.S.figs[id]; return f && f.alive ? g.crOf(f.tile) : null; }, id);
/** le héros `id` devient le héros actif, avec toutes ses actions */
const as = id => E(id => { const g = window.__game, S = g.S; const i = S.order.indexOf(id); if (i >= 0) S.turn = i; S.used = { move: false, action: false, attack: false }; g.computeReach(); }, id);
const act = async (pick, roll = 5) => { await E(([p, r]) => { window.__game.S.used.action = false; window.__pick = p; window.__roll = r; }, [pick, roll]); await run(() => window.__game.act(() => window.__game.interactPlace())); await dump(); };
const talk = async (id, pick, roll = 5) => { await E(([p, r]) => { window.__game.S.used.action = false; window.__pick = p; window.__roll = r; }, [pick, roll]); await E(id => window.__talk = id, id); await run(() => window.__game.act(() => window.__game.talk(window.__talk))); await dump(); };
const tp = async (place, pick = []) => { await E(([p, k]) => { window.__tp = p; window.__pick = k; }, [place, pick]); await run(() => window.__game.act(() => window.__game.teleport(window.__tp))); await dump(); };
/** pas à pas vers des cases voisines (règles « en entrant ») */
const step = async (cells, roll = 5) => { await E(([cs, r]) => { window.__cs = cs; window.__roll = r; }, [cells, roll]); await run(() => { const g = window.__game; return g.act(async () => { const a = g.active(); for (const c of window.__cs) await g.reveal(g.keyOf(c)); g.S.used.move = false; await g.moveHero(a, [g.S.figs[a].tile, ...window.__cs.map(g.keyOf)]); }); }); await dump(); };
const put = (id, cell) => E(([id, c]) => { const g = window.__game; g.S.figs[id].tile = g.keyOf(c); }, [id, cell]);
const kill = async id => { await E(id => { window.__roll = 5; window.__foe = id; }, id); for (let i = 0; i < 14 && await at(id); i++) await run(() => { const g = window.__game; g.S.used.attack = false; return g.act(() => g.attack(g.active(), window.__foe)); }); };
const endTurn = () => run(() => window.__game.act(() => window.__game.endTurn()));
/** fin de manche : passe les tours jusqu'aux Ténèbres incluses */
const nextRound = async () => { const r0 = await E(() => window.__game.S.round); for (let i = 0; i < 8 && !(await E(() => window.__game.S.ended)) && (await E(() => window.__game.S.round)) === r0; i++) await endTurn(); };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ serviceWorkers: 'block', viewport: { width: 1280, height: 800 } });
  await ctx.addInitScript(AUTOPILOT);
  page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push(String(e)));
  await page.goto(BASE + 'index.html');
  // mémoire : Hamelin dupé à l'Étape I (partie « main »), refus simple sinon
  const mem = MODE === 'main'
    ? { 'prologue.nomFondatrice': 'Aldegonde la Rousse', 'prologue.autelVu': true, 'prologue.liseAidee': true, 'acte1.hamelinDupe': true, 'acte1.nomJosse': 'Josse', 'acte1.seleneRagnier': true }
    : { 'prologue.liseAidee': true, 'acte1.hamelinRefuse': true };
  await E(([L, mem]) => { localStorage.clear(); localStorage.setItem('grimoire.editor.draft', JSON.stringify(L)); localStorage.setItem('grimoire.settings.v1', JSON.stringify({ dice: 'virtual', tips: false, setup: true, preset: 'low' }));
    localStorage.setItem('grimoire.campaign.v1', JSON.stringify({ completed: ['prologue', 'e1', 'e2'], memory: mem })); localStorage.setItem('__hold', '1'); }, [LEVEL, mem]);
  await page.goto(BASE + 'play.html?e=hex&level=draft');
  await page.waitForSelector('[data-h]', { timeout: 90000 }); await sleep(500);
  const want = MODE === 'main' ? ['ysolde', 'brann', 'selene'] : MODE === 'combat' ? ['aldric', 'selene'] : ['aldric', 'brann'];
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
  const narr0 = await E(() => window.__narr);
  check('intro lue', narr0.some(t => /La Source/.test(t)) && narr0.some(t => /Haut-Pays/.test(t)), JSON.stringify(narr0.map(t => t.slice(0, 30))));
  check('saison Été dans le HUD', await E(() => document.querySelector('.th-season')?.textContent === 'Été'));

  if (MODE === 'vie') {
    const tile = await E(() => { const g = window.__game, t = g.map.tiles.get(g.keyOf('3,7')); return { name: t.name, desc: t.desc, minor: t.minor }; });
    check('tuile 3,7 : nom, description, rencontre placée', tile.name === 'Le lit à sec' && !!tile.desc && tile.minor === 'truites', JSON.stringify(tile));
    // rencontre placée : les truites
    await put('aldric', '3,6'); await as('aldric');
    await step(['3,7']);
    await act(['Attraper les truites']);
    check('truites : 2 cartes R-02', (await state()).inv.poisson === 2, JSON.stringify((await state()).inv));
    // jeton Rencontre sur 4,7, carte imposée « Le bouquetin »
    await E(ids => { window.__game.S.encUsed = ids; }, LEVEL.encounters.cards.map(c => c.id).filter(id => id !== 'bouquetin'));
    await E(() => window.__game.reveal(window.__game.keyOf('4,7')));
    check('jeton Rencontre posé sur 4,7', await E(() => window.__game.R.poiShown.has(window.__game.keyOf('4,7'))));
    const b0 = (await state()).boost.aldric;
    await step(['4,7']);
    const enc = await E(() => ({ used: window.__game.S.encUsed.at(-1), seen: window.__seen.filter(x => /Rencontres d'été/.test(x)).length }));
    check('carte d\'été piochée (E-11)', enc.used === 'bouquetin' && enc.seen > 0 && (await state()).boost.aldric === Math.min(5, b0 + 1), JSON.stringify(enc));
    // paquet d'été : sur la neige, seulement des cartes « En haut » ou de partout
    await E(() => { window.__game.S.encUsed = []; });
    const drawn = [];
    for (let i = 0; i < 6; i++) {
      await E(() => { window.__roll = 5; window.__pick = ['Allumer|Serrer']; });
      await run(() => { const g = window.__game; g.S.figs.aldric.tile = g.keyOf('2,1'); return g.act(() => g.drawEncounter(g.keyOf('2,1'))); });
      drawn.push(await E(() => window.__game.S.encUsed.at(-1)));
    }
    const bad = drawn.filter(id => /^En bas/.test(LEVEL.encounters.cards.find(c => c.id === id).text));
    check('neige : aucune carte « En bas » piochée', !bad.length && drawn.length === 6, drawn.join(','));
    await put('aldric', '4,7');
    // chaleur : un test de Force raté en bas coûte 1 boost, pas avec l'outre
    await tp('carriere'); await E(() => { window.__game.S.boost.aldric = 3; });
    await act(['Aider au treuil'], 99);
    s = await state();
    check('chaleur : Force ratée à la carrière, −1 PV et −1 boost', s.boost.aldric === 2, JSON.stringify({ boost: s.boost, hp: s.hp }));
    await E(() => { window.__game.S.inv.outre = 1; });
    await tp('cabaneRousse'); await act(['Examiner les pierres'], 5);
    await tp('pins'); await act(['Souffler']);
    await E(() => { window.__game.S.boost.aldric = 3; });
    await put('aldric', '5,2'); await as('aldric'); await tp('hautGorges'); await act(['Escalader'], 99);
    check('outre : plus de boost perdu', (await state()).boost.aldric === 3, JSON.stringify((await state()).boost));
    // rôdeur : un loup du col sort de la brume
    await run(() => { const g = window.__game; return g.act(async () => { await g.reveal(g.keyOf('1,6')); await g.reveal(g.keyOf('2,6')); g.S.figs[g.active()].tile = g.keyOf('2,6'); await g.prowlPhase(); }); });
    check('rôdeur : le loup sort de la brume (1,6)', (await at('loupA')) === '1,6', String(await at('loupA')));
    // neige : déplacement −1, froid −1 PV au début du tour (pas au refuge)
    const mv = await E(() => { const g = window.__game, a = 'brann'; const m0 = g.moveOf(a); g.S.figs[a].tile = g.keyOf('2,3'); const m1 = g.moveOf(a); g.S.figs[a].tile = g.keyOf('3,6'); return [m0, m1]; });
    check('neige : une case de moins', mv[1] === mv[0] - 1, JSON.stringify(mv));
    // crevasses : avec la corde R-03, une chute ne coûte rien ; sans, −1 PV
    await put('aldric', '3,3'); await as('aldric');
    const hp0 = (await state()).hp.aldric; await E(() => { window.__game.S.inv.corde = 1; });
    await step(['3,2'], 99);
    const hp1 = (await state()).hp.aldric;
    check('corde R-03 : chute dans une crevasse sans perte de PV', hp1 === hp0, `${hp0} → ${hp1}`);
    await E(() => { window.__game.S.inv.corde = 0; }); await as('aldric');
    await step(['2,2'], 99);
    const hp2 = (await state()).hp.aldric;
    check('sans corde : la chute coûte 1 PV', hp2 === hp1 - 1, `${hp1} → ${hp2}`);
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  if (MODE === 'cartes') {
    // les 18 cartes d'été, une par une (jet réussi puis raté en alternance), avec de quoi payer les choix
    await E(() => { const g = window.__game; Object.assign(g.S.inv, { fagot: 2, poisson: 2 }); });
    const cards = LEVEL.encounters.cards;
    for (const [i, c] of cards.entries()) {
      await E(([id, all, r]) => { const g = window.__game; g.S.encUsed = all.filter(x => x !== id); window.__roll = r; window.__pick = ['défaussez|Échanger|bander|abriter']; }, [c.id, cards.map(x => x.id), i % 2 ? 99 : 5]);
      await run(() => { const g = window.__game; return g.act(() => g.drawEncounter(g.S.figs[g.active()].tile)); });
      const used = await E(() => window.__game.S.encUsed.at(-1));
      if (used !== c.id) check(`carte ${c.code}`, false, used);
    }
    check(`les ${cards.length} cartes d'été se jouent`, !errs.length, errs.join(' | '));
    // chaque rencontre placée : le héros actif sur la tuile, chaque activité
    const minors = Object.entries(LEVEL.tiles).filter(([, t]) => t.minor);
    for (const [k, t] of minors) {
      const m = LEVEL.minors.find(x => x.id === t.minor);
      for (const a of m.activities) {
        const lab = a.label.replace(/[()]/g, '.');
        await E(([k, lab]) => { const g = window.__game; g.S.used.action = false; window.__roll = 5; window.__pick = [lab]; window.__k = k; }, [k, lab]);
        await run(() => { const g = window.__game; return g.act(async () => { const key = g.keyOf(window.__k); await g.reveal(key); g.S.figs[g.active()].tile = key; await g.exploreTile(key); await g.interactPlace(); }); });
      }
    }
    s = await state();
    check(`les ${minors.length} rencontres placées se jouent`, !errs.length && s.inv.corde === 1 && s.inv.fagot >= 4, JSON.stringify(s.inv));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  if (MODE === 'defaite') {
    await run(() => { const g = window.__game; g.S.glas = g.S.glasMax - 1; return g.act(() => g.endTurn()); });
    for (let i = 0; i < 6 && !(await E(() => window.__game.S.ended)); i++) await endTurn();
    s = await state();
    check('défaite au dernier glas (pierre non lue)', !!s.ended && (await E(() => window.__narr)).some(t => /La montagne/.test(t)), JSON.stringify({ glas: s.glas, ended: s.ended, narr: await E(() => window.__narr.slice(-2)) }));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }

  // ---- partie jusqu'à la Source
  const lead = MODE === 'main' ? 'brann' : 'aldric';
  await as(lead);
  if (MODE === 'main') {
    // 1. Pierrefeu : Douce, la masse, le banc du bas
    await tp('pierrefeu', ['Brann descend au banc']);
    s = await state();
    check('Brann prend la masse', s.flags.includes('brannBanc') && s.inv.masse === 1, JSON.stringify(s.inv));
    await talk('douce', ['montons à la Source', 'Merci. Autre chose', 'lavandières', 'chaleur à crever', 'Mère', "parle de l'éboulement", "J'ai déjà la masse", 'Nous partons', 'resterons pour le chant']);
    s = await state();
    check('Douce : chemin, chanson des lavandières, outre, éboulement', ['eboulParle', 'indiceLav'].every(f => s.flags.includes(f)) && s.inv.outre === 1, s.flags.join(','));
    await tp('carriere'); await act(['Tenir le banc du bas']);
    await tp('pierrefeu'); await act(['Rester pour le chant']);
    s = await state();
    check('le chant du soir : pardon de Douce, silex', s.flags.includes('dousePardon') && s.inv.silexPierrefeu === 1 && s.mem['acte1.dousePardon'], JSON.stringify(s.mem));
    // 2. la cabane de la Rousse : le carnet (Ysolde)
    await as('selene'); await tp('cabaneRousse'); await act(['Fouiller sous'], 5);
    await as('ysolde'); await tp('cabaneRousse'); await act(['Décoller les pages']);
    s = await state();
    check('carnet lu', s.inv.carnet === 1 && s.mem['acte1.carnetLu'], JSON.stringify(s.mem));
    // 3. les gorges : la corde des Morel, la passerelle
    await as('brann'); await tp('gorges'); await act(['Aider Jacquet']);
    await act(['Prendre les passerelles']);
    s = await state();
    check('gorges : corde des Morel, haut des gorges', s.inv.cordeMorel === 1 && (await at('brann')) === '6,3', String(await at('brann')));
    // 4. Mabile, polie
    await as('ysolde'); await tp('cirque'); await talk('mabile', ['Volontiers', 'Ysolde fait monter', 'Personne', 'cloche sous', 'lavandières', 'Au revoir']);
    s = await state();
    check('Mabile : polie, flamme, cloche', s.flags.includes('mabilePolie') && s.flags.includes('clocheDite') && s.flags.includes('lavDit'), s.flags.join(','));
  } else if (MODE === 'combat') {
    // partie « combat » : col et refuge, puis la Source sans indice
    await tp('refuge'); await talk('anseau', ['couvertures', 'laisseriez pas', 'Rien']);
    s = await state();
    check('Anseau : couvertures', s.inv.couvertures === 1, JSON.stringify(s.inv));
    await tp('combe');
    await kill('loup1'); await kill('loup2');
    await act(['Fouiller la tanière']);
    check('combe : loups abattus, cloche de la meneuse', (await state()).inv.clocheMeneuse === 1);
    await tp('refuge'); await talk('anseau', ['retrouvé la cloche', 'Rien']);
    await tp('grottes'); await act(['Approcher la forme']);
    check('grottes : Ancelin', (await state()).quests.ancelin === 'done', JSON.stringify((await state()).quests));
    await tp('cirque');
    // scène d'Aldric : Mabile et le serment
    await talk('mabile', ['Volontiers', 'Aldric regarde la pierre', 'refusé de mettre le feu', 'Au revoir']);
    s = await state();
    check('Aldric et Mabile : le serment', s.mem['aldric.mabile'] === true, JSON.stringify(s.mem));
    // scène de Sélène : les morts de la glace
    await as('selene'); await tp('glacier'); await act(['Descendre vers les morts', 'Regarder les visages']);
    s = await state();
    check('Sélène au glacier : les visages', s.mem['selene.glacier'] === 'visages', JSON.stringify(s.mem));
    await as('aldric'); await tp('cirque');
  }
  // 5. la Source : crépuscule, lavandières, pierre
  await as(lead); await tp('source');
  await act(['Examiner la pierre']);
  if (MODE === 'main') {
    await act(['Attendre le crépuscule', 'Brann s.avance|Je connais cet air']);
    s = await state();
    check('lavandières : Brann tord avec elles', s.flags.includes('lavPassees') && s.mem['acte1.lavandieres'] === 'aidees' && !(await at('lav1')), JSON.stringify(s.mem));
  } else {
    await act(['Attendre le crépuscule', "Prendre l'autre bout", "Tordre dans l'autre sens"]);
    s = await state();
    check('lavandières : mauvais sens, Blessure, combat', s.flags.includes('lavCombat') && s.wounds.aldric === 1 && !!(await at('lav1')), JSON.stringify({ w: s.wounds, lav: await at('lav1') }));
    await E(() => { const g = window.__game; for (const h of g.S.party) g.S.figs[h].hp = 99; });
    for (const l of ['lav1', 'lav2', 'lav3']) await kill(l);
    s = await state();
    check('les trois lavandières vaincues', s.flags.includes('lavPassees'), s.flags.join(','));
  }
  await act(['Lire la pierre']);
  s = await state();
  check('pierre lue', s.flags.includes('pierreLue') && s.mem['acte1.pierreLue'] && (await E(() => window.__narr)).some(t => /moi qui te parle/i.test(t) || /pierre du marché/i.test(t)), JSON.stringify(s.mem));
  if (MODE === 'main') {
    await talk('mabile', ['moi qui te parle', 'Alors la dette', 'Au revoir']);
  }

  if (MODE === 'dernierglas') {
    // la descente traîne : au dernier glas, la neige tombe, mais la pierre est lue → victoire, Blessure pour qui est encore en haut
    await put('aldric', '2,1'); await put('brann', '3,7');
    await E(() => { const g = window.__game; g.S.glas = g.S.glasMax - 1; });
    await nextRound();
    s = await state();
    check('dernier glas : victoire quand même', !!s.ended && (await E(() => window.__narr)).some(t => /montagne tombe/i.test(t)) && (await E(() => window.__narr)).some(t => /Dents Grises/.test(t)), JSON.stringify({ ended: s.ended, narr: await E(() => window.__narr.slice(-3).map(t => t.slice(0, 30))) }));
    check('dernier glas : Blessure pour Aldric (en haut), pas pour Brann', s.wounds.aldric >= 2 && s.wounds.brann === 0, JSON.stringify(s.wounds));
    check('aucune erreur console', !errs.length, errs.join(' | '));
    await browser.close(); return;
  }
  // 6. la descente : l'embuscade d'Hamelin au-dessus du glacier
  await as(lead); await put(lead, '3,1'); await E(p => { window.__pick = p; }, MODE === 'combat' ? ['Montez. Cassez-la'] : ['Personne ne touche']); await step(['2,1'], 5);
  if (MODE === 'main') {
    // l'embuscade ouvre le dialogue : Sélène vole l'ordre ? c'est Brann qui parle ; on choisit le combat
    s = await state();
    check('embuscade : Hamelin furieux (dupé)', !!(await at('hamelinF')) && s.mem['acte1.contratRompu'] === true, JSON.stringify({ h: await at('hamelinF'), m: s.mem }));
    await E(() => { const g = window.__game; for (const h of g.S.party) g.S.figs[h].hp = 99; });
    await as('selene'); await put('selene', '2,1');
    for (const sid of ['soldat1', 'soldat2', 'soldat3']) if (await at(sid)) await kill(sid);
    await E(() => { window.__pick = ['Le laisser redescendre']; });
    await kill('hamelinF');
    s = await state();
    check('Hamelin vaincu : ordre du baron, épargné', s.inv.ordreBaron === 1 && s.mem['acte1.ordreBaron'] && s.mem['acte1.hamelinEpargne'], JSON.stringify(s.mem));
  } else {
    s = await state();
    check('embuscade : Hamelin laisse partir des « employés »', s.flags.includes('pierreLaissee') && !(await at('hamelin')) && s.mem['acte1.pierreBrisee'], JSON.stringify({ f: s.flags, m: s.mem }));
  }
  // 7. retour sur la route du Haut-Pays
  await as(lead); await tp('routeHaut');
  s = await state();
  const narr = await E(() => window.__narr.slice(-3).map(t => t.slice(0, 40)));
  check('victoire sur la route du Haut-Pays', !!s.ended && narr.some(t => /Dents Grises/.test(t)), JSON.stringify({ ended: s.ended, narr }));
  console.log('mémoire finale', JSON.stringify(s.mem), 'glas', s.glas, '/', s.glasMax);
  check('aucune erreur console', !errs.length, errs.join(' | '));
  await browser.close();
})();
