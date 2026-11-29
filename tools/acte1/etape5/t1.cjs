// Chemin principal : fin « aldegonde »
const { run } = require('./play.cjs');
run(async ({ G, tp, talk, place, endRound, state, idle, check, free, sleep }) => {
  let s = await state(); console.log(JSON.stringify(s));
  check('nuit au départ', await G(() => window.__game.S.tod === 'night'));
  check('tuiles du prologue retournées côté hiver', await G(() => Object.keys(window.__game.S.flips).length >= 15));
  check('gué gelé (terrain ice)', await G(() => window.__game.tileOf(window.__game.keyOf('5,4')).terrain === 'ice'));
  check('tentatives = 2 (Ysolde)', s.tent === 2);
  check('consigne retournez', (await G(() => window.__seen.join('\n'))).includes('côté hiver'));
  // Berthe : médaillon
  await talk('berthe', ['médaillon', 'Le lui donner']);
  s = await state(); check('médaillon jeté', s.flags.includes('medaillonJete') && !s.inv.medaillon, JSON.stringify(s.inv));
  // Aldric au verger (règle d'entrée)
  await free(); await G(async () => { const g = window.__game, k = g.keyOf; await g.act(async () => { await g.moveHero('aldric', [k('3,4'), k('2,3')]); g.S.used.move = true; }); }); await idle();
  check('compteur auVerger', await G(() => window.__game.S.counters.auVerger === 1));
  await endRound(); // tour d'Ysolde passé
  // Ysolde : Gardien
  await G(() => { const g = window.__game; while (g.active() !== 'ysolde' && g.S.turn < g.S.order.length) g.S.turn++; });
  console.log('actif', await G(() => window.__game.active()));
  await tp('pont');
  await talk('gardien', ['Votre lanterne']);
  s = await state(); check('lanterne reçue', s.inv.lanterne === 1, JSON.stringify(s.inv));
  await tp('forge');
  await talk('mathilde', ['réparer', 'silex du sac', ]);
  s = await state(); check('lanterne reforgée', s.flags.includes('lanterneForgee'), s.flags.join(','));
  await tp('tour');
  check('Gaspard à la Tour', await G(() => !!window.__game.S.figs.gaspard?.alive));
  await talk('gaspard', ['gamins']);
  await place(['Allumer la lanterne']);
  s = await state(); check('lanterne allumée', s.flags.includes('lanterneAllumee'), s.flags.join(','));
  // Fin de manche ; on laisse marcher Lise jusqu'au verger
  for (let i = 0; i < 8; i++) { s = await state(); if (s.inv.ossements) break; await endRound(); }
  s = await state(); console.log(JSON.stringify(s));
  check('restes d\'Aldegonde (Lise au verger)', s.inv.ossements === 1);
  // combat : un noyé
  s = await state();
  for (let i = 0; i < 6 && !(await G(() => !!window.__game.S.figs.noye1)); i++) await endRound();
  await G(() => { const g = window.__game; while (g.active() !== 'aldric' && g.S.turn < g.S.order.length) g.S.turn++; });
  if (await G(() => window.__game.S.figs.noye1?.alive)) {
    await tp('gue');
    for (let i = 0; i < 3; i++) { await free(); await G(() => window.__game.act(() => window.__game.attack('aldric', 'noye1'))); await idle(); }
    console.log('noye1', JSON.stringify(await G(() => window.__game.S.figs.noye1)));
  }
  await G(() => { const g = window.__game; while (g.active() !== 'ysolde' && g.S.turn < g.S.order.length) g.S.turn++; });
  console.log('actif', await G(() => window.__game.active()));
  await tp('pont');
  await talk('gardien', ['rallumée', '^\\D*Josse']);
  s = await state(); check('Josse nommé + Dame levée', s.flags.includes('josseNomme') && s.flags.includes('dameLevee'), s.flags.join(','));
  check('Dame Grise sur le pont', await G(() => !!window.__game.S.figs.dame?.alive));
  await talk('dame', ['Lire le marché']);
  await idle(90000);
  s = await state(); console.log(JSON.stringify(s));
  check('victoire', s.ended && s.mem['acte1.fin'] === 'aldegonde', JSON.stringify(s.mem));
  check('écran de fin', await G(() => /Victoire/.test(document.querySelector('.endscreen')?.innerText || '')));
});
