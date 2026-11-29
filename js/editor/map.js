// Panneau « Carte » : grille hexagonale (pointe en haut, lignes « odd-r ») qu'on peint à la souris / au doigt.
import { TERRAINS, TERRAIN_CODE as CODE } from '../core/terrains.js';
import { cellsOf } from '../core/level-check.js';
import { h, select, field, btn, input, textarea, options, checkbox } from './fields.js';

const S = 34, W = Math.sqrt(3) * S; // rayon et largeur d'un hexagone (px)
const center = (c, r) => [W * (c + 0.5 * (r & 1)) + W / 2 + 6, S * 1.5 * r + S + 6];
const hexPts = (x, y) => Array.from({ length: 6 }, (_, i) => { const a = Math.PI / 6 + i * Math.PI / 3; return `${(x + Math.cos(a) * S).toFixed(1)},${(y + Math.sin(a) * S).toFixed(1)}`; }).join(' ');

export function mapPanel(ctx) {
  const L = ctx.L, st = ctx.mapState ||= { tool: 'cell', terrain: 'plains', zone: '', place: L.places?.[0]?.id || '' };
  const cells = cellsOf(L.hexMap);
  const rows = Math.max(L.hexMap?.length || 0, 1), cols = Math.max(...(L.hexMap || ['']).map(r => r.length), 1);
  const dims = ctx.mapDims ||= { cols: Math.max(cols + 2, 8), rows: Math.max(rows + 2, 6) };
  dims.cols = Math.max(dims.cols, cols); dims.rows = Math.max(dims.rows, rows);
  const placeAt = new Map((L.places || []).filter(p => p.cell).map(p => [p.cell.join(','), p]));
  L.tiles ||= {};

  const write = () => { // cellules → hexMap (on retire les lignes/colonnes vides en fin)
    let maxR = -1, maxC = -1; for (const k of cells) { const [c, r] = k.split(',').map(Number); maxR = Math.max(maxR, r); maxC = Math.max(maxC, c); }
    L.hexMap = Array.from({ length: maxR + 1 }, (_, r) => Array.from({ length: maxC + 1 }, (_, c) => (cells.has(`${c},${r}`) ? 'o' : ' ')).join('').replace(/\s+$/, ''));
    ctx.changed();
  };
  const terrainOf = k => placeAt.get(k)?.terrain || L.tiles[k]?.terrain || null;

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  const wpx = W * (dims.cols + 0.5) + 12, hpx = S * 1.5 * (dims.rows - 1) + S * 2 + 12;
  svg.setAttribute('viewBox', `0 0 ${wpx} ${hpx}`); svg.setAttribute('class', 'hexmap'); svg.style.maxWidth = `${wpx}px`;
  const draw = () => {
    // codes des tuiles physiques dans l'ordre du jeu (ligne par ligne)
    const codes = {}, cnt = {};
    for (let r = 0; r < dims.rows; r++) for (let c = 0; c < dims.cols; c++) { const k = `${c},${r}`; if (!cells.has(k)) continue; const t = terrainOf(k); if (!t) continue; const Lt = CODE[t] || 'T'; cnt[Lt] = (cnt[Lt] || 0) + 1; codes[k] = `${Lt}-${String(cnt[Lt]).padStart(2, '0')}`; }
    let out = '';
    for (let r = 0; r < dims.rows; r++) for (let c = 0; c < dims.cols; c++) {
      const k = `${c},${r}`, [x, y] = center(c, r), on = cells.has(k), t = terrainOf(k), p = placeAt.get(k), z = L.tiles[k]?.zone, td = L.tiles[k] || {};
      out += `<g data-k="${k}" class="hx ${on ? 'on' : 'off'}${p ? ' place' : ''}${p?.start ? ' start' : ''}${on && td.blocked ? ' blocked' : ''}${st.tool === 'tile' && st.cell === k ? ' sel' : ''}">`;
      out += `<polygon points="${hexPts(x, y)}" fill="${on ? (t ? TERRAINS[t].tint : '#6b6457') : 'transparent'}"/>`;
      if (on && z) out += `<polygon points="${hexPts(x, y)}" class="zone"/><text x="${x}" y="${y - S * 0.55}" class="zt">${z}</text>`;
      if (on && td.blocked) out += `<polygon points="${hexPts(x, y)}" class="blk"/><text x="${x + S * 0.5}" y="${y - S * 0.4}" class="zt">⛔</text>`;
      if (on && (td.encounter || td.minor)) out += `<text x="${x - S * 0.5}" y="${y - S * 0.4}" class="zt" title="${td.encounter ? 'Jeton Rencontre' : 'Rencontre placée'}">${td.encounter ? '◆' : '✦'}</text>`;
      if (on && !p && td.name) out += `<text x="${x}" y="${y + 12}" class="pn tn">${td.name.slice(0, 14)}</text>`;
      if (on) out += `<text x="${x}" y="${y + (p || td.name ? -4 : 4)}" class="code${td.code ? ' own' : ''}">${td.code || codes[k] || (t ? '' : 'auto')}</text>`;
      if (p) out += `<text x="${x}" y="${y + 12}" class="pn">${(p.start ? '★ ' : '') + (p.name || p.id).slice(0, 14)}</text>`;
      out += `<text x="${x}" y="${y + S * 0.72}" class="cr">${k}</text></g>`;
    }
    svg.innerHTML = out;
  };
  const apply = k => {
    const [c, r] = k.split(',').map(Number);
    if (st.tool === 'cell') {
      if (cells.has(k)) { if (placeAt.has(k) && !confirm(`La case ${k} porte le lieu « ${placeAt.get(k).name} ». La retirer quand même ?`)) return; cells.delete(k); delete L.tiles[k]; }
      else { cells.add(k); if (!L.tiles[k]?.terrain) L.tiles[k] = { ...(L.tiles[k] || {}), terrain: st.terrain }; }
      write();
    } else if (st.tool === 'terrain') {
      if (!cells.has(k)) { cells.add(k); write(); }
      if (placeAt.has(k)) placeAt.get(k).terrain = st.terrain; else L.tiles[k] = { ...(L.tiles[k] || {}), terrain: st.terrain };
      ctx.changed();
    } else if (st.tool === 'zone') {
      if (!cells.has(k)) return;
      if (st.zone) L.tiles[k] = { ...(L.tiles[k] || {}), zone: st.zone }; else if (L.tiles[k]) delete L.tiles[k].zone;
      ctx.changed();
    } else if (st.tool === 'tile') {
      if (!cells.has(k)) return;
      st.cell = k; ctx.refresh(); return;
    } else if (st.tool === 'place') {
      const p = (L.places || []).find(x => x.id === st.place); if (!p || !cells.has(k)) return;
      if (placeAt.has(k) && placeAt.get(k) !== p) { alert(`Case déjà occupée par « ${placeAt.get(k).name} ».`); return; }
      if (p.cell) placeAt.delete(p.cell.join(','));
      p.cell = [c, r]; placeAt.set(k, p); ctx.changed();
    }
    draw();
  };
  let painting = false, last = null;
  svg.addEventListener('pointerdown', e => { const g = e.target.closest('[data-k]'); if (!g) return; painting = st.tool !== 'cell' && st.tool !== 'place'; last = g.dataset.k; apply(last); e.preventDefault(); });
  svg.addEventListener('pointermove', e => { if (!painting) return; const el = document.elementFromPoint(e.clientX, e.clientY)?.closest?.('[data-k]'); if (el && el.dataset.k !== last) { last = el.dataset.k; apply(last); } });
  addEventListener('pointerup', () => { painting = false; });
  draw();

  const toolRow = h('div', { class: 'tools' },
    ...[['cell', 'Ajouter / retirer des cases'], ['terrain', 'Peindre le terrain'], ['zone', 'Peindre une zone verrouillée'], ['place', 'Placer un lieu'], ['tile', 'Propriétés d\'une tuile']].map(([k, l]) =>
      h('button', { class: 'btn tool ' + (st.tool === k ? 'on' : ''), type: 'button', onclick: () => { st.tool = k; ctx.refresh(); } }, l)));
  const opts = h('div', { class: 'row' });
  if (st.tool === 'cell' || st.tool === 'terrain') opts.append(field('Terrain', select(st.terrain, options(ctx, 'terrain'), v => { st.terrain = v || 'plains'; })));
  if (st.tool === 'zone') opts.append(field('Zone', select(st.zone, options(ctx, 'zone'), v => { st.zone = v || ''; }, { empty: '(aucune : effacer)' }), 'Créez les zones dans « Événements ».'));
  if (st.tool === 'place') opts.append(field('Lieu à placer', select(st.place, options(ctx, 'place'), v => { st.place = v; })));
  if (st.tool === 'tile') { // propriétés d'une case : code, textes, rencontres, infranchissable
    const k = cells.has(st.cell) ? st.cell : null;
    if (!k) opts.append(h('p', { class: 'muted' }, 'Touchez une case pour régler son code de tuile physique (ex. A-F07, partagé entre niveaux), ses textes (nom, accroche, description), sa rencontre et si elle est infranchissable.'));
    else {
      const T = () => L.tiles[k] || {}, pl = placeAt.get(k);
      const upd = (prop, v) => { const t = { ...T() }; if (v === '' || v == null || v === false) delete t[prop]; else t[prop] = v; if (Object.keys(t).length) L.tiles[k] = t; else delete L.tiles[k]; ctx.changed(); draw(); };
      const encN = L.encounters?.cards?.length || 0;
      opts.append(h('div', { class: 'tileprops' },
        h('b', {}, `Case ${k}${pl ? ` — lieu « ${pl.name || pl.id} »` : ''}`),
        h('div', { class: 'row' },
          field('Code de la tuile', input(T().code, v => upd('code', v.trim()), { placeholder: 'auto' }), 'Vide = code automatique (lettre du terrain + numéro).'),
          field('Infranchissable', checkbox(T().blocked, v => upd('blocked', v), "Ni héros ni monstres n'y entrent"), 'Sauf règle « traverser » (onglet Général).'),
          field('Libellé (infranchissable)', input(T().label, v => upd('label', v), { placeholder: 'ex. Bras de rivière' }), 'Affiché si on touche la case infranchissable.')),
        pl ? h('p', { class: 'muted' }, 'Cette case porte un lieu : son nom, son accroche et sa description se règlent dans l\'onglet Lieux (les textes ci-dessous ne servent que sans lieu).') : null,
        h('div', { class: 'row' },
          field('Nom de la tuile', input(T().name, v => upd('name', v), { placeholder: 'ex. Les Hêtres noirs' }), 'Titre affiché en y entrant.'),
          field('Accroche (vue de loin)', input(T().teaser, v => upd('teaser', v), { placeholder: 'Une phrase, lue à la pose de la tuile' }), 'Vide = accroche du terrain.')),
        field('Description (en y entrant)', textarea(T().desc, v => upd('desc', v), { rows: 2 }), 'HTML simple accepté (<i>, <b>).'),
        h('div', { class: 'row' },
          field('Rencontre placée', select(T().minor || '', (L.minors || []).map(m => [m.id, m.name || m.id]), v => upd('minor', v), { empty: '(aucune)' }), 'Rencontre mineure de l\'onglet Lieux. Dès qu\'une tuile en a une, plus aucune n\'est tirée au sort.'),
          field('Jeton « Rencontre »', checkbox(T().encounter, v => upd('encounter', v), 'Piocher une carte du paquet'), encN ? `Jeton posé à la révélation ; on pioche une carte du paquet « ${L.encounters.name || L.encounters.id} » (${encN} cartes) en entrant.` : '⚠ Le niveau n\'a pas encore de paquet (onglet « Paquets de rencontres »).'))));
    }
  }
  const size = h('div', { class: 'row' },
    field('Colonnes', input(dims.cols, v => { dims.cols = Math.max(2, Math.min(30, v || 2)); ctx.refresh(); }, { type: 'number', cls: 'num' })),
    field('Lignes', input(dims.rows, v => { dims.rows = Math.max(2, Math.min(30, v || 2)); ctx.refresh(); }, { type: 'number', cls: 'num' })),
    btn('Tout effacer', () => { if (confirm('Retirer toutes les cases ?')) { cells.clear(); L.tiles = {}; write(); ctx.refresh(); } }, 'ghost'));
  const legend = h('div', { class: 'legend' }, ...Object.entries(TERRAINS).map(([k, v]) => h('span', {}, h('i', { style: `background:${v.tint}` }), `${CODE[k]} ${v.label}`)));
  return h('div', { class: 'panel map-panel' },
    h('h2', {}, 'Carte'),
    h('p', { class: 'muted' }, 'Pointe en haut ; les lignes impaires sont décalées d\'une demi-case. Les numéros (F-01…) sont ceux des tuiles physiques, attribués ligne par ligne (ou fixés avec « Propriétés d\'une tuile »). Glissez pour peindre.'),
    toolRow, opts, h('div', { class: 'map-wrap' }, svg), legend, size);
}
