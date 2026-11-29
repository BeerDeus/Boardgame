// Vérification d'un niveau JSON (éditeur + tools/validate-level.mjs) : références croisées, carte, dialogues.
import { TERRAINS } from './terrains.js';
import { STATS, DIFFICULTIES, SKILL_NAMES } from './stats.js';
import { HEROES } from './heroes.js';
import { EFFECTS, CONDS, parseCells, SEASONS, TERRAIN_WHEN, WOUND_STATS } from './level.js';

export const KINDS = {
  npc: 'Aubergiste (civil)', smith: 'Forgeron (civil)', child: 'Enfant (civil)', hunter: 'Chasseur (civil)', ferryman: 'Encapuchonné',
  skeleton: 'Squelette', skelwarrior: 'Squelette guerrier', skelrogue: 'Squelette voleur', sonneur: 'Squelette mage (grand)',
  wolf: 'Loup', fox: 'Renard', horse: 'Cheval',
  knight: 'Chevalier (modèle héros)', mage: 'Mage (modèle héros)', barbarian: 'Barbare (modèle héros)', rogue: 'Voleuse (modèle héros)',
  soldier: 'Soldat (civil, gris-bleu)', noble: 'Noble (vêtements sombres)', priest: 'Prêtre (robe brune)', oldwoman: 'Vieille femme (voûtée)',
  drowned: 'Noyé', silure: 'Silure géant (boss)', washer: 'Lavandière spectrale', ghost: 'Fantôme (pâle, translucide)',
};
export const TEAMS = { npc: 'PNJ', enemy: 'Ennemi', boss: 'Boss', mount: 'Monture' };

/** Cases de la carte : Set de "col,row" */
export const cellsOf = hexMap => { const s = new Set(); (hexMap || []).forEach((row, r) => [...row].forEach((ch, c) => { if (ch !== ' ' && ch !== '.') s.add(`${c},${r}`); })); return s; };
/** Voisins d'une case en lignes « odd-r » (rangées impaires décalées d'une demi-case vers la droite) */
export function neighborsOf(col, row) {
  const odd = row & 1;
  const d = odd ? [[1, 0], [-1, 0], [0, -1], [1, -1], [0, 1], [1, 1]] : [[1, 0], [-1, 0], [-1, -1], [0, -1], [-1, 1], [0, 1]];
  return d.map(([dc, dr]) => [col + dc, row + dr]);
}

/** Parcourt tous les effets/conditions du niveau : visit(kind, obj, where) */
export function walk(L, visit) {
  const eff = (list, where) => { for (const e of list || []) { visit('effect', e, where); const def = EFFECTS[e.type];
    for (const [k, t] of def?.fields || []) { if (t === 'effects') eff(e[k], `${where} › ${def.label}`); if (t === 'cond') cnd(e[k], where);
      if (t === 'options') for (const o of e[k] || []) { cnd(o.cond, where); eff(o.effects, `${where} › ${o.label || 'option'}`); } } } };
  const cnd = (c, where) => { if (!c?.type) return; visit('cond', c, where); for (const x of c.conds || []) cnd(x, where); if (c.cond) cnd(c.cond, where); };
  const acts = (list, where) => { for (const a of list || []) { cnd(a.cond, `${where} › ${a.label || a.id}`); cnd(a.hideIf, `${where} › ${a.label || a.id}`); eff(a.effects, `${where} › ${a.label || a.id}`); } };
  for (const p of L.places || []) acts(p.activities, `Lieu « ${p.name || p.id} »`);
  for (const [k, it] of Object.entries(L.items || {})) { cnd(it.useCond, `Objet « ${it.name || k} »`); eff(it.useEffects, `Objet « ${it.name || k} »`); }
  for (const m of L.minors || []) acts(m.activities, `Rencontre « ${m.name || m.id} »`);
  for (const [id, d] of Object.entries(L.dialogues || {})) for (const [nid, n] of Object.entries(d.nodes || {})) {
    const w = `Dialogue ${id} › ${nid}`;
    eff(n.effects, w); for (const v of n.variants || []) cnd(v.cond, w); for (const b of n.branches || []) cnd(b.cond, w);
    for (const c of n.choices || []) { cnd(c.cond, w); eff(c.effects, w); eff(c.test?.successEffects, w); eff(c.test?.failEffects, w); }
    eff(n.test?.successEffects, w); eff(n.test?.failEffects, w);
  }
  for (const [k, rules] of Object.entries(L.talk || {})) for (const r of rules) cnd(r.cond, `Parler à ${k}`);
  for (const key of ['afterTalk', 'onReveal', 'onEnter', 'glasEvents', 'onDefeat']) for (const [k, list] of Object.entries(L[key] || {})) eff(list, `${key} › ${k}`);
  for (const c of L.encounters?.cards || []) { const w = `Carte de rencontre « ${c.title || c.id} »`; cnd(c.cond, w); eff(c.effects, w); }
  for (const r of L.terrainRules || []) { const w = `Règle de terrain « ${r.label || r.id || '?'} »`; cnd(r.cond, w); eff(r.effects, w); }
  for (const c of L.cast || []) if (c.walk) { const w = `Marche de « ${c.name || c.id} »`; cnd(c.walk.cond, w); eff(c.walk.onStep, `${w} › à chaque pas`); eff(c.walk.onArrive, `${w} › à l'arrivée`); }
  cnd(L.rules?.crossBlocked, 'Règles › traverser les cases infranchissables');
  eff(L.onLastGlas, 'Au dernier glas');
  (L.intro || []).forEach((p, i) => cnd(p.cond, `Introduction › page ${i + 1}`));
}

export function checkLevel(L) {
  const errors = [], warnings = [];
  const E = (m, where = '') => errors.push(where ? `${where} : ${m}` : m), W = (m, where = '') => warnings.push(where ? `${where} : ${m}` : m);
  const cells = cellsOf(L.hexMap);
  const places = new Map(), cast = new Map(), items = new Set(Object.keys(L.items || {})), quests = new Set(Object.keys(L.quests || {}));
  const dialogues = L.dialogues || {}, zones = new Set((L.zones || []).map(z => z.id)), waves = new Set();
  if (!L.id) E('Le niveau n\'a pas d\'identifiant');
  if (!cells.size) E('La carte est vide');

  const usedCells = new Map();
  for (const p of L.places || []) {
    const w = `Lieu « ${p.name || p.id} »`;
    if (!p.id) E('identifiant manquant', w); else if (places.has(p.id)) E(`identifiant en double (${p.id})`, w);
    places.set(p.id, p);
    if (!TERRAINS[p.terrain]) E(`terrain inconnu « ${p.terrain} »`, w);
    if (!p.cell) E('pas de case sur la carte', w);
    else { const k = p.cell.join(','); if (!cells.has(k)) E(`la case ${k} n'existe pas sur la carte`, w); if (usedCells.has(k)) E(`même case que « ${usedCells.get(k)} »`, w); usedCells.set(k, p.name || p.id); }
    if (!p.desc) W('pas de description', w);
  }
  const starts = (L.places || []).filter(p => p.start);
  if (starts.length !== 1) E(starts.length ? 'Plusieurs lieux de départ' : 'Aucun lieu de départ (cochez « Départ » sur un lieu)');
  for (const c of L.cast || []) {
    const w = `Personnage « ${c.name || c.id} »`;
    if (!c.id) E('identifiant manquant', w); else if (cast.has(c.id)) E(`identifiant en double (${c.id})`, w);
    cast.set(c.id, c); if (c.spawnOn) waves.add(c.spawnOn);
    if (!KINDS[c.kind]) E(`modèle inconnu « ${c.kind} »`, w);
    if (!TEAMS[c.team]) E(`camp inconnu « ${c.team} »`, w);
    if (!places.has(c.place)) E(`lieu « ${c.place || '?'} » inconnu`, w);
    if (c.cell != null && !cells.has(String(c.cell))) E(`case « ${c.cell} » inexistante`, w);
    if (c.prowl && !['enemy', 'boss'].includes(c.team)) W('« rôde » ne sert qu\'aux ennemis', w);
    if (['enemy', 'boss'].includes(c.team) && !(c.hp > 0)) E('ennemi sans PV', w);
    if (c.figurine != null && typeof c.figurine !== 'string') E('figurine : texte attendu (ex. « Prêtre »)', w);
    if (c.team === 'npc' && !L.talk?.[c.id]?.length && !L.idleLine?.[c.id]) W('PNJ sans dialogue ni réplique', w);
  }
  for (const [id, q] of Object.entries(L.quests || {})) if (q.target && !places.has(q.target)) E(`cible « ${q.target} » inconnue`, `Quête « ${q.title || id} »`);
  for (const z of L.zones || []) if (z.beyond && !places.has(z.beyond)) E(`lieu « ${z.beyond} » inconnu`, `Zone ${z.id}`);
  const codes = new Map(), blocked = new Set();
  { const encIds = new Set(), codes = new Set();
    for (const c of L.encounters?.cards || []) { if (!c.id || encIds.has(c.id)) E(`identifiant de carte de rencontre manquant ou en double (${c.id})`); encIds.add(c.id); if (!c.code) W(`carte de rencontre « ${c.title || c.id} » sans code`); else if (codes.has(c.code)) E(`code de rencontre en double (${c.code})`); codes.add(c.code); }
    for (const [k, t] of Object.entries(L.tiles || {})) {
      if (t.minor && !(L.minors || []).some(m => m.id === t.minor)) E(`rencontre mineure « ${t.minor} » inconnue`, `Case ${k}`);
      if (t.encounter && !encIds.size) E('tuile « Rencontre » mais le niveau n\'a pas de paquet de rencontres', `Case ${k}`);
      if (t.encounter && t.minor) W('tuile à la fois « Rencontre » et rencontre mineure : la rencontre mineure l\'emporte', `Case ${k}`);
    } }
  for (const [k, t] of Object.entries(L.tiles || {})) { if (!cells.has(k)) continue; if (t.terrain && !TERRAINS[t.terrain]) E(`terrain inconnu « ${t.terrain} »`, `Case ${k}`); if (t.zone && !zones.has(t.zone)) E(`zone « ${t.zone} » non déclarée`, `Case ${k}`);
    if (t.code != null && t.code !== '') { if (typeof t.code !== 'string') E('code de tuile : texte attendu', `Case ${k}`); else if (codes.has(t.code)) E(`code « ${t.code} » déjà utilisé par la case ${codes.get(t.code)}`, `Case ${k}`); else codes.set(t.code, k); }
    if (t.blocked) blocked.add(k); }
  for (const k of blocked) if (usedCells.has(k)) W(`case infranchissable mais porte le lieu « ${usedCells.get(k)} »`, `Case ${k}`);
  for (const t of L.rules?.slow || []) if (!TERRAINS[t]) E(`terrain lent « ${t} » inconnu`, 'Règles › terrains lents');
  if (L.season && !SEASONS[L.season]) W(`saison « ${L.season} » inconnue (${Object.keys(SEASONS).join(', ')})`, 'Saison');
  // règles de terrain (saisons)
  (L.terrainRules || []).forEach((r, i) => {
    const w = `Règle de terrain « ${r.label || r.id || i + 1} »`;
    if (!TERRAIN_WHEN[r.when]) E(`moment « ${r.when || '?'} » inconnu (enter, turnStart, leave)`, w);
    if (r.terrain && !TERRAINS[r.terrain]) E(`terrain inconnu « ${r.terrain} »`, w);
    for (const k of parseCells(r.cells)) if (!cells.has(k)) E(`la case ${k} n'existe pas sur la carte`, w);
    if (r.cells && !parseCells(r.cells).length) E(`cases illisibles « ${r.cells} » (format c,r;c,r)`, w);
    if (!r.terrain && !parseCells(r.cells).length) W('ni terrain ni cases : s\'applique partout', w);
    if (!r.effects?.length) W('aucun effet', w);
  });
  // PNJ qui marchent (escorte)
  for (const c of L.cast || []) if (c.walk) {
    const w = `Marche de « ${c.name || c.id} »`, path = parseCells(c.walk.path);
    if (path.length < 2) E('chemin trop court (au moins 2 cases, format c,r;c,r)', w);
    path.forEach((k, i) => { if (!cells.has(k)) E(`la case ${k} n'existe pas sur la carte`, w);
      if (i && !neighborsOf(...path[i - 1].split(',').map(Number)).some(([a, b]) => `${a},${b}` === k)) E(`${path[i - 1]} → ${k} : cases non voisines`, w); });
    if (c.walk.steps != null && !(+c.walk.steps >= 1)) E('pas par phase : au moins 1', w);
    if (['enemy', 'boss'].includes(c.team)) W('un ennemi qui marche : prévu pour les PNJ (escorte)', w);
  }

  // dialogues
  const speakers = new Set(['hero', 'narrator', ...HEROES.map(h => h.id), ...cast.keys()]);
  for (const [id, d] of Object.entries(dialogues)) {
    const nodes = d.nodes || {}, w = `Dialogue « ${id} »`;
    if (!nodes[d.start]) E(`nœud de départ « ${d.start} » introuvable`, w);
    const reached = new Set(), stack = [d.start];
    const go = (to, where) => { if (to == null || to === '') return; if (!nodes[to]) E(`va vers « ${to} » qui n'existe pas`, where); else stack.push(to); };
    for (const [nid, n] of Object.entries(nodes)) {
      const wn = `${w} › ${nid}`;
      if (!speakers.has(n.s)) E(`personnage « ${n.s} » inconnu`, wn);
      if (!n.t && !n.variants?.length) W('texte vide', wn);
      if (n.test) { if (!STATS[n.test.stat]) E(`stat « ${n.test.stat} » inconnue`, wn); go(n.test.success, wn); go(n.test.fail, wn); go(n.next, wn); }
      else if (!n.choices?.length) go(n.next, wn);
      for (const b of n.branches || []) go(b.next, wn);
      for (const c of n.choices || []) { if (c.test) { if (!STATS[c.test.stat]) E(`stat « ${c.test.stat} » inconnue`, wn); if (!DIFFICULTIES[c.test.diff || 'normal']) E('difficulté inconnue', wn); go(c.test.success, wn); go(c.test.fail, wn); } go(c.next, wn); }
    }
    // nœuds jamais atteints
    while (stack.length) { const k = stack.pop(); if (reached.has(k) || !nodes[k]) continue; reached.add(k); const n = nodes[k];
      const tos = [n.next, n.test?.success, n.test?.fail, ...(n.branches || []).map(b => b.next), ...(n.choices || []).flatMap(c => [c.next, c.test?.success, c.test?.fail])];
      for (const t of tos) if (t && nodes[t]) stack.push(t); }
    for (const nid of Object.keys(nodes)) if (!reached.has(nid)) W(`le nœud « ${nid} » n'est jamais atteint`, w);
  }
  for (const [npc, rules] of Object.entries(L.talk || {})) {
    if (!cast.has(npc)) E(`personnage « ${npc} » inconnu`, 'Parler');
    for (const r of rules) if (r.dialogue && !dialogues[r.dialogue]) E(`dialogue « ${r.dialogue} » inconnu`, `Parler à ${npc}`);
  }

  // références dans les effets et conditions
  walk(L, (kind, o, where) => {
    const def = (kind === 'effect' ? EFFECTS : CONDS)[o.type];
    if (!def) { E(`${kind === 'effect' ? 'effet' : 'condition'} inconnu(e) « ${o.type} »`, where); return; }
    for (const [k, t] of def.fields) {
      const v = o[k];
      if (t === 'item' && !items.has(v)) E(`objet « ${v || '?'} » inconnu`, where);
      if (t === 'quest' && !quests.has(v)) E(`quête « ${v || '?'} » inconnue`, where);
      if (t === 'place' && !places.has(v)) E(`lieu « ${v || '?'} » inconnu`, where);
      if (t === 'zone' && !zones.has(v)) E(`zone « ${v || '?'} » inconnue`, where);
      if (t === 'cast' && !cast.has(v)) E(`personnage « ${v || '?'} » inconnu`, where);
      if (t === 'dialogue' && !dialogues[v]) E(`dialogue « ${v || '?'} » inconnu`, where);
      if (t === 'wave' && !waves.has(v)) E(`aucune figurine n'apparaît avec la vague « ${v || '?'} »`, where);
      if (t === 'stat' && !STATS[v]) E(`stat « ${v} » inconnue`, where);
      if (t === 'statc' && !SKILL_NAMES[v]) E(`stat « ${v} » inconnue`, where);
      if (t === 'hero' && !HEROES.some(h => h.id === v)) E(`héros « ${v || '?'} » inconnu`, where);
      if (t === 'flag' && !v) E('drapeau sans nom', where);
      if (t === 'terrain' && v && !TERRAINS[v]) E(`terrain inconnu « ${v} »`, where);
      if (t === 'terrain' && !v && o.type === 'onTerrain') E('terrain manquant', where);
      if (t === 'cell' && !cells.has(String(v ?? '').replace(/\s+/g, ''))) E(`case « ${v || '?'} » inexistante (format c,r)`, where);
      if (t === 'cells') { const ks = parseCells(v); if (!ks.length) E(`aucune case (format c,r;c,r)`, where); for (const k of ks) if (!cells.has(k)) E(`la case ${k} n'existe pas sur la carte`, where); }
      if (t === 'woundStat' && v && !WOUND_STATS.includes(v)) E(`stat « ${v} » inconnue`, where);
      if (t === 'cast' && /^walker/.test(o.type) && cast.has(v) && !cast.get(v).walk) E(`« ${v} » ne marche pas (pas de chemin)`, where);
    }
  });
  for (const key of ['onReveal', 'onEnter']) for (const k of Object.keys(L[key] || {})) if (!places.has(k)) E(`lieu « ${k} » inconnu`, key);
  for (const k of Object.keys(L.onDefeat || {})) if (!cast.has(k)) E(`personnage « ${k} » inconnu`, 'onDefeat');
  if (!L.dialogues || !Object.values(L.places || []).some(() => true)) W('Niveau sans lieu');

  // connexité de la carte (les cases infranchissables restent visibles mais ne se traversent pas)
  if (starts[0]?.cell && cells.has(starts[0].cell.join(','))) {
    const k0 = starts[0].cell.join(',');
    if (blocked.has(k0)) E('la case de départ est infranchissable', 'Carte');
    const flood = pass => { const seen = new Set([k0]), q = [starts[0].cell];
      while (q.length) { const [c, r] = q.shift(); for (const [nc, nr] of neighborsOf(c, r)) { const k = `${nc},${nr}`; if (cells.has(k) && !seen.has(k)) { seen.add(k); if (pass(k)) q.push([nc, nr]); } } }
      return seen; };
    const seen = flood(() => true), lost = [...cells].filter(k => !seen.has(k));
    if (lost.length) E(`${lost.length} case(s) inaccessibles depuis le départ : ${lost.slice(0, 6).join(' ; ')}`, 'Carte');
    if (blocked.size) { const seen2 = flood(k => !blocked.has(k)), cut = [...cells].filter(k => seen.has(k) && !seen2.has(k));
      if (cut.length) W(`${cut.length} case(s) coupées du départ par des cases infranchissables (accessibles avec « traverser » ou en retournant une tuile) : ${cut.slice(0, 6).join(' ; ')}`, 'Carte'); }
  }
  if (!(L.intro || []).length) W('Pas d\'introduction');
  if (!walkHas(L, 'victory')) W('Aucun effet « Victoire » : le niveau ne peut pas être gagné');
  return { errors, warnings };
}
function walkHas(L, type) { let f = false; walk(L, (k, o) => { if (k === 'effect' && o.type === type) f = true; }); return f; }
