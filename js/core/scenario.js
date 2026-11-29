// Moteur de règles (application « MJ ») — coopératif, au tour par tour.
// Manche : chaque héros joue (1 déplacement + 1 action + 1 attaque) ; les Ténèbres jouent
// à la fin (ordre fixe) ou à une position aléatoire (deck d'ordre façon Aeon's End).
// Les joueurs bougent leurs vraies figurines et lancent leurs vrais dés : l'app arbitre et raconte.
import { buildMap } from './mapgen.js';
import { bfs } from './grid.js';
import { TERRAINS, TERRAIN_CODE } from './terrains.js';
import { sfx } from './sfx.js';
import { settings, PRESETS } from './settings.js';
import { loadCampaignDef, loadCampaign, completeStep, heroProgress, pointsAvailable, applyProgress, perksOf, saveCampaign, levelOf, woundsOf } from './campaign.js';
import { draw as drawMonster, describeCard, cardLines, DECKS } from './monsters.js';
import { SKILL_NAMES, DIFFICULTIES, statKey, testChance } from './stats.js';
import { evalCond, runEffects, parseCells, SEASONS, WOUND_STATS } from './level.js';
import { tweensActive } from './tween.js';
import { woundCard } from './cards.js';

const SAVE_V = 7;
const PARTY_BONUS = { 1: 3, 2: 2, 3: 1, 4: 0 }; // glas supplémentaires selon la taille du groupe
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DROP_GAP = 420; // ms entre deux tuiles qui tombent (une par une)
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

const saveKeyOf = (engineId, draft) => { const seed = +(new URLSearchParams(location.search).get('seed') || 1); return draft ? `grimoire.save.draft.v${SAVE_V}` : `grimoire.save.v${SAVE_V}.${engineId}.${seed}`; };
/** Étape de la partie sauvegardée (pour construire le bon plateau avant de proposer la reprise) */
export function savedStepId(engineId) { try { const raw = JSON.parse(localStorage.getItem(saveKeyOf(engineId, false))); if (raw?.v === SAVE_V && !raw.ended) return raw.step; } catch {} return null; }

export async function runScenario({ engine, ui, dialogue, engineId, ready, draft = null, stepId = null }) {
  // mode test (éditeur) : une seule étape, sauvegarde séparée, aucune progression de campagne
  const STEPS = draft ? [draft] : (await loadCampaignDef()).steps;
  const grid = engine.grid;
  const seed = +(new URLSearchParams(location.search).get('seed') || 1);
  const saveKey = saveKeyOf(engineId, draft);
  const step = STEPS.find(s => s.id === stepId && !s.soon) || STEPS.find(s => !s.soon);
  const campaign = loadCampaign();

  // ------------------------------------------------------------------ partie sauvegardée ou nouvelle
  let S = null, resetup = false;
  try { const raw = JSON.parse(localStorage.getItem(saveKey)); if (raw?.v === SAVE_V && !raw.ended) S = raw; } catch {}
  if (S) { // une partie existe : on demande au lieu de reprendre en silence
    ready?.();
    const step0 = STEPS.find(x => x.id === S.step);
    const choice = await ui.resumePrompt({ title: `${step0?.num || ''} — ${step0?.title || ''}`, round: S.round, glas: S.glas, glasMax: S.glasMax, party: S.party, when: S.savedAt });
    if (choice === 'new') { localStorage.removeItem(saveKey); if (S.step !== step.id) { location.reload(); return; } S = null; } // autre étape : autre plateau
    else resetup = choice === 'setup';
  }
  const resumed = !!S;
  let st;
  if (!S) {
    ready?.();
    const def0 = (await step.load()).STORY;
    // montées de niveau en attente (entre deux étapes)
    for (const h of def0.heroes) {
      const p = heroProgress(campaign, h.id);
      while (pointsAvailable(p) > 0) {
        const cur = applyProgress(h, p);
        const pick = await ui.levelUp({ hero: cur, skills: Object.keys(SKILL_NAMES).map(k => ({ id: k, name: SKILL_NAMES[k], value: cur.skills[k] ?? 30 })), perks: perksOf(h).filter(x => !p.perks.includes(x.id)) });
        if (pick.skill) p.skills[pick.skill] = (p.skills[pick.skill] || 0) + 5; else p.perks.push(pick.perk);
        p.spent++; saveCampaign(campaign);
      }
    }
    const pick = await ui.partySelect({ tips: settings.tips, step, completed: campaign.completed, heroes: def0.heroes, glasBase: def0.glasBase, partyBonus: PARTY_BONUS, progress: Object.fromEntries(def0.heroes.map(h => { const p = heroProgress(campaign, h.id); return [h.id, { level: levelOf(p.xp), won: draft ? [] : [...p.won] }]; })) });
    dialogue.cover?.(); // écran noir jusqu'à l'introduction (pas de plateau entre-temps)
    st = def0;
    if (pick.tips != null) settings.set({ tips: pick.tips });
    const n = pick.party.length;
    S = { v: SAVE_V, step: step.id, party: pick.party, difficulty: pick.difficulty, turnMode: pick.turnMode,
      glasMax: st.glasBase[pick.difficulty] + PARTY_BONUS[n], glas: 0, round: 0, order: [], turn: 0,
      used: { move: false, action: false, attack: false }, revealed: [], figs: {}, boost: {}, flags: {}, inv: {}, quests: {}, seen: {}, done: [],
      counters: {}, unlocked: [], mounted: false, tod: 'dusk', ended: false, ko: [], memoryOut: {}, stats: { kills: 0, dice: 0, ko: 0, boosts: 0, t0: Date.now() }, hstats: {} };
  } else st = (await STEPS.find(s => s.id === S.step).load()).STORY;
  S.walk ||= {}; S.flips ||= {}; S.wounds ||= {}; S.encDone ||= {}; S.encUsed ||= []; // PNJ qui marchent · tuiles retournées · Blessures
  // fiches de héros = base du scénario + progression de campagne (niveaux, avantages)
  st = { ...st, heroes: st.heroes.map(h => applyProgress(h, campaign.heroes?.[h.id])) };

  const map = buildMap(grid, st, seed);
  const tileOf = k => map.tiles.get(k);
  const L0 = st.level || {}; // JSON du niveau : saison, règles, règles de terrain, tuiles
  /** « c,r » (coordonnées de la carte) → clé de case de la grille */
  const keyOf = cr => { const [c, r] = String(cr ?? '').split(',').map(Number); const k = grid.offsetKey?.(c, r); return k && grid.has(k) ? k : null; };
  const crOf = k => { const c = grid.get(k); return c?.col != null ? `${c.col},${c.row}` : ''; };
  const tileDefOf = k => st.tiles?.[crOf(k)] || null;
  /** Case infranchissable (tuile « blocked » ou retournée) ; « traverser » = règle crossBlocked du niveau (ex. barque) */
  const blockedAt = k => !!(S.flips[k]?.blocked ?? tileDefOf(k)?.blocked);
  const crossOK = () => !!L0.rules?.crossBlocked?.type && evalCond(L0.rules.crossBlocked, g);
  const tileLabel = k => S.flips[k]?.label || tileDefOf(k)?.label || '';
  const placeOf = k => tileOf(k)?.place;
  const placeDef = id => st.places.find(p => p.id === id);
  /** Site d'une case : lieu du scénario, ou rencontre mineure (activités propres à la case) */
  const siteOf = k => {
    const t = tileOf(k); if (!t) return null;
    if (t.place) return placeDef(t.place);
    if (t.minor) { const m = st.minors.find(x => x.id === t.minor); return m && { ...m, minor: true, activities: m.activities.map(a => ({ ...a, id: `${a.id}@${k}` })) }; }
    return null;
  };
  const def = id => st.heroes.find(h => h.id === id) || st.cast.find(c => c.id === id);
  const nParty = S.party.length;
  const scaledHp = c => Math.max(1, (c.hp || 1) + (nParty >= 3 ? 1 : 0) - (nParty === 1 ? 1 : 0));
  const inParty = c => !c.minParty || nParty >= c.minParty;
  // numéros des tuiles physiques (lettre du terrain + numéro) et des figurines de monstres
  // code explicite (tiles["c,r"].code, ex. « A-F07 ») : la même tuile physique peut servir dans plusieurs niveaux
  { const cnt = {}; for (const c of grid.cells) { const t = map.tiles.get(c.key), L = TERRAIN_CODE[t.terrain] || 'T'; cnt[L] = (cnt[L] || 0) + 1; t.code = tileDefOf(c.key)?.code || `${L}-${String(cnt[L]).padStart(2, '0')}`; } }
  for (const [k, f] of Object.entries(S.flips)) if (f.terrain && TERRAINS[f.terrain] && map.tiles.get(k)) map.tiles.get(k).terrain = f.terrain; // tuiles déjà retournées
  // PNJ qui marchent (escorte) : chemin en clés de grille ; la 1re case est leur case de départ
  const WPATH = Object.fromEntries(st.cast.filter(c => c.walk).map(c => [c.id, parseCells(c.walk.path).map(keyOf).filter(Boolean)]));
  const isWalker = id => WPATH[id]?.length >= 2;
  const figShown = id => !S.walk[id] || !!S.walk[id].shown;
  const figNo = {}; { const cnt = {}; for (const c of st.cast) if (['enemy', 'boss'].includes(c.team) && c.team !== 'boss') { cnt[c.name] = (cnt[c.name] || 0) + 1; figNo[c.id] = cnt[c.name]; } }
  const dispName = id => { const d = def(id); return figNo[id] ? `${d.name} ${figNo[id]}` : d.name; };
  /** Consigne de figurine : « Figurine Prêtre — père Aubrin » (figurine générique de la boîte, champ « figurine ») */
  const figTitle = id => { const d = def(id); return d?.figurine ? `Figurine ${d.figurine} — ${dispName(id)}` : dispName(id); };
  const figData = id => { const d = def(id); return { id, name: dispName(id), kind: d.kind, color: d.color, base: d.base || d.color, team: d.team || 'hero', idle: d.idle }; };

  // ------------------------------------------------------------------ visibilité (brouillard total)
  const locked = k => {
    const t = tileOf(k); if (!t || t.void) return true;
    if (t.zone && !S.unlocked.includes(t.zone)) return true;
    const pd = t.place && placeDef(t.place);
    return !!(pd?.hiddenUntil && !S.flags[pd.hiddenUntil]);
  };
  if (!resumed) {
    S.revealed = [map.start, ...grid.neighbors(map.start).filter(k => !locked(k))];
    for (const id of S.party) { S.figs[id] = { tile: map.start, hp: def(id).hp, alive: true }; S.boost[id] = Math.min(boostMaxOf(id), st.boost.start + (def(id).boostStart || 0)); }
    for (const [k, n] of Object.entries(campaign.stash || {})) if (n > 0) S.inv[k] = n; // objets conservés de la campagne
    for (const c of st.cast) if (!c.spawnOn && inParty(c) && !isWalker(c.id) && (c.cell ? keyOf(c.cell) : map.placeKey[c.place]) === map.start) S.figs[c.id] = { tile: map.start, hp: scaledHp(c), alive: true };
    for (const c of st.cast) if (!c.spawnOn && inParty(c) && isWalker(c.id)) { S.figs[c.id] = { tile: WPATH[c.id][0], hp: scaledHp(c), alive: true }; S.walk[c.id] = { i: 0, shown: false }; }
    // Blessures de l'étape précédente (campagne ; pas en test depuis l'éditeur)
    if (!draft) for (const id of S.party) for (const w of woundsOf(campaign, id)) addWound(id, w.stat, w.n ?? -10, false);
    S.explored = [map.start];
  }
  S.hstats ||= {}; S.decks ||= {}; S.cond ||= {}; S.explored ||= [...S.revealed];
  const explored = new Set(S.explored);
  const revealed = new Set(S.revealed);
  const save = () => { S.revealed = [...revealed]; S.explored = [...explored]; S.savedAt = Date.now(); try { localStorage.setItem(saveKey, JSON.stringify(S)); } catch {} };
  const R = { reach: new Map(), busy: false, marks: new Set(), setupTiles: [], setupFigs: [], setupTokens: [], poiShown: new Set() };
  S.log ||= []; ui.setEvents?.(S.log);
  ui.onEvent = e => { S.log.push(e); if (S.log.length > 60) S.log.shift(); };

  // ------------------------------------------------------------------ plateau
  // Point d'intérêt : toute case dont le site a des activités porte un jeton (toutes les interactions de lieu passent par lui).
  // Il n'apparaît qu'une fois la case visitée, et disparaît quand plus rien n'y est proposé (fait, contourné…).
  const ENC_POI = { icon: 'rune', label: 'Rencontre' };
  const isEnc = k => !!tileOf(k)?.encounter && !!st.encounters?.cards?.length && !siteOf(k);
  const poiDefOf = t => { if (isEnc(t.key)) return ENC_POI; const sd = siteOf(t.key); if (!sd?.activities?.length) return null; return t.poi || { icon: sd.poi?.icon || sd.activities[0].icon || 'place', label: sd.name }; };
  // nouvelle partie : plateau vide, les premières tuiles tomberont du ciel après l'introduction
  for (const t of map.tiles.values()) { t.poiDef = poiDefOf(t); engine.addTile({ ...t, label: TERRAINS[t.terrain].label, revealed: resumed && revealed.has(t.key), explored: resumed && explored.has(t.key), poi: t.poiDef, poiHidden: true }); }
  engine.resetCamera(true);
  if (resumed) {
    ready?.();
    for (const [id, f] of Object.entries(S.figs)) if (f.alive && figShown(id)) await engine.addFigure(figData(id), f.tile, { spawn: false });
  }
  if (S.tod === 'night') engine.setTimeOfDay('night');
  engine.applySettings?.(settings.gfx); engine.setFinish?.(settings.finish);

  const party = () => S.party.map(def);
  const heroes = () => party().filter(h => S.figs[h.id]?.alive);
  const active = () => S.order[S.turn];
  const activeDef = () => def(active()) || party()[0];
  const enemies = () => Object.entries(S.figs).filter(([id, f]) => f.alive && ['enemy', 'boss'].includes(def(id).team)).map(([id, f]) => ({ id, ...f }));
  const enemiesOn = k => enemies().filter(e => e.tile === k);
  // monture (talent « mount ») : un seul cavalier par groupe, sa monture est une figurine du niveau
  const rider = () => party().find(h => h.mount && st.cast.some(c => c.id === h.mount.cast));
  const mountId = () => rider()?.mount.cast;
  const isRiding = id => !!S.mounted && rider()?.id === id && !!S.figs[mountId()]?.alive;
  const slowHere = id => (L0.rules?.slow || []).includes(tileOf(S.figs[id]?.tile)?.terrain); // terrains lents (neige…) : −1 déplacement
  const moveOf = id => { const m = def(id).move + (isRiding(id) ? def(id).mount.bonus : 0); return slowHere(id) ? Math.max(1, m - 1) : m; };
  function boostMaxOf(id) { return st.boost.max + (def(id)?.boostMax || 0); }
  const hstat = (id, k, n = 1) => { S.hstats[id] ||= {}; S.hstats[id][k] = (S.hstats[id][k] || 0) + n; };
  /** Blessure (campagne) : −10 à une stat ; now = reçue pendant cette étape (enregistrée dans la campagne à la fin) */
  function addWound(id, stat, n = -10, now = true) {
    (S.wounds[id] ||= []).push({ stat, n, now });
    S.statMods ||= {}; S.statMods[id] ||= {}; S.statMods[id][stat] = (S.statMods[id][stat] || 0) + n;
  }

  // ------------------------------------------------------------------ HUD
  function refreshHUD() {
    const a = active(), ad = activeDef();
    ui.setParty(party().map(h => ({ ...h, hp: S.figs[h.id].hp, max: h.hp, ko: !S.figs[h.id].alive, mounted: isRiding(h.id), turn: h.id === a, boost: S.boost[h.id], boostMax: boostMaxOf(h.id), poison: S.cond[h.id]?.poison, stun: S.cond[h.id]?.stun, wounds: (S.wounds[h.id] || []).map(w => `−${Math.abs(w.n)} ${SKILL_NAMES[w.stat] || w.stat}`) })), id => { engine.focusFigure(id); if (id !== a) ui.toast(`${def(id).name} attend son tour.`); });
    ui.setActive(a);
    ui.setTurnHUD({ round: S.round, season: SEASONS[L0.season] || '', hero: ad, used: S.used, glas: S.glas, glasMax: S.glasMax, night: S.tod === 'night', boost: S.boost[ad.id] ?? 0, boostMax: boostMaxOf(ad.id),
      order: S.order.map((o, i) => (o === 'dark' ? { dark: true, done: i < S.turn } : { name: def(o).name, color: def(o).color, active: i === S.turn, done: i < S.turn })) });
    ui.setInventory(Object.entries(S.inv).filter(([k, n]) => n > 0 && st.items[k]).map(([k, n]) => ({ ...st.items[k], id: k, n, usable: !!st.items[k].use || k === 'herbes' })), useItem);
    // barre de PV sous la plaque de nom (héros et monstres)
    for (const [id, f] of Object.entries(S.figs)) { if (!f.alive) continue; const d = def(id), tm = d?.team || 'hero'; if (tm === 'hero') engine.setHp?.(id, f.hp, d.hp); else if (tm === 'enemy' || tm === 'boss') engine.setHp?.(id, f.hp, scaledHp(d)); }
    // Les quêtes ne sont jamais affichées (ni panneau, ni marqueurs) : les joueurs prennent des notes.
    // Elles restent suivies en interne (conditions, XP de fin d'étape).
    refreshActions();
  }
  /** Activités proposées sur une case : sans celles déjà faites (« une fois ») ni devenues inutiles (« disparaît si ») ;
   *  une activité dont la condition n'est pas remplie n'est montrée (grisée) que si elle a un indice « Requiert ». */
  function placeActivities(key) {
    const pd = siteOf(key); if (!pd?.activities) return [];
    return pd.activities.filter(a => !(a.once && S.done.includes(a.id)) && !a.hideIf?.(g)).map(a => {
      let disabled = null;
      if (a.cond && !a.cond(g)) { if (!a.need) return null; disabled = `Requiert : ${a.need}`; }
      else if (a.blockedByEnemies && enemiesOn(key).length) disabled = 'Des ennemis bloquent l\'accès';
      return { ...a, disabled };
    }).filter(Boolean);
  }
  const poiWanted = k => isEnc(k) ? revealed.has(k) && !S.encDone[k] : !!tileOf(k)?.poiDef && explored.has(k) && placeActivities(k).length > 0;
  /** Affiche / retire les jetons d'intérêt selon l'état ; consignes pour la table (poser / retirer le jeton) */
  function syncPois({ silent = false } = {}) {
    for (const k of revealed) {
      const t = tileOf(k); if (!t?.poiDef) continue;
      const want = poiWanted(k), shown = R.poiShown.has(k);
      if (want === shown) continue;
      engine.setPoi?.(k, want);
      if (want) { R.poiShown.add(k); if (!silent) R.setupTokens.push(k); }
      else { R.poiShown.delete(k); if (!silent) ui.toast(isEnc(k) ? `Rencontre faite : retirez le jeton Rencontre de ${t.code}.` : `Plus rien à faire à <b>${siteOf(k)?.name || t.name}</b> : retirez son jeton d'intérêt (${t.code}).`, 5000); }
    }
  }
  function refreshActions() {
    const id = active(), f = S.figs[id];
    if (!f?.alive || S.ended) { ui.setActions([]); return; }
    const acts = [];
    if (def(id).healAura) acts.push({ icon: 'glow', label: def(id).healAura.name, disabled: S.used.action, action: () => act(() => glow(id)) });
    if (rider()?.id === id && S.figs[mountId()]?.alive && S.figs[mountId()].tile === f.tile) acts.push({ icon: 'horse', label: S.mounted ? 'Pied à terre' : 'En selle', action: () => act(() => toggleMount()) });
    if (R.undo?.id === id) acts.push({ icon: 'back', label: 'Annuler le déplacement', action: () => act(() => undoMove(), { keepUndo: true }) });
    acts.push({ icon: 'end', label: 'Fin du tour', primary: true, pulse: S.used.move && S.used.action && S.used.attack, action: () => act(() => endTurn()) });
    ui.setActions(acts);
  }

  /** Objet à carte unique : coché dans l'éditeur, ou par défaut les objets de quête et les reliques */
  const uniqueItem = it => it.unique ?? ['quete', 'relique'].includes(it.type);
  // ------------------------------------------------------------------ API exposée aux scénarios
  /** Héros visés par un effet : active | here | all | id */
  const whoIds = who => { const a = active(); return who === 'all' ? heroes().map(h => h.id) : who === 'here' ? heroes().filter(h => S.figs[h.id].tile === S.figs[a].tile).map(h => h.id) : [who === 'active' || !who ? a : who].filter(id => S.figs[id]?.alive); };
  /** Valeur effective d'une stat (fiche + bonus du niveau) */
  const skillOf = (id, k) => { k = statKey(k); return (def(id)?.skills?.[k] ?? 30) + (S.statMods?.[id]?.[k] || 0); };
  /** Un héros tombe (combat, piège mortel…) */
  async function knockOut(hid, why = '') {
    const hf = S.figs[hid], h = def(hid); if (!hf?.alive) return;
    hf.alive = false; S.stats.ko++; S.ko.push(hid); S.cond[hid] = {};
    if (rider()?.id === hid) S.mounted = false;
    await engine.removeFigure(hid, { animate: true });
    ui.toast(`${h.name} tombe${why} ! Retour au hameau à la prochaine manche. <b>+1 glas</b>`, 3200);
    g.glas(1);
    if (L0.rules?.wounds) await inflictWound(hid);
    if (!heroes().length) await finish(false);
  }
  /** Carte Blessure : −10 à une stat tirée au sort (jamais deux fois la même), pour cette étape et la suivante */
  async function inflictWound(hid) {
    const h = def(hid), free = WOUND_STATS.filter(k => !(S.wounds[hid] || []).some(w => w.stat === k));
    if (!h || !free.length) return;
    const stat = free[Math.floor(Math.random() * free.length)];
    addWound(hid, stat, -10, true); hstat(hid, 'wounds');
    ui.floatText(engine.screenPos(hid), `−10 ${SKILL_NAMES[stat]}`, '#ff7a6a');
    refreshHUD(); save();
    const card = woundCard(stat); // carte physique B-01…B-05 (planche cards.html)
    await ui.cardPrompt({ item: card, mode: 'take', label: `Blessure · ${h.name}`, title: `Prenez une carte Blessure : −10 ${SKILL_NAMES[stat]}`,
      text: `<b>${h.name}</b> prend la carte <b>${card.code} · Blessure (${SKILL_NAMES[stat]})</b> et la pose devant lui : −10 ${SKILL_NAMES[stat]} pendant cette étape et toute l'étape suivante de la campagne.` });
  }
  const g = {
    flag: k => !!S.flags[k], set: (k, v = true) => { S.flags[k] = v; },
    // --- lecture de l'état (conditions de l'éditeur)
    activeId: () => active(), skillOf, hpOf: id => S.figs[id]?.hp ?? 0, maxHpOf: id => def(id)?.hp ?? 0, partySize: () => S.party.length, difficulty: () => S.difficulty, round: () => S.round, glasNow: () => S.glas,
    heroAt: (id, cells) => !!S.figs[id]?.alive && cells.includes(crOf(S.figs[id].tile)),
    isNight: () => S.tod === 'night', counterOf: k => S.counters[k] || 0,
    /** {héros} → nom du héros actif */
    fill: t => String(t ?? '').replace(/\{h[ée]ros\}|\{hero\}/gi, activeDef()?.name || 'vous'),
    // --- effets supplémentaires (éditeur)
    addCounter(k, n) { S.counters[k] = (S.counters[k] || 0) + n; },
    async damage(n, who, lethal) {
      for (const id of whoIds(who)) {
        const f = S.figs[id]; f.hp -= n; sfx.hit(); ui.floatText(engine.screenPos(id), `-${n} PV`, '#ff6a4a');
        if (f.hp <= 0) { if (lethal) await knockOut(id); else f.hp = 1; }
      }
      refreshHUD();
    },
    statBonus(k, n, who, duration) {
      k = statKey(k);
      for (const id of whoIds(who)) {
        if (duration === 'campaign') { // permanent : enregistré dans la campagne (sauf en test depuis l'éditeur)
          def(id).skills[k] = (def(id).skills[k] ?? 30) + n;
          if (!draft) { const p = heroProgress(campaign, id); p.skills[k] = (p.skills[k] || 0) + n; saveCampaign(campaign); }
        } else { S.statMods ||= {}; S.statMods[id] ||= {}; S.statMods[id][k] = (S.statMods[id][k] || 0) + n; }
        ui.floatText(engine.screenPos(id), `${n > 0 ? '+' : ''}${n} ${SKILL_NAMES[k] || k}`, n > 0 ? '#9fd0ff' : '#ff7a6a');
      }
      if (n > 0) sfx.magic(); refreshHUD();
    },
    dmgBonus(n, who, duration) {
      for (const id of whoIds(who)) {
        if (duration === 'campaign') { def(id).dmg = (def(id).dmg || 1) + n; if (!draft) { const p = heroProgress(campaign, id); p.dmg = (p.dmg || 0) + n; saveCampaign(campaign); } }
        else { S.dmgMods ||= {}; S.dmgMods[id] = (S.dmgMods[id] || 0) + n; }
        ui.floatText(engine.screenPos(id), `${n > 0 ? '+' : ''}${n} dégât${Math.abs(n) > 1 ? 's' : ''}`, '#ffb070');
      }
      sfx.magic(); refreshHUD();
    },
    setStatus(kind, who) {
      for (const id of whoIds(who)) {
        const c = S.cond[id] ||= {};
        if (kind === 'cure') { c.poison = false; c.stun = false; ui.floatText(engine.screenPos(id), 'Guéri', '#8fe07a'); }
        else { c[kind] = true; ui.floatText(engine.screenPos(id), kind === 'poison' ? 'Empoisonné' : 'Étourdi', '#ff9a6a'); }
      }
      refreshHUD();
    },
    addXp(n, who) { S.bonusXp ||= {}; for (const id of who === 'all' ? S.party : whoIds(who)) { S.bonusXp[id] = (S.bonusXp[id] || 0) + n; ui.floatText(engine.screenPos(id), `+${n} XP`, '#ffd36a'); } },
    async moveHeroesTo(place, who) {
      const k = map.placeKey[place]; if (!k) return;
      if (!revealed.has(k)) await reveal(k);
      for (const id of whoIds(who)) { const f = S.figs[id]; if (f.tile === k) continue; await engine.moveFigure(id, [f.tile, k], { follow: true }); f.tile = k; }
      await exploreTile(k); await revealAround(k); await flushSetup();
    },
    async despawn(id) { const f = S.figs[id]; if (!f?.alive) return; f.alive = false; await engine.removeFigure(id, { animate: true }); refreshHUD(); },
    addGlasMax(n) { S.glasMax = Math.max(S.glas + 1, S.glasMax + n); ui.toast(`Limite de glas : <b>${S.glasMax}</b>`, 2400); refreshHUD(); },
    async defeat() { await finish(false); },
    choose: o => ui.choose(o),
    has: k => (S.inv[k] || 0) > 0,
    /** Objet obtenu : la carte physique est prise dans la pioche d'objets */
    async give(k, n = 1) {
      const it = st.items[k]; if (!it) return;
      if (uniqueItem(it)) { // une seule carte physique : un 2e exemplaire (déjà possédé ou déjà utilisé) n'est pas pris
        if ((S.inv[k] || 0) > 0 || S.gone?.[k]) { await ui.cardPrompt({ item: it, mode: 'already' }); return; }
        n = 1;
      }
      S.inv[k] = (S.inv[k] || 0) + n; refreshHUD(); save(); await ui.cardPrompt({ item: it, mode: 'take', n });
    },
    /** Objet utilisé ou perdu : la carte est défaussée */
    async take(k) { if (!(S.inv[k] > 0)) return; S.inv[k]--; (S.gone ||= {})[k] = true; refreshHUD(); save(); await ui.cardPrompt({ item: st.items[k], mode: 'discard' }); },
    questActive: id => S.quests[id] === 'active',
    questDoneQ: id => S.quests[id] === 'done',
    questStart(id) { if (S.quests[id] || !st.quests[id]) return; S.quests[id] = 'active'; save(); },
    questDone(id) { if (S.quests[id] === 'done' || !st.quests[id]) return; S.quests[id] = 'done'; save(); },
    toast: (m, ms) => ui.toast(m, ms),
    narrate: o => dialogue.narrate(o),
    bell() { sfx.bell(); engine.shake?.(0.03); },
    night() { if (S.tod === 'night') return; S.tod = 'night'; engine.setTimeOfDay('night'); refreshHUD(); },
    enemiesAt: place => enemiesOn(map.placeKey[place]).length > 0,
    alive: id => !!S.figs[id]?.alive,
    inc: k => (S.counters[k] = (S.counters[k] || 0) + 1),
    /** Boosts : n>0 gain, n<0 perte. who = 'active' | 'all' | 'here' | id */
    boost(n, who = 'active') {
      const a = active(), ids = who === 'all' ? heroes().map(h => h.id) : who === 'here' ? heroes().filter(h => S.figs[h.id].tile === S.figs[a].tile).map(h => h.id) : [who === 'active' ? a : who];
      for (const id of ids) {
        const before = S.boost[id] ?? 0; S.boost[id] = Math.max(0, Math.min(boostMaxOf(id), before + n));
        if (S.boost[id] !== before) ui.floatText(engine.screenPos(id), `${n > 0 ? '+' : ''}${S.boost[id] - before} ✦`, n > 0 ? '#ffd36a' : '#ff7a6a');
      }
      if (n > 0) sfx.magic(); refreshHUD();
    },
    /** Test de stat : D100 ≤ stat + difficulté (+ modificateur). diff : facile | normal | difficile | heroique */
    async test(skill, label, mod = 0, diff = 'normal') {
      await tip('dice');
      skill = statKey(skill);
      const h = activeDef(), base = skillOf(h.id, skill), chance = testChance(base, diff, mod), dm = DIFFICULTIES[diff]?.mod ?? 0;
      S.stats.dice++;
      const parts = [`${SKILL_NAMES[skill] || skill} ${base} %`];
      if (dm) parts.push(`${DIFFICULTIES[diff].label} ${dm > 0 ? '+' : '−'}${Math.abs(dm)}`);
      if (mod) parts.push(`${mod > 0 ? '+' : '−'}${Math.abs(mod)}`);
      const r = await ui.rollD100({ chance, label: `${h.name} — ${label}`, detail: parts.join(' · '), color: h.color, boosts: S.boost[h.id] || 0, stat: skill });
      spendBoost(h.id, r.spent);
      return r.ok;
    },
    glas(n) {
      S.glas = Math.min(S.glasMax, Math.max(0, S.glas + n)); ui.setGlas?.(S.glas, S.glasMax, n);
      if (n > 0) g.bell();
      refreshHUD();
    },
    revealPlace: async id => { await reveal(map.placeKey[id]); await exploreTile(map.placeKey[id]); await flushSetup(); },
    async unlockZone(id) {
      if (S.unlocked.includes(id)) return; S.unlocked.push(id);
      const ks = new Set(); for (const k of revealed) for (const n of grid.neighbors(k)) if (!revealed.has(n) && tileOf(n).zone === id && !locked(n)) ks.add(n);
      await Promise.all([...ks].map((k, i) => sleep(i * DROP_GAP).then(() => reveal(k, { focus: i === 0 }))));
      await flushSetup();
    },
    async spawn(id) { await spawn(id); await flushSetup(); },
    async spawnWave(tag) { for (const c of st.cast) if (c.spawnOn === tag && inParty(c)) await spawn(c.id); await flushSetup(); },
    /** Soins : who = 'active' | 'here' | 'all' */
    heal(n, who = 'active') {
      const a = active(), ids = who === 'all' ? heroes().map(h => h.id) : who === 'here' ? heroes().filter(h => S.figs[h.id].tile === S.figs[a].tile).map(h => h.id) : [a];
      for (const id of ids) { const f = S.figs[id], mx = def(id).hp, b = f.hp; f.hp = Math.min(mx, f.hp + n); if (f.hp > b) ui.floatText(engine.screenPos(id), `+${f.hp - b} PV`, '#8fe07a'); if (S.cond[id]?.poison) { S.cond[id].poison = false; ui.toast(`${def(id).name} n'est plus empoisonné.`); } }
      refreshHUD();
    },
    async revealNearestPlace() {
      const from = grid.get(S.figs[active()].tile);
      const cand = st.places.map(p => map.placeKey[p.id]).filter(k => k && !revealed.has(k) && !locked(k)).sort((a, b) => { const A = grid.get(a), B = grid.get(b); return Math.hypot(A.x - from.x, A.z - from.z) - Math.hypot(B.x - from.x, B.z - from.z); });
      if (!cand.length) { ui.toast('Les traces ne mènent nulle part de nouveau.'); return; }
      ui.toast(`Les traces mènent à <b>${tileOf(cand[0]).name}</b>.`); await reveal(cand[0]); await flushSetup();
    },
    async restHere() {
      const k = S.figs[active()].tile;
      for (const h of heroes()) if (S.figs[h.id].tile === k) { S.figs[h.id].hp = h.hp; ui.floatText(engine.screenPos(h.id), 'PV max', '#8fe07a'); }
      g.boost(1, 'here'); sfx.success(); refreshHUD();
    },
    dialogue: (id, npc) => talkScript(id, npc),
    remember: (k, v = true) => { S.memoryOut[k] = v; },
    /** Réputation (cachée aux joueurs) : g.rep('gaspard', +1) ; g.repOf('gaspard') */
    rep: (npc, d) => { S.memoryOut['rep.' + npc] = (S.memoryOut['rep.' + npc] || 0) + d; },
    repOf: npc => (campaign.memory['rep.' + npc] || 0) + (S.memoryOut['rep.' + npc] || 0),
    memory: k => campaign.memory[k],
    async victory() { await finish(true); },
    // --- Acte I : tuiles retournées, terrains, PNJ qui marchent, Blessures
    onTerrain: t => tileOf(S.figs[active()]?.tile)?.terrain === t,
    inParty: id => S.party.includes(id),
    tileBlocked: cr => { const k = keyOf(cr); return !!k && blockedAt(k); },
    stopMove() { R.stopMove = true; },
    walkerForce(id, mode) { if (S.walk[id]) { S.walk[id].force = mode; save(); } },
    walkerAt: (id, cr) => !!S.figs[id]?.alive && S.figs[id].tile === keyOf(cr),
    walkerLeft: id => (S.walk[id] && isWalker(id) ? WPATH[id].length - 1 - S.walk[id].i : 99),
    hasWound: (id, stat) => (S.wounds[id] || []).some(w => !stat || w.stat === stat),
    async wound(who) { for (const id of whoIds(who)) await inflictWound(id); },
    async healWounds(who) {
      for (const id of whoIds(who)) {
        const ws = S.wounds[id] || []; if (!ws.length && !campaign.wounds?.[id]) continue;
        for (const w of ws) if (S.statMods?.[id]) S.statMods[id][w.stat] = (S.statMods[id][w.stat] || 0) - w.n;
        S.wounds[id] = [];
        if (!draft && campaign.wounds?.[id]) { delete campaign.wounds[id]; saveCampaign(campaign); }
        ui.floatText(engine.screenPos(id), 'Blessures guéries', '#8fe07a'); refreshHUD(); save();
        const stats = new Set([...ws.map(w => w.stat), ...(campaign.wounds?.[id] || []).map(w => w.stat)]);
        for (const st0 of stats) { const card = woundCard(st0); await ui.cardPrompt({ item: card, mode: 'discard', label: `Blessure guérie · ${def(id).name}`, title: 'Défaussez la carte Blessure', text: `${def(id).name} est guéri : remettez la carte <b>${card.code} · Blessure (${SKILL_NAMES[st0]})</b> dans la boîte.` }); }
      }
      sfx.magic(); refreshHUD(); save();
    },
    /** Retourne des tuiles : nouveau terrain et/ou case infranchissable ; consigne groupée pour la table */
    async flipTile(cells, terrain, blocked, label) {
      const ks = [...new Set(cells.map(keyOf).filter(Boolean))]; if (!ks.length) return;
      const items = [], anims = [];
      for (const k of ks) {
        const t = tileOf(k), f = (S.flips[k] ||= {});
        if (terrain && TERRAINS[terrain] && t.terrain !== terrain) { t.terrain = terrain; f.terrain = terrain; if (revealed.has(k)) engine.focusTile(k); anims.push(engine.setTileTerrain?.(k, terrain)); }
        f.blocked = !!blocked; if (label) f.label = label;
        if (revealed.has(k)) items.push({ icon: 'map', code: t.code, title: `Retournez la tuile ${t.code}${label ? ` (${label})` : ''}`, sub: `${TERRAINS[t.terrain].label}${blocked ? ' · infranchissable' : ''}` });
      }
      await Promise.all(anims);
      // un héros sur une case devenue infranchissable : vers la case libre la plus proche
      if (blocked && !crossOK()) for (const h of heroes()) {
        const hf = S.figs[h.id]; if (!ks.includes(hf.tile)) continue;
        const { dist } = bfs(grid, hf.tile, k => revealed.has(k), 6), to = [...dist].filter(([k]) => k !== hf.tile && !blockedAt(k)).sort((a, b) => a[1] - b[1])[0]?.[0];
        if (!to) continue;
        const ride = isRiding(h.id) ? mountId() : null;
        await Promise.all([engine.moveFigure(h.id, [hf.tile, to], { follow: false }), ride ? engine.moveFigure(ride, [hf.tile, to], { follow: false }) : null]);
        hf.tile = to; if (ride) S.figs[ride].tile = to;
        items.push({ portrait: { kind: h.kind, color: h.color }, title: `Déplacez ${h.name} sur ${tileOf(to).code}`, sub: 'Sa case est devenue infranchissable.', code: tileOf(to).code });
      }
      save();
      if (items.length && !S.ended) {
        if (settings.setup) { engine.showCodes?.(ks, true); await ui.setupPrompt({ title: ks.length > 1 ? 'Retournez les tuiles' : 'Retournez la tuile', items }); engine.showCodes?.(ks, false); }
        else ui.toast(items.map(i => i.title).join('<br>'), 6000);
      }
    },
  };
  for (const [name, fn] of Object.entries(st.helpers || {})) g[name] = (...a) => fn(g, ...a);
  // ------------------------------------------------------------------ conseils du tutoriel (une fois chacun)
  const TIPS = {
    setup: ['map', 'Mettre en place la table', 'L\'app joue le maître du jeu : à chaque découverte, elle vous dit quelles <b>tuiles</b> poser (avec un plan), puis quels <b>jetons</b> et quelles <b>figurines</b> placer. Faites-le sur la table, puis touchez « C\'est fait ».'],
    turn: ['move', 'Votre tour', 'Chaque héros a <b>1 déplacement</b> (cases dorées, 2 cases), <b>1 action</b> (lieu, PNJ ou talent) et <b>1 attaque</b>, dans l\'ordre que vous voulez. Touchez une case dorée pour bouger : l\'app demande confirmation. Bougez votre vraie figurine en même temps.'],
    explore: ['eye', 'Explorer', 'Une nouvelle tuile ne montre que son illustration. Ce qu\'elle contient (lieu, personnages, monstres) n\'apparaît que lorsqu\'un héros y entre.'],
    npc: ['person', 'Parler', 'Touchez un PNJ (socle doré) pour lui parler : cela utilise l\'action du tour. Écoutez bien… et <b>prenez des notes sur papier</b> : certains PNJ vous interrogeront plus tard.'],
    place: ['place', 'Interagir avec un lieu', 'Un <b>point d\'intérêt</b> (médaillon sur la case) marque ce qu\'on peut faire ici : touchez-le pour tout voir. Vous pouvez tout faire en une seule action. S\'il est sur une case voisine, le héros s\'y rend d\'abord (déplacement). Quand il n\'y a plus rien à faire, le jeton disparaît.'],
    enemy: ['attack', 'Combat', 'Un monstre ! Touchez-le pour l\'attaquer (l\'attaque du tour, séparée de l\'action). Portée : même case ou case voisine (2 pour Ysolde). Traverser sa case sans s\'arrêter provoque une <b>embuscade</b>.'],
    dice: ['dice', 'Les dés', 'Lancez <b>deux d10</b> : celui des dizaines et celui des unités (00 + 0 = 100). Saisissez le résultat : réussite s\'il est <b>inférieur ou égal</b> à la chance affichée. Avant de lancer, dépensez des <b>boosts</b> ✦ : +10 % chacun. Vous en regagnez 1 par manche.'],
    dark: ['skull', 'Les Ténèbres', 'Après les héros, chaque type de monstre tire une <b>carte d\'action</b> (initiative, déplacement, attaque…). Certaines cartes peuvent ne rien faire si vous êtes loin ! Puis la cloche sonne : <b>+1 glas</b>. Au dernier glas, c\'est perdu.'],
    end: ['end', 'Fin du tour', 'Déplacement, action et attaque utilisés : touchez <b>Fin du tour</b> pour passer au héros suivant.'],
  };
  async function tip(id) {
    if (!settings.tips || !st.tutorial) return;
    S.tipsSeen ||= [];
    if (S.tipsSeen.includes(id)) return;
    S.tipsSeen.push(id); save();
    const [ic3, title, text] = TIPS[id];
    if (await ui.tip({ title, text, icon: ic3 })) settings.set({ tips: false });
  }
  function spendBoost(id, n) { if (!n) return; S.boost[id] = Math.max(0, (S.boost[id] || 0) - n); S.stats.boosts += n; refreshHUD(); }

  // ------------------------------------------------------------------ manches & tours
  async function startRound() {
    S.round++; ui.round = S.round;
    for (const id of S.ko) { const f = S.figs[id]; Object.assign(f, { alive: true, hp: def(id).hp, tile: map.start }); await engine.addFigure(figData(id), map.start, { spawn: true }); ui.toast(`${def(id).name} revient au hameau.`); }
    S.ko = [];
    if (S.round > 1) for (const h of heroes()) S.boost[h.id] = Math.min(boostMaxOf(h.id), (S.boost[h.id] || 0) + st.boost.perRound);
    const ids = heroes().map(h => h.id);
    if (S.turnMode === 'deck') { S.order = shuffle([...ids, 'dark']); } else S.order = [...ids, 'dark'];
    S.turn = 0;
    await ui.turnBanner({ title: `Manche ${S.round}`, subtitle: `${SEASONS[L0.season] ? SEASONS[L0.season] + ' · ' : ''}Glas ${S.glas} / ${S.glasMax}${S.round > 1 ? ` · +${st.boost.perRound} boost par héros` : ''}${S.turnMode === 'deck' ? ' · ordre tiré au sort' : ''}`, color: '#c9a45c' });
    await nextTurn();
  }
  async function nextTurn() {
    while (S.turn < S.order.length) {
      const o = S.order[S.turn];
      if (o === 'dark') { await darkPhase(); if (S.ended) return; S.turn++; continue; }
      if (S.figs[o]?.alive) return startHeroTurn(o);
      S.turn++;
    }
    return startRound();
  }
  async function startHeroTurn(id) {
    S.used = { move: false, action: false, attack: false }; save();
    const h = def(id);
    engine.setRingColor?.(parseInt(h.color.slice(1), 16));
    select(id); engine.focusFigure(id);
    await ui.turnBanner({ title: `Au tour de ${h.name}`, subtitle: `${h.role} · déplacement ${moveOf(id)} · action · attaque`, color: h.color, kind: h.kind });
    const c = S.cond[id] ||= {};
    if (h.regen) { const f = S.figs[id]; if (f.hp < h.hp) { const b = f.hp; f.hp = Math.min(h.hp, f.hp + h.regen); ui.floatText(engine.screenPos(id), `+${f.hp - b} PV`, '#8fe07a'); } }
    if (c.poison) { const f = S.figs[id]; if (f.hp > 1) { f.hp--; ui.floatText(engine.screenPos(id), '-1 poison', '#9be07a'); } ui.toast(`${h.name} souffre du poison (−1 PV). Un soin le guérit.`, 2600); }
    if (c.stun) { c.stun = false; S.used.attack = true; ui.toast(`${h.name} est étourdi : pas d'attaque ce tour.`, 2600); }
    await runTerrainRules('turnStart', S.figs[id].tile, id); // règles de terrain (froid, eau…)
    if (S.ended) return;
    if (!S.figs[id]?.alive) { S.turn++; return nextTurn(); }
    refreshHUD();
    await tip('turn');
    if (Object.keys(S.figs).some(i => def(i).team === 'npc' && S.figs[i].alive)) await tip('npc');
  }
  async function endTurn() { R.undo = null; engine.highlight([], []); S.turn++; await nextTurn(); return false; }
  async function darkPhase() {
    engine.setSelected(null); engine.highlight([], []); refreshHUD();
    await tip('dark');
    await ui.turnBanner({ title: 'Les Ténèbres', subtitle: 'Les ennemis agissent · la cloche sonne', color: '#8a1c1c', dark: true });
    await walkPhase(); if (S.ended) return; // les PNJ qui marchent avancent avant les monstres
    await prowlPhase(); // les rôdeurs cachés près des héros sortent de la brume
    S.decks ||= {};
    const kinds = [...new Set(enemies().map(e => def(e.id).kind))];
    const plays = kinds.map(kind => { const group = enemies().filter(e => def(e.id).kind === kind); const d0 = def(group[0].id); return { kind, group, d0, card: drawMonster(S.decks, kind) }; }).sort((a, b) => a.card.init - b.card.init);
    if (plays.length) await ui.monsterCards(plays.map(p => ({ kind: p.d0.kind, color: p.d0.color, title: `${p.d0.name}${p.group.length > 1 ? ` ×${p.group.length}` : ''}`, card: p.card, lines: cardLines(p.card) })));
    for (const p of plays) {
      engine.focusFigure(p.group[0].id, { soft: true });
      await ui.monsterCard({ title: `${p.d0.name} · initiative ${p.card.init}`, card: p.card.name, desc: describeCard(p.card) });
      for (const en of p.group) { if (S.ended) return; if (S.figs[en.id]?.alive) await enemyAct(en.id, p.card); }
    }
    if (S.ended) return;
    const before = S.glas, extra = st.bossExtraGlas && S.figs[st.bossExtraGlas]?.alive ? 1 : 0;
    g.glas(1 + extra);
    ui.toast(`La cloche sonne : <b>glas ${S.glas}/${S.glasMax}</b>`, 2400);
    await sleep(800);
    for (let n = before + 1; n <= S.glas; n++) if (st.glasEvents?.[n]) await st.glasEvents[n](g);
    if (S.glasMax - S.glas === 2) ui.toast('⚠ Plus que <b>2 glas</b> !', 3000);
    if (S.glas >= S.glasMax) { if (st.onLastGlas) await st.onLastGlas(g); return finish(false); } // « au dernier glas » peut encore donner la victoire
    save();
  }

  // ------------------------------------------------------------------ portée & déplacement
  function computeReach() {
    R.reach.clear();
    const id = active(), f = S.figs[id]; if (!f?.alive || S.used.move) return;
    const { dist } = bfs(grid, f.tile, heroPass, moveOf(id));
    for (const [k, d] of dist) if (d > 0) R.reach.set(k, d);
  }
  function select(id) { engine.setSelected(id); computeReach(); engine.highlight([...R.reach.keys()], []); }
  /** Cases où un héros peut aller : révélées et franchissables (ou « traverser » actif) */
  function heroPass(k) { return revealed.has(k) && (!blockedAt(k) || crossOK()); }
  const pathFor = (from, to, max = 12) => bfs(grid, from, heroPass, max).pathTo(to);

  async function revealAround(k) {
    const ks = grid.neighbors(k).filter(n => !revealed.has(n) && !locked(n));
    await Promise.all(ks.map((n, i) => sleep(i * DROP_GAP).then(() => reveal(n, { focus: false }))));
  }
  async function reveal(key, { focus = true } = {}) {
    if (revealed.has(key)) return;
    revealed.add(key); sfx.reveal();
    R.setupTiles.push(key);
    await engine.revealTile(key, { focus });
    save();
  }
  /** Entrer dans une case pour la 1re fois : son contenu (lieu, PNJ, monstres, jeton) apparaît */
  async function exploreTile(key) {
    if (explored.has(key)) return false;
    if (!revealed.has(key)) await reveal(key, { focus: false });
    explored.add(key);
    const t = tileOf(key), pl = t.place, site = siteOf(key);
    engine.setExplored?.(key, true);
    if (poiWanted(key)) { engine.setPoi?.(key, true); R.poiShown.add(key); R.setupTokens.push(key); }
    for (const c of st.cast) if (!c.spawnOn && !S.figs[c.id] && inParty(c) && (c.cell ? keyOf(c.cell) === key : pl && c.place === pl)) await spawn(c.id);
    if (site?.desc && !site.minor) ui.toast(`<b>${site.name}</b> — ${site.desc}${R.poiShown.has(key) ? '<br><small>Touchez le point d\'intérêt pour interagir.</small>' : ''}`, 4500);
    else if (t.desc || site?.desc) ui.toast(`<b>${t.name}</b>${t.desc ? ` — ${t.desc}` : ''}${site?.minor ? `<br>${site.name} : ${site.desc || ''}` : ''}`, 4500);
    if (isEnc(key) && !S.encDone[key]) await drawEncounter(key);
    if (pl && st.onReveal?.[pl]) await st.onReveal[pl](g);
    save(); return true;
  }
  const teaserOf = k => { const t = tileOf(k), pd = t.place && placeDef(t.place); return pd?.teaser || t.teaser || TERRAINS[t.terrain].teaser || ''; };
  /** Tuile marquée « Rencontre » : l'appli tire une carte du paquet de la saison (la même carte physique est piochée) */
  async function drawEncounter(key) {
    const deck = st.encounters, cards = deck.cards.filter(c => !S.encUsed.includes(c.id));
    const ok = cards.filter(c => !c.condF || c.condF(g)), pool = ok.length ? ok : cards.length ? cards : deck.cards;
    const card = pool[Math.floor(Math.random() * pool.length)];
    S.encDone[key] = true; S.encUsed.push(card.id); save();
    const item = { name: card.title, type: 'rencontre', typeLabel: deck.name || 'Rencontre', effect: card.text, code: card.code, art: card.art, icon: card.icon || 'rune' };
    await ui.cardPrompt({ item, mode: 'take', title: deck.name || 'Rencontre', text: `Piochez la carte <b>${card.code}</b> du paquet « ${deck.name || 'Rencontres'} » et lisez-la à voix haute.`, label: 'Lu' });
    await card.run(g);
    if (card.keep) { ui.toast(`Gardez la carte <b>${card.code}</b> devant vous.`, 3000); } else ui.toast(`Défaussez la carte <b>${card.code}</b>.`, 2600);
    refreshHUD();
  }
  async function spawn(id) {
    const c = def(id), key = map.placeKey[c.place]; if (S.figs[id] || !inParty(c)) return;
    if (isWalker(id)) { S.figs[id] = { tile: WPATH[id][0], hp: scaledHp(c), alive: true }; S.walk[id] = { i: 0, shown: false }; await syncWalkers(); return; }
    const k0 = c.cell ? keyOf(c.cell) : key;
    S.figs[id] = { tile: k0, hp: scaledHp(c), alive: true };
    if (!revealed.has(k0)) await reveal(k0, { focus: false });
    R.setupFigs.push(id);
    await engine.addFigure(figData(id), k0, { spawn: true });
  }
  /** Rôdeurs (cast.prowl = N cases) : un monstre encore caché sur une tuile révélée sort de la brume
   *  au tour des Ténèbres si un héros est à N cases ou moins ; il agit aussitôt. */
  async function prowlPhase() {
    const out = [];
    for (const c of st.cast) {
      if (!c.prowl || c.spawnOn || S.figs[c.id] || !inParty(c)) continue;
      const k = c.cell ? keyOf(c.cell) : map.placeKey[c.place]; if (!k || !revealed.has(k) || explored.has(k)) continue;
      const n = c.prowl === true ? 1 : +c.prowl || 1;
      const near = bfs(grid, k, x => revealed.has(x) && !blockedAt(x), n).dist;
      if (heroes().some(h => near.has(S.figs[h.id].tile))) out.push(c.id);
    }
    if (!out.length) return;
    for (const id of out) await spawn(id);
    ui.toast(`<b>Quelque chose sort de la brume !</b> ${out.map(dispName).join(', ')}`, 3600);
    await flushSetup();
  }
  /** Consignes de mise en place pour la table physique, regroupées par moment */
  async function flushSetup() {
    const tiles = R.setupTiles.splice(0), figs = R.setupFigs.splice(0), tokens = R.setupTokens.splice(0);
    if (!settings.setup || S.ended) return;
    if (tiles.length || figs.length) await tip('setup');
    if (tiles.length && S.round >= 1) await tip('explore');
    if (tiles.length) {
      engine.highlight([], tiles); engine.focusTile(tiles[0]);
      const heroTiles = new Set(heroes().map(h => S.figs[h.id].tile)), isNew = new Set(tiles);
      const mapView = { type: grid.type, cells: [...revealed].map(k => { const c = grid.get(k), t = tileOf(k), pd = t.place && placeDef(t.place);
        return { x: c.x, z: c.z, w: grid.w, h: grid.h, code: t.code, color: TERRAINS[t.terrain].tint, isNew: isNew.has(k), hero: heroTiles.has(k), place: pd && explored.has(k) ? pd.name.split(' ').slice(-1)[0] : '' }; }) };
      engine.showCodes?.(tiles, true);
      await ui.setupPrompt({ title: tiles.length > 1 ? `Placez ${tiles.length} tuiles` : 'Placez la tuile', mapView, note: 'Posez chaque tuile en surbrillance contre les tuiles déjà sur la table, comme sur le plan (et sur le plateau à l\'écran).',
        items: tiles.map(k => { const t = tileOf(k); return { icon: 'map', code: t.code, title: `${TERRAINS[t.terrain].label}${S.flips[k]?.label ? ` (${S.flips[k].label})` : ''}${blockedAt(k) ? ' · infranchissable' : ''}`, sub: teaserOf(k) }; }) });
      engine.showCodes?.(tiles, false);
    }
    if (tokens.length || figs.length) {
      const items = [
        ...tokens.map(k => { const t = tileOf(k), pd = siteOf(k); if (!pd) return { icon: ENC_POI.icon, title: `Jeton Rencontre${st.encounters?.name ? ` (${st.encounters.name})` : ''}`, sub: `Posez-le sur ${t.code} : on y piochera une carte`, code: t.code }; return { icon: pd.poi?.icon || pd.icon || 'place', title: `Jeton d'intérêt : ${pd.name}`, sub: `Posez-le sur ${t.code}`, code: t.code }; }),
        ...figs.map(id => { const d = def(id); return { portrait: { kind: d.kind, color: d.color }, title: figTitle(id), sub: `${d.team === 'npc' ? 'PNJ' : d.team === 'boss' ? 'Boss' : d.team === 'enemy' ? `Monstre · ${S.figs[id]?.hp} PV` : d.role || ''} — sur ${tileOf(S.figs[id].tile).code}`, code: d.team === 'enemy' ? `n°${figNo[id] || 1}` : '' }; }),
      ];
      engine.focusFigure(figs[0] || '', { soft: true }); if (!figs.length && tokens[0]) engine.focusTile(tokens[0]);
      await ui.setupPrompt({ title: figs.length ? 'Placez les figurines' : 'Placez le jeton', items });
    }
    if (tiles.length && active()) select(active());
  }
  /** Déplacement case par case : chaque pas révèle les cases voisines ; traverser une case ennemie = embuscade */
  async function moveHero(id, path) {
    if (!path || path.length < 2) return;
    engine.highlight([], []);
    const f = S.figs[id], last = path.length - 1;
    const ride = isRiding(id), mid = mountId();
    R.stopMove = false;
    for (let i = 1; i <= last; i++) {
      if (blockedAt(path[i]) && !crossOK()) { ui.toast(`<b>Infranchissable</b>${tileLabel(path[i]) ? ` — ${tileLabel(path[i])}` : ''} : ${def(id).name} s'arrête.`); break; } // tuile retournée en chemin
      await runTerrainRules('leave', path[i - 1], id); if (!f.alive || S.ended) return;
      if (R.stopMove) break;
      await Promise.all([engine.moveFigure(id, [path[i - 1], path[i]], { follow: true }), ride ? engine.moveFigure(mid, [path[i - 1], path[i]], { follow: false }) : null]);
      f.tile = path[i]; if (ride) S.figs[mid].tile = path[i];
      sfx.step();
      await exploreTile(path[i]);
      await revealAround(path[i]); await syncWalkers(); await flushSetup();
      await runTerrainRules('enter', path[i], id); if (!f.alive || S.ended) return;
      if (R.stopMove) { if (i < last) ui.toast(`${def(id).name} s'arrête ici.`, 2600); break; }
      if (i < last && enemiesOn(path[i]).length) { await ambush(id, path[i]); if (!f.alive) return; }
    }
    R.stopMove = false;
    const pd = siteOf(f.tile);
    if (pd && !pd.minor && st.onEnter?.[pd.id]) await st.onEnter[pd.id](g, id);
  }
  // ------------------------------------------------------------------ règles de terrain (saisons)
  /** when = enter | turnStart | leave ; une règle vise un terrain et/ou des cases (les deux doivent correspondre) */
  async function runTerrainRules(when, k, hid) {
    const rules = L0.terrainRules; if (!rules?.length || !k) return;
    const cr = crOf(k), terr = tileOf(k)?.terrain;
    for (const r of rules) {
      if (r.when !== when || (r.terrain && r.terrain !== terr)) continue;
      const cs = parseCells(r.cells); if (cs.length && !cs.includes(cr)) continue;
      if (r.cond?.type && !evalCond(r.cond, g)) continue;
      await runEffects(r.effects, g);
      if (!S.figs[hid]?.alive || S.ended) return;
    }
  }
  // ------------------------------------------------------------------ PNJ qui marchent (escorte)
  /** Figurine d'un marcheur posée si sa case est révélée ; « hidden » : seulement une fois sa case explorée ou un héros à côté */
  async function syncWalkers({ silent = false } = {}) {
    for (const [id, w] of Object.entries(S.walk)) {
      const f = S.figs[id], c = def(id); if (!f?.alive || !c) continue;
      const near = () => heroes().some(h => { const t = S.figs[h.id].tile; return t === f.tile || grid.neighbors(t).includes(f.tile); });
      const want = revealed.has(f.tile) && (!c.walk?.hidden || w.shown || explored.has(f.tile) || near());
      if (want === !!w.shown) continue;
      w.shown = want;
      if (want) { await engine.addFigure(figData(id), f.tile, { spawn: true }); if (!silent) R.setupFigs.push(id); }
      else { await engine.removeFigure(id, { animate: false }); if (!silent) ui.toast(`${c.name} s'éloigne hors de vue : <b>retirez sa figurine</b>.`, 5000); }
    }
  }
  /** Début des Ténèbres : chaque marcheur dont la condition est vraie avance de « steps » cases */
  async function walkPhase() {
    const moved = [];
    for (const [id, w] of Object.entries(S.walk)) {
      const f = S.figs[id], c = def(id), path = WPATH[id]; if (!f?.alive || !c?.walk || !isWalker(id) || w.i >= path.length - 1) continue;
      if (!(w.force === 'go' || (w.force !== 'stop' && evalCond(c.walk.cond, g)))) continue;
      const from = f.tile, was = !!w.shown;
      for (let n = Math.max(1, +c.walk.steps || 1); n > 0 && w.i < path.length - 1; n--) {
        const a = f.tile, b = path[w.i + 1]; w.i++; f.tile = b;
        if (w.shown && revealed.has(b)) { engine.focusFigure(id, { soft: true }); await engine.moveFigure(id, [a, b], { follow: false }); }
        if (c.walk.onStep?.length) await runEffects(c.walk.onStep, g);
        if (w.i === path.length - 1) { w.done = true; if (c.walk.onArrive?.length) await runEffects(c.walk.onArrive, g); }
        if (S.ended || !f.alive) break;
      }
      save(); if (S.ended) return;
      moved.push({ id, from, was });
    }
    if (!moved.length) return;
    await syncWalkers();
    const vis = moved.filter(m => S.figs[m.id]?.alive && S.walk[m.id].shown && S.figs[m.id].tile !== m.from);
    for (const m of vis) { const last = WPATH[m.id].at(-1), to = tileOf(S.figs[m.id].tile).code; ui.toast(`${dispName(m.id)} avance vers <b>${revealed.has(last) ? siteOf(last)?.name || tileOf(last).name : 'l\'inconnu'}</b>${settings.setup ? '' : ` : déplacez sa figurine sur <b>${to}</b>`}.`, 3000); }
    const onTable = vis.filter(m => m.was && !R.setupFigs.includes(m.id)); // déjà sur la table : à déplacer
    if (onTable.length && settings.setup) await ui.setupPrompt({ title: onTable.length > 1 ? 'Déplacez les figurines' : 'Déplacez la figurine',
      items: onTable.map(m => { const d = def(m.id), t = tileOf(S.figs[m.id].tile); return { portrait: { kind: d.kind, color: d.color }, title: `Déplacez ${figTitle(m.id)} sur ${t.code}`, sub: explored.has(t.key) ? siteOf(t.key)?.name || t.name : TERRAINS[t.terrain].label, code: t.code }; }) });
    await flushSetup(); save();
  }
  // ------------------------------------------------------------------ annuler un déplacement
  // Seulement si rien n'a changé à part la position : chemin déjà exploré, aucune tuile révélée,
  // aucune embuscade, aucun jet de dés, aucun effet de lieu (drapeaux, objets, quêtes…).
  const stateSig = () => JSON.stringify({ ...S, figs: undefined, used: undefined, savedAt: undefined, revealed: undefined, explored: undefined, tipsSeen: undefined }) + revealed.size + '/' + explored.size;
  function undoSnapshot(id, path) {
    const ride = isRiding(id) ? mountId() : null;
    return { id, path: [...path], ride, turn: S.turn, round: S.round, known: path.slice(1).every(k => explored.has(k)), safe: !path.slice(1, -1).some(k => enemiesOn(k).length), sig: stateSig(),
      figs: JSON.stringify(Object.entries(S.figs).filter(([fid]) => fid !== id && fid !== ride)) };
  }
  function undoAllowed(b) {
    const f = S.figs[b.id];
    return b.known && b.safe && f?.alive && f.tile === b.path.at(-1) && S.turn === b.turn && S.round === b.round && !S.ended && stateSig() === b.sig
      && JSON.stringify(Object.entries(S.figs).filter(([fid]) => fid !== b.id && fid !== b.ride)) === b.figs;
  }
  async function undoMove() {
    const u = R.undo; R.undo = null;
    if (!u || active() !== u.id || !undoAllowed(u)) { ui.toast('Ce déplacement ne peut plus être annulé.'); return; }
    const back = [...u.path].reverse(), f = S.figs[u.id];
    engine.highlight([], []);
    await Promise.all([engine.moveFigure(u.id, back, { follow: true }), u.ride ? engine.moveFigure(u.ride, back, { follow: false }) : null]);
    f.tile = u.path[0]; if (u.ride) S.figs[u.ride].tile = u.path[0];
    S.used.move = false;
    ui.toast(`Déplacement annulé : remettez ${def(u.id).name} sur <b>${tileOf(u.path[0]).code}</b>.`, 3200);
  }
  async function ambush(heroId, k) {
    const foes = enemiesOn(k).map(e => def(e.id)).sort((a, b) => b.atk - a.atk), e = foes[0];
    ui.toast(`<b>Embuscade !</b> ${e.name} frappe au passage.`, 2200);
    const dg = def(heroId).dodge;
    if (dg) {
      if (await g.test(dg.stat || 'agilite', 'Esquiver l\'embuscade', 0, dg.diff || 'normal')) { ui.floatText(engine.screenPos(heroId), 'Esquive', '#8fe07a'); return; }
    }
    await enemyStrike(enemiesOn(k).find(x => def(x.id) === e).id, heroId, true);
  }

  // ------------------------------------------------------------------ actions
  async function interactPlace() {
    if (S.used.action) { ui.toast('Action déjà utilisée ce tour.'); return; }
    const k = S.figs[active()].tile, pd = siteOf(k);
    const n = await ui.locationPanel({
      title: pd.name, desc: pd.desc, hero: activeDef(), icon: tileOf(k).poiDef?.icon || 'place',
      list: () => placeActivities(k),
      run: async a => { await a.run(g); if (a.once) S.done.push(a.id); save(); },
    });
    if (n > 0) S.used.action = true;
  }
  async function glow(id) {
    const k = S.figs[id].tile, ha = def(id).healAura, here = heroes().filter(h => S.figs[h.id].tile === k && (ha.self || h.id !== id));
    sfx.magic(); engine.animate?.(id, 'cast');
    for (const h of here) { const f = S.figs[h.id]; const before = f.hp; f.hp = Math.min(h.hp, f.hp + ha.heal); if (f.hp > before) ui.floatText(engine.screenPos(h.id), `+${f.hp - before}`, '#8fe07a'); }
    S.used.action = true; refreshHUD();
  }
  async function toggleMount() {
    S.mounted = !S.mounted;
    const r = rider(); if (!r) return;
    ui.toast(S.mounted ? `${r.name} monte en selle : <b>déplacement ${moveOf(r.id)}</b>.` : `${r.name} met pied à terre.`);
    await engine.bump(mountId(), null);
  }
  function useItem(item) {
    const it = st.items[item];
    if (it.use) { // effets définis dans l'éditeur
      if (it.useCond && !evalCond(it.useCond, g)) { ui.toast(`<b>${it.name}</b> — ${it.useNeed || 'pas maintenant.'}`); return; }
      return act(async () => { await it.use(g); if (it.consume !== false) await g.take(item); save(); });
    }
    if (item !== 'herbes') { ui.toast(`<b>${it.name}</b> — ${it.desc}`, 3200); return; }
    const id = active(), f = S.figs[id], h = def(id);
    if (!f?.alive || f.hp >= h.hp) { ui.toast(`${h.name} n'a pas besoin de soins.`); return; }
    act(() => g.take('herbes')); f.hp = Math.min(h.hp, f.hp + 3); ui.floatText(engine.screenPos(id), '+3', '#8fe07a'); sfx.magic(); refreshHUD(); save();
  }

  // ------------------------------------------------------------------ combat (provisoire : un jet D100)
  const distTo = (from, to, max) => bfs(grid, from, k => revealed.has(k), max).dist.get(to);
  /** riposte = contre-attaque gratuite (maladresse d'un monstre) : n'utilise pas l'attaque du tour */
  async function attack(heroId, enemyId, { riposte = false } = {}) {
    await tip('dice');
    const h = def(heroId), e = def(enemyId), ef = S.figs[enemyId];
    S.stats.dice++;
    const chance = Math.max(5, Math.min(95, skillOf(heroId, 'combat') - e.def));
    const r = await ui.rollD100({ chance, label: `${h.name} ${riposte ? 'riposte contre' : 'attaque'} ${dispName(enemyId)}`, detail: `${h.combatName} ${skillOf(heroId, 'combat')} % − défense ${e.def} %`, color: h.color, boosts: S.boost[heroId] || 0, stat: 'combat' });
    spendBoost(heroId, r.spent);
    if (h.range > 1 && S.figs[heroId].tile !== ef.tile) { sfx.magic(); engine.animate?.(heroId, 'cast'); await sleep(500); } else await engine.bump(heroId, enemyId);
    if (!riposte) S.used.attack = true;
    if (!r.ok) {
      ui.floatText(engine.screenPos(enemyId), r.fumble ? 'Maladresse !' : 'Raté', '#cfc6b0');
      // maladresse : le monstre riposte aussitôt (1 PV, sans jet)
      if (r.fumble && S.figs[heroId]?.alive) {
        await sleep(350); await engine.bump(enemyId, heroId);
        const hf = S.figs[heroId]; hf.hp -= 1; sfx.hit(); ui.floatText(engine.screenPos(heroId), '-1', '#ff6a4a');
        ui.toast(`<b>Maladresse !</b> ${dispName(enemyId)} profite de l'ouverture et riposte : <b>${h.name} −1 PV</b>.`, 3200);
        refreshHUD(); if (hf.hp <= 0) await knockOut(heroId);
      }
      return;
    }
    // dégâts = base + 1 par tranche de 20 sous la chance (marge de réussite), ×2 sur critique
    const bonus = Math.max(0, Math.floor((r.chance - r.roll) / 20));
    let dmg = (h.dmg + (S.dmgMods?.[heroId] || 0) + bonus) * (r.crit ? 2 : 1); if (e.undead && g.has('eau')) dmg++;
    if (ef.shield) { const blocked = Math.min(ef.shield, dmg); dmg -= blocked; ui.floatText(engine.screenPos(enemyId), `Bouclier −${blocked}`, '#9ccbff'); await sleep(300); }
    if (dmg <= 0) return;
    sfx.hit(); ef.hp -= dmg; ui.floatText(engine.screenPos(enemyId), `-${dmg}${r.crit ? ' !' : ''}`, '#ff6a4a');
    if (r.crit) hstat(heroId, 'crits');
    if (ef.hp <= 0) { ef.alive = false; S.stats.kills++; hstat(heroId, 'kills'); await engine.removeFigure(enemyId, { animate: true }); await st.onDefeat?.[enemyId]?.(g); }
  }
  async function enemyAct(eid, card = {}) {
    const ef = S.figs[eid], ed = def(eid); if (!ef.alive) return;
    ef.shield = card.shield || 0;
    if (card.shield) ui.floatText(engine.screenPos(eid), `Bouclier ${card.shield}`, '#9ccbff');
    if (card.heal) { const mx = scaledHp(ed); if (ef.hp < mx) { ef.hp = Math.min(mx, ef.hp + card.heal); ui.floatText(engine.screenPos(eid), `+${card.heal}`, '#8fe07a'); } }
    if (card.glas) g.glas(card.glas);
    const steps = ed.static ? 0 : card.move || 0, range = card.atk ? (card.atk.range ?? 0) : 0;
    // les monstres ne traversent pas les cases infranchissables (la portée d'attaque, elle, passe au-dessus)
    const { dist, pathTo } = bfs(grid, ef.tile, k => revealed.has(k) && !blockedAt(k), 4 + steps);
    // IA : parmi les héros atteignables ce tour (déplacement + portée), viser le plus blessé (achever),
    // sinon le plus proche. Une carte peut forcer « target: 'nearest' ».
    const cands = heroes().map(h => { const t = S.figs[h.id].tile, d = dist.get(t); return { id: h.id, d: d ?? distTo(ef.tile, t, 4 + steps + range), hp: S.figs[h.id].hp, cut: d == null }; }).filter(x => x.d != null);
    const nearest = cands.slice().sort((a, b) => a.d - b.d || a.hp - b.hp)[0];
    const inReach = cands.filter(x => x.d <= steps + range).sort((a, b) => a.hp - b.hp || a.d - b.d);
    let best = card.target === 'nearest' ? nearest : inReach[0] || nearest;
    if (!best || best.d > 3 + steps) return; // trop loin : ne réagit pas
    best = { ...best };
    if (steps && best.d > range) {
      // héros hors d'atteinte à pied (case infranchissable) : s'approcher au plus près
      const near = () => { const tg = S.figs[best.id].tile; let o = null; for (const [k, d] of dist) { if (d > steps) continue; const r = distTo(k, tg, 4 + steps + range); if (r != null && (!o || r < o.r || (r === o.r && d < o.d))) o = { k, d, r }; } return o; };
      const o = best.cut ? near() : null;
      const p = best.cut ? (o ? pathTo(o.k) : [ef.tile]) : pathTo(S.figs[best.id].tile);
      let n = best.cut ? p.length - 1 : Math.min(steps, best.d - range);
      // garde (cast.guard = N) : ne s'éloigne pas à plus de N cases de son lieu
      const homeK = ed.cell ? keyOf(ed.cell) : map.placeKey[ed.place];
      if (ed.guard != null && homeK) {
        const home = bfs(grid, homeK, () => true, 12).dist;
        while (n > 0 && (home.get(p[n]) ?? 99) > ed.guard) n--;
      }
      if (n > 0) { await engine.moveFigure(eid, p.slice(0, n + 1), { follow: false }); ef.tile = p[n]; best.d = best.cut ? distTo(ef.tile, S.figs[best.id].tile, 4 + steps + range) ?? 99 : best.d - n; }
    }
    if (!card.atk || best.d > range) { if (card.atk) ui.floatText(engine.screenPos(eid), 'Hors de portée', '#cfc6b0'); return; }
    // zone : tous les héros à portée (portée 0 = ceux de la case)
    const targets = card.atk.aoe ? heroes().filter(h => distTo(ef.tile, S.figs[h.id].tile, range) != null).map(h => h.id) : [best.id];
    for (const hid of targets) {
      for (let n = card.double ? 2 : 1; n > 0; n--) { if (!S.figs[hid]?.alive || !ef.alive || S.ended) break; await enemyStrike(eid, hid, false, card.atk); }
    }
  }
  async function enemyStrike(eid, hid, ambushHit = false, atk = { dmg: 1 }) {
    const ed = def(eid), h = def(hid), hf = S.figs[hid], bonus = atk.bonus || 0, dmg = atk.dmg || 1;
    engine.focusFigure(hid, { soft: true });
    S.stats.dice++;
    const chance = Math.max(5, Math.min(95, ed.atk - h.armor + (ambushHit ? 10 : 0) + bonus));
    const { ok, fumble } = await ui.rollD100({ chance, label: `${dispName(eid)} attaque ${h.name}${ambushHit ? ' (embuscade)' : ''} — ${dmg} dégât${dmg > 1 ? 's' : ''}`, detail: `Attaque ${ed.atk} % − armure ${h.armor} %${bonus ? ` ${bonus > 0 ? '+' : '−'} ${Math.abs(bonus)} carte` : ''}${ambushHit ? ' + 10 embuscade' : ''} · lancez pour l'ennemi`, color: '#8a1c1c', enemy: true });
    await engine.bump(eid, hid);
    if (!ok) {
      ui.floatText(engine.screenPos(hid), fumble ? 'Maladresse !' : 'Paré', '#cfc6b0');
      // maladresse du monstre : le héros visé riposte gratuitement s'il est à portée
      if (fumble && hf.alive && S.figs[eid]?.alive && !S.ended && distTo(hf.tile, S.figs[eid].tile, h.range) != null) {
        ui.toast(`<b>Maladresse de ${dispName(eid)} !</b> ${h.name} riposte (attaque gratuite).`, 3200);
        await sleep(400); await attack(hid, eid, { riposte: true }); refreshHUD();
      }
      return;
    }
    sfx.hit(); hf.hp -= dmg; ui.floatText(engine.screenPos(hid), `-${dmg}`, '#ff6a4a');
    const c = S.cond[hid] ||= {};
    if (atk.poison && hf.hp > 0 && !c.poison) { c.poison = true; ui.toast(`${h.name} est <b>empoisonné</b> (−1 PV par tour, jusqu'à un soin).`, 2800); }
    if (atk.stun && hf.hp > 0) { c.stun = true; ui.toast(`${h.name} est <b>étourdi</b> : pas d'attaque à son prochain tour.`, 2800); }
    refreshHUD();
    if (hf.hp <= 0) await knockOut(hid);
  }

  // ------------------------------------------------------------------ dialogues
  async function talkScript(dlgId, npcId) {
    const heroId = active(), hero = def(heroId);
    engine.highlight([], []); ui.vignette(true);
    engine.animate?.(heroId, 'talk');
    await dialogue.play(st.dialogues[dlgId], {
      g, dlgId, sceneTitle: siteOf(S.figs[npcId]?.tile)?.name || def(npcId)?.name,
      speaker: s => { const d = s === 'hero' ? hero : def(s) || hero; return { name: d.name, kind: d.kind, color: d.color }; },
      onSpeaker: s => engine.cinematic({ ids: [heroId, npcId], focus: s === 'hero' ? heroId : npcId }),
      isSeen: k => !!S.seen[k], markSeen: k => { S.seen[k] = 1; },
    });
    engine.endCinematic(); ui.vignette(false);
    await st.afterTalk?.[dlgId]?.(g);
  }
  async function talk(npcId) {
    const hid = active(), hf = S.figs[hid], nf = S.figs[npcId], n = def(npcId);
    const id = st.talk[npcId]?.(g);
    if (!id) { ui.toast(st.idleLine?.[npcId]?.(g) || `${n.name} n'a rien à dire.`); return; }
    if (S.used.action) { ui.toast('Action déjà utilisée ce tour.'); return; }
    const same = hf.tile === nf.tile || (isWalker(npcId) && grid.neighbors(hf.tile).includes(nf.tile)); // un marcheur se parle aussi depuis une case voisine
    const p = same ? null : pathFor(hf.tile, nf.tile, moveOf(hid));
    const canGo = !same && !S.used.move && p && p.length - 1 <= moveOf(hid);
    if (!same && !canGo) { ui.toast(`${n.name} est trop loin (${S.used.move ? 'déplacement déjà utilisé' : 'hors de portée'}).`); engine.focusFigure(npcId, { soft: true }); return; }
    const ok = await ui.confirm({ title: `Parler à ${n.name} ?`, text: `${n.role || ''}${same ? '' : '<br><b>Se déplacer jusqu\'à lui/elle</b> (utilise le déplacement)'}<br><small>Utilise l'action du tour.</small>`, portrait: { kind: n.kind, color: n.color }, ok: 'Parler', cancel: 'Annuler' });
    if (!ok) return;
    if (!same) { await moveHero(hid, p); S.used.move = true; if (!S.figs[hid].alive) return; }
    S.used.action = true;
    await talkScript(id, npcId);
  }

  // ------------------------------------------------------------------ entrées
  async function act(fn, { keepUndo = false } = {}) {
    if (R.busy || dialogue.open || S.ended) return;
    R.busy = true; ui.setBusy(true);
    if (!keepUndo) R.undo = null; // le héros fait autre chose : le déplacement n'est plus annulable
    let changedTurn = false;
    try {
      changedTurn = (await fn()) === false; if (!S.ended) { syncPois(); await syncWalkers(); } await flushSetup();
      if (!changedTurn && !S.ended) {
        if (enemies().length) await tip('enemy');
        const af = S.figs[active()];
        if (af?.alive && R.poiShown.has(af.tile) && !S.used.action) await tip('place');
        if (S.used.move && S.used.action && S.used.attack) await tip('end');
      }
    }
    catch (e) { console.error(e); }
    finally {
      R.busy = false; ui.setBusy(false); save();
      if (!S.ended && !changedTurn && S.figs[active()]?.alive) select(active());
      refreshHUD();
    }
  }
  engine.onTap = hit => {
    if (R.busy || dialogue.open || S.ended) return;
    const a = active(), af = S.figs[a]; if (!af) return;
    if (hit.type === 'figure') {
      const id = hit.id, tm = def(id)?.team; if (!S.figs[id]?.alive) return;
      if (tm === 'hero' || !tm) { engine.focusFigure(id, { soft: true }); if (id !== a) ui.toast(`C'est au tour de <b>${def(a).name}</b>.`); return; }
      if (tm === 'npc') return act(() => talk(id));
      if (tm === 'enemy' || tm === 'boss') return act(() => monsterSheet(id));
      if (tm === 'mount') { const r = rider(); if (r && a === r.id && id === mountId() && af.tile === S.figs[id].tile) return act(() => toggleMount()); ui.toast(`${def(id).name} n'obéit qu'à ${r && id === mountId() ? r.name : 'son cavalier'}.`); return; }
    }
    if (hit.type === 'poi' || hit.type === 'tile') {
      const k = hit.key, t = tileOf(k);
      if (k === af.tile && R.poiShown.has(k)) return act(() => interactPlace());
      if (hit.type === 'poi' && R.poiShown.has(k)) return poiTap(k);
      if (k !== af.tile && revealed.has(k) && blockedAt(k) && !crossOK()) { ui.toast(`<b>Infranchissable</b>${tileLabel(k) ? ` — ${tileLabel(k)}` : ''} (${t.code})`, 3200); engine.focusTile(k); return; }
      if (R.reach.has(k)) {
        const p = pathFor(af.tile, k, moveOf(a));
        const danger = p.slice(1, -1).filter(x => enemiesOn(x).length).length;
        const known = explored.has(k), site = known ? siteOf(k) : null;
        const title = site ? site.name : `${TERRAINS[t.terrain].label} (${t.code})`;
        const text = `<i>${site?.desc || teaserOf(k)}</i><br>${p.length - 1} case(s)${known ? '' : ' · <b>inexploré</b>'}${danger ? `<br><b>⚠ Embuscade</b> : le chemin traverse ${danger} case(s) ennemie(s).` : ''}<br><small>Utilise le déplacement du tour.</small>`;
        return act(async () => {
          if (!(await ui.confirm({ title: `Aller : ${title} ?`, text, ok: 'Y aller', cancel: 'Annuler', danger: !!danger }))) return;
          const before = undoSnapshot(a, p);
          await moveHero(a, p); S.used.move = true;
          R.undo = undoAllowed(before) ? before : null;
        });
      }
      if (S.used.move && k !== af.tile) ui.toast('Déplacement déjà utilisé ce tour.');
      else ui.toast(explored.has(k) ? `<b>${siteOf(k)?.name || TERRAINS[t.terrain].label}</b> · ${t.code}` : `${TERRAINS[t.terrain].label} (${t.code}) — <i>${teaserOf(k)}</i>`, 3200);
      engine.focusTile(k);
    }
  };
  /** Point d'intérêt d'une autre case : s'y rendre (déplacement) puis interagir (action) */
  function poiTap(k) {
    const a = active(), af = S.figs[a], site = siteOf(k);
    if (S.used.action) { ui.toast('Action déjà utilisée ce tour.'); engine.focusTile(k); return; }
    if (!R.reach.has(k)) { ui.toast(`<b>${site?.name || tileOf(k).name}</b> est trop loin (${S.used.move ? 'déplacement déjà utilisé' : 'hors de portée'}).`); engine.focusTile(k); return; }
    const p = pathFor(af.tile, k, moveOf(a)), danger = p.slice(1, -1).filter(x => enemiesOn(x).length).length;
    return act(async () => {
      const ok = await ui.confirm({ title: `Aller : ${site?.name || tileOf(k).name} ?`, text: `<i>${site?.desc || teaserOf(k)}</i><br>${p.length - 1} case(s), puis interaction avec le lieu.${danger ? `<br><b>⚠ Embuscade</b> : le chemin traverse ${danger} case(s) ennemie(s).` : ''}<br><small>Utilise le déplacement et l'action du tour.</small>`, ok: 'Y aller', cancel: 'Annuler', danger: !!danger });
      if (!ok) return;
      await moveHero(a, p); S.used.move = true;
      if (!S.figs[a]?.alive || S.ended || S.figs[a].tile !== k) return;
      if (R.poiShown.has(k) || placeActivities(k).length) await interactPlace();
    });
  }
  /** Fiche monstre (tap) : attaquer, s'approcher puis attaquer, ou seulement consulter */
  function approachPath(a, target, range) {
    const af = S.figs[a], { dist, pathTo } = bfs(grid, af.tile, heroPass, moveOf(a));
    let best = null;
    for (const [k, d] of dist) {
      if (d === 0 || distTo(k, target, range) == null) continue;
      const p = pathTo(k), danger = p.slice(1, -1).filter(x => enemiesOn(x).length).length;
      if (!best || danger < best.danger || (danger === best.danger && d < best.d)) best = { p, d, danger };
    }
    return best;
  }
  async function monsterSheet(id) {
    const a = active(), af = S.figs[a], h = def(a), e = def(id), ef = S.figs[id];
    const reachTxt = h.range === 1 ? 'même case ou voisine' : `${h.range} cases`;
    let mode = null, reason = '', ap = null;
    if (S.used.attack) reason = 'Attaque déjà utilisée ce tour.';
    else if (distTo(af.tile, ef.tile, h.range) != null) mode = 'attack';
    else if (!S.used.move && (ap = approachPath(a, ef.tile, h.range))) mode = 'approach';
    else reason = `Hors de portée (portée ${reachTxt})${S.used.move ? ' et déplacement déjà utilisé' : ', même en se déplaçant'}.`;
    const chance = Math.max(5, Math.min(95, skillOf(a, 'combat') - e.def)), crit = Math.max(1, Math.floor(chance / 5));
    const base = (h.dmg || 1) + (S.dmgMods?.[a] || 0), holy = e.undead && g.has('eau');
    const deck = DECKS[e.kind] || DECKS.default, atks = deck.filter(c => c.atk);
    const dmgs = atks.map(c => c.atk.dmg || 1), rng0 = Math.max(0, ...atks.map(c => c.atk.range ?? 0));
    const traits = [e.team === 'boss' ? 'Boss' : null, e.undead ? 'Mort-vivant' : null, e.static ? 'Immobile' : null, e.guard != null ? `Garde son lieu (≤ ${e.guard} case${e.guard > 1 ? 's' : ''})` : null,
      atks.some(c => c.atk.poison) ? 'Peut empoisonner' : null, atks.some(c => c.atk.stun) ? 'Peut étourdir' : null, atks.some(c => c.atk.aoe) ? 'Frappe toute la case' : null, deck.some(c => c.shield) ? 'Se protège (bouclier)' : null, deck.some(c => c.heal) ? 'Se soigne' : null, ef.shield ? `Bouclier actif : −${ef.shield} dégât(s)` : null].filter(Boolean);
    const forecast = [
      `Touche si D100 ≤ <b>${chance}</b> : ${h.combatName || 'Combat'} ${skillOf(a, 'combat')} % − défense ${e.def} % · <b>+10</b> par boost (${S.boost[a] || 0} dispo)`,
      `Dégâts <b>${base}</b>${holy ? ' <b>+1</b> (eau bénite)' : ''}, <b>+1</b> par tranche de 20 sous la chance, <b>×2</b> sur critique (≤ ${crit})`,
      mode === 'approach' ? `Se déplace d'abord de ${ap.d} case(s)${ap.danger ? ` · <b>⚠ embuscade</b> sur ${ap.danger} case(s)` : ''} (utilise le déplacement)` : null,
      `Utilise l'attaque du tour.`].filter(Boolean);
    const go = await ui.monsterSheet({
      name: dispName(id), tag: e.team === 'boss' ? 'Boss' : 'Monstre', color: e.color, kind: e.kind, hp: Math.max(0, ef.hp), max: scaledHp(e), desc: e.desc || '',
      stats: [['shield', 'Défense', `${e.def} %`], ['attack', 'Attaque', `${e.atk} %`], ['heart', 'Dégâts', dmgs.length ? (Math.min(...dmgs) === Math.max(...dmgs) ? `${dmgs[0]}` : `${Math.min(...dmgs)}–${Math.max(...dmgs)}`) : '—'], ['move', 'Portée', rng0 ? `${rng0} cases` : 'contact']],
      traits, forecast, chance: mode ? chance : null, mode, reason, model: () => engine.figureSheet?.(figData(id)),
    });
    if (!go) return;
    if (mode === 'approach') {
      await moveHero(a, ap.p); S.used.move = true;
      if (!S.figs[a]?.alive || !S.figs[id]?.alive || S.ended) return;
      if (distTo(S.figs[a].tile, S.figs[id].tile, h.range) == null) { ui.toast('La cible est hors de portée.'); return; }
    }
    await attack(a, id);
  }
  engine.onLongPress = k => {
    const t = tileOf(k); if (!t || !revealed.has(k)) return;
    const who = Object.entries(S.figs).filter(([, f]) => f.alive && f.tile === k).map(([id]) => def(id).name).join(', ');
    const blk = blockedAt(k) ? ` · <b>infranchissable</b>${tileLabel(k) ? ` (${tileLabel(k)})` : ''}` : '';
    ui.toast(explored.has(k) ? `<b>${siteOf(k)?.name || TERRAINS[t.terrain].label}</b> (${t.code})${blk}${who ? '<br>' + who : ''}` : `${TERRAINS[t.terrain].label} (${t.code})${blk} — <i>${teaserOf(k)}</i>`, 3200);
  };
  engine.onFps = n => ui.setFps(n);
  ui.onKey = { select: i => { const h = party()[i]; if (h) engine.focusFigure(h.id); }, focus: () => engine.focusFigure(active()), deselect: () => {}, endTurn: () => act(() => endTurn()) };

  // ------------------------------------------------------------------ fin
  async function finish(win) {
    if (S.ended) return; S.ended = true; save();
    // XP de fin d'étape (victoire seulement) : commune (victoire + quêtes) + bonus perso (ennemis, critiques).
    // Défaite : aucune XP. Étape déjà gagnée par ce héros : aucune XP non plus.
    const quests = Object.values(S.quests).filter(q => q === 'done').length;
    const common = (win ? 30 : 10) + 5 * quests;
    const xp = Object.fromEntries(S.party.map(id => [id, common + 4 * (S.hstats[id]?.kills || 0) + 2 * (S.hstats[id]?.crits || 0) + (S.bonusXp?.[id] || 0)]));
    const stash = Object.fromEntries(Object.entries(S.inv).filter(([k, n]) => n > 0 && st.items[k]?.keep));
    const wounds = Object.fromEntries(S.party.map(id => [id, (S.wounds[id] || []).filter(w => w.now)])); // Blessures reçues : pour l'étape suivante
    const gains = draft ? Object.fromEntries(S.party.map(id => [id, { xp: win ? xp[id] : 0, level: levelOf(heroProgress(campaign, id).xp), up: 0, why: win ? 'test' : 'defeat' }])) // test : rien n'est enregistré
      : completeStep(S.step, { win, memory: { ...(st.remember?.(g) || {}), ...S.memoryOut }, xp, stash, wounds });
    await sleep(700);
    if (win) { sfx.bell(); for (const h of heroes()) engine.animate?.(h.id, 'cheer'); await sleep(1200); }
    await dialogue.narrate(win ? st.victoryText : st.defeatText);
    const s = S.stats, mins = Math.round((Date.now() - s.t0) / 60000);
    ui.endScreen({
      title: win ? 'Victoire !' : 'Défaite', subtitle: `${st.title} — ${S.party.map(id => def(id).name).join(', ')}`,
      xp: S.party.map(id => ({ name: def(id).name, color: def(id).color, ...gains[id] })),
      stats: [['Manches', S.round], ['Glas', `${S.glas} / ${S.glasMax}`], ['Tuiles découvertes', `${revealed.size} / ${grid.cells.length}`], ['Ennemis vaincus', s.kills], ['Jets de dés', s.dice], ['Boosts dépensés', s.boosts], ['Chutes', s.ko], ['Durée réelle', `${mins} min`]],
      onReplay: () => { localStorage.removeItem(saveKey); location.reload(); },
    });
  }

  // ------------------------------------------------------------------ menu
  function buildMenu() {
    const gx = settings.gfx, det = settings.detected;
    const setG = patch => { if (settings.set({ gfx: patch })) ui.reloadPrompt(); };
    ui.buildMenu([
      { title: 'Partie', items: [
        { label: 'Inventaire (bourse commune)', action: () => ui.openInventory() },
        { label: 'Journal', action: () => ui.openJournal() },
        { type: 'seg', label: 'Ordre des tours', value: S.turnMode, options: [{ label: 'Fixe', value: 'fixed' }, { label: 'Aléatoire', value: 'deck' }], onChange: v => { S.turnMode = v; save(); ui.toast(v === 'deck' ? 'Dès la prochaine manche : ordre tiré au sort, les Ténèbres peuvent frapper au milieu.' : 'Dès la prochaine manche : ordre fixe.', 3200); } },
        { label: 'Relire l\'introduction', action: async () => { for (const p of st.intro) if (!p.cond?.type || evalCond(p.cond, g)) await dialogue.narrate(p); } },
        { label: 'Nouvelle partie (choix des héros)', action: () => { if (confirm('Effacer la partie en cours sur ce moteur ?')) { localStorage.removeItem(saveKey); location.reload(); } } },
        { label: 'Carte procédurale (nouvelle graine)', action: () => { const u = new URL(location.href); u.searchParams.set('seed', String(2 + Math.floor(Math.random() * 9999))); location.href = u; } },
        ...(seed !== 1 ? [{ label: 'Revenir à la carte du scénario', action: () => { const u = new URL(location.href); u.searchParams.delete('seed'); location.href = u; } }] : []),
      ] },
      { title: 'Application', items: [
        { label: 'Débloquer l\'interface (si plus rien ne répond)', action: () => { R.busy = false; ui.setBusy(false); ui.root.querySelectorAll('.cmodal.open').forEach(m => m.classList.remove('open')); dialogue.uncover?.(); engine.endCinematic?.(); ui.vignette(false); save(); if (S.figs[active()]?.alive) select(active()); refreshHUD(); ui.toast('Interface débloquée.'); } },
        { label: 'Forcer la mise à jour', action: async () => { ui.toast('Mise à jour de tous les fichiers…', 4000); const { hardRefresh } = await import('./pwa.js'); await hardRefresh(); } },
      ] },
      { title: 'Caméra', items: [
        { label: 'Recentrer la vue', action: () => engine.resetCamera() },
        { label: 'Centrer sur le héros actif', action: () => engine.focusFigure(active()) },
      ] },
      { title: 'Table physique', items: [
        { type: 'toggle', label: 'Consignes de mise en place', value: settings.setup, onChange: v => settings.set({ setup: v }) },
        { type: 'toggle', label: 'Conseils du tutoriel', value: settings.tips, onChange: v => settings.set({ tips: v }) },
        { label: 'Revoir les conseils', action: () => { S.tipsSeen = []; save(); settings.set({ tips: true }); ui.toast('Les conseils réapparaîtront.'); } },
        { label: 'Refaire la mise en place de la table', action: () => act(() => fullSetup()) },
      ] },
      { title: 'Dés (D100)', items: [
        { type: 'seg', label: 'Lancer', value: settings.dice, options: [{ label: 'Physiques', value: 'physical' }, { label: 'Virtuels', value: 'virtual' }], onChange: v => settings.set({ dice: v }) },
      ] },
      { title: `Graphismes — détecté : ${PRESETS[det.tier].label}`, items: [
        { type: 'seg', label: 'Qualité', value: settings.preset, options: [{ label: 'Auto', value: 'auto' }, ...Object.entries(PRESETS).map(([k, p]) => ({ label: p.label, value: k }))], onChange: v => { if (settings.set({ preset: v })) ui.reloadPrompt(); buildMenu(); } },
        ...(engine.supports?.shadows ? [{ type: 'seg', label: 'Ombres', value: gx.shadows, options: [['off', 'Non'], ['low', 'Basses'], ['high', 'Hautes'], ['ultra', 'Ultra']].map(([value, label]) => ({ value, label })), onChange: v => setG({ shadows: v }) }] : []),
        ...(engine.supports?.resolution === false ? [] : [{ type: 'seg', label: 'Résolution', value: gx.res, options: [0.5, 0.65, 0.85, 1].map(v => ({ label: `${Math.round(v * 100)}%`, value: v })), onChange: v => setG({ res: v }) },
          { type: 'toggle', label: 'Résolution dynamique', value: gx.dynRes, onChange: v => setG({ dynRes: v }) }]),
        { type: 'seg', label: 'Limite FPS', value: gx.fpsCap, options: [{ label: '30', value: 30 }, { label: '60', value: 60 }, { label: '∞', value: 0 }], onChange: v => setG({ fpsCap: v }) },
        { type: 'seg', label: 'Ambiance au repos', value: gx.ambientFps, options: [{ label: 'Figée', value: 0 }, { label: '24', value: 24 }, { label: '30', value: 30 }, { label: '60', value: 60 }], onChange: v => setG({ ambientFps: v }) },
        { type: 'seg', label: 'Particules', value: gx.particles, options: [{ label: '0', value: 0 }, { label: '½', value: 0.5 }, { label: '1', value: 1 }, { label: '1½', value: 1.5 }], onChange: v => setG({ particles: v }) },
        ...(engine.supports?.postfx ? [{ type: 'toggle', label: 'Post-process', value: gx.postfx, onChange: v => setG({ postfx: v }) }] : []),
        { type: 'toggle', label: 'Animations & lumières vivantes', value: gx.lightFx, onChange: v => setG({ lightFx: v, idleAnim: v }) },
        ...(engine.supports?.aa !== false ? [{ type: 'toggle', label: 'Anticrénelage (recharge)', value: gx.aa, onChange: v => setG({ aa: v }) }] : []),
        { type: 'seg', label: 'Densité décors (recharge)', value: gx.props, options: [{ label: '½', value: 0.55 }, { label: '¾', value: 0.8 }, { label: '1', value: 1 }, { label: '1¼', value: 1.25 }], onChange: v => setG({ props: v }) },
        { type: 'toggle', label: 'Afficher FPS', value: false, onChange: v => ui.showFps(v) },
      ] },
      { title: 'Figurines', items: [
        { type: 'seg', label: 'Finition', value: settings.finish, options: [{ label: 'Peintes', value: 'painted' }, { label: 'Grises', value: 'grey' }, { label: 'Bronze', value: 'bronze' }], onChange: v => { settings.set({ finish: v }); engine.setFinish?.(v); } },
        ...(engine.setFigScale ? [{ type: 'seg', label: 'Taille', value: 1, options: [{ label: 'S', value: 0.8 }, { label: 'M', value: 1 }, { label: 'L', value: 1.25 }], onChange: v => engine.setFigScale(v) }] : []),
        ...(engine.setLabels ? [{ type: 'toggle', label: 'Noms au-dessus des figurines', value: true, onChange: v => engine.setLabels(v) }] : []),
      ] },
      { title: 'Audio', items: [
        { type: 'seg', label: 'Volume', value: settings.volume, options: [{ label: '0', value: 0 }, { label: '30', value: 0.3 }, { label: '70', value: 0.7 }, { label: '100', value: 1 }], onChange: v => settings.set({ volume: v }) },
        { type: 'toggle', label: 'Vent d\'ambiance', value: settings.music, onChange: v => settings.set({ music: v }) },
        { type: 'toggle', label: 'Vibrations', value: settings.haptics, onChange: v => settings.set({ haptics: v }) },
      ] },
      ...(engine.menu || []),
      { title: 'Debug (tests)', items: [
        { label: 'Révéler toute la carte (hors zones verrouillées)', action: () => act(async () => { const ks = grid.cells.filter(x => !revealed.has(x.key) && !tileOf(x.key).zone).map(x => x.key); await Promise.all(ks.map((k, i) => sleep(i * 40).then(() => reveal(k, { focus: false })))); }) },
        { label: 'Rendre déplacement + action + attaque', action: () => { S.used = { move: false, action: false, attack: false }; select(active()); refreshHUD(); } },
        { label: '+5 boosts au héros actif', action: () => g.boost(5) },
        ...st.places.filter(p => !p.near).map(p => ({ label: `→ Téléporter : ${p.name}`, action: () => act(() => teleport(p.id)) })),
      ] },
    ]);
  }
  async function teleport(pl) {
    const k = map.placeKey[pl], id = active(), f = S.figs[id];
    if (!revealed.has(k)) await reveal(k);
    if (f.tile !== k) { await engine.moveFigure(id, [f.tile, k], { follow: true }); f.tile = k; }
    await exploreTile(k);
    await revealAround(k);
    const p = placeOf(k); if (p && st.onEnter?.[p]) await st.onEnter[p](g, id);
  }
  settings.subscribe(() => engine.applySettings?.(settings.gfx));
  buildMenu();
  // Garde-fou : si le jeu reste « occupé » plusieurs secondes sans rien d'affiché ni d'animé
  // (fenêtre fermée par erreur…), on rend la main aux joueurs au lieu de rester bloqué.
  let idleBusy = 0;
  setInterval(() => {
    const shown = document.querySelector('.cmodal.open, .dialogue.open, .narration.open, .d100.open, .turn-banner.show, .endscreen.open, .mcard.in');
    if (!R.busy || S.ended || shown || tweensActive()) { idleBusy = 0; return; }
    if (++idleBusy < 12) return;
    idleBusy = 0; console.warn('Garde-fou : interface débloquée');
    R.busy = false; ui.setBusy(false); engine.endCinematic?.(); ui.vignette(false); save();
    if (S.figs[active()]?.alive) select(active()); refreshHUD();
  }, 1000);
  window.__game = { S, R, dialogue, g, map, moveOf, exploreTile, explored, revealed, act, talk, attack, reveal, teleport, interactPlace, endTurn, def, active, moveHero, pathFor, keyOf, crOf, tileOf, blockedAt, heroPass, knockOut, walkPhase, syncWalkers, computeReach, darkPhase, prowlPhase, drawEncounter };

  // ------------------------------------------------------------------ démarrage
  refreshHUD();
  // Démarrage (intro, mise en place, 1re manche et ses conseils) : les taps sont bloqués jusqu'à la fin,
  // sinon une confirmation ouverte pendant ce temps serait écrasée par un conseil et resterait sans réponse.
  R.busy = true; ui.setBusy(true);
  try {
  if (!resumed) {
    for (const p of st.intro || []) if (!p.cond?.type || evalCond(p.cond, g)) await dialogue.narrate(p); // page sautée si sa condition est fausse
    dialogue.uncover?.(); await sleep(500); // fin du fondu de la narration
    // les premières tuiles tombent du ciel une par une (case de départ d'abord), puis les figurines apparaissent
    engine.setExplored?.(map.start, true); syncPois({ silent: true }); // jeton du départ : apparaît avec sa tuile
    const first = [map.start, ...[...revealed].filter(k => k !== map.start)];
    await Promise.all(first.map((k, i) => sleep(i * DROP_GAP).then(() => { sfx.reveal(); return engine.revealTile(k, { focus: false }); })));
    for (const [id, f] of Object.entries(S.figs)) if (f.alive && figShown(id)) await engine.addFigure(figData(id), f.tile, { spawn: true });
    R.setupTiles.push(...first); R.setupFigs.push(...Object.keys(S.figs).filter(figShown));
    for (const k of R.poiShown) R.setupTokens.push(k);
    await syncWalkers(); // marcheurs visibles dès le départ
    await flushSetup();
    // Blessures de l'étape précédente : rappel des cartes à garder
    const hurt = S.party.flatMap(id => (S.wounds[id] || []).map(w => ({ id, w })));
    if (hurt.length) await ui.setupPrompt({ title: 'Blessures de l\'étape précédente', note: 'Ces cartes Blessure s\'appliquent pendant toute cette étape, puis se défaussent.',
      items: hurt.map(({ id, w }) => { const h = def(id); return { portrait: { kind: h.kind, color: h.color }, title: `${h.name} : −${Math.abs(w.n)} ${SKILL_NAMES[w.stat] || w.stat}`, sub: 'Gardez la carte Blessure devant ce héros.', code: woundCard(w.stat).code }; }) });
    await g.questStart(Object.keys(st.quests)[0]);
    await startRound();
  } else {
    ui.round = S.round; ui.toast(`Partie reprise · Manche ${S.round}`, 2200); syncPois({ silent: true });
    const h = activeDef(); engine.setRingColor?.(parseInt(h.color.slice(1), 16)); select(h.id); engine.focusFigure(h.id); refreshHUD();
    if (resetup) await fullSetup();
  }
  } catch (e) { console.error(e); }
  finally { R.busy = false; ui.setBusy(false); if (!S.ended && S.figs[active()]?.alive) select(active()); refreshHUD(); }
  /** Remettre toute la table en place (reprise de partie, table rangée…) */
  async function fullSetup() {
    R.setupTiles.push(...revealed);
    R.setupTokens.push(...R.poiShown);
    R.setupFigs.push(...Object.keys(S.figs).filter(id => S.figs[id].alive && figShown(id)));
    const was = settings.setup; settings.setup = true; await flushSetup(); settings.setup = was;
  }
}
