// Partie A : Ysolde + Brann + Sélène, Hamelin dupé à l'Étape I. Chemin principal jusqu'à la victoire.
const L = require('./lib.cjs');
const { G, check, sleep } = L;
(async () => {
  const memory = { 'prologue.nomFondatrice': 'Aldegonde la Rousse', 'prologue.autelVu': true, 'prologue.liseAidee': true, 'acte1.hamelinDupe': true, 'acte1.nomJosse': true, 'acte1.seleneRagnier': true };
  const { browser, page, errs } = await L.open({ party: ['ysolde', 'brann', 'selene'], memory });
  const narr = await G(page, () => window.__narr);
  check('intro : 3 pages dont « Pour Brann »', narr.length === 3 && narr.some(t => /Pour Brann/.test(t)), narr.map(t => t.slice(0, 30)).join(' / '));
  check('intro : cartes Blessure', narr.some(t => /cartes Blessure/.test(t)));
  let s = await L.state(page); console.log('départ', JSON.stringify({ glasMax: s.glasMax, figs: s.figs }));
  check('saison Été dans le HUD', await G(page, () => document.querySelector('.th-season')?.textContent === 'Été'));

  // Pierrefeu : arrivée de Brann
  await G(page, () => { window.__force = true; });
  console.log('--- Pierrefeu');
  await L.teleport(page, 'brann', 'pierrefeu', ['banc du bas']);
  s = await L.state(page);
  check('Brann prend la masse', s.flags.brannBanc && s.inv.masse === 1, JSON.stringify(s.inv));
  check('consigne Figurine Matrone — Douce', (await G(page, () => window.__seen.join('\n'))).includes('Figurine Matrone — Douce'));
  await L.talk(page, 'brann', 'douce', ['montons à la Source', 'Lequel', 'lavandières', 'Mère', 'éboulement', "J'ai déjà la masse", 'Nous partons', 'resterons']);
  s = await L.state(page);
  check('Douce : éboulement parlé, indice lavandière, chemin', s.flags.eboulParle && s.flags.indiceLav && s.quests.chemin === 'done');
  check('Douce : pas de silex avant le chant (Brann)', !s.inv.silexPierrefeu);
  console.log('--- Carrière : banc du bas');
  await L.teleport(page, 'brann', 'carriere');
  await L.interact(page, 'brann', ['Tenir le banc']);
  s = await L.state(page); check('banc tenu', s.flags.bancTenu);
  await L.teleport(page, 'brann', 'pierrefeu');
  await L.interact(page, 'brann', ['chant du soir']);
  s = await L.state(page);
  check('pardon de Douce + silex', s.mem['acte1.dousePardon'] === true && s.inv.silexPierrefeu === 1, JSON.stringify(s.mem));

  console.log('--- Cabane de la Rousse');
  await L.teleport(page, 'ysolde', 'cabaneRousse');
  await L.interact(page, 'ysolde', ["Fouiller sous l'âtre", 'Décoller les pages', 'pierres taillées']);
  s = await L.state(page);
  check('carnet + carnetLu', s.inv.carnet === 1 && s.mem['acte1.carnetLu'] === true);
  check('texte du carnet (pommier de la Combe)', (await G(page, () => window.__narr.join('\n'))).includes('pommier de la Combe'));

  // un tour réel (Ténèbres, règles de terrain)
  console.log('--- fin de manche');
  for (let i = 0; i < 3; i++) await L.endTurn(page);
  s = await L.state(page); console.log('manche', s.round, 'glas', s.glas, JSON.stringify(s.figs));

  console.log('--- Mabile');
  await L.teleport(page, 'ysolde', 'cirque');
  await L.talk(page, 'ysolde', 'mabile', ['Volontiers', 'Comment lit-on', 'Et les lavandières', 'flamme bleue', 'Personne. Des livres', 'cloche sous', 'Au revoir']);
  s = await L.state(page);
  const dl = await G(page, () => document.body.innerText);
  check('Mabile : poli, indice, cloche', s.flags.mabilePolie && s.flags.lavDit && s.flags.clocheDite);

  console.log('--- La Source');
  for (const h of ['ysolde', 'brann', 'selene']) await L.teleport(page, h, 'source');
  s = await L.state(page); console.log(JSON.stringify(s.figs));
  await L.interact(page, 'ysolde', ['Examiner la pierre', 'Attendre le crépuscule', "Prendre l'autre bout", "autre sens"]);
  s = await L.state(page);
  check('crépuscule + lavandières (mauvais sens : Blessure, combat)', s.flags.crepuscule && s.flags.lavCombat && (s.wounds.ysolde || []).length === 1, JSON.stringify(s.wounds));
  check('3 lavandières sur la table', ['lav1', 'lav2', 'lav3'].every(l => /^3,0/.test(s.figs[l] || '')), JSON.stringify(s.figs));
  check('consigne Figurine Spectre', (await G(page, () => window.__seen.join('\n'))).includes('Figurine Spectre'));
  // Ténèbres avec les lavandières
  await L.endTurn(page); await L.endTurn(page); await L.endTurn(page);
  s = await L.state(page); console.log('après Ténèbres', JSON.stringify(s.figs), 'glas', s.glas);
  for (const l of ['lav1', 'lav2', 'lav3']) { const n = await L.attackUntil(page, 'brann', l, 25); console.log(l, 'en', n, 'attaques'); }
  s = await L.state(page);
  check('lavandières vaincues → passage', s.flags.lavPassees && s.quests.lavandieres === 'done');
  await G(page, () => { window.__force = null; }); // Ysolde lit sans jet
  await L.interact(page, 'ysolde', ['Lire la pierre']);
  s = await L.state(page);
  const allN = await G(page, () => window.__narr.join('\n'));
  check('pierre lue : moi qui te parle', s.mem['acte1.pierreLue'] === true && allN.includes('moi qui te parle') && allN.includes('Josse'));
  check('limite de glas +2', s.glasMax === 33 + 2, String(s.glasMax));

  console.log('--- Descente : embuscade');
  await G(page, () => { window.__force = true; });
  await L.walk(page, 'selene', ['3,1'], ['approcher, la main']);
  s = await L.state(page);
  check('Hamelin furieux (dupé) + contrat rompu', /^3,2/.test(s.figs.hamelinF || '') && !s.figs.hamelin && s.mem['acte1.contratRompu'] === true, JSON.stringify(s.figs));
  check('Sélène vole l\'ordre', s.inv.ordreBaron === 1 && s.mem['selene.ordreVole'] === true && s.mem['acte1.ordreBaron'] === true);
  check('crevasses : test Agilité joué', (await G(page, () => window.__tests.join('|'))).includes('crevasses'));
  check('3 arbalétriers (3 héros, minParty)', ['soldat1', 'soldat2', 'soldat3'].every(x => s.figs[x]), JSON.stringify(s.figs));
  await G(page, () => { window.__force = null; });
  const n = await L.attackUntil(page, 'brann', 'hamelinF', 30);
  console.log('Hamelin en', n, 'attaques');
  await L.drive(page, ['laisser redescendre']);
  s = await L.state(page);
  check('Hamelin épargné, soldats partis', s.mem['acte1.hamelinEpargne'] === true && !/†/.test('') && ['soldat1', 'soldat2', 'soldat3'].every(x => / †/.test(s.figs[x])), JSON.stringify(s.figs));
  // laisser filer le temps : avalanche
  for (let i = 0; i < 18 && !(await L.state(page)).flags.avalanche; i++) await L.endTurn(page);
  s = await L.state(page);
  check('avalanche tombée', s.flags.avalanche, `compteur ${s.counters.aval}`);
  const hit = Object.keys(s.flags).filter(k => /^enseveli_/.test(k));
  check('les traînards sont ensevelis (Blessure)', hit.length >= 1, hit.join(','));
  console.log('Blessures', JSON.stringify(s.wounds));
  console.log('--- Retour sur la route');
  await L.teleport(page, s.active, 'routeHaut');
  await sleep(2000); await L.drive(page, []).catch(() => {});
  s = await L.state(page);
  check('VICTOIRE', s.ended === true && s.quests.descente === 'done');
  const endTxt = await G(page, () => document.querySelector('.endscreen')?.innerText || '');
  check('écran de victoire', /Victoire/.test(endTxt), endTxt.slice(0, 80));
  console.log('mémoire', JSON.stringify(s.mem));
  console.log('quêtes', JSON.stringify(s.quests));
  L.fs.writeFileSync(__dirname + '/seen-a.txt', (await G(page, () => window.__seen.join('\n=====\n'))) + '\n#####\n' + (await G(page, () => window.__narr.join('\n=====\n'))));
  await page.screenshot({ path: __dirname + '/a.png' });
  check('aucune erreur console', !errs.length, errs.join(' | '));
  await browser.close();
})().catch(async e => { console.error(e); process.exit(1); });
