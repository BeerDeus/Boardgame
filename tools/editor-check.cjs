// Test de l'éditeur : charge un niveau, parcourt les onglets et formulaires, exporte (doit être identique), puis « Tester ».
// node tools/editor-check.cjs [levels/etape1.json]   (serveur : python3 -m http.server 8765 --bind 127.0.0.1)
const { chromium } = require('playwright');
const fs = require('fs');
const BASE = 'http://127.0.0.1:8765/';
const FILE = process.argv[2] || 'levels/etape1.json';
const LEVEL = JSON.parse(fs.readFileSync(__dirname + '/../' + FILE, 'utf8'));
const check = (name, ok, extra = '') => { console.log(`${ok ? 'OK   ' : 'ÉCHEC'} ${name}${extra ? ' — ' + extra : ''}`); if (!ok) process.exitCode = 1; };
const diff = (a, b, p = '', out = []) => {
  if (JSON.stringify(a) === JSON.stringify(b)) return out;
  if (a && b && typeof a === 'object' && typeof b === 'object' && Array.isArray(a) === Array.isArray(b)) { for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) diff(a[k], b[k], `${p}.${k}`, out); }
  else out.push(`${p}: ${JSON.stringify(a)?.slice(0, 60)} ≠ ${JSON.stringify(b)?.slice(0, 60)}`);
  return out;
};
(async () => {
  const browser = await chromium.launch(), errs = [];
  const ctx = await browser.newContext({ acceptDownloads: true, serviceWorkers: 'block', viewport: { width: 1400, height: 900 } });
  await ctx.addInitScript(() => { setInterval(() => { document.querySelector('.narration.open .n-card button')?.click(); document.querySelector('.turn-banner.show')?.click(); if (window.__game) document.querySelector('.cmodal.open :is([data-go], [data-yes], [data-r="resume"])')?.click(); }, 300); });
  await ctx.addInitScript(([lv]) => { if (!sessionStorage.getItem('__init')) { sessionStorage.setItem('__init', 1); localStorage.clear(); localStorage.setItem('grimoire.editor.level', lv); localStorage.setItem('grimoire.settings.v1', JSON.stringify({ dice: 'virtual', tips: false, setup: true, preset: 'low' })); } }, [JSON.stringify(LEVEL)]);
  const page = await ctx.newPage();
  page.on('pageerror', e => errs.push(e.message + ' @ ' + (e.stack || '').split('\n').slice(1, 3).join(' '))); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('dialog', d => d.accept()); page.setDefaultTimeout(5000);
  await page.goto(BASE + 'editor.html'); await page.waitForSelector('#nav .tab');
  const tab = async l => { await page.click(`#nav .tab:text-is("${l}")`); await page.waitForTimeout(150); };
  const tabs = await page.$$eval('#nav .tab', b => b.map(x => x.textContent));
  for (const t of tabs) await tab(t);
  check('tous les onglets s\'ouvrent', !errs.length, tabs.join(', '));
  // chaque fiche des listes latérales (lieux, rencontres mineures, personnages, dialogues, cartes)
  const every = async t => { await tab(t); const n = await page.$$eval('.side .side-it', x => x.length); for (let i = 0; i < n; i++) { await page.$$eval('.side .side-it', (x, i) => x[i].click(), i); await page.waitForTimeout(40); } return n; };
  const seen = []; for (const t of ['Lieux', 'Personnages', 'Dialogues', 'Paquets de rencontres']) seen.push(`${t} ${await every(t)}`);
  check('toutes les fiches s\'ouvrent', !errs.length, seen.join(', ') + ' ' + errs.slice(0, 3).join(' | '));
  // Carte › Propriétés d'une tuile : chaque case
  await tab('Carte'); await page.click('button.tool:has-text("Propriétés")');
  const keys = Object.keys(LEVEL.tiles || {}).filter(k => LEVEL.tiles[k].name || LEVEL.tiles[k].minor || LEVEL.tiles[k].encounter);
  for (const k of keys) await page.dispatchEvent(`[data-k="${k}"]`, 'pointerdown');
  const k0 = keys.find(k => LEVEL.tiles[k].name) || keys[0];
  if (k0) { await page.dispatchEvent(`[data-k="${k0}"]`, 'pointerdown'); const v = await page.inputValue('.tileprops label.fld:has(span:text-is("Nom de la tuile")) input'); check('formulaire de tuile', v === LEVEL.tiles[k0].name, `${k0} : « ${v} »`); }
  // Personnages : chaque ennemi
  await tab('Personnages');
  for (const c of LEVEL.cast.filter(c => ['enemy', 'boss'].includes(c.team))) await page.click(`.side :text-is("${c.name || c.id}") >> nth=0`).catch(e => errs.push('clic ' + c.id));
  check('fiches des personnages', !errs.length, errs.slice(0, 3).join(' | '));
  const foe = LEVEL.cast.find(c => c.cell);
  if (foe) { // plusieurs monstres peuvent porter le même nom : on essaie chacun
    const n = await page.$$eval('.side .side-it', (x, nm) => x.filter(e => e.querySelector('b')?.textContent === nm).length, foe.name || foe.id); let sel = '';
    for (let i = 0; i < n && sel !== foe.cell; i++) { await page.$$eval('.side .side-it', (x, [nm, i]) => x.filter(e => e.querySelector('b')?.textContent === nm)[i].click(), [foe.name || foe.id, i]); await page.waitForTimeout(60); sel = await page.$eval('label.fld:has(span:text-is("Case précise")) select', s => s.value); }
    check('case précise d\'un monstre', sel === foe.cell, `${foe.id} : ${sel}`); }
  // Paquets de rencontres : chaque carte
  await tab('Paquets de rencontres');
  for (const c of LEVEL.encounters?.cards || []) await page.click(`.side :text-is("${c.code || '?'} · ${c.title || c.id}") >> nth=0`);
  if (LEVEL.encounters) check('cartes de rencontre', await page.$('.cardprev svg') != null, `${LEVEL.encounters.cards.length} cartes`);
  check('aucune erreur dans l\'éditeur', !errs.length, errs.slice(0, 3).join(' | '));
  // export
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#export')]);
  const out = JSON.parse(fs.readFileSync(await dl.path(), 'utf8'));
  const d = diff(LEVEL, out).filter(x => !/^\.format:/.test(x));
  check("export identique au fichier", !d.length, d.length + " écart(s) : " + [...new Set(d.map(x => x.replace(/^.*\.(\w+): /, "$1: ")))].slice(0, 12).join(" ; "));
  // modification par les formulaires puis 2e export
  if (process.env.EDIT) {
    await tab('Carte'); await page.click('button.tool:has-text("Propriétés")'); await page.dispatchEvent('[data-k="0,0"]', 'pointerdown').catch(() => {});
    const K = Object.keys(LEVEL.tiles).find(k => !LEVEL.tiles[k].encounter && !LEVEL.tiles[k].blocked);
    await page.dispatchEvent(`[data-k="${K}"]`, 'pointerdown');
    await page.fill('.tileprops label.fld:has(span:text-is("Nom de la tuile")) input', 'Essai de nom');
    await page.fill('.tileprops label.fld:has(span:text-is("Description (en y entrant)")) textarea', 'Une description.');
    await page.check('.tileprops label.fld:has(span:text-is("Jeton « Rencontre »")) input');
    await tab('Personnages'); const foe = LEVEL.cast.find(c => c.team === 'enemy' && !c.prowl);
    if (foe) { await page.click(`.side :text-is("${foe.name || foe.id}") >> nth=0`); await page.check('label.fld:has(span:text-is("Rôdeur")) input'); await page.fill('label.fld:has(span:text-is("Distance de sortie (cases)")) input', '2'); await page.selectOption('label.fld:has(span:text-is("Case précise")) select', K); }
    await tab('Paquets de rencontres'); await page.click('.side button:has-text("+ Carte")');
    await page.fill('label.fld:has(span:text-is("Titre")) input', 'Carte d\'essai'); await page.fill('label.fld:has(span:text-is("Texte imprimé")) textarea', 'Texte.');
    const [d2] = await Promise.all([page.waitForEvent('download'), page.click('#export')]);
    const o2 = JSON.parse(fs.readFileSync(await d2.path(), 'utf8')), t = o2.tiles[K], f = o2.cast.find(c => c.id === foe?.id), nc = o2.encounters.cards.at(-1);
    check('modifications exportées', t.name === 'Essai de nom' && t.desc === 'Une description.' && t.encounter === true && (!foe || (f.prowl === 2 && f.cell === K)) && nc.title === 'Carte d\'essai' && nc.text === 'Texte.' && /^\w+-\d\d$/.test(nc.code), JSON.stringify({ t, prowl: f?.prowl, cell: f?.cell, nc }));
    await browser.close(); return;
  }
  // Tester
  const [pop] = await Promise.all([ctx.waitForEvent('page'), page.click('#test')]);
  pop.on('pageerror', e => errs.push('jeu : ' + e.message));
  await pop.waitForSelector('[data-h]', { timeout: 90000 }); await pop.waitForTimeout(500);
  await pop.evaluate(() => document.querySelector('[data-go]')?.click());
  await pop.waitForFunction(() => window.__game?.S?.round >= 1, null, { timeout: 90000 }).catch(() => {});
  const st = await pop.evaluate(() => ({ url: location.search, round: window.__game?.S?.round, party: window.__game?.S?.party, title: window.__game?.R?.level?.title || document.title }));
  check('« Tester » lance le niveau dans le jeu', /level=draft/.test(st.url) && st.round >= 1 && !errs.length, JSON.stringify(st) + (errs.length ? ' ' + errs.slice(0, 3).join(' | ') : ''));
  await browser.close();
})();
