// Éditeur de niveaux Grimoire : produit un fichier niveau JSON (levels/<id>.json) lu par le jeu.
import { emptyLevel, LEVEL_FORMAT, SEASONS, TERRAIN_WHEN } from '../core/level.js';
import { checkLevel, walk, KINDS, TEAMS } from '../core/level-check.js';
import { STATS, DIFFICULTIES } from '../core/stats.js';
import { HEROES } from '../core/heroes.js';
import { TERRAINS } from '../core/terrains.js';
import { statBadge, statChip } from '../core/stat-icons.js';
import { DRAFT_KEY } from '../core/campaign.js';
import { h, input, textarea, checkbox, select, field, row, btn, icoBtn, fieldFor, effectsEditor, condEditor, sideList, options, iconSelect, uniqueId, slug, IMAGES, lazyEffects, lazyList } from './fields.js';
import { mapPanel } from './map.js';
import { itemCardSVG, ITEM_TYPES, ART_NAMES, ART, plain } from '../core/cards.js';
import { panelCampaign, publishDialog } from './campaign.js';
import { panelHeroes } from './heroes-panel.js';
import { initGuide, toggleGuide, update as updateGuide, markTested } from './guide.js';
import { dialogueTree, previewDialogue, toMd, toHtml } from './dialogue-tree.js';
import { initLevelsDrawer, refreshDrawer, toggleDrawer } from './levels-drawer.js';

const STORE = 'grimoire.editor.level';
const $ = s => document.querySelector(s);
let L = load() || emptyLevel();
const ui = { tab: 'general', sel: {}, collapsed: new Set() };
const ctx = { get L() { return L; }, changed, refresh: render, check: () => checkLevel(L), onPublished: () => { const w = WORK(); w[L.id] = { level: L, src: JSON.stringify(L) }; saveWork(w); refreshDrawer(); } };

// ------------------------------------------------------------------ copies de travail par niveau
// grimoire.editor.levels = { id: { level, src } } — src = version du jeu au moment du chargement
// (null : niveau jamais publié ; absent : inconnue, ancienne sauvegarde). Modifié = level ≠ src.
const WORK_KEY = 'grimoire.editor.levels';
let work = null;
const WORK = () => { if (!work) { try { work = JSON.parse(localStorage.getItem(WORK_KEY)) || {}; } catch { work = {}; } } return work; };
const saveWork = w => { work = w; try { localStorage.setItem(WORK_KEY, JSON.stringify(w)); } catch { alert('Stockage du navigateur plein : exportez vos niveaux.'); } };
let curKey = null; // identifiant sous lequel le niveau ouvert est rangé (suivi des renommages)
function stashCurrent() {
  if (!L?.id) return;
  const w = WORK(), prev = w[curKey] || w[L.id];
  if (curKey && curKey !== L.id) delete w[curKey];
  w[L.id] = { level: L, ...(prev && 'src' in prev ? { src: prev.src } : {}) };
  curKey = L.id; saveWork(w);
}
function isModified(id) {
  const e = id === L.id ? { level: L, src: WORK()[id]?.src } : WORK()[id];
  if (!e) return false;
  return e.src === undefined ? true : JSON.stringify(e.level) !== e.src;
}
async function fetchLevel(file) { const d = normalize(await (await fetch(file, { cache: 'no-cache' })).json()); return { d, src: JSON.stringify(d) }; }
/** Ouvre un niveau : copie de travail si elle existe, sinon la version du jeu. Si la version du jeu a changé
 *  depuis et que la copie locale est modifiée, on demande laquelle garder. */
async function openLevel(id, file) {
  stashCurrent();
  const w = WORK(), local = w[id];
  let game = null;
  if (file) { try { game = await fetchLevel(file); } catch (e) { if (!local) { alert('Niveau illisible : ' + e.message); return; } } }
  let pick, src;
  if (!local) { pick = game.d; src = game.src; }
  else if (!game) { pick = local.level; src = local.src; }
  else {
    const loc = JSON.stringify(local.level), unchanged = local.src !== undefined && loc === local.src;
    if (loc === game.src || unchanged) { pick = game.d; src = game.src; } // pas de modification locale : on prend la dernière version du jeu
    else if (local.src === game.src) { pick = local.level; src = local.src; } // modifié localement, jeu inchangé
    else if (confirm(`« ${local.level.title || id} » a des modifications locales non publiées, mais la version du jeu a changé depuis.\n\nOK = garder mes modifications locales\nAnnuler = prendre la version actuelle du jeu`)) { pick = local.level; src = game.src; }
    else { pick = game.d; src = game.src; }
  }
  w[id] = { level: pick, src }; saveWork(w);
  replaceLevel(pick, id);
}
async function revertLevel(id, file) {
  if (!confirm('Abandonner les modifications locales de ce niveau et reprendre la version du jeu ?')) return;
  try { const g = await fetchLevel(file); const w = WORK(); w[id] = { level: g.d, src: g.src }; saveWork(w); if (id === L.id) replaceLevel(g.d, id); else refreshDrawer(); }
  catch (e) { alert('Niveau illisible : ' + e.message); }
}
/** Remplace le niveau ouvert sans le ranger (déjà fait) */
function replaceLevel(d, key) { undo = []; L = normalize(d); curKey = key ?? L.id; lastSnap = JSON.stringify(L); ui.sel = {}; try { localStorage.setItem(STORE, lastSnap); } catch {} updateBadge(); render(); }

// ------------------------------------------------------------------ sauvegarde auto + annuler
let undo = [], lastSnap = JSON.stringify(L), snapT = null, checkT = null;
function load() { try { return JSON.parse(localStorage.getItem(STORE)); } catch { return null; } }
function changed() {
  try { localStorage.setItem(STORE, JSON.stringify(L)); } catch {}
  $('#saved').textContent = 'Enregistré (navigateur)';
  clearTimeout(snapT); snapT = setTimeout(() => { const s = JSON.stringify(L); if (s !== lastSnap) { undo.push(lastSnap); if (undo.length > 80) undo.shift(); lastSnap = s; } stashCurrent(); refreshDrawer(); }, 500);
  clearTimeout(checkT); checkT = setTimeout(() => { updateBadge(); updateGuide(); }, 400);
  refreshLists();
}
function doUndo() { const s = undo.pop(); if (!s) return; L = JSON.parse(s); lastSnap = s; try { localStorage.setItem(STORE, s); } catch {} render(); }
/** Nouveau niveau / fichier ouvert / guide : le niveau en cours est d'abord rangé dans sa copie de travail */
function setLevel(d, { src = null } = {}) {
  stashCurrent();
  L = normalize(d); undo = []; lastSnap = JSON.stringify(L); ui.sel = {};
  const w = WORK(); if (w[L.id] && !confirm(`Un niveau « ${L.id} » existe déjà dans ce navigateur (${w[L.id].level?.title || ''}). Le remplacer ?`)) { const keep = w[curKey]; if (keep) { L = normalize(keep.level); lastSnap = JSON.stringify(L); } render(); return; }
  w[L.id] = { level: L, src }; curKey = L.id; saveWork(w);
  changed(); render();
}
function normalize(d) { const e = emptyLevel(); for (const k of Object.keys(e)) if (d[k] === undefined) d[k] = e[k]; d.format = LEVEL_FORMAT; return d; }
L = normalize(L);

// listes de suggestions (drapeaux, vagues)
function refreshLists() {
  const flags = new Set(), waves = new Set();
  walk(L, (k, o) => { if (o.flag) flags.add(o.flag); });
  for (const p of L.places || []) if (p.hiddenUntil) flags.add(p.hiddenUntil);
  for (const c of L.cast || []) if (c.spawnOn) waves.add(c.spawnOn);
  $('#dl-flags').innerHTML = [...flags].map(f => `<option value="${f}">`).join('');
  $('#dl-waves').innerHTML = [...waves].map(f => `<option value="${f}">`).join('');
}
function updateBadge() {
  const { errors, warnings } = checkLevel(L);
  const b = $('#badge'); b.textContent = errors.length ? `✗ ${errors.length}` : warnings.length ? `⚠ ${warnings.length}` : '✓';
  b.className = 'badge ' + (errors.length ? 'ko' : warnings.length ? 'warn' : 'ok');
  b.title = errors.length ? `${errors.length} erreur(s) — voir « Vérifier »` : 'Niveau valide';
}
/** Renomme un identifiant partout (clés de référence + dictionnaires) */
function rename(kind, oldId, newId) {
  if (!newId || oldId === newId) return;
  const keys = { place: ['place', 'target', 'beyond'], cast: ['cast', 'npc', 's'], item: ['item'], quest: ['quest'], dialogue: ['dialogue'] }[kind];
  const deep = o => { if (Array.isArray(o)) return o.forEach(deep); if (!o || typeof o !== 'object') return; for (const [k, v] of Object.entries(o)) { if (keys.includes(k) && v === oldId) o[k] = newId; else deep(v); } };
  deep(L);
  const rk = (obj) => { if (obj && oldId in obj) { obj[newId] = obj[oldId]; delete obj[oldId]; } };
  if (kind === 'place') { rk(L.onReveal); rk(L.onEnter); }
  if (kind === 'cast') { rk(L.talk); rk(L.idleLine); rk(L.onDefeat); }
  if (kind === 'item') rk(L.items);
  if (kind === 'quest') rk(L.quests);
  if (kind === 'dialogue') { rk(L.dialogues); rk(L.afterTalk); }
}
const idField = (kind, cur, apply, taken) => {
  const el = input(cur, () => {}); el.addEventListener('change', () => {
    const v = slug(el.value); if (!v || v === cur) { el.value = cur; return; }
    if (taken.has(v)) { alert(`L'identifiant « ${v} » existe déjà.`); el.value = cur; return; }
    rename(kind, cur, v); apply(v); changed(); render();
  });
  return field('Identifiant', el, 'Utilisé par les références ; renommé partout automatiquement.');
};

// ------------------------------------------------------------------ panneaux
const TABS = [['campaign', 'Campagne'], ['heroes', 'Héros'], ['general', 'Général'], ['map', 'Carte'], ['places', 'Lieux'], ['cast', 'Personnages'], ['dialogues', 'Dialogues'], ['quests', 'Quêtes & objets'], ['events', 'Événements'], ['encounters', 'Paquets de rencontres'], ['check', 'Vérifier'], ['help', 'Aide']];

function panelGeneral() {
  const p = h('div', { class: 'panel' }, h('h2', {}, 'Général'));
  p.append(row(
    field('Identifiant du niveau', input(L.id, v => { L.id = slug(v); changed(); }), 'Nom du fichier : levels/<id>.json'),
    field('Titre', input(L.title, v => { L.title = v; changed(); })),
    field('Tutoriel', checkbox(L.tutorial, v => { L.tutorial = v; changed(); }, 'Afficher les conseils'))));
  p.append(h('h3', {}, 'Glas (limite avant défaite)'), h('p', { class: 'muted' }, 'Limite = base selon la difficulté + bonus selon le nombre de héros (solo +3, duo +2, trio +1).'),
    row(...['facile', 'normal', 'difficile'].map(k => field(k[0].toUpperCase() + k.slice(1), input(L.glasBase[k], v => { L.glasBase[k] = v; changed(); }, { type: 'number', cls: 'num' })))));
  p.append(h('h3', {}, 'Boosts ✦'), row(
    field('Au départ', input(L.boost.start, v => { L.boost.start = v; changed(); }, { type: 'number', cls: 'num' })),
    field('Maximum', input(L.boost.max, v => { L.boost.max = v; changed(); }, { type: 'number', cls: 'num' })),
    field('Gagnés par manche', input(L.boost.perRound, v => { L.boost.perRound = v; changed(); }, { type: 'number', cls: 'num' }))));
  // Acte I : saison, Blessures, cases infranchissables (champs créés seulement s'ils servent)
  const rules = L.rules || {}, rctx = { ...ctx, changed: () => { if (Object.keys(rules).length) L.rules = rules; else delete L.rules; changed(); } };
  p.append(h('h3', {}, 'Saison et règles'), row(
    field('Saison', select(L.season || '', Object.entries(SEASONS), v => { if (v) L.season = v; else delete L.season; changed(); }, { empty: '(aucune)' }), 'Affichée dans la bannière de manche et le HUD. Les effets se règlent dans « Événements › Règles de terrain ».'),
    field('Blessures', checkbox(rules.wounds, v => { if (v) rules.wounds = true; else delete rules.wounds; rctx.changed(); }, 'Un héros qui tombe prend une carte Blessure'), '−10 à une stat tirée au sort, pour cette étape et toute la suivante.')),
    h('div', { class: 'nested' }, h('div', { class: 'nested-l' }, 'Les héros traversent les cases infranchissables si… (ex. le groupe a une barque)'), condEditor(rules, 'crossBlocked', rctx)),
    field('Terrains lents (déplacement −1)', h('div', { class: 'chips' }, ...Object.entries(TERRAINS).map(([k, t]) => checkbox((rules.slow || []).includes(k), v => {
      const s = new Set(rules.slow || []); if (v) s.add(k); else s.delete(k);
      if (s.size) rules.slow = Object.keys(TERRAINS).filter(x => s.has(x)); else delete rules.slow; rctx.changed(); }, t.label))), 'Un héros qui commence son déplacement sur l\'un de ces terrains avance d\'une case de moins (neige…).'));
  p.append(h('h3', {}, 'Introduction (pages de narration)'));
  const pages = h('div');
  L.intro.forEach((pg, i) => { const b = narrBlock(pg, `Page ${i + 1}`, () => { L.intro.splice(i, 1); changed(); render(); }); b.append(fieldFor('cond', pg, 'cond', ctx, 'Affichée seulement si (ex. « Le héros fait partie du groupe »)')); pages.append(b); });
  p.append(pages, btn('+ Page d\'introduction', () => { L.intro.push({ title: '', image: IMAGES[0], text: '' }); changed(); render(); }, 'small'));
  L.victoryText ||= { title: 'Victoire', image: IMAGES[3], text: '' }; L.defeatText ||= { title: 'Défaite', image: IMAGES[1], text: '' };
  p.append(h('h3', {}, 'Fin'), narrBlock(L.victoryText, 'Texte de victoire'), narrBlock(L.defeatText, 'Texte de défaite'));
  p.append(h('h3', {}, 'Illustration des tuiles (facultatif)'), row(
    field('Image', input(L.tileArt?.url, v => { if (v) L.tileArt = { width: 1536, height: 1024, margin: 20, ...L.tileArt, url: v }; else delete L.tileArt; changed(); }, { placeholder: 'assets/maps/mon-niveau.jpg' }), 'Grande peinture plaquée sur les tuiles (1536×1024, plan de référence).')));
  return p;
}
function narrBlock(o, label, onDel) {
  return h('div', { class: 'card' }, h('div', { class: 'card-h' }, h('b', {}, label), onDel ? icoBtn('✕', 'Supprimer', onDel, 'del') : null),
    row(fieldFor('text', o, 'title', ctx, 'Titre'), fieldFor('image', o, 'image', ctx, 'Image')), fieldFor('longtext', o, 'text', ctx, 'Texte'));
}

// --- lieux
function activitiesEditor(list) {
  const box = h('div', { class: 'acts' });
  list.forEach((a, i) => box.append(h('details', { class: 'card', open: list.length < 3 || undefined },
    h('summary', {}, h('b', {}, a.label || a.id), h('small', {}, ` · ${a.effects?.length || 0} effet(s)${a.once ? ' · une fois' : ''}`), icoBtn('✕', 'Supprimer', () => { list.splice(i, 1); changed(); render(); }, 'del')),
    row(fieldFor('text', a, 'label', ctx, 'Intitulé'), h('label', { class: 'fld' }, h('span', {}, 'Icône'), iconSelect(a.icon, v => { a.icon = v; changed(); }))),
    fieldFor('text', a, 'desc', ctx, 'Description (sous le bouton)'),
    row(fieldFor('bool', a, 'once', ctx, 'Une seule fois'), fieldFor('bool', a, 'blockedByEnemies', ctx, 'Bloqué si ennemis'), fieldFor('text', a, 'need', ctx, 'Indice si condition non remplie (sinon activité masquée)')),
    fieldFor('cond', a, 'cond', ctx, 'Disponible si'),
    fieldFor('cond', a, 'hideIf', ctx, 'Disparaît si (devenue inutile, contournée…)'),
    fieldFor('effects', a, 'effects', ctx, 'Effets'))));
  box.append(btn('+ Activité', () => { list.push({ id: uniqueId('activite', new Set(list.map(x => x.id))), label: 'Nouvelle activité', icon: 'eye', once: true, effects: [] }); changed(); render(); }, 'small'));
  return box;
}
function panelPlaces() {
  const sel = ui.sel.place && L.places.find(p => p.id === ui.sel.place) ? ui.sel.place : L.places[0]?.id;
  const items = [...L.places.map(p => ({ id: p.id, label: (p.start ? '★ ' : '') + (p.name || p.id), sub: p.cell ? `case ${p.cell.join(',')}` : '⚠ pas de case', group: 'Lieux' })),
    ...(L.minors || []).map(m => ({ id: 'minor:' + m.id, label: m.name || m.id, sub: 'rencontre mineure', group: 'Rencontres mineures (cases libres)' }))];
  const side = sideList(items, ui.sel.minor ? 'minor:' + ui.sel.minor : sel, id => { if (id.startsWith('minor:')) { ui.sel.minor = id.slice(6); } else { ui.sel.minor = null; ui.sel.place = id; } render(); }, {
    groups: true, addLabel: '+ Lieu', onAdd: () => { const id = uniqueId('lieu', new Set(L.places.map(p => p.id))); L.places.push({ id, name: 'Nouveau lieu', terrain: 'plains', teaser: '', desc: '', activities: [] }); ui.sel = { place: id }; changed(); render(); },
    onDelete: id => { if (id.startsWith('minor:')) { L.minors = L.minors.filter(m => m.id !== id.slice(6)); } else if (confirm('Supprimer ce lieu ?')) L.places = L.places.filter(p => p.id !== id); changed(); render(); } });
  side.append(btn('+ Rencontre mineure', () => { L.minors ||= []; const id = uniqueId('rencontre', new Set(L.minors.map(m => m.id))); L.minors.push({ id, name: 'Rencontre', icon: 'eye', terrains: [], desc: '', activities: [] }); ui.sel = { minor: id }; changed(); render(); }, 'small wide'));
  let form;
  if (ui.sel.minor) {
    const m = L.minors.find(x => x.id === ui.sel.minor);
    form = h('div', { class: 'form' }, h('h2', {}, m.name || m.id), h('p', { class: 'muted' }, 'Petites rencontres posées au hasard sur les cases sans lieu (au moins autour du départ). Probabilité ailleurs : voir « Événements ».'),
      row(minorIdField(m), fieldFor('text', m, 'name', ctx, 'Nom'), h('label', { class: 'fld' }, h('span', {}, 'Icône'), iconSelect(m.icon, v => { m.icon = v; changed(); }))),
      fieldFor('text', m, 'desc', ctx, 'Description'),
      h('p', { class: 'muted' }, (() => { const on = Object.entries(L.tiles || {}).filter(([, t]) => t.minor === m.id).map(([k, t]) => t.code || k); return on.length ? `Placée sur : ${on.join(', ')} (onglet Carte › Propriétés d'une tuile).` : 'Placée sur aucune tuile : tirée au sort sur les cases libres des terrains cochés (si aucune tuile du niveau n\'a de rencontre placée).'; })()),
      field('Terrains possibles', h('div', { class: 'chips' }, ...options(ctx, 'terrain').map(([k, l]) => checkbox((m.terrains || []).includes(k), v => { m.terrains = (m.terrains || []).filter(x => x !== k); if (v) m.terrains.push(k); changed(); }, l)))),
      h('h3', {}, 'Activités'), activitiesEditor(m.activities ||= []));
  } else if (sel) {
    const p = L.places.find(x => x.id === sel);
    L.onReveal ||= {}; L.onEnter ||= {};
    form = h('div', { class: 'form' }, h('h2', {}, p.name || p.id),
      row(idField('place', p.id, v => { p.id = v; ui.sel.place = v; }, new Set(L.places.map(x => x.id))), fieldFor('text', p, 'name', ctx, 'Nom')),
      row(fieldFor('terrain', p, 'terrain', ctx, 'Terrain'),
        field('Case', select(p.cell?.join(','), [...new Set((L.hexMap || []).flatMap((r, ri) => [...r].map((ch, ci) => (ch !== ' ' ? `${ci},${ri}` : null)).filter(Boolean)))].map(k => [k, k]), v => { p.cell = v ? v.split(',').map(Number) : undefined; changed(); }, { empty: '—' }), 'Ou « Placer un lieu » dans l\'onglet Carte.'),
        field('Départ', checkbox(p.start, v => { for (const x of L.places) delete x.start; if (v) p.start = true; changed(); render(); }, 'Case de départ des héros'))),
      fieldFor('text', p, 'teaser', ctx, 'Aperçu (visible quand la tuile apparaît, avant d\'y entrer)'),
      fieldFor('longtext', p, 'desc', ctx, 'Description (en entrant)'),
      row(field('Jeton d\'intérêt', checkbox(!!p.poi, v => { if (v) p.poi = { icon: 'place', label: p.name }; else delete p.poi; changed(); render(); }, 'Icône personnalisée'), 'Automatique dès que le lieu a des activités : il apparaît à la visite et disparaît quand plus rien n\'est proposé.'),
        p.poi ? h('label', { class: 'fld' }, h('span', {}, 'Icône du jeton'), iconSelect(p.poi.icon, v => { p.poi.icon = v; changed(); })) : null,
        fieldFor('flag', p, 'hiddenUntil', ctx, 'Caché tant que ce drapeau n\'est pas posé')),
      h('h3', {}, 'Activités (point d\'intérêt de la case)'), activitiesEditor(p.activities ||= []),
      h('h3', {}, 'Événements'),
      h('div', { class: 'nested' }, h('div', { class: 'nested-l' }, 'Quand la tuile est découverte'), lazyEffects(L.onReveal, p.id, ctx)),
      h('div', { class: 'nested' }, h('div', { class: 'nested-l' }, 'Quand un héros y entre'), lazyEffects(L.onEnter, p.id, ctx)));
  } else form = h('div', { class: 'form' }, h('p', { class: 'muted' }, 'Aucun lieu.'));
  return h('div', { class: 'split' }, side, form);
}

// --- personnages
function panelCast() {
  const sel = L.cast.find(c => c.id === ui.sel.cast) ? ui.sel.cast : L.cast[0]?.id;
  const order = { npc: 0, mount: 1, enemy: 2, boss: 3 };
  const items = L.cast.slice().sort((a, b) => (order[a.team] ?? 9) - (order[b.team] ?? 9)).map(c => ({ id: c.id, label: c.name || c.id, sub: `${KINDS[c.kind] || c.kind} · ${L.places.find(p => p.id === c.place)?.name || '⚠ sans lieu'}${c.spawnOn ? ` · vague ${c.spawnOn}` : ''}`, group: TEAMS[c.team] || c.team }));
  const side = sideList(items, sel, id => { ui.sel.cast = id; render(); }, { groups: true, addLabel: '+ Personnage',
    onAdd: () => { const id = uniqueId('perso', new Set(L.cast.map(c => c.id))); L.cast.push({ id, name: 'Nouveau', kind: 'npc', team: 'npc', color: '#c9a45c', base: '#d4a84a', place: L.places[0]?.id, role: '' }); ui.sel.cast = id; changed(); render(); },
    onDelete: id => { if (confirm('Supprimer ce personnage ?')) { L.cast = L.cast.filter(c => c.id !== id); changed(); render(); } } });
  if (!sel) return h('div', { class: 'split' }, side, h('div', { class: 'form' }, h('p', { class: 'muted' }, 'Aucun personnage.')));
  const c = L.cast.find(x => x.id === sel), foe = ['enemy', 'boss'].includes(c.team);
  const form = h('div', { class: 'form' }, h('h2', {}, c.name || c.id),
    row(idField('cast', c.id, v => { c.id = v; ui.sel.cast = v; }, new Set(L.cast.map(x => x.id))), fieldFor('text', c, 'name', ctx, 'Nom'), fieldFor('text', c, 'role', ctx, 'Rôle')),
    row(field('Camp', select(c.team, Object.entries(TEAMS), v => { c.team = v; if (['enemy', 'boss'].includes(v)) { c.hp ??= 2; c.atk ??= 40; c.def ??= 5; c.color = '#8a1c1c'; c.base = '#6a1616'; } changed(); render(); })),
      field('Modèle 3D', select(c.kind, Object.entries(KINDS), v => { c.kind = v; changed(); })),
      fieldFor('place', c, 'place', ctx, 'Lieu'), field('Figurine de la boîte', input(c.figurine, v => { if (v) c.figurine = v; else delete c.figurine; changed(); }, { placeholder: 'ex. Prêtre' }), 'Consigne : « Figurine Prêtre — père Aubrin ». Voir docs/FIGURINES.md.'), field('Couleur du socle', input(c.base || c.color, v => { c.base = v; changed(); }, { type: 'color' }))),
    row(fieldFor('wave', c, 'spawnOn', ctx, 'Apparaît avec la vague (sinon en entrant dans le lieu)'), fieldFor('number', c, 'minParty', ctx, 'Seulement à partir de N héros'),
      field('Pose', select(c.idle || 'idle', [['idle', 'Debout'], ['sit', 'Assis']], v => { if (v === 'idle') delete c.idle; else c.idle = v; changed(); }))));
  if (foe) {
    L.onDefeat ||= {};
    form.append(h('h3', {}, 'Combat'),
      row(fieldFor('number', c, 'hp', ctx, 'PV'), fieldFor('number', c, 'atk', ctx, 'Attaque %'), fieldFor('number', c, 'def', ctx, 'Défense %'), fieldFor('number', c, 'guard', ctx, 'Garde : reste à ≤ N cases de son lieu')),
      row(fieldFor('bool', c, 'undead', ctx, 'Mort-vivant'), fieldFor('bool', c, 'static', ctx, 'Immobile')),
      row(field('Case précise', select(c.cell || '', options(ctx, 'cell'), v => { if (v) c.cell = v; else delete c.cell; changed(); }, { empty: '(case du lieu)' }), 'Posé sur cette case (pas forcément un lieu) : il apparaît quand un héros y entre. Le lieu ci-dessus reste son rattachement.'),
        field('Rôdeur', checkbox(!!c.prowl, v => { if (v) c.prowl = 1; else delete c.prowl; changed(); render(); }, 'Sort de la brume au tour des Ténèbres'), 'Encore caché sur une tuile révélée, il apparaît si un héros s\'approche, puis agit aussitôt.'),
        c.prowl ? field('Distance de sortie (cases)', input(c.prowl, v => { c.prowl = Math.max(1, Math.round(v) || 1); changed(); }, { type: 'number', cls: 'num' }), 'Un héros à N cases ou moins.') : null),
      fieldFor('text', c, 'desc', ctx, 'Description (fiche monstre)'),
      h('div', { class: 'nested' }, h('div', { class: 'nested-l' }, 'Quand il est vaincu'), lazyEffects(L.onDefeat, c.id, ctx)));
  } else {
    L.talk ||= {}; L.idleLine ||= {};
    const [rules, rctx] = lazyList(L.talk, c.id, ctx);
    const rbox = h('div', { class: 'rules' });
    rules.forEach((r, i) => rbox.append(h('div', { class: 'card rule' },
      h('div', { class: 'card-h' }, h('b', {}, `Règle ${i + 1}`), icoBtn('↑', 'Monter', () => { if (i) { [rules[i - 1], rules[i]] = [rules[i], rules[i - 1]]; rctx.changed(); render(); } }), icoBtn('✕', 'Supprimer', () => { rules.splice(i, 1); rctx.changed(); render(); }, 'del')),
      row(field('Dialogue', select(r.dialogue, options(ctx, 'dialogue'), v => { r.dialogue = v || ''; changed(); }, { empty: '(rien à dire → réplique)' })), condEditorField(r, 'cond', 'Si')))));
    form.append(h('h3', {}, 'Quand on lui parle'), h('p', { class: 'muted' }, 'La première règle dont la condition est vraie choisit le dialogue. « Rien à dire » affiche la réplique ci-dessous.'), rbox,
      btn('+ Règle', () => { rules.push({ dialogue: Object.keys(L.dialogues)[0] || '' }); rctx.changed(); render(); }, 'small'),
      field('Réplique quand il n\'a rien à dire', input(L.idleLine[c.id], v => { if (v) L.idleLine[c.id] = v; else delete L.idleLine[c.id]; changed(); })),
      walkEditor(c),
      btn('Créer un dialogue pour ce personnage', () => { const id = uniqueId(c.id, new Set(Object.keys(L.dialogues))); L.dialogues[id] = { start: 'a', nodes: { a: { s: c.id, t: 'Bonjour, voyageurs.', next: null } } }; rules.push({ dialogue: id }); ui.tab = 'dialogues'; ui.sel.dialogue = id; rctx.changed(); render(); }, 'ghost'));
  }
  return h('div', { class: 'split' }, side, form);
}
/** Identifiant d'une rencontre mineure : renommé aussi sur les tuiles qui la portent */
function minorIdField(m) {
  const cur = m.id, el = input(cur, () => {});
  el.addEventListener('change', () => {
    const v = slug(el.value); if (!v || v === cur) { el.value = cur; return; }
    if (L.minors.some(x => x.id === v)) { alert(`L'identifiant « ${v} » existe déjà.`); el.value = cur; return; }
    m.id = v; for (const t of Object.values(L.tiles || {})) if (t.minor === cur) t.minor = v;
    ui.sel.minor = v; changed(); render();
  });
  return field('Identifiant', el, 'Renommé aussi sur les tuiles.');
}
const condEditorField = (o, k, label) => h('label', { class: 'fld' }, h('span', {}, label), condEditor(o, k, ctx));
/** PNJ qui marche (escorte) : chemin case par case, avancé au début de chaque phase des Ténèbres */
function walkEditor(c) {
  const box = h('details', { class: 'card', open: c.walk ? true : undefined }, h('summary', {}, h('b', {}, 'Marche (escorte)'), h('small', {}, c.walk ? ` · ${(c.walk.path || '').split(';').filter(Boolean).length} case(s)` : ' · immobile')));
  box.append(field('Ce PNJ marche', checkbox(!!c.walk, v => { if (v) c.walk = { path: L.places.find(p => p.id === c.place)?.cell?.join(',') || '', steps: 1 }; else delete c.walk; changed(); render(); }, 'Avance seul à chaque phase des Ténèbres')));
  if (!c.walk) return box;
  const w = c.walk;
  box.append(fieldFor('cells', w, 'path', ctx, 'Chemin (c,r;c,r… — 1re case = départ, cases voisines)'),
    row(fieldFor('number', w, 'steps', ctx, 'Cases par phase', 1), fieldFor('bool', w, 'hidden', ctx, 'Caché tant qu\'on ne l\'a pas trouvé (case explorée ou héros à côté)')),
    fieldFor('cond', w, 'cond', ctx, 'Avance si (vide = toujours)'),
    fieldFor('effects', w, 'onStep', ctx, 'À chaque pas'),
    fieldFor('effects', w, 'onArrive', ctx, 'En arrivant (dernière case)'));
  return box;
}

// --- dialogues
function panelDialogues() {
  const ids = Object.keys(L.dialogues);
  const sel = ids.includes(ui.sel.dialogue) ? ui.sel.dialogue : ids[0];
  const side = sideList(ids.map(id => ({ id, label: id, sub: `${Object.keys(L.dialogues[id].nodes || {}).length} réplique(s)` })), sel, id => { ui.sel.dialogue = id; render(); }, {
    addLabel: '+ Dialogue', onAdd: () => { const id = uniqueId(prompt('Identifiant du dialogue ?', 'dialogue') || 'dialogue', new Set(ids)); L.dialogues[id] = { start: 'a', nodes: { a: { s: L.cast.find(c => c.team === 'npc')?.id || 'hero', t: '', next: null } } }; ui.sel.dialogue = id; changed(); render(); },
    onDelete: id => { if (confirm(`Supprimer le dialogue « ${id} » ?`)) { delete L.dialogues[id]; changed(); render(); } } });
  if (!sel) return h('div', { class: 'split' }, side, h('div', { class: 'form' }, h('p', { class: 'muted' }, 'Aucun dialogue. Créez-en un, puis reliez-le à un PNJ dans « Personnages ».')));
  const d = L.dialogues[sel];
  const who = [['narrator', 'Narrateur (ambiance)'], ['hero', 'Héros actif'], ...HEROES.map(x => [x.id, `${x.name} (héros)`]), ...L.cast.map(c => [c.id, c.name || c.id])];
  const users = Object.entries(L.talk || {}).filter(([, rs]) => rs.some(r => r.dialogue === sel)).map(([k]) => L.cast.find(c => c.id === k)?.name || k);
  L.afterTalk ||= {};
  const form = h('div', { class: 'form' }, h('h2', {}, `Dialogue « ${sel} »`),
    h('p', { class: 'muted' }, users.length ? `Lancé en parlant à : ${users.join(', ')}.` : '⚠ Aucun PNJ ne lance ce dialogue (onglet Personnages → « Quand on lui parle ») — il peut aussi être lancé par un effet.'),
    row(idField('dialogue', sel, v => { ui.sel.dialogue = v; }, new Set(ids))),
    field('Texte d\'ambiance (narrateur, affiché en premier)', textarea(toMd(d.scene), v => { d.scene = toHtml(v); changed(); }, { rows: 3, placeholder: 'Ex. : L\'auberge sent la soupe et la fumée. Berthe essuie un gobelet sans vous quitter des yeux…' }), 'Décrit la scène avant la première réplique. Laisser vide pour commencer directement.'),
    h('details', {}, h('summary', {}, `Effets à la fin du dialogue (${L.afterTalk[sel]?.length || 0})`), lazyEffects(L.afterTalk, sel, ctx)),
    h('div', { class: 'tree-bar' },
      btn('▶ Essayer ce dialogue', () => previewDialogue(d, { ctx, who }), 'accent'),
      btn('Tout déplier', () => { for (const k of [...ui.collapsed]) if (k.startsWith(sel + ':')) ui.collapsed.delete(k); render(); }, 'small'),
      btn('Replier les réponses', () => { for (const k of Object.keys(d.nodes || {})) if (k !== d.start) ui.collapsed.add(`${sel}:${k}`); render(); }, 'small'),
      h('span', { class: 'tree-legend' }, h('i', { class: 'lg-npc' }), 'PNJ ', h('i', { class: 'lg-hero' }), 'héros ', h('i', { class: 'lg-narr' }), 'narrateur ', h('i', { class: 'lg-test' }), 'jet de dés')),
    h('p', { class: 'muted tree-help' }, 'Se lit de haut en bas, comme un script. Sous un choix, « ＋ Répondre » écrit la réplique suivante ; le menu « → » peut aussi renvoyer vers une réplique déjà écrite (↪, ex. retour au menu). « 🎲 Ajouter un test » fait lancer les dés : chaque issue a ses effets et sa propre suite. Écrivez **gras** pour mettre en gras.'),
    dialogueTree(d, { ctx, who, changed, render, collapsed: ui.collapsed, dlgId: sel }));
  return h('div', { class: 'split' }, side, form);
}
// --- quêtes et objets
function panelQuests() {
  const qs = h('div', { class: 'grid2' });
  for (const [id, q] of Object.entries(L.quests)) qs.append(h('div', { class: 'card' },
    h('div', { class: 'card-h' }, h('b', {}, q.title || id), icoBtn('✕', 'Supprimer', () => { delete L.quests[id]; changed(); render(); }, 'del')),
    idField('quest', id, () => {}, new Set(Object.keys(L.quests))), fieldFor('text', q, 'title', ctx, 'Titre'), fieldFor('text', q, 'hint', ctx, 'Indice'), fieldFor('place', q, 'target', ctx, 'Lieu visé (marqueur)')));
  const its = h('div', { class: 'grid2' });
  for (const [id, it] of Object.entries(L.items)) its.append(h('div', { class: 'card' },
    h('div', { class: 'card-h' }, h('b', {}, it.name || id), icoBtn('✕', 'Supprimer', () => { delete L.items[id]; changed(); render(); }, 'del')),
    idField('item', id, () => {}, new Set(Object.keys(L.items))),
    row(fieldFor('text', it, 'name', ctx, 'Nom'), h('label', { class: 'fld' }, h('span', {}, 'Icône'), iconSelect(it.icon, v => { it.icon = v; changed(); }))),
    fieldFor('text', it, 'desc', ctx, 'Description'), row(fieldFor('bool', it, 'keep', ctx, 'Conservé dans la campagne'),
      field('Carte unique', checkbox(it.unique ?? ['quete', 'relique'].includes(it.type), v => { it.unique = v; changed(); }, 'Un seul exemplaire'), 'Un 2ᵉ exemplaire obtenu (déjà possédé ou utilisé) : « Ne prenez pas la carte ». Par défaut : objets de quête et reliques.')),
    h('details', { class: 'card-phys' }, h('summary', {}, `Carte physique ${it.code || '(sans code)'}`),
      h('div', { class: 'cardrow' }, h('div', { class: 'cardprev', html: itemCardSVG(it, { width: '126px', height: '176px' }) }),
        h('div', {}, row(field('Code', input(it.code, v => { it.code = v; changed(); }, { placeholder: 'O-05' })),
          field('Type', select(it.type || '', Object.entries(ITEM_TYPES), v => { it.type = v || undefined; changed(); render(); }, { empty: '(auto)' }))),
          field('Illustration', select(it.art || '', Object.keys(ART).map(k => [k, ART_NAMES[k] ? `${ART_NAMES[k]} (${k})` : k]), v => { it.art = v || undefined; changed(); render(); }, { empty: '(selon l\'icône)' })),
          field('Texte de la carte', textarea(it.effect, v => { it.effect = v; changed(); }, { rows: 2, placeholder: it.desc || 'Effet imprimé sur la carte' }), 'Vide = la description.')))),
    h('details', { open: it.useEffects?.length ? true : undefined }, h('summary', {}, `Utilisable depuis l'inventaire (${it.useEffects?.length || 0} effet(s))`),
      row(field('Consommé à l\'usage', checkbox(it.consume !== false, v => { if (v) delete it.consume; else it.consume = false; changed(); }))),
      fieldFor('cond', it, 'useCond', ctx, 'Utilisable si'), fieldFor('text', it, 'useNeed', ctx, 'Message si pas utilisable'), fieldFor('effects', it, 'useEffects', ctx, 'Effets quand on l\'utilise'))));
  return h('div', { class: 'panel' }, h('h2', {}, 'Quêtes'), h('p', { class: 'muted' }, 'Démarrées / terminées par des effets. La première quête démarre automatiquement au début du niveau. Les quêtes ne sont pas affichées aux joueurs (ils prennent des notes) : elles servent aux conditions et à l\'XP de fin d\'étape.'), qs,
    btn('+ Quête', () => { const id = uniqueId('quete', new Set(Object.keys(L.quests))); L.quests[id] = { title: 'Nouvelle quête', hint: '' }; changed(); render(); }, 'small'),
    h('h2', {}, 'Objets'), its,
    btn('+ Objet', () => { const id = uniqueId('objet', new Set(Object.keys(L.items))); const nums = Object.values(L.items).map(x => +String(x.code || '').replace(/\D/g, '') || 0); L.items[id] = { name: 'Nouvel objet', icon: 'coin', desc: '', code: `O-${String(Math.max(0, ...nums) + 1).padStart(2, '0')}`, type: 'quete' }; changed(); render(); }, 'small'));
}

// --- événements
function panelEvents() {
  L.glasEvents ||= {}; L.zones ||= []; L.remember ||= [];
  const ge = h('div');
  for (const n of Object.keys(L.glasEvents).sort((a, b) => a - b)) ge.append(h('div', { class: 'nested' }, h('div', { class: 'nested-l' }, `Au glas n° ${n}`, icoBtn('✕', 'Supprimer', () => { delete L.glasEvents[n]; changed(); render(); }, 'del')), effectsEditor(L.glasEvents[n], ctx)));
  const last = L.onLastGlas || [], lastGlas = effectsEditor(last, { ...ctx, changed: () => { if (last.length) L.onLastGlas = last; else delete L.onLastGlas; changed(); } });
  const zs = h('div');
  L.zones.forEach((z, i) => zs.append(h('div', { class: 'card' }, row(fieldFor('text', z, 'id', ctx, 'Identifiant'), fieldFor('text', z, 'label', ctx, 'Nom'),
    field('Ou : toutes les cases à l\'est de', select(z.beyond, options(ctx, 'place'), v => { if (v) z.beyond = v; else delete z.beyond; changed(); }, { empty: '(cases peintes sur la carte)' })),
    icoBtn('✕', 'Supprimer', () => { L.zones.splice(i, 1); changed(); render(); }, 'del')))));
  const rm = h('div');
  L.remember.forEach((r, i) => rm.append(h('div', { class: 'card' }, row(fieldFor('text', r, 'key', ctx, 'Clé (ex. etape1.marchandSauve)'), fieldFor('flag', r, 'flag', ctx, 'Valeur = ce drapeau'), fieldFor('text', r, 'value', ctx, 'ou valeur fixe'), icoBtn('✕', 'Supprimer', () => { L.remember.splice(i, 1); changed(); render(); }, 'del')))));
  const tr = h('div');
  (L.terrainRules || []).forEach((r, i) => tr.append(h('div', { class: 'card' },
    h('div', { class: 'card-h' }, h('b', {}, r.label || r.id || `Règle ${i + 1}`), icoBtn('✕', 'Supprimer', () => { L.terrainRules.splice(i, 1); if (!L.terrainRules.length) delete L.terrainRules; changed(); render(); }, 'del')),
    row(fieldFor('text', r, 'id', ctx, 'Identifiant'), fieldFor('text', r, 'label', ctx, 'Nom (ex. Eau glacée)'), field('Quand', select(r.when, Object.entries(TERRAIN_WHEN), v => { r.when = v || 'enter'; changed(); }))),
    row(fieldFor('terrain', r, 'terrain', ctx, 'Terrain (vide = tous)'), fieldFor('cells', r, 'cells', ctx, 'Et/ou cases (c,r;c,r…)')),
    fieldFor('cond', r, 'cond', ctx, 'Seulement si'), fieldFor('effects', r, 'effects', ctx, 'Effets (sur le héros concerné, qui est le héros actif)'))));
  return h('div', { class: 'panel' },
    h('h2', {}, 'Règles de terrain (saisons)'), h('p', { class: 'muted' }, 'Ex. hiver : entrer dans l\'eau coûte 1 PV ; glace : « Arrêter le déplacement ». Une règle vise un terrain et/ou des cases (les deux doivent correspondre).'), tr,
    btn('+ Règle de terrain', () => { (L.terrainRules ||= []).push({ id: uniqueId('regle', new Set((L.terrainRules || []).map(x => x.id))), label: '', when: 'enter', terrain: 'water', effects: [] }); changed(); render(); }, 'small'),
    h('h2', {}, 'Événements de glas'), h('p', { class: 'muted' }, 'Déclenchés quand la cloche atteint ce nombre de glas (fin de chaque manche).'), ge,
    row(btn('+ Événement de glas', () => { const n = prompt('Au glas numéro ?', '3'); if (n && +n > 0) { L.glasEvents[+n] ||= []; changed(); render(); } }, 'small')),
    h('h3', {}, 'Au dernier glas (avant la défaite)'), h('p', { class: 'muted' }, 'Joués quand le dernier glas sonne. L\'effet « Victoire » évite la défaite (ex. objectif rempli, il ne reste qu\'à fuir).'), lastGlas,
    h('h2', {}, 'Zones verrouillées'), h('p', { class: 'muted' }, 'Peignez les cases d\'une zone dans l\'onglet Carte. Elles restent invisibles jusqu\'à l\'effet « Déverrouiller une zone ».'), zs,
    btn('+ Zone', () => { L.zones.push({ id: uniqueId('zone', new Set(L.zones.map(z => z.id))), label: '' }); changed(); render(); }, 'small'),
    h('h2', {}, 'Mémoire de campagne (fin du niveau)'), h('p', { class: 'muted' }, 'Ce que les niveaux suivants pourront lire (condition « Mémoire de campagne »).'), rm,
    btn('+ Souvenir', () => { L.remember.push({ key: `${L.id}.`, flag: '' }); changed(); render(); }, 'small'),
    h('h2', {}, 'Rencontres mineures'), field('Probabilité sur les cases libres éloignées (0 à 1)', input(L.minorChance ?? 0, v => { L.minorChance = v; changed(); }, { type: 'number', cls: 'num' })));
}

// --- vérification / aide
// --- paquet de rencontres (cartes piochées sur les tuiles « Rencontre »)
const ENC_MAX = 110; // texte imprimé sur la carte
const encItem = (c, dk) => ({ name: c.title, type: 'rencontre', typeLabel: dk.name || 'Rencontre', effect: c.text, code: c.code, art: c.art, icon: c.icon || 'rune' });
async function copyDeckFrom(file) {
  try {
    const d = await (await fetch(file, { cache: 'no-cache' })).json();
    if (!d.encounters?.cards?.length) { alert('Ce niveau n\'a pas de paquet de rencontres.'); return; }
    if (L.encounters?.cards?.length && !confirm(`Remplacer le paquet actuel (${L.encounters.cards.length} cartes) par « ${d.encounters.name} » (${d.encounters.cards.length} cartes) ?`)) return;
    L.encounters = JSON.parse(JSON.stringify(d.encounters)); ui.sel.enc = null; changed(); render();
  } catch (e) { alert('Lecture impossible : ' + e.message); }
}
function deckSources(sel) { // étapes de la campagne qui ont un niveau (chargées à la demande)
  fetch('levels/campaign.json', { cache: 'no-cache' }).then(r => r.json()).then(C => {
    for (const a of C.acts || []) for (const st of a.steps || []) if (st.level && st.level !== `levels/${L.id}.json`) sel.append(h('option', { value: st.level }, `${st.num || ''} ${st.title || st.id}`.trim()));
  }).catch(() => {});
  return sel;
}
function panelEncounters() {
  const p = h('div', { class: 'panel' });
  const copy = deckSources(h('select', { onchange: e => { if (e.target.value) copyDeckFrom(e.target.value); e.target.value = ''; } }, h('option', { value: '' }, 'Copier le paquet d\'une étape…')));
  if (!L.encounters) {
    p.append(h('h2', {}, 'Paquets de rencontres'),
      h('p', { class: 'muted' }, 'Un paquet de cartes Rencontre par saison (H-01… pour l\'hiver). Une tuile marquée « Jeton Rencontre » (onglet Carte › Propriétés d\'une tuile) reçoit un jeton à sa révélation ; en y entrant, l\'appli tire une carte et dit laquelle piocher. Le paquet est recopié à l\'identique dans chaque niveau de la saison (mêmes codes) ; la planche cards.html l\'imprime une seule fois.'),
      row(btn('Créer un paquet', () => { const se = L.season || 'hiver'; L.encounters = { id: se, name: 'Rencontres', cards: [] }; changed(); render(); }), copy));
    return p;
  }
  const dk = L.encounters; dk.cards ||= [];
  const sel = dk.cards.find(c => c.id === ui.sel.enc) ? ui.sel.enc : dk.cards[0]?.id;
  const uses = Object.entries(L.tiles || {}).filter(([, t]) => t.encounter).map(([k, t]) => t.code || k);
  const head = h('div', { class: 'form' },
    h('h2', {}, `Paquet « ${dk.name || dk.id} »`),
    row(field('Identifiant du paquet', input(dk.id, v => { dk.id = slug(v); changed(); }), 'La saison, ex. hiver, printemps. Sert à dédoublonner la planche d\'impression.'),
      field('Nom', input(dk.name, v => { dk.name = v; changed(); }), 'Imprimé sur les cartes, ex. « Rencontres d\'hiver ».')),
    h('p', { class: 'muted' }, uses.length ? `${dk.cards.length} carte(s). Jetons Rencontre sur : ${uses.join(', ')}.` : `${dk.cards.length} carte(s). ⚠ Aucune tuile « Jeton Rencontre » : le paquet ne sert pas (onglet Carte › Propriétés d'une tuile).`),
    row(copy, btn('Supprimer le paquet', () => { if (confirm('Supprimer tout le paquet de rencontres ?')) { delete L.encounters; for (const t of Object.values(L.tiles || {})) delete t.encounter; changed(); render(); } }, 'ghost')));
  const items = dk.cards.map(c => ({ id: c.id, label: `${c.code || '?'} · ${c.title || c.id}`, sub: plain(c.text).length > ENC_MAX ? `⚠ texte trop long (${plain(c.text).length})` : (c.cond ? 'sous condition' : '') }));
  const nextCode = () => { const pre = dk.cards[0]?.code?.split('-')[0] || (dk.name || dk.id || 'R')[0].toUpperCase(); const n = Math.max(0, ...dk.cards.map(c => +String(c.code || '').replace(/\D/g, '') || 0)) + 1; return `${pre}-${String(n).padStart(2, '0')}`; };
  const side = sideList(items, sel, id => { ui.sel.enc = id; render(); }, { addLabel: '+ Carte',
    onAdd: () => { const id = uniqueId('carte', new Set(dk.cards.map(c => c.id))); dk.cards.push({ id, code: nextCode(), title: 'Nouvelle rencontre', text: '', effects: [] }); ui.sel.enc = id; changed(); render(); },
    onDelete: id => { if (confirm('Supprimer cette carte ?')) { dk.cards = dk.cards.filter(c => c.id !== id); changed(); render(); } } });
  let form;
  if (!sel) form = h('div', { class: 'form' }, h('p', { class: 'muted' }, 'Aucune carte : « + Carte ».'));
  else {
    const c = dk.cards.find(x => x.id === sel), i = dk.cards.indexOf(c);
    const prev = h('div', { class: 'cardprev', html: itemCardSVG(encItem(c, dk), { width: '189px', height: '264px' }) });
    const redraw = () => { prev.innerHTML = itemCardSVG(encItem(c, dk), { width: '189px', height: '264px' }); };
    const cnt = h('small', { class: 'enc-count' });
    const count = () => { const n = plain(c.text).length; cnt.textContent = `${n} / ${ENC_MAX} caractères imprimés`; cnt.className = 'enc-count' + (n > ENC_MAX ? ' over' : ''); };
    const idEl = input(c.id, () => {}); idEl.addEventListener('change', () => { const v = slug(idEl.value); if (!v || v === c.id) { idEl.value = c.id; return; } if (dk.cards.some(x => x.id === v)) { alert(`L'identifiant « ${v} » existe déjà.`); idEl.value = c.id; return; } c.id = v; ui.sel.enc = v; changed(); render(); });
    const txt = textarea(c.text, v => { c.text = v; count(); redraw(); changed(); }, { rows: 3, placeholder: 'Lu à voix haute ; dit le test et ses conséquences.' });
    count();
    form = h('div', { class: 'form' },
      h('div', { class: 'card-h' }, h('h2', {}, `${c.code || '?'} · ${c.title || c.id}`),
        icoBtn('↑', 'Monter', () => { if (i) { [dk.cards[i - 1], dk.cards[i]] = [dk.cards[i], dk.cards[i - 1]]; changed(); render(); } }),
        icoBtn('⧉', 'Dupliquer', () => { const cp = JSON.parse(JSON.stringify(c)); cp.id = uniqueId(c.id, new Set(dk.cards.map(x => x.id))); cp.code = nextCode(); dk.cards.splice(i + 1, 0, cp); ui.sel.enc = cp.id; changed(); render(); })),
      h('div', { class: 'cardrow' }, prev, h('div', {},
        row(field('Identifiant', idEl, 'Interne (cartes déjà tirées).'), field('Code', input(c.code, v => { c.code = v.trim(); redraw(); changed(); }, { placeholder: 'H-01' }), 'Imprimé sur la carte physique.')),
        field('Titre', input(c.title, v => { c.title = v; redraw(); changed(); })),
        field('Texte imprimé', txt, cnt),
        row(field('Illustration', select(c.art || '', Object.keys(ART).map(k => [k, ART_NAMES[k] ? `${ART_NAMES[k]} (${k})` : k]), v => { if (v) c.art = v; else delete c.art; redraw(); changed(); }, { empty: '(selon l\'icône)' }), 'Dessins SVG de js/core/cards.js (ART). Chaque carte doit avoir la sienne.'),
          h('label', { class: 'fld' }, h('span', {}, 'Icône (sans illustration)'), iconSelect(c.icon, v => { if (v) c.icon = v; else delete c.icon; redraw(); changed(); }))),
        field('Le joueur la garde', checkbox(c.keep, v => { if (v) c.keep = true; else delete c.keep; changed(); }, 'Gardée devant soi (sinon défaussée)')))),
      fieldFor('cond', c, 'cond', ctx, 'Peut être tirée si (vide = toujours ; sinon une autre carte est tirée)'),
      fieldFor('effects', c, 'effects', ctx, 'Effets quand on la pioche'));
    if (!c.cond) delete c.cond;
  }
  p.append(head, h('div', { class: 'split' }, side, form));
  return p;
}

function panelCheck() {
  const { errors, warnings } = checkLevel(L);
  return h('div', { class: 'panel' }, h('h2', {}, 'Vérification'),
    errors.length || warnings.length ? null : h('p', { class: 'ok big' }, '✓ Aucun problème détecté.'),
    errors.length ? h('div', { class: 'errs' }, h('h3', {}, `${errors.length} erreur(s) — à corriger`), ...errors.map(e => h('div', { class: 'err' }, '✗ ' + e))) : null,
    warnings.length ? h('div', { class: 'warns' }, h('h3', {}, `${warnings.length} avertissement(s)`), ...warnings.map(e => h('div', { class: 'warn' }, '⚠ ' + e))) : null);
}
function panelHelp() {
  return h('div', { class: 'panel help', html: `<h2>Aide</h2>
  <ol><li><b>Carte</b> : ajoutez des cases, peignez les terrains, placez les lieux (un lieu = une case).</li>
  <li><b>Lieux</b> : texte d'aperçu, description, <b>activités</b> faites d'<b>effets</b>, proposées par le <b>point d'intérêt</b> de la case (« Disparaît si » le retire quand il devient inutile).</li>
  <li><b>Personnages</b> : PNJ (avec « Quand on lui parle »), ennemis (PV, attaque, défense), apparition en entrant dans le lieu ou par <b>vague</b>.</li>
  <li><b>Dialogues</b> : nœuds de texte reliés entre eux ; un nœud se termine par une suite simple, des <b>choix</b>, ou un <b>test de stat</b> qui mène à deux nœuds (réussite / échec). Un choix peut aussi lancer les dés.</li>
  <li><b>Tester ▸</b> ouvre le niveau dans le jeu (onglet séparé, sans toucher à la campagne).</li>
  <li><b>Campagne</b> : Actes et étapes de l'accueil (ordre, déblocage, titres, illustrations) ; « + Étape : niveau en cours » ajoute ce niveau.</li>
  <li><b>⇪ Publier</b> envoie <code>levels/&lt;id&gt;.json</code> et <code>levels/campaign.json</code> sur GitHub (branche déployée par Hostinger). Refusé si le niveau ou la campagne ont des erreurs. Il faut un <b>jeton GitHub fine-grained</b> (ce dépôt seulement, <i>Contents : Read and write</i>), saisi une fois et gardé seulement dans ce navigateur : la fenêtre de publication explique comment le créer.</li>
  <li><b>Exporter</b> télécharge <code>&lt;id&gt;.json</code> (copie de sauvegarde, ou ajout manuel dans <code>levels/</code>).</li></ol>
  <p><b>Première fois ?</b> Ouvrez le <b>🧭 Guide</b> (barre du haut) : il vous fait créer une petite étape complète, pas à pas.</p>
  <h3>Tests de stat</h3><p>Réussite si D100 ≤ stat du héros actif + difficulté (Facile +20, Normal 0, Difficile −20, Héroïque −40) + modificateur. Les boosts ✦ ajoutent +10 chacun. </p><div class="stat-legend">${statChip('combat')} attaques ; ${Object.entries(STATS).map(([k, s]) => `<span>${statChip(k)} ${s.desc}</span>`).join('')}</div>
  <h3>Ce qu'on peut faire</h3><p>Effets rangés par catégorie : récit, dés et logique (test, si/sinon, hasard, fenêtre de choix, compteur), héros (boosts, soins, blessure, <b>bonus/malus de stat</b> pour le niveau ou permanent, poison/étourdi, XP, déplacement), objets et quêtes, carte (révéler, <b>déverrouiller une zone</b>, apparitions, départ d'un PNJ), partie (glas, limite de glas, victoire/défaite). Dans les textes, <code>{héros}</code> est remplacé par le nom du héros actif.</p>
  <h3>Drapeaux</h3><p>Mémoire du niveau : « Poser un drapeau » puis condition « Drapeau posé ». Leur nom est libre (ex. <code>pontOuvert</code>).</p>
  <p class="muted">Le travail est enregistré automatiquement dans ce navigateur. Exportez régulièrement pour garder une copie.</p>` });
}

// ------------------------------------------------------------------ rendu
function render() {
  const nav = $('#nav'); nav.innerHTML = '';
  for (const [k, l] of TABS) nav.append(h('button', { class: 'tab ' + (ui.tab === k ? 'on' : ''), type: 'button', onclick: () => { ui.tab = k; render(); } }, l));
  const main = $('#main'), sc = main.scrollTop;
  main.innerHTML = '';
  const P = { campaign: () => panelCampaign(ctx), heroes: () => panelHeroes(ctx), general: panelGeneral, map: () => mapPanel(ctx), places: panelPlaces, cast: panelCast, dialogues: panelDialogues, quests: panelQuests, events: panelEvents, encounters: panelEncounters, check: panelCheck, help: panelHelp }[ui.tab];
  main.append(P()); main.scrollTop = sc;
  $('#title').textContent = L.title || L.id; refreshLists(); updateBadge(); updateGuide(); refreshDrawer();
}

// ------------------------------------------------------------------ barre d'outils
$('#new').onclick = () => {
  const id = prompt('Identifiant du nouveau niveau (nom du fichier levels/<id>.json) ?', uniqueId('nouveau', new Set(Object.keys(WORK()))));
  if (!id) return; const d = emptyLevel(); d.id = slug(id) || 'nouveau'; setLevel(d);
};
// Étapes de la campagne : panneau à gauche
$('#example').onclick = () => toggleDrawer();
curKey = L.id;
{ // première ouverture avec les copies par niveau : le niveau en cours y est rangé (version du jeu inconnue)
  const w = WORK(); if (!w[L.id]) { w[L.id] = { level: L }; saveWork(w); }
}
initLevelsDrawer({
  L: () => L, work: () => WORK(), isModified, openLevel, revert: revertLevel,
  forget: id => { const w = WORK(); delete w[id]; saveWork(w); },
  goTab: (t, sel) => { ui.tab = t; if (sel) ui.sel = { ...sel }; render(); },
  newLevel: () => $('#new').onclick(),
  newLevelFor: d => setLevel(d, { src: null }),
});
$('#publish').onclick = () => publishDialog(ctx);
$('#guide').onclick = () => toggleGuide();
initGuide({ get L() { return L; }, setLevel, goTab: t => { ui.tab = t; render(); }, check: () => checkLevel(L) });
$('#open').onclick = () => $('#file').click();
$('#file').onchange = async e => { const f = e.target.files[0]; if (!f) return; try { setLevel(JSON.parse(await f.text())); } catch (err) { alert('Fichier illisible : ' + err.message); } e.target.value = ''; };
$('#export').onclick = () => {
  const { errors } = checkLevel(L);
  if (errors.length && !confirm(`${errors.length} erreur(s) détectée(s). Exporter quand même ?`)) return;
  const a = h('a', { href: URL.createObjectURL(new Blob([JSON.stringify(L, null, 1)], { type: 'application/json' })), download: `${L.id || 'niveau'}.json` }); a.click();
};
$('#undo').onclick = doUndo;
$('#test').onclick = () => {
  const { errors } = checkLevel(L);
  if (errors.length) { ui.tab = 'check'; render(); if (!confirm(`${errors.length} erreur(s) : le niveau risque de ne pas fonctionner. Tester quand même ?`)) return; }
  try { localStorage.setItem(DRAFT_KEY, JSON.stringify(L)); localStorage.removeItem('grimoire.save.draft.v7'); } catch {}
  markTested(); updateGuide();
  window.open('play.html?e=hex&level=draft', 'grimoire-test');
};
addEventListener('keydown', e => { if ((e.ctrlKey || e.metaKey) && e.key === 'z' && !e.target.closest('input, textarea')) { e.preventDefault(); doUndo(); } });
render();
