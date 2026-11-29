// Cartes d'objets physiques (format poker 63 × 88 mm) : recto illustré + verso commun, en SVG.
// Utilisées par le jeu (« Prenez la carte », « Défaussez la carte ») et par la planche d'impression (cards.html).
import { iconSVGString } from './icons.js';
import { SKILL_NAMES } from './stats.js';

export const CARD_MM = { w: 63, h: 88 };
export const ITEM_TYPES = { conso: 'Consommable', quete: 'Objet de quête', equip: 'Équipement', relique: 'Relique' };
const TYPE_COLORS = { conso: '#3f8a4a', quete: '#a2782a', equip: '#3f6aa8', relique: '#7a3fa8', blessure: '#8a2222', rencontre: '#3a6a8a' };
/** Cartes Blessure (une par stat, codes B-01…B-05) : −10 à la stat jusqu'à la fin de l'étape suivante */
export const WOUND_CODES = { force: 'B-01', agilite: 'B-02', intelligence: 'B-03', volonte: 'B-04', combat: 'B-05' };
export const woundCard = stat => ({ name: 'Blessure', type: 'blessure', typeLabel: SKILL_NAMES[stat] || stat, icon: stat, code: WOUND_CODES[stat] || 'B-??',
  effect: `−10 ${SKILL_NAMES[stat] || stat} jusqu'à la fin de l'étape suivante.` });

let uid = 0;
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
/** Texte HTML léger → texte brut */
export const plain = s => String(s ?? '').replace(/<br\s*\/?>/gi, ' ').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
/** Découpe un texte en lignes d'environ `max` caractères */
function wrap(text, max) {
  const out = []; let line = '';
  for (const w of plain(text).split(' ')) {
    if (!w) continue;
    if ((line + ' ' + w).trim().length > max && line) { out.push(line); line = w; } else line = (line + ' ' + w).trim();
  }
  if (line) out.push(line);
  return out;
}

// ------------------------------------------------------------------ illustrations (zone 500 × 400, origine 0,0)
export const ART = {
  herbes: u => `
    <ellipse cx="250" cy="360" rx="150" ry="22" fill="#000" opacity=".25"/>
    <g stroke="#1f3a14" stroke-width="5" stroke-linejoin="round">
      <path d="M250 340 C200 260 130 220 80 120 C170 140 230 200 250 340Z" fill="url(#${u}leaf)"/>
      <path d="M250 340 C300 250 370 210 420 110 C330 130 270 200 250 340Z" fill="url(#${u}leaf)"/>
      <path d="M250 340 C230 240 240 140 250 50 C275 140 275 240 250 340Z" fill="url(#${u}leaf2)"/>
      <path d="M250 340 C210 290 170 280 120 250 C180 240 220 270 250 340Z" fill="url(#${u}leaf2)"/>
      <path d="M250 340 C290 290 330 280 380 250 C320 240 280 270 250 340Z" fill="url(#${u}leaf2)"/>
    </g>
    <g fill="none" stroke="#d8f0a0" stroke-width="3" opacity=".7"><path d="M250 330 C240 230 245 150 250 70"/><path d="M245 330 C190 250 140 200 95 135"/><path d="M255 330 C310 250 360 200 405 125"/></g>
    <rect x="215" y="300" width="70" height="34" rx="8" fill="#8a5a2a" stroke="#3a2210" stroke-width="5"/>
    <path d="M222 317h56" stroke="#d9b070" stroke-width="4"/>
    <g fill="#f4e07a"><circle cx="175" cy="150" r="9"/><circle cx="330" cy="145" r="8"/><circle cx="250" cy="95" r="7"/></g>`,
  huile: u => `
    <ellipse cx="250" cy="365" rx="140" ry="20" fill="#000" opacity=".25"/>
    <path d="M190 120 h120 v30 c40 20 70 60 70 120 c0 60 -50 95 -130 95 s-130 -35 -130 -95 c0 -60 30 -100 70 -120z" fill="url(#${u}glass)" stroke="#2a1a08" stroke-width="7"/>
    <path d="M140 270 c0 50 45 80 110 80 s110 -30 110 -80 c-20 15 -60 25 -110 25 s-90 -10 -110 -25z" fill="url(#${u}oil)" opacity=".95"/>
    <rect x="195" y="70" width="110" height="55" rx="10" fill="#7a4a1a" stroke="#2a1a08" stroke-width="7"/>
    <path d="M205 85h90M205 100h90" stroke="#c9905a" stroke-width="5"/>
    <path d="M175 190 c-10 30 -10 60 0 90" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".45" fill="none"/>
    <path d="M240 240 c-25 -40 -10 -70 10 -95 c20 30 35 55 10 95z" fill="url(#${u}fire)" opacity=".9"/>`,
  eau: u => `
    <ellipse cx="250" cy="365" rx="120" ry="18" fill="#000" opacity=".25"/>
    <path d="M215 60h70v70c55 25 85 75 85 135c0 65-55 100-120 100s-120-35-120-100c0-60 30-110 85-135z" fill="url(#${u}glass)" stroke="#1a2a3a" stroke-width="7"/>
    <path d="M140 260c0 55 45 90 110 90s110-35 110-90c-25 14-65 22-110 22s-85-8-110-22z" fill="url(#${u}water)"/>
    <rect x="205" y="40" width="90" height="30" rx="8" fill="#c9a45c" stroke="#3a2a10" stroke-width="6"/>
    <path d="M250 175v120M215 215h70" stroke="#fff6d0" stroke-width="16" stroke-linecap="round"/>
    <path d="M250 175v120M215 215h70" stroke="#e8c56a" stroke-width="8" stroke-linecap="round"/>
    <circle cx="250" cy="230" r="120" fill="url(#${u}halo)"/>
    <path d="M175 180c-12 30-12 70 0 100" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".5" fill="none"/>`,
  poupee: u => `
    <ellipse cx="250" cy="370" rx="130" ry="18" fill="#000" opacity=".25"/>
    <path d="M200 175 L120 250 L150 270 L210 215Z M300 175 L380 250 L350 270 L290 215Z" fill="#c98a5a" stroke="#4a2a14" stroke-width="6" stroke-linejoin="round"/>
    <path d="M195 165 h110 l35 175 h-180z" fill="url(#${u}cloth)" stroke="#4a2a14" stroke-width="7" stroke-linejoin="round"/>
    <path d="M205 230 h90 M200 270 h100 M193 310 h115" stroke="#e8d0a0" stroke-width="5" stroke-dasharray="12 9"/>
    <path d="M215 340 l-10 30 h35 l5 -30z M285 340 l10 30 h-35 l-5 -30z" fill="#7a4a2a" stroke="#4a2a14" stroke-width="5"/>
    <circle cx="250" cy="115" r="62" fill="#f0d2a8" stroke="#4a2a14" stroke-width="7"/>
    <path d="M190 100 c10 -55 110 -60 120 0 c-15 -20 -30 -25 -60 -25 s-45 5 -60 25z" fill="#a8502a" stroke="#4a2a14" stroke-width="5"/>
    <path d="M190 105 c-25 30 -20 70 -5 95 M310 105 c25 30 20 70 5 95" stroke="#a8502a" stroke-width="14" stroke-linecap="round" fill="none"/>
    <g fill="#2a1a10"><circle cx="232" cy="117" r="9"/><circle cx="268" cy="117" r="9"/></g><g fill="#f0d2a8"><circle cx="229" cy="114" r="2.5"/><circle cx="265" cy="114" r="2.5"/></g>
    <path d="M232 145 q18 14 36 0" stroke="#8a2a2a" stroke-width="5" fill="none" stroke-linecap="round"/>
    <circle cx="215" cy="135" r="9" fill="#e89a8a" opacity=".7"/><circle cx="285" cy="135" r="9" fill="#e89a8a" opacity=".7"/>`,
  cle: u => `
    <ellipse cx="250" cy="360" rx="160" ry="18" fill="#000" opacity=".25"/>
    <g transform="rotate(-30 250 210)">
      <circle cx="150" cy="210" r="70" fill="none" stroke="url(#${u}metal)" stroke-width="30"/>
      <circle cx="150" cy="210" r="70" fill="none" stroke="#2a1a08" stroke-width="4"/><circle cx="150" cy="210" r="40" fill="none" stroke="#2a1a08" stroke-width="4"/>
      <rect x="215" y="195" width="215" height="30" rx="6" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="5"/>
      <path d="M360 222 v50 h25 v-25 h20 v40 h25 v-65z" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="5" stroke-linejoin="round"/>
      <circle cx="150" cy="210" r="14" fill="#c93a2a" stroke="#2a1a08" stroke-width="4"/>
    </g>`,
  pierre: u => `
    <ellipse cx="250" cy="355" rx="160" ry="20" fill="#000" opacity=".25"/>
    <path d="M110 300 L150 170 L250 120 L360 160 L400 280 L320 345 L170 345Z" fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="7" stroke-linejoin="round"/>
    <path d="M150 170 L230 220 L250 120 M230 220 L320 345 M230 220 L400 280 M230 220 L110 300" stroke="#0e0e14" stroke-width="3" opacity=".55" fill="none"/>
    <path d="M150 170 L250 120 L230 220Z" fill="#fff" opacity=".12"/>
    <g fill="#ffd36a"><path d="M380 120 l10 30 30 10 -30 10 -10 30 -10 -30 -30 -10 30 -10z"/><circle cx="430" cy="210" r="7"/><circle cx="345" cy="95" r="5"/><circle cx="415" cy="90" r="4"/></g>
    <path d="M300 200 l60 -55" stroke="#ffb347" stroke-width="5" stroke-linecap="round"/>`,
  lettre: u => `
    <ellipse cx="250" cy="360" rx="170" ry="18" fill="#000" opacity=".25"/>
    <path d="M95 110 h260 c25 0 40 15 40 40 v190 h-270 c-20 0 -30 -15 -30 -30z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="6"/>
    <path d="M355 110 c25 0 45 15 45 40 s-20 35 -40 35 h-5" fill="#e8d2a0" stroke="#5a3a1a" stroke-width="6"/>
    <g stroke="#6a4a2a" stroke-width="5" stroke-linecap="round" opacity=".7"><path d="M130 160h190M130 195h170M130 230h185M130 265h120"/></g>
    <circle cx="310" cy="295" r="34" fill="#a8222a" stroke="#4a0a0a" stroke-width="5"/>
    <path d="M296 282 l14 26 14 -26" stroke="#ffb0a0" stroke-width="5" fill="none" stroke-linecap="round"/>`,
  lanterne: u => `
    <ellipse cx="250" cy="365" rx="110" ry="16" fill="#000" opacity=".25"/>
    <circle cx="250" cy="230" r="140" fill="url(#${u}halo)"/>
    <path d="M215 55 a35 35 0 0 1 70 0" stroke="#2a1a08" stroke-width="9" fill="none"/>
    <path d="M185 90 h130 l-20 -30 h-90z" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="6" stroke-linejoin="round"/>
    <rect x="180" y="90" width="140" height="210" rx="12" fill="#ffcf6a" opacity=".35" stroke="#2a1a08" stroke-width="7"/>
    <path d="M250 255 c-35 -45 -10 -85 0 -110 c15 30 40 60 0 110z" fill="url(#${u}fire)"/>
    <path d="M180 140h140M180 250h140M250 90v210" stroke="#2a1a08" stroke-width="6" opacity=".7"/>
    <path d="M170 300 h160 v40 h-160z" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="6"/>`,
  pain: u => `
    <ellipse cx="250" cy="350" rx="170" ry="20" fill="#000" opacity=".25"/>
    <path d="M90 270 c0 -90 70 -150 160 -150 s160 60 160 150 c0 40 -40 60 -160 60 s-160 -20 -160 -60z" fill="url(#${u}bread)" stroke="#4a2a10" stroke-width="7"/>
    <g stroke="#f4d49a" stroke-width="8" stroke-linecap="round" opacity=".85"><path d="M150 210 l40 -40M215 195 l45 -50M285 200 l40 -40"/></g>`,
  silex: u => `
    <ellipse cx="250" cy="355" rx="150" ry="20" fill="#000" opacity=".25"/>
    <path d="M130 300 C120 230 170 150 250 135 C330 120 390 180 385 250 C380 320 320 350 250 350 C190 350 140 340 130 300Z" fill="url(#${u}stone)" stroke="#0e0e14" stroke-width="7"/>
    <path d="M170 190 C210 160 260 150 300 160" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".25" fill="none"/>
    <path d="M200 260 l40 -25 35 30 45 -20" stroke="#0e0e14" stroke-width="4" opacity=".6" fill="none"/>
    <g fill="#ffd36a"><path d="M395 140 l7 22 22 7 -22 7 -7 22 -7 -22 -22 -7 22 -7z"/><circle cx="420" cy="210" r="5"/><circle cx="370" cy="110" r="4"/></g>`,
  briquet: u => `
    <ellipse cx="250" cy="360" rx="170" ry="20" fill="#000" opacity=".25"/>
    <path d="M90 250 C90 180 140 150 200 150 H300 C360 150 410 180 410 250" fill="none" stroke="url(#${u}metal)" stroke-width="34" stroke-linecap="round"/>
    <path d="M90 250 C90 180 140 150 200 150 H300 C360 150 410 180 410 250" fill="none" stroke="#2a1a08" stroke-width="4" stroke-linecap="round"/>
    <path d="M90 250 c-10 25 10 40 30 30 M410 250 c10 25 -10 40 -30 30" fill="none" stroke="url(#${u}metal)" stroke-width="22" stroke-linecap="round"/>
    <rect x="150" y="190" width="200" height="60" rx="10" fill="#c98a4a" stroke="#3a2208" stroke-width="5"/>
    <path d="M165 205h170M165 235h170" stroke="#8a5226" stroke-width="4"/>
    <path d="M235 300 C220 270 250 250 255 225 C275 255 290 280 265 305Z" fill="url(#${u}fire)"/>
    <g fill="#ffd36a"><circle cx="210" cy="275" r="6"/><circle cx="300" cy="270" r="5"/><circle cx="320" cy="300" r="4"/><circle cx="185" cy="305" r="4"/></g>`,
  medaillon: u => `
    <ellipse cx="250" cy="360" rx="130" ry="18" fill="#000" opacity=".25"/>
    <path d="M190 40 C210 90 230 110 250 120 C270 110 290 90 310 40" fill="none" stroke="url(#${u}gold)" stroke-width="7" stroke-dasharray="4 6"/>
    <circle cx="250" cy="235" r="115" fill="url(#${u}gold)" stroke="#3a2208" stroke-width="6"/>
    <circle cx="250" cy="235" r="90" fill="#7a4a10" stroke="#3a2208" stroke-width="4"/>
    <circle cx="250" cy="235" r="82" fill="url(#${u}gold)" opacity=".85"/>
    <path d="M250 175 L268 215 L312 220 L278 248 L288 292 L250 270 L212 292 L222 248 L188 220 L232 215Z" fill="#5a3a10" opacity=".75"/>
    <rect x="238" y="112" width="24" height="18" rx="5" fill="url(#${u}gold)" stroke="#3a2208" stroke-width="4"/>
    <path d="M190 175 C210 160 230 155 250 155" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".5" fill="none"/>`,
  anneau: u => `
    <ellipse cx="250" cy="350" rx="130" ry="18" fill="#000" opacity=".25"/>
    <ellipse cx="250" cy="250" rx="120" ry="85" fill="none" stroke="url(#${u}gold)" stroke-width="34"/>
    <ellipse cx="250" cy="250" rx="120" ry="85" fill="none" stroke="#3a2208" stroke-width="4"/>
    <ellipse cx="250" cy="250" rx="86" ry="52" fill="none" stroke="#3a2208" stroke-width="4"/>
    <path d="M215 160 l35 -55 35 55 -35 30z" fill="url(#${u}gem)" stroke="#1a0a2a" stroke-width="5" stroke-linejoin="round"/>
    <path d="M232 150 l18 -28" stroke="#fff" stroke-width="5" opacity=".7" stroke-linecap="round"/>`,
};
export const ART_NAMES = { chronique: 'Chronique (livre relié de bois)', cleCrypte: 'Clé de crypte', chandelier: 'Chandelier d\'étain', cataplasmeVert: 'Cataplasme du rebouteux', herbes: 'Herbes', huile: 'Flacon d\'huile', eau: 'Fiole bénite', poupee: 'Poupée', cle: 'Clé', pierre: 'Pierre étincelante', silex: 'Silex noir', briquet: 'Briquet (pierre à feu forgée)', lettre: 'Lettre scellée', medaillon: 'Médaillon', lanterne: 'Lanterne', pain: 'Pain', anneau: 'Anneau' };
// ------------------------------------------------------------------ Acte I
Object.assign(ART, {
  bonnet: u => `
    <ellipse cx="250" cy="360" rx="160" ry="20" fill="#000" opacity=".25"/>
    <path d="M110 300 C100 180 170 95 250 95 C330 95 400 180 390 300 Z" fill="#efe6d2" stroke="#5a4a32" stroke-width="7" stroke-linejoin="round"/>
    <path d="M110 300 C180 330 320 330 390 300 L395 330 C320 362 180 362 105 330 Z" fill="#e2d6bc" stroke="#5a4a32" stroke-width="7" stroke-linejoin="round"/>
    <g stroke="#c8bba0" stroke-width="4" fill="none" opacity=".8"><path d="M150 140 C200 120 300 120 350 140"/><path d="M128 200 C200 180 300 180 372 200"/><path d="M118 260 C200 245 300 245 382 260"/></g>
    <path d="M85 330 C60 350 55 375 70 390 M415 330 C440 350 445 375 430 390" stroke="#c9a0a0" stroke-width="7" fill="none" stroke-linecap="round"/>
    <g stroke="#b8323a" stroke-width="9" stroke-linecap="round"><path d="M225 190v70M275 190v70M225 225h50"/></g>
    <g fill="#b8323a"><circle cx="205" cy="290" r="5"/><circle cx="250" cy="295" r="5"/><circle cx="295" cy="290" r="5"/></g>`,
  barque: u => `
    <path d="M40 300 Q250 340 460 300" stroke="#3a6a8a" stroke-width="10" fill="none" opacity=".6"/>
    <path d="M60 330 Q250 365 440 330" stroke="#3a6a8a" stroke-width="8" fill="none" opacity=".4"/>
    <path d="M70 220 L430 220 Q400 310 330 315 L170 315 Q100 310 70 220 Z" fill="url(#${u}bread)" stroke="#2a160c" stroke-width="7" stroke-linejoin="round"/>
    <g stroke="#4a2a12" stroke-width="5" opacity=".7"><path d="M90 250 Q250 268 410 250"/><path d="M115 283 Q250 298 385 283"/></g>
    <rect x="160" y="226" width="16" height="70" fill="#5a3418"/><rect x="320" y="226" width="16" height="70" fill="#5a3418"/>
    <path d="M300 120 L180 300" stroke="#6b4a2b" stroke-width="12" stroke-linecap="round"/>
    <path d="M165 300 L150 345 L205 330 Z" fill="#8a5a2a" stroke="#2a160c" stroke-width="5"/>`,
  crampons: u => `
    <ellipse cx="250" cy="360" rx="170" ry="20" fill="#000" opacity=".25"/>
    <g fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="5" stroke-linejoin="round">
      <path d="M90 250 h130 v30 h-130z"/><path d="M280 250 h130 v30 h-130z"/>
    </g>
    <g fill="#c8ccd6" stroke="#1a1a22" stroke-width="4" stroke-linejoin="round">
      <path d="M100 280 l12 45 12 -45z"/><path d="M140 280 l12 45 12 -45z"/><path d="M180 280 l12 45 12 -45z"/>
      <path d="M290 280 l12 45 12 -45z"/><path d="M330 280 l12 45 12 -45z"/><path d="M370 280 l12 45 12 -45z"/>
    </g>
    <g fill="none" stroke="url(#${u}leather)" stroke-width="12" stroke-linecap="round"><path d="M100 250 C110 170 210 170 215 250"/><path d="M290 250 C300 170 400 170 405 250"/></g>
    <g fill="#e0a83c" stroke="#5a3a10" stroke-width="3"><rect x="145" y="180" width="22" height="16" rx="3"/><rect x="335" y="180" width="22" height="16" rx="3"/></g>`,
  harpon: u => `
    <ellipse cx="250" cy="365" rx="170" ry="16" fill="#000" opacity=".25"/>
    <path d="M90 350 L380 80" stroke="#6b4a2b" stroke-width="16" stroke-linecap="round"/>
    <path d="M90 350 L380 80" stroke="#a8784a" stroke-width="5" stroke-linecap="round" opacity=".6"/>
    <path d="M370 90 L440 30 L410 110 Z" fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="6" stroke-linejoin="round"/>
    <path d="M392 72 L360 60 M410 92 L420 125" stroke="#c8ccd6" stroke-width="10" stroke-linecap="round"/>
    <path d="M150 300 C200 330 260 330 300 300 C340 270 330 220 290 220" stroke="#d9c9a0" stroke-width="6" fill="none" stroke-dasharray="14 8"/>`,
  graisse: u => `
    <ellipse cx="250" cy="365" rx="140" ry="20" fill="#000" opacity=".25"/>
    <path d="M150 160 h200 l-15 190 h-170z" fill="#8a6a4a" stroke="#2a1a08" stroke-width="7" stroke-linejoin="round"/>
    <path d="M150 160 h200 l-4 40 h-192z" fill="#f1e6c8" stroke="#2a1a08" stroke-width="6"/>
    <path d="M170 182 C200 168 240 196 270 178 C300 165 320 186 330 182" stroke="#d8c8a0" stroke-width="6" fill="none"/>
    <rect x="140" y="130" width="220" height="34" rx="8" fill="url(#${u}leather)" stroke="#120804" stroke-width="5"/>
    <path d="M190 250 l20 -20 15 18 20 -25 25 30 20 -15" stroke="#3a2a1a" stroke-width="6" fill="none" stroke-linejoin="round"/>
    <g fill="#d8d8d8"><path d="M200 290 l8 -18 8 18z"/><path d="M240 296 l8 -18 8 18z"/><path d="M280 290 l8 -18 8 18z"/></g>`,
  cataplasme: u => `
    <ellipse cx="250" cy="360" rx="160" ry="20" fill="#000" opacity=".25"/>
    <path d="M100 210 C140 150 360 150 400 210 L400 290 C360 340 140 340 100 290 Z" fill="#e8dcc0" stroke="#5a4a32" stroke-width="7"/>
    <path d="M100 250 C160 230 340 230 400 250" stroke="#c8b890" stroke-width="5" fill="none"/>
    <path d="M150 210 C200 190 300 190 350 210 L350 275 C300 300 200 300 150 275 Z" fill="url(#${u}leaf)" opacity=".85"/>
    <g fill="#f4e07a"><circle cx="200" cy="240" r="7"/><circle cx="260" cy="230" r="6"/><circle cx="305" cy="255" r="7"/></g>
    <path d="M400 230 C440 230 450 270 420 285 L400 290" stroke="#8a5a2a" stroke-width="8" fill="none" stroke-linecap="round"/>`,
  ordre: u => `
    <ellipse cx="250" cy="360" rx="170" ry="18" fill="#000" opacity=".25"/>
    <path d="M110 95 h280 v240 h-280z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="6"/>
    <path d="M110 95 c-25 0 -25 30 0 30 M390 335 c25 0 25 -30 0 -30" stroke="#5a3a1a" stroke-width="6" fill="#e8d2a0"/>
    <g stroke="#6a4a2a" stroke-width="5" stroke-linecap="round" opacity=".7"><path d="M145 140h210M145 170h190M145 200h205M145 230h150"/></g>
    <path d="M300 280 l-20 70 25 -18 20 22 0 -74z" fill="#4a5a7a" stroke="#1a2232" stroke-width="4"/>
    <circle cx="310" cy="275" r="38" fill="#4a5a7a" stroke="#1a2232" stroke-width="5"/>
    <path d="M292 262 h36 v18 c0 12 -18 20 -18 20 s-18 -8 -18 -20z" fill="#b8c0d0" stroke="#1a2232" stroke-width="3"/>`,
  registre: u => `
    <ellipse cx="250" cy="365" rx="180" ry="18" fill="#000" opacity=".3"/>
    <path d="M70 120 L250 140 L430 120 L430 330 L250 350 L70 330 Z" fill="url(#${u}leather)" stroke="#0e0604" stroke-width="6" stroke-linejoin="round"/>
    <path d="M90 130 L250 148 L250 335 L90 318 Z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="4"/>
    <path d="M410 130 L250 148 L250 335 L410 318 Z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="4"/>
    <g stroke="#6a4a2a" stroke-width="4" stroke-linecap="round" opacity=".65"><path d="M110 175 L230 188 M110 205 L230 218 M110 235 L210 245 M270 188 L390 175 M270 218 L390 205 M270 248 L370 238"/></g>
    <path d="M270 285 L340 278" stroke="#7a1a1a" stroke-width="7" stroke-linecap="round"/>
    <path d="M330 150 v-60 l12 14 12 -14 v60" fill="#a8222a" stroke="#4a0a0a" stroke-width="3"/>
    <path d="M120 300 C150 290 170 310 200 296" stroke="#4a6a7a" stroke-width="10" opacity=".35" fill="none"/>`,
  pageRongee: u => `
    <ellipse cx="250" cy="360" rx="160" ry="18" fill="#000" opacity=".25"/>
    <path d="M120 90 h260 v170 l-20 20 -15 -10 -25 30 -20 -15 -30 25 -25 -20 -30 30 -20 -25 -25 15 -20 -20 -30 10z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="6" stroke-linejoin="round"/>
    <g stroke="#6a4a2a" stroke-width="5" stroke-linecap="round" opacity=".7"><path d="M150 130h200M150 160h185M150 190h200M150 220h120"/></g>
    <g fill="#8a6a4a" opacity=".55"><circle cx="330" cy="225" r="14"/><circle cx="175" cy="245" r="9"/></g>`,
  carnet: u => `
    <ellipse cx="250" cy="360" rx="150" ry="18" fill="#000" opacity=".3"/>
    <path d="M140 90 h210 c15 0 25 10 25 25 v215 h-235z" fill="url(#${u}leather)" stroke="#0e0604" stroke-width="6"/>
    <path d="M140 90 v240" stroke="#5a3a1a" stroke-width="10"/>
    <path d="M350 230 h50 v40 h-50" fill="none" stroke="#3a2010" stroke-width="8" stroke-linecap="round"/>
    <g fill="none" stroke="#e8a050" stroke-width="5"><circle cx="255" cy="200" r="42"/></g>
    <path d="M255 225 c-22 -22 -6 -42 0 -54 c8 16 22 30 0 54z" fill="url(#${u}fire)"/>
    <path d="M160 300 c40 10 60 -6 100 6 s70 -4 100 2" stroke="#3a2a1a" stroke-width="10" opacity=".4" fill="none"/>`,
  sacSilex: u => `
    <ellipse cx="250" cy="362" rx="160" ry="20" fill="#000" opacity=".3"/>
    <path d="M150 170 C110 220 110 330 170 345 L330 345 C390 330 390 220 350 170 Z" fill="#a8885a" stroke="#3a2a10" stroke-width="7" stroke-linejoin="round"/>
    <path d="M170 170 C200 150 300 150 330 170 L320 140 C290 125 210 125 180 140 Z" fill="#8a6a3a" stroke="#3a2a10" stroke-width="6"/>
    <path d="M180 150 C220 175 280 175 320 150" stroke="#5a3a18" stroke-width="8" fill="none"/>
    <g fill="#1a1a22" stroke="#4a4a5a" stroke-width="3"><path d="M210 150 l25 -30 30 12 -10 30z"/><path d="M260 145 l30 -25 25 20 -25 20z"/></g>
    <g fill="#ffd36a"><path d="M230 112 l4 -16 4 16z"/><path d="M300 108 l5 -18 5 18z"/></g>`,
  recu: u => `
    <ellipse cx="250" cy="360" rx="160" ry="18" fill="#000" opacity=".25"/>
    <path d="M130 80 h240 v270 h-240z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="6"/>
    <path d="M130 80 l-8 270" stroke="#a88a5a" stroke-width="6" stroke-dasharray="10 6"/>
    <g stroke="#6a4a2a" stroke-width="4" stroke-linecap="round" opacity=".7"><path d="M155 120h140M155 150h140M155 180h140M155 210h140M155 240h140M155 270h140"/></g>
    <g stroke="#6a4a2a" stroke-width="4" stroke-linecap="round"><path d="M320 120h30M320 150h30M320 180h30M320 210h30M320 240h30"/></g>
    <path d="M150 268 h210" stroke="#a8222a" stroke-width="8" stroke-linecap="round"/>`,
  ossements: u => `
    <ellipse cx="250" cy="355" rx="180" ry="22" fill="#000" opacity=".3"/>
    <path d="M80 330 C140 290 360 290 420 330 Z" fill="#4a3a28"/>
    <g fill="#e8e0c8" stroke="#5a4a32" stroke-width="5" stroke-linejoin="round">
      <path d="M130 300 L330 250"/><circle cx="125" cy="295" r="14"/><circle cx="125" cy="312" r="12"/><circle cx="335" cy="245" r="14"/><circle cx="340" cy="262" r="12"/>
      <path d="M200 180 c0 -45 100 -45 100 0 c0 25 -15 35 -15 50 h-70 c0 -15 -15 -25 -15 -50z"/>
    </g>
    <g fill="#3a2a1a"><circle cx="230" cy="190" r="12"/><circle cx="270" cy="190" r="12"/></g>
    <path d="M130 300 L330 250" stroke="#e8e0c8" stroke-width="16" stroke-linecap="round"/>
    <path d="M350 310 C390 250 400 180 360 120 C340 170 330 240 350 310" fill="#c8551e" stroke="#6a2a0a" stroke-width="5"/>
    <circle cx="190" cy="320" r="16" fill="none" stroke="#c9963e" stroke-width="7"/>`,
  brindille: u => `
    <ellipse cx="250" cy="360" rx="130" ry="18" fill="#000" opacity=".25"/>
    <path d="M200 200 C190 260 180 320 190 345 L310 345 C320 320 310 260 300 200 Z" fill="url(#${u}cloth)" stroke="#4a1a1a" stroke-width="6"/>
    <path d="M200 215 C170 235 150 270 145 300" stroke="#e8d0a8" stroke-width="22" stroke-linecap="round"/>
    <path d="M300 215 C312 225 318 232 320 238" stroke="#e8d0a8" stroke-width="22" stroke-linecap="round"/>
    <path d="M316 228 l10 12 M322 222 l12 8" stroke="#8a6a4a" stroke-width="4"/>
    <circle cx="250" cy="160" r="48" fill="#efdcb8" stroke="#6a4a2a" stroke-width="6"/>
    <g stroke="#6b4a2b" stroke-width="7" stroke-linecap="round" fill="none"><path d="M215 125 L190 85 M235 115 L228 70 M260 113 L270 68 M282 122 L310 85 M222 118 L205 92"/></g>
    <g fill="#3a2a1a"><circle cx="234" cy="158" r="6"/><circle cx="266" cy="158" r="6"/></g>
    <path d="M232 182 C245 192 258 192 270 182" stroke="#8a2a2a" stroke-width="5" fill="none" stroke-linecap="round"/>
    <path d="M220 240 h60 M225 280 h50" stroke="#f0c0a0" stroke-width="4" stroke-dasharray="8 6"/>`,
  // ressources (R-xx) et butin
  fagot: u => `
    <ellipse cx="250" cy="355" rx="170" ry="20" fill="#000" opacity=".25"/>
    <g stroke="#2a160c" stroke-width="5" stroke-linecap="round">
      <path d="M90 300 L410 200" stroke="#8a5a2a" stroke-width="22"/><path d="M90 260 L410 250" stroke="#a8784a" stroke-width="22"/>
      <path d="M95 220 L405 300" stroke="#7a4a1e" stroke-width="22"/><path d="M110 330 L380 160" stroke="#9a6a3a" stroke-width="18"/>
    </g>
    <path d="M230 170 C215 220 215 300 235 340 M270 170 C285 220 285 300 265 340" stroke="#c9a060" stroke-width="12" fill="none"/>
    <g fill="#e8d0a0"><circle cx="90" cy="300" r="10"/><circle cx="90" cy="260" r="10"/><circle cx="95" cy="220" r="10"/></g>`,
  poisson: u => `
    <ellipse cx="250" cy="355" rx="170" ry="18" fill="#000" opacity=".25"/>
    <path d="M90 240 C150 160 300 150 380 230 C300 310 150 320 90 240 Z" fill="#a8a088" stroke="#3a3020" stroke-width="7"/>
    <path d="M380 230 L450 180 L440 240 L450 300 Z" fill="#8a8068" stroke="#3a3020" stroke-width="6" stroke-linejoin="round"/>
    <circle cx="140" cy="225" r="10" fill="#1a1a1a"/><path d="M175 200 C190 230 190 255 175 280" stroke="#3a3020" stroke-width="5" fill="none"/>
    <g stroke="#6a6048" stroke-width="4" fill="none" opacity=".7"><path d="M210 200 l20 20 -20 20 M250 200 l20 20 -20 20 M290 205 l20 20 -20 20"/></g>
    <path d="M250 140 v-60" stroke="#6b4a2b" stroke-width="6"/><circle cx="250" cy="75" r="9" fill="none" stroke="#6b4a2b" stroke-width="5"/>`,
  corde: u => `
    <ellipse cx="250" cy="355" rx="160" ry="20" fill="#000" opacity=".25"/>
    <g fill="none" stroke="#a8844a" stroke-width="18"><ellipse cx="250" cy="250" rx="140" ry="70"/><ellipse cx="250" cy="235" rx="120" ry="58"/><ellipse cx="250" cy="220" rx="100" ry="46"/></g>
    <g fill="none" stroke="#5a3a18" stroke-width="3" stroke-dasharray="6 10"><ellipse cx="250" cy="250" rx="140" ry="70"/><ellipse cx="250" cy="235" rx="120" ry="58"/><ellipse cx="250" cy="220" rx="100" ry="46"/></g>
    <path d="M370 260 C420 300 430 340 400 370" stroke="#a8844a" stroke-width="18" fill="none" stroke-linecap="round"/>`,
  flasque: u => `
    <ellipse cx="250" cy="360" rx="130" ry="18" fill="#000" opacity=".25"/>
    <path d="M160 170 h180 c25 0 40 20 40 45 v110 c0 20 -15 30 -35 30 h-190 c-20 0 -35 -10 -35 -30 v-110 c0 -25 15 -45 40 -45z" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="7"/>
    <rect x="215" y="105" width="70" height="70" rx="8" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="6"/>
    <rect x="225" y="80" width="50" height="30" rx="6" fill="#5a3418" stroke="#2a1a08" stroke-width="5"/>
    <path d="M150 230 h200 v60 h-200z" fill="url(#${u}leather)" stroke="#120804" stroke-width="5"/>
    <path d="M180 245 c-10 25 -10 30 0 35" stroke="#fff" stroke-width="8" opacity=".4" fill="none"/>`,
  croc: u => `
    <ellipse cx="250" cy="355" rx="140" ry="18" fill="#000" opacity=".25"/>
    <path d="M150 120 C200 90 300 90 350 120" stroke="#5a3a18" stroke-width="8" fill="none"/>
    <path d="M210 115 C215 200 235 290 260 340 C270 280 285 200 290 115 Z" fill="#f0e8d0" stroke="#5a4a32" stroke-width="7" stroke-linejoin="round"/>
    <path d="M230 130 C238 200 250 260 258 300" stroke="#c8bba0" stroke-width="6" fill="none"/>
    <circle cx="250" cy="118" r="16" fill="#a8222a" stroke="#4a0a0a" stroke-width="4"/>`,
  // paquet « Rencontres d'hiver »
  tempete: u => `
    <rect x="40" y="60" width="420" height="300" fill="#3a4a5a" opacity=".5"/>
    <g stroke="#e8eef5" stroke-width="6" stroke-linecap="round" opacity=".85">
      <path d="M60 110 l90 30 M120 170 l120 35 M70 230 l110 30 M200 120 l130 40 M250 220 l140 40 M300 300 l120 30 M90 300 l100 25 M330 160 l100 30"/></g>
    <g fill="#fff">${[[100,90],[180,150],[300,110],[380,200],[140,260],[260,280],[400,320],[220,200]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="7"/>`).join('')}</g>
    <path d="M120 360 L170 250 L220 360 M280 360 L320 270 L360 360" fill="#2a3a2a" stroke="#1a2a1a" stroke-width="5"/>`,
  visageGlace: u => `
    <rect x="50" y="90" width="400" height="260" rx="20" fill="#b9d3e0" stroke="#5a7a8a" stroke-width="6"/>
    <g opacity=".55"><ellipse cx="250" cy="220" rx="70" ry="85" fill="#6a8a9a"/>
      <ellipse cx="225" cy="205" rx="12" ry="9" fill="#1a2a3a"/><ellipse cx="275" cy="205" rx="12" ry="9" fill="#1a2a3a"/><ellipse cx="250" cy="255" rx="16" ry="11" fill="#1a2a3a"/></g>
    <g stroke="#fff" stroke-width="4" opacity=".8" fill="none"><path d="M90 130 l60 40 30 -20 M330 120 l40 60 50 -10 M110 310 l70 -30 M310 320 l60 -40"/></g>
    <path d="M60 110 l120 0" stroke="#fff" stroke-width="10" opacity=".4"/>`,
  voyageur: u => `
    <ellipse cx="250" cy="360" rx="150" ry="18" fill="#000" opacity=".3"/>
    <path d="M250 110 C300 110 320 160 320 200 L340 350 L160 350 L180 200 C180 160 200 110 250 110 Z" fill="#5a4a3a" stroke="#1a120a" stroke-width="7"/>
    <path d="M200 130 C220 80 280 80 300 130 C290 160 210 160 200 130 Z" fill="#3a2e22" stroke="#1a120a" stroke-width="6"/>
    <ellipse cx="250" cy="150" rx="28" ry="20" fill="#1a120a"/>
    <path d="M340 180 L380 360" stroke="#6b4a2b" stroke-width="10" stroke-linecap="round"/>
    <path d="M150 230 h60 v60 h-60z" fill="#8a6a3a" stroke="#1a120a" stroke-width="5"/>`,
  traces: u => `
    <rect x="40" y="70" width="420" height="290" rx="20" fill="#e8eef5" opacity=".9"/>
    <g fill="#5a6a7a">${[[120,320],[170,290],[200,250],[250,225],[280,185],[330,165],[355,125],[400,105]].map(([x, y], i) => `<g transform="translate(${x} ${y}) rotate(${-30 + (i % 2) * 15})"><ellipse rx="14" ry="17"/><circle cx="-12" cy="-22" r="6"/><circle cx="0" cy="-27" r="6"/><circle cx="12" cy="-22" r="6"/></g>`).join('')}</g>`,
  glaceFendue: u => `
    <rect x="40" y="80" width="420" height="280" rx="16" fill="#b9d3e0" stroke="#5a7a8a" stroke-width="6"/>
    <path d="M250 220 L120 100 M250 220 L420 120 M250 220 L90 300 M250 220 L400 340 M250 220 L260 360 M250 220 L300 90" stroke="#1a2a3a" stroke-width="7" fill="none"/>
    <path d="M170 160 L200 230 L150 260 M330 160 L310 260 L370 270" stroke="#1a2a3a" stroke-width="4" fill="none"/>
    <circle cx="250" cy="220" r="34" fill="#1a3a4a"/><circle cx="250" cy="220" r="20" fill="#0a1a24"/>`,
  feu: u => `
    <ellipse cx="250" cy="350" rx="150" ry="22" fill="#000" opacity=".3"/>
    <circle cx="250" cy="250" r="150" fill="url(#${u}halo)"/>
    <g stroke="#2a160c" stroke-width="6" stroke-linecap="round"><path d="M150 340 L350 290" stroke="#6b4a2b" stroke-width="22"/><path d="M150 290 L350 340" stroke="#5a3a1e" stroke-width="22"/></g>
    <path d="M250 300 C170 240 220 160 250 100 C270 160 340 220 250 300 Z" fill="url(#${u}fire)"/>
    <path d="M250 300 C215 260 240 210 252 180 C265 215 290 260 250 300 Z" fill="#fff0a0"/>`,
  corbeau: u => `
    <path d="M60 300 C150 280 350 270 440 290" stroke="#3a2a1a" stroke-width="14" fill="none" stroke-linecap="round"/>
    <path d="M190 280 C160 220 190 150 260 150 C310 150 340 190 330 230 L400 250 L320 265 C300 285 240 295 190 280 Z" fill="#1a1a22" stroke="#000" stroke-width="5"/>
    <path d="M260 150 C280 120 320 120 330 140 L370 150 L330 165 C320 175 290 175 275 165 Z" fill="#22222c" stroke="#000" stroke-width="5"/>
    <circle cx="310" cy="145" r="7" fill="#e8c56a"/>
    <path d="M220 280 l-10 30 M250 284 l-6 30" stroke="#1a1a22" stroke-width="6"/>`,
  autelNiche: u => `
    <ellipse cx="250" cy="360" rx="150" ry="18" fill="#000" opacity=".3"/>
    <path d="M150 360 V170 C150 100 350 100 350 170 V360 Z" fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="7"/>
    <path d="M185 340 V185 C185 140 315 140 315 185 V340 Z" fill="#1a1a22"/>
    <path d="M250 180 C275 180 285 210 280 240 L290 330 L210 330 L220 240 C215 210 225 180 250 180 Z" fill="#9a9aa8"/>
    <path d="M150 220 C120 240 110 280 130 300" stroke="#b8323a" stroke-width="8" fill="none"/><circle cx="230" cy="335" r="10" fill="url(#${u}gold)"/>`,
  // paquet « Rencontres de crue » (Étape II)
  cercueilDerive: u => `
    <rect x="40" y="250" width="420" height="120" fill="url(#${u}water)" opacity=".9"/>
    <path d="M60 270 q40 -12 80 0 t80 0 t80 0 t80 0 t80 0" stroke="#cfe0ea" stroke-width="5" fill="none" opacity=".7"/>
    <g transform="rotate(-8 250 240)"><path d="M150 200 L330 190 L370 230 L330 270 L150 270 L120 235 Z" fill="#6b4a2b" stroke="#1a120a" stroke-width="7" stroke-linejoin="round"/>
      <path d="M140 205 L325 190 L345 175 L160 190 Z" fill="#8a6a3a" stroke="#1a120a" stroke-width="5"/>
      <path d="M230 210 v40 M212 228 h36" stroke="#d8c8a0" stroke-width="7" stroke-linecap="round"/></g>
    <path d="M80 330 q30 -10 60 0 M300 340 q40 -12 80 0" stroke="#e8eef5" stroke-width="4" fill="none"/>`,
  barqueVide: u => `
    <rect x="40" y="220" width="420" height="150" fill="url(#${u}water)" opacity=".85"/>
    <path d="M90 250 C150 300 350 300 410 250 L380 300 C330 330 170 330 120 300 Z" fill="#5a3a1e" stroke="#1a120a" stroke-width="7" stroke-linejoin="round"/>
    <path d="M120 262 C180 290 320 290 380 262" stroke="#8a6a3a" stroke-width="6" fill="none"/>
    <path d="M300 110 L230 300" stroke="#6b4a2b" stroke-width="9" stroke-linecap="round"/>
    <path d="M60 340 q30 -10 60 0 t60 0 M290 350 q30 -10 60 0 t60 0" stroke="#cfe0ea" stroke-width="4" fill="none" opacity=".8"/>
    <circle cx="390" cy="110" r="26" fill="#e8eef5" opacity=".35"/>`,
  averse: u => `
    <path d="M70 140 C60 90 130 70 160 100 C180 50 280 50 300 100 C330 70 420 80 420 140 Z" fill="#4a5a6a" stroke="#1a2a3a" stroke-width="6"/>
    <g stroke="#9ab8d0" stroke-width="5" stroke-linecap="round">${[90, 130, 170, 210, 250, 290, 330, 370, 400].map((x, i) => `<path d="M${x} ${160 + (i % 3) * 20} l-18 50 M${x + 10} ${250 + (i % 2) * 25} l-18 50"/>`).join('')}</g>
    <rect x="40" y="330" width="420" height="40" fill="url(#${u}water)"/>
    <g fill="none" stroke="#cfe0ea" stroke-width="3">${[110, 200, 290, 380].map(x => `<ellipse cx="${x}" cy="345" rx="22" ry="6"/>`).join('')}</g>`,
  chienToit: u => `
    <rect x="40" y="290" width="420" height="80" fill="url(#${u}water)"/>
    <path d="M110 300 L250 170 L390 300 Z" fill="#b89a5a" stroke="#4a3a1a" stroke-width="7" stroke-linejoin="round"/>
    <path d="M150 265 l40 -10 M200 230 l50 -10 M260 240 l60 10 M300 270 l50 10" stroke="#7a6a3a" stroke-width="5"/>
    <g transform="translate(250 170)"><ellipse cx="0" cy="-12" rx="34" ry="20" fill="#3a2a1a"/><circle cx="30" cy="-34" r="16" fill="#3a2a1a"/>
      <path d="M38 -46 l10 -16 l4 18 Z" fill="#3a2a1a"/><path d="M-20 0 v18 M15 0 v18 M-34 -16 q-20 -10 -24 -30" stroke="#3a2a1a" stroke-width="8" stroke-linecap="round" fill="none"/>
      <circle cx="36" cy="-36" r="3" fill="#e8c56a"/></g>`,
  anguilles: u => `
    <rect x="40" y="70" width="420" height="300" rx="18" fill="url(#${u}water)" opacity=".9"/>
    <path d="M80 160 C150 120 200 220 270 170 S380 120 420 170" stroke="#2a3a1e" stroke-width="22" fill="none" stroke-linecap="round"/>
    <path d="M90 280 C160 240 210 330 290 290 S390 250 430 300" stroke="#3a4a24" stroke-width="20" fill="none" stroke-linecap="round"/>
    <circle cx="415" cy="166" r="4" fill="#e8c56a"/><circle cx="425" cy="296" r="4" fill="#e8c56a"/>
    <path d="M60 220 q30 -10 60 0 t60 0 M300 220 q30 -10 60 0" stroke="#cfe0ea" stroke-width="4" fill="none" opacity=".7"/>`,
  digue: u => `
    <rect x="40" y="90" width="230" height="280" fill="url(#${u}water)"/>
    <path d="M200 370 L250 120 L460 120 L460 370 Z" fill="#6a5a3a" stroke="#2a1e0e" stroke-width="7"/>
    <path d="M250 120 L460 120" stroke="#4a6a2a" stroke-width="12"/>
    <path d="M255 170 L300 210 L270 250 L320 300 L290 350" stroke="#1a120a" stroke-width="7" fill="none"/>
    <path d="M270 250 C330 240 360 280 460 270 L460 330 C380 330 320 320 290 300 Z" fill="url(#${u}water)" opacity=".9"/>
    <g stroke="#e8eef5" stroke-width="4" fill="none"><path d="M300 270 q20 10 40 0 t40 0"/><path d="M60 200 q30 -10 60 0 t60 0"/></g>`,
  sangsues: u => `
    <ellipse cx="250" cy="355" rx="150" ry="18" fill="#000" opacity=".3"/>
    <path d="M160 80 C190 70 220 90 220 130 L240 350 L150 350 L140 130 C140 100 150 85 160 80 Z" fill="#c9a888" stroke="#4a2a1a" stroke-width="7"/>
    <path d="M260 90 C290 80 320 100 320 140 L350 350 L260 350 L250 140 C250 110 255 95 260 90 Z" fill="#c9a888" stroke="#4a2a1a" stroke-width="7"/>
    <g fill="#1e1a12" stroke="#0a0806" stroke-width="3">${[[175, 170], [200, 240], [165, 290], [285, 200], [310, 270], [280, 320]].map(([x, y], i) => `<ellipse cx="${x}" cy="${y}" rx="9" ry="22" transform="rotate(${i * 25 - 40} ${x} ${y})"/>`).join('')}</g>
    <rect x="40" y="300" width="420" height="70" fill="url(#${u}water)" opacity=".75"/>`,
  soeurQueteuse: u => `
    <ellipse cx="250" cy="360" rx="140" ry="18" fill="#000" opacity=".3"/>
    <path d="M250 100 C305 100 325 150 325 200 L350 355 L150 355 L175 200 C175 150 195 100 250 100 Z" fill="#2a2a30" stroke="#0a0a10" stroke-width="7"/>
    <path d="M205 135 C215 105 285 105 295 135 L290 175 L210 175 Z" fill="#e8e4d8" stroke="#0a0a10" stroke-width="5"/>
    <ellipse cx="250" cy="150" rx="26" ry="22" fill="#d8b898"/>
    <path d="M200 260 h100 v60 h-100z" fill="#8a6a3a" stroke="#1a120a" stroke-width="5"/><path d="M215 260 C215 235 285 235 285 260" stroke="#1a120a" stroke-width="5" fill="none"/>
    <path d="M250 190 v40 M235 205 h30" stroke="#d8c8a0" stroke-width="5"/>`,
  ratsFuite: u => `
    <rect x="40" y="300" width="420" height="70" fill="url(#${u}water)"/>
    ${[[130, 250, 1], [250, 210, 1.2], [370, 260, .9], [190, 320, .8], [320, 320, .9]].map(([x, y, s]) => `<g transform="translate(${x} ${y}) scale(${s})"><ellipse rx="40" ry="22" fill="#4a3e34" stroke="#1a120a" stroke-width="4"/><circle cx="38" cy="-8" r="16" fill="#4a3e34" stroke="#1a120a" stroke-width="4"/><circle cx="34" cy="-22" r="7" fill="#7a5a5a"/><circle cx="46" cy="-10" r="3" fill="#e8c56a"/><path d="M-40 4 C-70 10 -80 -10 -100 0" stroke="#7a5a5a" stroke-width="5" fill="none"/></g>`).join('')}`,
  clocheNoyee: u => `
    <rect x="40" y="70" width="420" height="300" rx="18" fill="url(#${u}water)"/>
    <path d="M250 130 C300 130 320 180 325 240 L345 290 L155 290 L175 240 C180 180 200 130 250 130 Z" fill="#6a7a6a" stroke="#1a2a22" stroke-width="7" opacity=".85"/>
    <circle cx="250" cy="300" r="16" fill="#3a4a3a"/>
    <g fill="none" stroke="#cfe0ea" stroke-width="4" opacity=".7"><ellipse cx="250" cy="210" rx="130" ry="100"/><ellipse cx="250" cy="210" rx="170" ry="130"/></g>
    <g fill="#e8eef5" opacity=".6"><circle cx="200" cy="110" r="8"/><circle cx="270" cy="95" r="5"/><circle cx="300" cy="115" r="7"/></g>`,
  painMouille: u => `
    <ellipse cx="250" cy="350" rx="160" ry="20" fill="#000" opacity=".3"/>
    <path d="M140 340 C120 260 160 170 230 160 L290 160 C360 170 390 260 370 340 Z" fill="url(#${u}cloth)" stroke="#3a2a1a" stroke-width="7"/>
    <path d="M200 165 C210 130 290 130 300 165" stroke="#3a2a1a" stroke-width="7" fill="none"/>
    <ellipse cx="250" cy="250" rx="70" ry="45" fill="url(#${u}bread)" stroke="#5a3a1a" stroke-width="5"/>
    <path d="M215 235 q35 -15 70 0" stroke="#5a3a1a" stroke-width="4" fill="none"/>
    <rect x="40" y="320" width="420" height="50" fill="url(#${u}water)" opacity=".7"/>
    <g fill="#9ab8d0">${[[170, 300], [330, 290], [210, 200], [300, 210]].map(([x, y]) => `<path d="M${x} ${y} q6 12 0 16 q-6 -4 0 -16z"/>`).join('')}</g>`,
  vague: u => `
    <rect x="40" y="70" width="420" height="300" fill="#3a4a5a" opacity=".4"/>
    <path d="M40 370 L40 260 C120 250 160 160 260 140 C340 125 400 170 380 220 C360 250 320 230 330 205 C300 210 290 250 330 270 C380 290 430 270 460 250 L460 370 Z" fill="url(#${u}water)" stroke="#1a2a3a" stroke-width="7"/>
    <path d="M260 140 C300 135 350 150 370 180" stroke="#e8eef5" stroke-width="8" fill="none" stroke-linecap="round"/>
    <g fill="#e8eef5">${[[280, 120], [320, 110], [360, 130], [240, 125]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="7"/>`).join('')}</g>`,
  deserteur: u => `
    <ellipse cx="250" cy="360" rx="150" ry="18" fill="#000" opacity=".3"/>
    <path d="M250 125 C300 125 315 170 315 210 L330 355 L170 355 L185 210 C185 170 200 125 250 125 Z" fill="#7a2a2a" stroke="#1a0a0a" stroke-width="7"/>
    <path d="M200 140 C205 90 295 90 300 140 Z" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6"/>
    <ellipse cx="250" cy="160" rx="26" ry="22" fill="#d8b898"/>
    <path d="M140 300 L210 220" stroke="#5a4a3a" stroke-width="9" stroke-linecap="round"/><path d="M120 320 L160 280 M135 270 L175 310" stroke="#8a8a96" stroke-width="7" stroke-linecap="round"/>
    <path d="M210 230 h80" stroke="#d8c8a0" stroke-width="6" stroke-dasharray="8 6"/>`,
  heron: u => `
    <rect x="40" y="290" width="420" height="80" fill="url(#${u}water)" opacity=".85"/>
    <path d="M230 300 L225 360 M260 300 L265 360" stroke="#3a3a3a" stroke-width="6"/>
    <path d="M200 300 C170 240 210 190 260 200 C310 210 320 260 300 300 Z" fill="#b8c0c8" stroke="#2a2a32" stroke-width="6"/>
    <path d="M265 205 C255 160 270 120 300 110" stroke="#b8c0c8" stroke-width="16" fill="none" stroke-linecap="round"/>
    <circle cx="305" cy="108" r="16" fill="#b8c0c8" stroke="#2a2a32" stroke-width="5"/><path d="M318 106 L380 118 L318 116 Z" fill="#c8a04a" stroke="#4a3a1a" stroke-width="3"/>
    <path d="M300 98 C280 90 270 92 260 100" stroke="#1a1a22" stroke-width="5" fill="none"/>
    <g stroke="#3a5a2a" stroke-width="6">${[80, 100, 410, 430].map(x => `<path d="M${x} 300 v-90"/>`).join('')}</g>`,
  boisFlotte: u => `
    <rect x="40" y="250" width="420" height="120" fill="url(#${u}water)" opacity=".9"/>
    <g stroke="#2a1a0a" stroke-width="6" stroke-linecap="round">
      <path d="M80 260 L400 220" stroke="#8a6a4a" stroke-width="26"/><path d="M120 300 L430 290" stroke="#7a5a3a" stroke-width="22"/><path d="M60 330 L330 340" stroke="#9a7a5a" stroke-width="20"/></g>
    <path d="M380 222 l30 -40 M200 296 l-20 -36" stroke="#5a3a1e" stroke-width="8" stroke-linecap="round"/>
    <path d="M60 360 q30 -10 60 0 t60 0 t60 0" stroke="#cfe0ea" stroke-width="4" fill="none" opacity=".8"/>`,
  lavandiere: u => `
    <rect x="40" y="300" width="420" height="70" fill="url(#${u}water)"/>
    <path d="M230 120 C280 120 300 170 300 220 L320 310 L170 310 L190 220 C190 170 200 120 230 120 Z" fill="#d8dce0" stroke="#5a6a7a" stroke-width="6" opacity=".85"/>
    <ellipse cx="235" cy="145" rx="24" ry="22" fill="#e8eef5" opacity=".9"/>
    <path d="M300 240 L370 300" stroke="#8a6a3a" stroke-width="10" stroke-linecap="round"/>
    <path d="M300 300 C330 290 380 290 420 305 L410 330 C370 320 330 320 300 330 Z" fill="#f4f2ea" stroke="#5a6a7a" stroke-width="4"/>
    <path d="M90 320 q30 -10 60 0 M330 350 q30 -10 60 0" stroke="#cfe0ea" stroke-width="4" fill="none"/>
    <path d="M200 140 C150 150 130 200 140 250" stroke="#e8eef5" stroke-width="5" fill="none" opacity=".6"/>`,
  // objets de l'Étape II
  chronique: u => `
    <ellipse cx="250" cy="355" rx="160" ry="20" fill="#000" opacity=".3"/>
    <path d="M110 120 L250 140 L390 120 L390 330 L250 350 L110 330 Z" fill="url(#${u}paper)" stroke="#4a3a1a" stroke-width="6"/>
    <path d="M100 112 L250 132 L250 360 L100 340 Z" fill="#6b4a2b" stroke="#2a1a0a" stroke-width="7" stroke-linejoin="round"/>
    <path d="M250 132 L400 112 L400 340 L250 360 Z" fill="#7a5a34" stroke="#2a1a0a" stroke-width="7" stroke-linejoin="round"/>
    <g stroke="#3a2a12" stroke-width="4" fill="none"><path d="M120 150 L235 165 M120 320 L235 335 M265 165 L380 150 M265 335 L380 320"/></g>
    <path d="M325 190 l0 60 M300 215 l50 0" stroke="url(#${u}gold)" stroke-width="9" stroke-linecap="round"/>
    <g fill="url(#${u}metal)"><circle cx="135" cy="175" r="8"/><circle cx="135" cy="300" r="8"/><circle cx="380" cy="160" r="8"/><circle cx="380" cy="310" r="8"/></g>`,
  cleCrypte: u => `
    <ellipse cx="250" cy="350" rx="150" ry="18" fill="#000" opacity=".3"/>
    <circle cx="160" cy="200" r="60" fill="none" stroke="url(#${u}metal)" stroke-width="22"/>
    <circle cx="160" cy="200" r="60" fill="none" stroke="#1a1a22" stroke-width="4"/>
    <rect x="215" y="188" width="190" height="24" rx="10" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="4"/>
    <path d="M340 200 v60 h20 v-30 h20 v40 h20 v-70" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6" stroke-linejoin="round"/>
    <path d="M160 140 C140 110 170 90 190 105" stroke="#7a5a34" stroke-width="7" fill="none"/>
    <path d="M150 192 h20 M160 182 v20" stroke="#1a1a22" stroke-width="6"/>`,
  chandelier: u => `
    <ellipse cx="250" cy="355" rx="130" ry="18" fill="#000" opacity=".3"/>
    <path d="M180 345 C180 315 320 315 320 345 Z" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6"/>
    <path d="M240 320 L235 170 L265 170 L260 320 Z" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6"/>
    <ellipse cx="250" cy="240" rx="26" ry="12" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="5"/>
    <path d="M200 170 h100 l-10 -20 h-80 Z" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6"/>
    <rect x="236" y="90" width="28" height="60" fill="#f0e8d0" stroke="#5a4a32" stroke-width="5"/>
    <path d="M250 50 C265 70 262 85 250 90 C238 85 235 70 250 50 Z" fill="url(#${u}fire)"/>`,
  cataplasmeVert: u => `
    <ellipse cx="250" cy="350" rx="160" ry="20" fill="#000" opacity=".3"/>
    <path d="M110 230 C120 330 380 330 390 230 Z" fill="#8a6a44" stroke="#3a2a12" stroke-width="7"/>
    <ellipse cx="250" cy="230" rx="140" ry="36" fill="#5a7a2a" stroke="#3a2a12" stroke-width="7"/>
    <g fill="#7a9a3a">${[[200, 222], [260, 236], [300, 220], [230, 240]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="10"/>`).join('')}</g>
    <path d="M300 200 C320 140 380 120 420 130 C400 170 350 200 300 200 Z" fill="url(#${u}leaf)" stroke="#1f3a14" stroke-width="5"/>
    <path d="M190 205 C170 150 120 130 90 140 C110 175 150 200 190 205 Z" fill="url(#${u}leaf2)" stroke="#1f3a14" stroke-width="5"/>
    <path d="M330 240 L420 170" stroke="#6b4a2b" stroke-width="10" stroke-linecap="round"/>`,
  // paquet « Rencontres d'hiver » : une illustration par carte
  criGlace: u => `
    <rect x="40" y="80" width="420" height="280" rx="16" fill="#c8dce8" stroke="#5a7a8a" stroke-width="6"/>
    <ellipse cx="250" cy="250" rx="60" ry="70" fill="#8aa8b8" opacity=".6"/>
    <ellipse cx="250" cy="270" rx="22" ry="30" fill="#1a2a3a" opacity=".75"/>
    <circle cx="228" cy="228" r="7" fill="#1a2a3a" opacity=".7"/><circle cx="272" cy="228" r="7" fill="#1a2a3a" opacity=".7"/>
    <g fill="none" stroke="#3a5a6a" stroke-width="5" opacity=".8"><path d="M330 220 q20 30 0 60"/><path d="M355 205 q30 45 0 90"/><path d="M170 220 q-20 30 0 60"/><path d="M145 205 q-30 45 0 90"/></g>`,
  clocheGlace: u => `
    <rect x="40" y="80" width="420" height="280" rx="16" fill="#b9d3e0" stroke="#5a7a8a" stroke-width="6"/>
    <path d="M250 150 C290 150 305 190 310 240 L325 280 L175 280 L190 240 C195 190 210 150 250 150 Z" fill="#7a6a4a" stroke="#2a2a1a" stroke-width="6" opacity=".55"/>
    <path d="M250 140 v-30" stroke="#2a2a1a" stroke-width="6" opacity=".5"/>
    <path d="M90 120 L180 200 L150 260 M410 130 L330 190 L370 300 M200 340 L250 300 L300 345" stroke="#1a2a3a" stroke-width="5" fill="none"/>`,
  chanson: u => `
    <rect x="40" y="60" width="420" height="300" fill="#dde4ea" opacity=".35"/>
    <path d="M330 330 C330 260 345 200 360 180 C375 200 390 260 390 330 Z" fill="#6a7a8a" opacity=".5"/>
    <circle cx="360" cy="168" r="14" fill="#6a7a8a" opacity=".5"/>
    <g fill="#2a2a32" stroke="#2a2a32" stroke-width="5">
      <path d="M120 230 v-80 l50 -15 v80" fill="none"/><ellipse cx="112" cy="232" rx="14" ry="10"/><ellipse cx="162" cy="217" rx="14" ry="10"/>
      <path d="M240 190 v-70" fill="none"/><ellipse cx="232" cy="192" rx="14" ry="10"/><path d="M240 120 q25 10 20 35" fill="none"/></g>
    <path d="M60 330 C150 300 250 340 460 320" stroke="#fff" stroke-width="8" fill="none" opacity=".8"/>`,
  colporteur: u => `
    <ellipse cx="250" cy="360" rx="170" ry="18" fill="#000" opacity=".25"/>
    <path d="M330 360 L330 90 C330 70 370 70 370 90 L370 360 Z" fill="#4a3a2a" stroke="#1a120a" stroke-width="7"/>
    <path d="M170 360 C160 300 190 250 230 245 C280 240 310 260 320 300 L330 360 Z" fill="#5a4a3a" stroke="#1a120a" stroke-width="7"/>
    <circle cx="265" cy="215" r="30" fill="#c8c0b8" stroke="#1a120a" stroke-width="6"/>
    <path d="M232 205 C240 175 290 175 298 205" fill="#3a2e22" stroke="#1a120a" stroke-width="5"/>
    <circle cx="200" cy="320" r="18" fill="#8a6a3a" stroke="#1a120a" stroke-width="5"/>
    <g fill="#fff">${[[200, 230], [300, 270], [180, 280], [240, 330]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="6"/>`).join('')}</g>`,
  gamin: u => `
    <ellipse cx="240" cy="360" rx="120" ry="16" fill="#000" opacity=".25"/>
    <path d="M240 180 C275 180 285 210 285 240 L295 350 L185 350 L195 240 C195 210 205 180 240 180 Z" fill="#7a4a2a" stroke="#1a120a" stroke-width="7"/>
    <circle cx="240" cy="160" r="30" fill="#e0c0a0" stroke="#1a120a" stroke-width="6"/>
    <path d="M208 150 C210 120 270 120 272 150 Z" fill="#b8323a" stroke="#1a120a" stroke-width="5"/>
    <path d="M195 230 C175 250 170 270 172 290 M285 230 C330 200 350 170 360 150" stroke="#b8323a" stroke-width="10" fill="none" stroke-linecap="round"/>
    <path d="M360 90 L320 370" stroke="#6b4a2b" stroke-width="9" stroke-linecap="round"/><path d="M360 90 l18 -10 M360 90 l-6 -20" stroke="#5a5a62" stroke-width="7" stroke-linecap="round"/>`,
  cavaliers: u => `
    <rect x="40" y="300" width="420" height="70" fill="#e8eef5" opacity=".8"/>
    ${[[130, 1], [250, .9], [360, .8]].map(([x, s]) => `<g transform="translate(${x} 300) scale(${s})" fill="#2a2a32">
      <path d="M-60 -10 C-60 -50 40 -50 50 -20 L75 -55 L85 -45 L65 -5 L55 0 L50 50 L40 50 L35 5 L-35 5 L-40 50 L-50 50 Z"/>
      <path d="M-15 -45 C-15 -75 15 -75 15 -45 Z"/><circle cx="0" cy="-88" r="12"/><path d="M-5 -100 l20 -25" stroke="#7a1a1a" stroke-width="6"/></g>`).join('')}`,
  bourrasque: u => `
    <rect x="40" y="70" width="420" height="300" fill="#4a5a6a" opacity=".4"/>
    <g fill="none" stroke="#e8eef5" stroke-width="8" stroke-linecap="round">
      <path d="M60 140 C200 120 320 140 340 180 C355 210 320 230 300 210"/><path d="M80 230 C200 210 360 230 400 270 C420 295 390 315 370 295"/><path d="M60 310 C160 300 230 310 260 330"/></g>
    <g fill="#fff">${[[150, 180], [260, 200], [380, 150], [200, 280], [320, 330], [110, 270]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="8"/>`).join('')}</g>`,
  givre: u => `
    <ellipse cx="250" cy="350" rx="160" ry="16" fill="#000" opacity=".25"/>
    <path d="M110 320 L360 110 L380 130 L130 340 Z" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6"/>
    <path d="M120 300 l40 40 M100 330 l30 -30" stroke="#5a3a1e" stroke-width="12" stroke-linecap="round"/>
    <g stroke="#e8f4ff" stroke-width="4" stroke-linecap="round">${[[220, 230], [280, 180], [330, 140], [170, 270]].map(([x, y]) => `<path d="M${x - 14} ${y} h28 M${x} ${y - 14} v28 M${x - 10} ${y - 10} l20 20 M${x + 10} ${y - 10} l-20 20"/>`).join('')}</g>`,
  calme: u => `
    <rect x="40" y="70" width="420" height="300" fill="#2a3a4a" opacity=".45"/>
    <circle cx="350" cy="140" r="38" fill="#f4f0e0"/><circle cx="335" cy="132" r="38" fill="#2a3a4a" opacity=".25"/>
    <path d="M40 300 C140 270 260 290 460 270 L460 370 L40 370 Z" fill="#e8eef5"/>
    <g fill="#1e2a22"><path d="M100 300 L125 220 L150 300 Z"/><path d="M140 296 L160 240 L180 296 Z"/></g>
    <g fill="#fff" opacity=".7"><circle cx="120" cy="120" r="3"/><circle cx="200" cy="100" r="2"/><circle cx="250" cy="150" r="3"/><circle cx="420" cy="220" r="2"/></g>`,
  loupSeul: u => `
    <g fill="#1e2a22">${[60, 110, 400, 440].map(x => `<path d="M${x} 330 L${x + 25} 120 L${x + 50} 330 Z"/>`).join('')}</g>
    <path d="M40 330 L460 330 L460 370 L40 370 Z" fill="#e8eef5"/>
    <path d="M230 330 C215 280 220 230 245 210 L250 170 L262 190 L274 172 L278 212 C300 235 300 290 290 330 Z" fill="#5a5a62" stroke="#1a1a22" stroke-width="6"/>
    <path d="M290 325 C330 330 340 310 335 295" stroke="#5a5a62" stroke-width="12" fill="none" stroke-linecap="round"/>
    <circle cx="255" cy="215" r="4" fill="#e8c56a"/><circle cx="272" cy="215" r="4" fill="#e8c56a"/>`,
  brochet: u => `
    <rect x="40" y="80" width="420" height="280" rx="16" fill="#b9d3e0" stroke="#5a7a8a" stroke-width="6"/>
    <path d="M90 230 C150 180 300 180 370 220 L420 190 L410 230 L420 270 L370 240 C300 280 150 280 90 230 Z" fill="#5a6a3a" stroke="#1a2a14" stroke-width="6" opacity=".85"/>
    <path d="M90 230 L130 222 L130 238 Z" fill="#e8eef5"/><circle cx="120" cy="222" r="6" fill="#e8c56a"/>
    <g fill="#8a9a5a" opacity=".8">${[180, 230, 280, 320].map(x => `<ellipse cx="${x}" cy="230" rx="12" ry="7"/>`).join('')}</g>
    <path d="M60 120 L160 170 M440 320 L360 300" stroke="#1a2a3a" stroke-width="4"/>`,
  piegeLoup: u => `
    <path d="M40 300 C140 280 300 290 460 280 L460 370 L40 370 Z" fill="#e8eef5"/>
    <ellipse cx="250" cy="300" rx="120" ry="26" fill="url(#${u}metal)" stroke="#1a1a22" stroke-width="6"/>
    <path d="M140 300 C140 200 360 200 360 300" fill="none" stroke="url(#${u}metal)" stroke-width="16"/>
    <path d="M140 300 C140 200 360 200 360 300" fill="none" stroke="#1a1a22" stroke-width="4"/>
    <g fill="#c8c8d0" stroke="#1a1a22" stroke-width="3">${[170, 200, 230, 260, 290, 320].map(x => `<path d="M${x} 242 l10 22 l10 -22 Z"/>`).join('')}</g>
    <path d="M360 300 C400 300 420 320 440 340" stroke="#5a5a62" stroke-width="6" fill="none" stroke-dasharray="10 6"/>`,
});
// ------------------------------------------------------------------ Acte I, Étape III : objets et « Rencontres d'été »
Object.assign(ART, {
  tracesSabots: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#dfe8f0"/>
    <path d="M40 120 C160 100 340 110 460 90 L460 40 L40 40Z" fill="#b8c8d8"/>
    ${[[110, 340], [160, 300], [195, 262], [240, 228], [270, 196], [310, 168], [335, 142], [365, 120]].map(([x, y], i) => `<g transform="translate(${x} ${y}) rotate(-35) scale(${1 - i * .08})"><path d="M-14 -22 C-14 -34 14 -34 14 -22 L12 18 C12 26 -12 26 -12 18Z" fill="#7a8a9a" opacity=".75"/><path d="M-12 10 h24" stroke="#4a5a6a" stroke-width="4"/></g>`).join('')}
    <path d="M370 100 C380 70 420 70 430 100 L430 130 L370 130Z" fill="#9ab0c8" stroke="#4a5a6a" stroke-width="4"/>`,
  serac: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#8ab0d0"/>
    <path d="M40 370 L40 250 L180 200 L460 260 L460 370Z" fill="#e8f0f8" stroke="#6a8aa8" stroke-width="5"/>
    <path d="M230 60 L330 80 L350 190 L250 210 L210 120Z" fill="#bfe0f0" stroke="#2a5a7a" stroke-width="6" stroke-linejoin="round"/>
    <path d="M240 90 L300 100 M230 140 L320 150" stroke="#fff" stroke-width="5" opacity=".7"/>
    <g fill="#bfe0f0" stroke="#2a5a7a" stroke-width="4">${[[200, 230, 14], [360, 230, 18], [290, 250, 10], [170, 190, 9]].map(([x, y, r]) => `<path d="M${x - r} ${y} l${r} ${-r} l${r} ${r} l${-r} ${r}z"/>`).join('')}</g>
    <g stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"><path d="M200 70 l-30 -10 M360 90 l30 -14 M190 110 l-36 4"/></g>`,
  feuForet: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#4a3a2a"/>
    <g fill="#2a3a1a">${[70, 130, 370, 430].map(x => `<path d="M${x} 330 L${x + 30} 90 L${x + 60} 330 Z"/>`).join('')}</g>
    <path d="M40 330 h420 v40 h-420z" fill="#6a5030"/>
    <path d="M200 330 C200 300 300 300 300 330Z" fill="#5a3a1a" stroke="#1a0a04" stroke-width="5"/>
    <path d="M230 310 C220 280 250 270 245 245 C265 265 275 285 265 310Z" fill="url(#${u}fire)"/>
    <g fill="none" stroke="#a8a098" stroke-width="14" stroke-linecap="round" opacity=".55"><path d="M250 240 C230 200 270 170 250 130 C235 100 260 80 250 60"/></g>`,
  carriers: u => `
    <path d="M40 120 L460 300 L460 370 L40 370Z" fill="#c8c0b0" stroke="#6a6258" stroke-width="5"/>
    <path d="M200 215 l130 56 -18 40 -130 -56z" fill="#8a6a4a" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M200 175 l130 56 0 40 -130 -56z" fill="#e8e4dc" stroke="#4a4a52" stroke-width="5"/>
    ${[[140, 160], [370, 250]].map(([x, y]) => `<circle cx="${x}" cy="${y - 50}" r="16" fill="#e8c8a0" stroke="#3a2a1a" stroke-width="4"/><path d="M${x - 18} ${y - 32} h36 l6 70 h-48z" fill="#9a9a9a" stroke="#2a2a2a" stroke-width="4"/>`).join('')}
    <path d="M158 140 L210 190 M352 230 L330 250" stroke="#5a3a1a" stroke-width="6"/>
    <g fill="none" stroke="#e8c56a" stroke-width="4" opacity=".7"><path d="M110 80 c10 -10 20 -10 26 0 M150 70 c8 -8 16 -8 22 0"/></g>`,
  marchandEau: u => `
    <path d="M40 320 C160 300 340 300 460 320 L460 370 L40 370Z" fill="#c8b070"/>
    <circle cx="160" cy="150" r="24" fill="#e8c8a0" stroke="#3a2a1a" stroke-width="5"/>
    <path d="M128 142 c0 -40 64 -40 64 0 l14 6 h-92z" fill="#5a3a5a" stroke="#1a0a1a" stroke-width="4"/>
    <path d="M132 175 h56 l14 140 h-84z" fill="#7a4a6a" stroke="#2a0a2a" stroke-width="5"/>
    <path d="M190 200 L300 230" stroke="#7a4a6a" stroke-width="16" stroke-linecap="round"/>
    <rect x="260" y="230" width="160" height="70" rx="8" fill="#8a6a3a" stroke="#2a1a0a" stroke-width="5"/>
    ${[290, 330, 370, 405].map(x => `<path d="M${x - 10} 230 v-40 h20 v40z" fill="url(#${u}glass)" stroke="#2a3a3a" stroke-width="3"/><rect x="${x - 5}" y="180" width="10" height="10" fill="#8a5a2a"/>`).join('')}`,
  chienBerger: u => `
    <path d="M40 320 C160 300 340 300 460 320 L460 370 L40 370Z" fill="#8a9a5a"/>
    <path d="M140 250 C150 200 300 200 320 240 L320 270 C280 280 170 280 140 270Z" fill="#3a3028" stroke="#120e0a" stroke-width="6"/>
    <path d="M150 230 C200 215 280 215 310 235" stroke="#e8e0d0" stroke-width="12" fill="none" opacity=".8"/>
    <path d="M310 240 L340 180 L380 175 L395 205 L360 230" fill="#3a3028" stroke="#120e0a" stroke-width="6" stroke-linejoin="round"/>
    <path d="M345 182 l-4 -30 l20 24 M372 178 l10 -28 l6 30" fill="#3a3028" stroke="#120e0a" stroke-width="5"/>
    <path d="M370 205 h24" stroke="#e8e0d0" stroke-width="10" stroke-linecap="round"/><circle cx="368" cy="192" r="4" fill="#e8c56a"/>
    <path d="M330 220 C336 236 352 238 360 226" stroke="#a8322a" stroke-width="7" fill="none"/>
    <path d="M160 270 v45 M200 275 v42 M280 275 v42 M310 268 v45" stroke="#120e0a" stroke-width="11" stroke-linecap="round"/>
    <path d="M140 250 C110 240 100 210 115 195" stroke="#3a3028" stroke-width="12" fill="none" stroke-linecap="round"/>`,
  ordreBaron: u => `
    <ellipse cx="250" cy="362" rx="165" ry="18" fill="#000" opacity=".25"/>
    <path d="M140 70 h220 v260 h-220z" fill="url(#${u}paper)" stroke="#5a3a1a" stroke-width="6"/>
    <path d="M125 70 h250 c12 0 12 24 0 24 h-250 c-12 0 -12 -24 0 -24z M125 318 h250 c12 0 12 24 0 24 h-250 c-12 0 -12 -24 0 -24z" fill="#d8bf88" stroke="#5a3a1a" stroke-width="5"/>
    <g stroke="#6a4a2a" stroke-width="5" stroke-linecap="round" opacity=".7"><path d="M170 125h160M170 150h145M170 175h160M170 200h110"/></g>
    <path d="M175 250 c20 -25 30 10 45 -8 s20 -20 30 0 s25 10 40 -12" stroke="#2a1a3a" stroke-width="4" fill="none" stroke-linecap="round"/>
    <path d="M300 300 l-14 52 18 -12 14 16 4 -54z" fill="#a8222a" stroke="#4a0a0a" stroke-width="3"/>
    <circle cx="305" cy="292" r="34" fill="#b8282e" stroke="#4a0a0a" stroke-width="5"/>
    <path d="M290 305 v-22 h6 v-8 h6 v8 h6 v-8 h6 v8 h6 v22z" fill="#e8a0a0" stroke="#4a0a0a" stroke-width="2"/>`,
  outre: u => `
    <ellipse cx="250" cy="362" rx="140" ry="18" fill="#000" opacity=".25"/>
    <path d="M150 170 C120 230 130 330 230 345 C320 358 380 310 375 240 C370 180 320 150 280 150 L270 120 L230 120 L222 152 C190 150 165 155 150 170Z" fill="url(#${u}leather)" stroke="#0e0604" stroke-width="7" stroke-linejoin="round"/>
    <path d="M175 200 C200 190 240 192 270 205" stroke="#6a4a2a" stroke-width="4" fill="none" opacity=".7"/>
    <rect x="226" y="92" width="48" height="34" rx="6" fill="#8a6a3a" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M222 150 C150 130 120 80 150 60 C180 40 230 70 250 95" stroke="#a8844a" stroke-width="7" fill="none"/>
    <g fill="url(#${u}water)" stroke="#1a3a5a" stroke-width="3"><path d="M330 330 c-12 18 -12 30 0 30 s12 -12 0 -30z"/><path d="M370 300 c-9 13 -9 22 0 22 s9 -9 0 -22z"/></g>`,
  couvertures: u => `
    <ellipse cx="250" cy="362" rx="175" ry="18" fill="#000" opacity=".25"/>
    ${[[250, 300, '#b8a888'], [250, 225, '#8a7a5a'], [250, 150, '#c8b898']].map(([x, y, c]) => `
    <rect x="${x - 150}" y="${y - 38}" width="300" height="76" rx="38" fill="${c}" stroke="#3a2a1a" stroke-width="6"/>
    <path d="M${x - 70} ${y - 38} v76 M${x + 60} ${y - 38} v76" stroke="#7a2a2a" stroke-width="10" opacity=".8"/>
    <ellipse cx="${x + 150}" cy="${y}" rx="18" ry="36" fill="${c}" stroke="#3a2a1a" stroke-width="5"/>
    <path d="M${x + 150} ${y - 22} c-10 8 -10 36 0 44" stroke="#3a2a1a" stroke-width="3" fill="none"/>`).join('')}`,
  cordeMorel: u => `
    <ellipse cx="250" cy="360" rx="160" ry="20" fill="#000" opacity=".25"/>
    <g fill="none" stroke="#7a5a30" stroke-width="20"><circle cx="220" cy="230" r="110"/><circle cx="220" cy="230" r="82"/><circle cx="220" cy="230" r="54"/></g>
    <g fill="none" stroke="#2a1a0a" stroke-width="3" stroke-dasharray="4 9"><circle cx="220" cy="230" r="110"/><circle cx="220" cy="230" r="82"/><circle cx="220" cy="230" r="54"/></g>
    <path d="M320 270 C360 300 380 320 385 345" stroke="#7a5a30" stroke-width="18" fill="none" stroke-linecap="round"/>
    <path d="M385 345 l0 -10 M370 330 C365 380 410 395 425 360 L415 350" stroke="url(#${u}metal)" stroke-width="14" fill="none" stroke-linecap="round"/>
    <path d="M370 330 C365 380 410 395 425 360" stroke="#1a1a22" stroke-width="3" fill="none"/>`,
  baume: u => `
    <ellipse cx="250" cy="362" rx="130" ry="18" fill="#000" opacity=".25"/>
    <path d="M160 190 C150 260 160 330 250 345 C340 330 350 260 340 190Z" fill="#a8683a" stroke="#3a1a0a" stroke-width="7" stroke-linejoin="round"/>
    <ellipse cx="250" cy="190" rx="92" ry="24" fill="#d8902a" stroke="#3a1a0a" stroke-width="6"/>
    <ellipse cx="250" cy="188" rx="70" ry="15" fill="url(#${u}oil)"/>
    <path d="M180 195 C178 230 186 240 190 260 C194 240 196 220 196 200" fill="url(#${u}oil)" stroke="#7a4a10" stroke-width="3"/>
    <path d="M300 120 L380 60" stroke="#4a3a1a" stroke-width="7" stroke-linecap="round"/>
    <g stroke="#3f7a2a" stroke-width="5" stroke-linecap="round">${[0, 1, 2, 3, 4, 5].map(i => `<path d="M${312 + i * 11} ${112 - i * 8} l-14 -26 M${312 + i * 11} ${112 - i * 8} l24 -6"/>`).join('')}</g>`,
  masse: u => `
    <ellipse cx="250" cy="362" rx="175" ry="18" fill="#000" opacity=".25"/>
    <path d="M80 300 h340 l-20 50 h-300z" fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="6" stroke-linejoin="round"/>
    <path d="M140 300 L360 110" stroke="#8a5a2a" stroke-width="22" stroke-linecap="round"/>
    <path d="M140 300 L360 110" stroke="#3a1a0a" stroke-width="3"/>
    <path d="M318 70 l92 80 -40 46 -92 -80z" fill="url(#${u}stone)" stroke="#12121a" stroke-width="7" stroke-linejoin="round"/>
    <path d="M330 92 l62 54" stroke="#c8c8d8" stroke-width="5" opacity=".6"/>
    <g stroke="#e8e8f0" stroke-width="4" stroke-linecap="round" opacity=".7"><path d="M170 290 l-20 -20 M200 295 l-5 -28 M120 292 l-30 -8"/></g>`,
  clocheMeneuse: u => `
    <ellipse cx="250" cy="362" rx="150" ry="18" fill="#000" opacity=".25"/>
    <path d="M90 140 C120 60 380 60 410 140" stroke="#6a4a2a" stroke-width="26" fill="none" stroke-linecap="round"/>
    <path d="M90 140 C120 60 380 60 410 140" stroke="#2a1a0a" stroke-width="3" fill="none" stroke-dasharray="14 10"/>
    <path d="M395 120 l20 14 -14 10z" fill="#a8844a"/>
    <path d="M250 110 v30" stroke="#5a3a1a" stroke-width="10"/>
    <path d="M190 160 h120 l15 140 h-150z" fill="url(#${u}metal)" stroke="#2a1a08" stroke-width="7" stroke-linejoin="round"/>
    <path d="M220 200 l18 10 -6 18" stroke="#2a1a08" stroke-width="4" fill="none"/>
    <circle cx="250" cy="318" r="16" fill="#5a3a10" stroke="#2a1a08" stroke-width="5"/>`,

  orageSec: u => `
    <rect x="40" y="40" width="420" height="330" fill="#2a2438"/>
    <path d="M40 140 C120 90 200 120 260 80 C330 40 410 90 460 70 L460 40 L40 40Z" fill="#141220"/>
    <path d="M40 370 L140 250 L200 300 L280 210 L360 290 L460 230 L460 370Z" fill="#4a4048" stroke="#1a1418" stroke-width="5"/>
    <path d="M285 70 L250 160 L290 160 L240 260 L300 150 L262 150 L300 70Z" fill="#fff6c0" stroke="#e8c56a" stroke-width="4" stroke-linejoin="round"/>
    <circle cx="245" cy="265" r="30" fill="url(#${u}halo)"/>`,
  pierrier: u => `
    <path d="M40 120 L460 330 L460 370 L40 370Z" fill="#8a8072" stroke="#3a3228" stroke-width="5"/>
    <g fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="4">${[[120, 190, 26], [190, 230, 20], [250, 255, 30], [330, 300, 22], [380, 315, 16], [160, 270, 14]].map(([x, y, r]) => `<path d="M${x - r} ${y} l${r * .6} ${-r} l${r * 1.2} ${r * .2} l${r * .3} ${r} l${-r * 1.4} ${r * .4}z"/>`).join('')}</g>
    <g stroke="#e8dcc0" stroke-width="5" stroke-linecap="round" opacity=".6"><path d="M95 160 l-30 -10 M165 200 l-30 -14 M225 225 l-34 -14"/></g>`,
  chevrier: u => `
    <path d="M40 300 C160 270 320 280 460 300 L460 370 L40 370Z" fill="#9aa860"/>
    <circle cx="140" cy="160" r="22" fill="#e8c8a0" stroke="#3a2a1a" stroke-width="5"/>
    <path d="M115 185 h50 l10 100 h-70z" fill="#8a5a3a" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M118 290 v30 M160 290 v30" stroke="#2a1a0a" stroke-width="10" stroke-linecap="round"/>
    <path d="M190 120 C210 110 215 130 205 140 L180 330" stroke="#6a4a2a" stroke-width="8" fill="none" stroke-linecap="round"/>
    ${[[300, 260], [390, 285]].map(([x, y]) => `<g fill="#e8e0d0" stroke="#2a2a2a" stroke-width="5"><ellipse cx="${x}" cy="${y}" rx="42" ry="24"/><path d="M${x + 38} ${y - 12} l24 -24 l10 20z"/><path d="M${x + 58} ${y - 36} c6 -14 -4 -22 -14 -20 M${x + 64} ${y - 34} c10 -12 4 -22 -6 -22" fill="none"/></g><path d="M${x - 25} ${y + 20} v26 M${x + 25} ${y + 20} v26" stroke="#2a2a2a" stroke-width="7"/>`).join('')}`,
  taons: u => `
    <circle cx="380" cy="100" r="46" fill="#ffd36a" stroke="#c9963e" stroke-width="5"/>
    <path d="M40 320 C160 300 340 310 460 320 L460 370 L40 370Z" fill="#c8b070"/>
    <circle cx="200" cy="200" r="22" fill="#e8c8a0" stroke="#3a2a1a" stroke-width="5"/>
    <path d="M178 222 h44 l12 100 h-68z" fill="#5a6a8a" stroke="#1a1a2a" stroke-width="5"/>
    <path d="M222 240 l50 -40" stroke="#5a6a8a" stroke-width="16" stroke-linecap="round"/>
    <g fill="#1a1a14">${[[140, 150], [170, 130], [230, 140], [260, 170], [120, 190], [250, 120], [290, 150], [150, 240], [270, 210], [200, 110], [110, 150], [300, 190]].map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="7" ry="5"/><path d="M${x - 6} ${y - 4} l-6 -8 M${x + 6} ${y - 4} l6 -8" stroke="#8a8a9a" stroke-width="3"/>`).join('')}</g>`,
  fraises: u => `
    <path d="M40 330 C160 300 340 300 460 330 L460 370 L40 370Z" fill="#4a6a2a"/>
    <g fill="url(#${u}leaf)" stroke="#1f3a14" stroke-width="4">${[[120, 250], [380, 240], [250, 300]].map(([x, y]) => `<path d="M${x} ${y} c-50 -10 -60 -60 -20 -70 c10 -30 50 -30 60 0 c40 10 30 60 -20 70z"/>`).join('')}</g>
    ${[[190, 200], [260, 180], [320, 220], [230, 260]].map(([x, y]) => `<path d="M${x} ${y + 40} C${x - 30} ${y + 10} ${x - 28} ${y - 20} ${x} ${y - 20} C${x + 28} ${y - 20} ${x + 30} ${y + 10} ${x} ${y + 40}Z" fill="#d83a3a" stroke="#5a0a0a" stroke-width="4"/><path d="M${x - 16} ${y - 20} l16 -14 l16 14" stroke="#3f7a2a" stroke-width="6" fill="none"/><g fill="#ffe08a">${[[-8, 0], [8, 2], [0, 16], [-10, 18], [10, 20]].map(([a, b]) => `<circle cx="${x + a}" cy="${y + b}" r="2.5"/>`).join('')}</g>`).join('')}`,
  vipereSoleil: u => `
    <circle cx="380" cy="90" r="40" fill="#ffd36a" stroke="#c9963e" stroke-width="5"/>
    <path d="M80 330 C100 250 400 250 420 330 Z" fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="6"/>
    <path d="M160 285 C160 240 340 240 340 285 C340 315 180 315 190 285 C200 260 300 260 300 285 C300 300 240 300 240 285" fill="none" stroke="#6a6a52" stroke-width="22" stroke-linecap="round"/>
    <path d="M160 285 C160 240 340 240 340 285 C340 315 180 315 190 285 C200 260 300 260 300 285 C300 300 240 300 240 285" fill="none" stroke="#2a2a1a" stroke-width="4" stroke-dasharray="10 12"/>
    <path d="M160 285 C150 240 120 230 100 240" stroke="#6a6a52" stroke-width="20" fill="none" stroke-linecap="round"/>
    <circle cx="98" cy="236" r="4" fill="#e8c56a"/>`,
  ruisseau: u => `
    <path d="M40 60 h420 v310 h-420z" fill="#7a7266"/>
    <path d="M230 60 C200 140 300 180 260 250 C230 300 280 340 260 370 L300 370 C320 330 270 300 300 250 C340 180 240 140 270 60Z" fill="url(#${u}water)" stroke="#1a3a5a" stroke-width="4"/>
    <g fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="4">${[[150, 140, 40], [350, 200, 46], [160, 300, 50], [380, 330, 36], [200, 220, 24]].map(([x, y, r]) => `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * .6}"/>`).join('')}</g>
    <g stroke="#fff" stroke-width="3" opacity=".7" fill="none"><path d="M245 120 c10 6 20 6 28 0 M262 220 c10 6 20 6 28 0 M268 320 c8 5 16 5 24 0"/></g>`,
  muletier: u => `
    <path d="M40 320 C160 300 340 300 460 320 L460 370 L40 370Z" fill="#b8a070"/>
    <path d="M150 230 C150 180 330 180 340 230 L340 260 C300 270 190 270 150 260Z" fill="#6a5a4a" stroke="#1a1410" stroke-width="6"/>
    <path d="M335 225 L380 150 L410 160 L395 240" fill="#6a5a4a" stroke="#1a1410" stroke-width="6" stroke-linejoin="round"/>
    <path d="M385 150 l-6 -40 l14 34 M402 156 l8 -40 l2 40" stroke="#1a1410" stroke-width="6" fill="#6a5a4a"/>
    <path d="M170 260 v60 M210 262 v58 M290 262 v58 M330 260 v60" stroke="#3a2a1a" stroke-width="12" stroke-linecap="round"/>
    <path d="M180 190 h140 v-40 c0 -30 -140 -30 -140 0z" fill="#8a6a3a" stroke="#2a1a0a" stroke-width="5"/>
    <rect x="160" y="185" width="50" height="60" rx="8" fill="#a8844a" stroke="#2a1a0a" stroke-width="5"/><rect x="290" y="185" width="50" height="60" rx="8" fill="#a8844a" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M155 220 C120 230 110 260 120 280" stroke="#3a2a1a" stroke-width="6" fill="none"/>`,
  clocheRoche: u => `
    <path d="M40 370 L180 90 L250 160 L320 70 L460 370Z" fill="url(#${u}stone)" stroke="#12121a" stroke-width="6" stroke-linejoin="round"/>
    <path d="M215 250 C215 200 285 200 285 250 L295 300 H205Z" fill="#2a2a32" stroke="#c9963e" stroke-width="4" stroke-dasharray="8 6" opacity=".9"/>
    <circle cx="250" cy="310" r="10" fill="#c9963e" opacity=".8"/>
    <g fill="none" stroke="#e8c56a" stroke-width="4" opacity=".55"><path d="M170 270 C150 240 150 210 170 180 M140 285 C110 240 110 200 140 160 M330 270 C350 240 350 210 330 180 M360 285 C390 240 390 200 360 160"/></g>`,
  mirage: u => `
    <rect x="40" y="40" width="420" height="330" fill="#e8c890"/>
    <circle cx="250" cy="110" r="44" fill="#fff0b0" opacity=".9"/>
    <path d="M40 260 L460 260 L460 370 L40 370Z" fill="#c8a060"/>
    <g fill="none" stroke="#f8e8c0" stroke-width="4" opacity=".8">${[200, 225, 280, 305].map(y => `<path d="M60 ${y} c30 -8 50 8 80 0 s50 8 80 0 s50 8 80 0 s50 8 80 0 s50 8 80 0"/>`).join('')}</g>
    <g opacity=".75"><circle cx="330" cy="215" r="8" fill="#fff"/><path d="M322 224 h16 l6 36 h-28z" fill="#fff"/><path d="M338 230 l14 -14" stroke="#fff" stroke-width="4"/></g>`,
  bouquetinCorniche: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#9ab8d0"/>
    <path d="M240 370 L240 270 L460 250 L460 370Z" fill="url(#${u}stone)" stroke="#12121a" stroke-width="6"/>
    <path d="M300 255 C300 210 380 205 400 230 L400 255Z" fill="#8a6a4a" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M395 230 l15 -40 l22 8 l-12 34z" fill="#8a6a4a" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M412 192 C400 150 360 130 340 150 C360 150 380 170 395 196" fill="#c8b898" stroke="#2a1a0a" stroke-width="5"/>
    <path d="M425 196 C430 150 410 125 390 128 C405 140 415 165 415 195" fill="#c8b898" stroke="#2a1a0a" stroke-width="4"/>
    <path d="M310 255 v-2 M330 255 v0" stroke="#2a1a0a" stroke-width="8"/>
    <path d="M40 370 L120 300 L180 330 L240 290 L240 370Z" fill="#6a6a7a"/>`,
  nuageCrete: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#b8c8d8"/>
    <path d="M40 370 L190 120 L260 200 L320 150 L460 370Z" fill="url(#${u}stone)" stroke="#12121a" stroke-width="6" stroke-linejoin="round"/>
    <path d="M190 120 L215 160 L170 160Z M320 150 L340 180 L300 180Z" fill="#f0f4f8"/>
    <g fill="#f4f6f8" stroke="#8a9aaa" stroke-width="4"><path d="M90 220 C70 180 130 160 150 180 C170 140 240 140 260 175 C290 150 350 160 350 195 C400 190 420 240 380 250 L110 250 C70 250 70 225 90 220Z"/></g>`,
  trainard: u => `
    <path d="M40 310 C160 290 340 300 460 310 L460 370 L40 370Z" fill="#a8a088"/>
    <path d="M140 300 C130 250 230 250 230 300Z" fill="url(#${u}stone)" stroke="#1a1a22" stroke-width="5"/>
    <circle cx="200" cy="170" r="22" fill="#e8c8a0" stroke="#3a2a1a" stroke-width="5"/>
    <path d="M176 160 c0 -26 48 -26 48 0z" fill="#8a8a9a" stroke="#1a1a22" stroke-width="4"/>
    <path d="M175 195 h50 l8 70 h-66z" fill="#7a2a2a" stroke="#2a0a0a" stroke-width="5"/>
    <path d="M225 265 L310 285 L320 300 M175 265 L250 300" stroke="#3a3a4a" stroke-width="14" stroke-linecap="round"/>
    <path d="M318 296 h20" stroke="#e8e0d0" stroke-width="16" stroke-linecap="round"/>
    <path d="M360 330 L440 300 M380 300 L400 340" stroke="#5a3a1a" stroke-width="8" stroke-linecap="round"/><path d="M372 296 C390 320 410 330 430 330" stroke="#2a2a2a" stroke-width="3" fill="none"/>`,
  grele: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#6a7484"/>
    <path d="M70 150 C40 110 100 70 140 95 C160 50 250 50 270 95 C300 70 380 80 380 125 C430 125 440 175 400 180 L100 180 C60 180 50 160 70 150Z" fill="#3a4250" stroke="#1a1e26" stroke-width="5"/>
    <g fill="#f0f4f8" stroke="#8a9aaa" stroke-width="2">${[[110, 220], [160, 260], [210, 215], [260, 280], [300, 230], [350, 270], [130, 310], [230, 330], [330, 320], [390, 225], [180, 350], [290, 355]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="9"/>`).join('')}</g>
    <g stroke="#c8d0d8" stroke-width="2" opacity=".6">${[[110, 220], [210, 215], [300, 230], [390, 225]].map(([x, y]) => `<path d="M${x + 6} ${y - 12} l8 -18"/>`).join('')}</g>`,
  lingeBuisson: u => `
    <path d="M40 320 C160 300 340 300 460 320 L460 370 L40 370Z" fill="#8a8a6a"/>
    <g fill="#3f5a2a" stroke="#1f2a14" stroke-width="5">${[[180, 280, 60], [270, 260, 70], [340, 290, 55]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}"/>`).join('')}</g>
    <path d="M140 210 C200 190 220 230 260 205 C300 180 320 220 370 200" stroke="#f4f4f8" stroke-width="30" fill="none" stroke-linecap="round"/>
    <path d="M150 205 l20 18 M190 200 l20 20 M230 210 l18 18 M270 200 l20 18 M310 200 l18 18 M345 204 l16 16" stroke="#b8c0c8" stroke-width="4"/>
    <g fill="#141418">${[[200, 240], [260, 235], [320, 238]].map(([x, y]) => `<path d="M${x} ${y} c-8 14 -8 24 0 24 s8 -10 0 -24z"/>`).join('')}</g>`,
  truitesFlaque: u => `
    <path d="M40 60 h420 v310 h-420z" fill="#d8d0b8"/>
    <g fill="#f0ece0" stroke="#8a8270" stroke-width="3">${[[80, 100], [420, 120], [90, 330], [430, 320], [250, 80]].map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="26" ry="16"/>`).join('')}</g>
    <ellipse cx="250" cy="230" rx="170" ry="100" fill="url(#${u}water)" stroke="#5a6a5a" stroke-width="6" opacity=".9"/>
    ${[[200, 210, 1], [300, 250, -1]].map(([x, y, d]) => `<g transform="translate(${x} ${y}) scale(${d} 1)"><path d="M-50 0 C-30 -20 30 -20 50 0 C30 20 -30 20 -50 0Z" fill="#8a8a5a" stroke="#2a2a1a" stroke-width="4"/><path d="M50 0 l22 -16 v32z" fill="#8a8a5a" stroke="#2a2a1a" stroke-width="4"/><circle cx="-34" cy="-4" r="4" fill="#1a1a14"/><g fill="#c84a3a">${[-10, 6, 20].map(a => `<circle cx="${a}" cy="-4" r="3"/>`).join('')}</g></g>`).join('')}`,
  boisMort: u => `
    <path d="M40 310 C160 290 340 300 460 310 L460 370 L40 370Z" fill="#e8eef5"/>
    <g stroke-linecap="round">
      <path d="M90 320 L380 270" stroke="#8a6a4a" stroke-width="22"/><path d="M120 300 L420 330" stroke="#a8845a" stroke-width="18"/><path d="M150 330 L350 300" stroke="#7a5a3a" stroke-width="16"/>
      <path d="M240 290 L270 240 M310 280 L330 250 M200 318 L190 280" stroke="#6a4a2a" stroke-width="7"/></g>
    <g stroke="#2a1a0a" stroke-width="3" fill="none" opacity=".7"><path d="M110 315 L360 272 M140 302 L400 327"/></g>
    <g fill="#c8a04a">${[[270, 240], [330, 250], [190, 280]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4"/>`).join('')}</g>`,
  nuitFroide: u => `
    <path d="M40 40 h420 v330 h-420z" fill="#141a30"/>
    <circle cx="370" cy="100" r="34" fill="#e8eef5"/><circle cx="385" cy="92" r="30" fill="#141a30"/>
    <g fill="#fff">${[[90, 80], [150, 130], [210, 70], [260, 120], [120, 190], [300, 60], [430, 160], [60, 150]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3"/>`).join('')}</g>
    <path d="M40 370 L160 200 L230 260 L320 180 L460 370Z" fill="#3a4258" stroke="#0a0e18" stroke-width="5"/>
    <path d="M160 200 L185 235 L140 235Z M320 180 L345 215 L295 215Z" fill="#e8eef5"/>
    <circle cx="230" cy="300" r="16" fill="#c8a080" stroke="#1a1410" stroke-width="4"/>
    <path d="M205 320 C205 300 255 300 255 320 L262 370 H198Z" fill="#4a3a2a" stroke="#1a1410" stroke-width="5"/>
    <g fill="none" stroke="#c8d8e8" stroke-width="4" opacity=".7"><path d="M250 292 c14 -6 18 -16 30 -14 M252 300 c16 -2 26 -10 36 -6"/></g>`,
});
const ICON_ART = { herb: 'herbes', flask: 'huile', drop: 'eau', person: 'poupee', key: 'cle', scroll: 'lettre' };

const defs = u => `
  <linearGradient id="${u}parch" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3e4bf"/><stop offset=".6" stop-color="#e6d0a0"/><stop offset="1" stop-color="#cfb27a"/></linearGradient>
  <radialGradient id="${u}vig" cx="50%" cy="45%" r="70%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#4a2e10" stop-opacity=".45"/></radialGradient>
  <linearGradient id="${u}rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2c2"/><stop offset=".35" stop-color="#c9963e"/><stop offset=".7" stop-color="#6a4212"/><stop offset="1" stop-color="#e8c06a"/></linearGradient>
  <radialGradient id="${u}scene" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="#5a4a3a"/><stop offset=".7" stop-color="#2a1e16"/><stop offset="1" stop-color="#120c08"/></radialGradient>
  <linearGradient id="${u}leaf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b8e06a"/><stop offset="1" stop-color="#3f7a2a"/></linearGradient>
  <linearGradient id="${u}leaf2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8f08a"/><stop offset="1" stop-color="#5a9a3a"/></linearGradient>
  <linearGradient id="${u}glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfe6e0" stop-opacity=".55"/><stop offset=".5" stop-color="#8ab0a8" stop-opacity=".35"/><stop offset="1" stop-color="#3a5a5a" stop-opacity=".6"/></linearGradient>
  <linearGradient id="${u}oil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd36a"/><stop offset="1" stop-color="#b8701a"/></linearGradient>
  <linearGradient id="${u}water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe6ff"/><stop offset="1" stop-color="#3a7ab8"/></linearGradient>
  <linearGradient id="${u}fire" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ff7a2a"/><stop offset=".5" stop-color="#ffb347"/><stop offset="1" stop-color="#fff0a0"/></linearGradient>
  <radialGradient id="${u}halo"><stop offset="0" stop-color="#fff6c0" stop-opacity=".55"/><stop offset="1" stop-color="#fff6c0" stop-opacity="0"/></radialGradient>
  <linearGradient id="${u}cloth" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8665a"/><stop offset="1" stop-color="#8a2a2a"/></linearGradient>
  <linearGradient id="${u}metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0d890"/><stop offset=".5" stop-color="#a87a2a"/><stop offset="1" stop-color="#5a3a10"/></linearGradient>
  <linearGradient id="${u}gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0b0"/><stop offset=".5" stop-color="#e0a83c"/><stop offset="1" stop-color="#7a4a10"/></linearGradient>
  <linearGradient id="${u}stone" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8a8a9a"/><stop offset=".6" stop-color="#4a4a5a"/><stop offset="1" stop-color="#22222c"/></linearGradient>
  <linearGradient id="${u}paper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf0d0"/><stop offset="1" stop-color="#d8bf88"/></linearGradient>
  <linearGradient id="${u}bread" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8a050"/><stop offset="1" stop-color="#8a4a1a"/></linearGradient>
  <linearGradient id="${u}gem" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d0a0ff"/><stop offset="1" stop-color="#4a1a8a"/></linearGradient>
  <linearGradient id="${u}leather" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a2a18"/><stop offset=".5" stop-color="#2a160c"/><stop offset="1" stop-color="#160a04"/></linearGradient>`;

/**
 * Recto d'une carte d'objet. item = { name, type, desc, effect, code, art, icon }
 * opts.width / opts.height : taille CSS (par défaut 63 mm × 88 mm pour l'impression)
 */
export function itemCardSVG(item, { width = `${CARD_MM.w}mm`, height = `${CARD_MM.h}mm`, cls = 'item-card' } = {}) {
  const u = `ic${++uid}_`;
  const type = item.type || (item.keep ? 'conso' : 'quete');
  const tc = TYPE_COLORS[type] || '#a2782a';
  const artKey = ART[item.art] ? item.art : ICON_ART[item.icon];
  const art = artKey ? ART[artKey](u) : `<svg x="110" y="60" width="280" height="280" viewBox="0 0 24 24">${iconSVGString(item.icon || 'coin', '#e8c56a', 1.4).replace(/^<svg[^>]*>|<\/svg>$/g, '').replace(/^/, '<g fill="none" stroke="#e8c56a" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">') + '</g>'}</svg>`;
  const name = item.name || '?', tl = item.typeLabel || ITEM_TYPES[type] || type;
  const nameSize = name.length > 24 ? 29 : name.length > 19 ? 33 : name.length > 16 ? 40 : 46;
  let lines = wrap(item.effect || item.desc || '', 26), fs = 34;
  if (lines.length > 4) { lines = wrap(item.effect || item.desc || '', 31).slice(0, 6); fs = 28; }
  return `<svg class="${cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 630 880" width="${width}" height="${height}" role="img" aria-label="Carte ${esc(name)}">
  <defs>${defs(u)}<clipPath id="${u}clip"><rect x="62" y="150" width="506" height="400" rx="18"/></clipPath></defs>
  <rect width="630" height="880" rx="34" fill="#1a1008"/>
  <rect x="14" y="14" width="602" height="852" rx="26" fill="url(#${u}rim)"/>
  <rect x="26" y="26" width="578" height="828" rx="20" fill="url(#${u}parch)"/>
  <rect x="26" y="26" width="578" height="828" rx="20" fill="url(#${u}vig)"/>
  <rect x="40" y="40" width="550" height="800" rx="16" fill="none" stroke="#7a5a2a" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>
  <!-- titre -->
  <path d="M60 60 h510 l-14 36 l14 36 h-510 l14 -36z" fill="#2a1a0c" stroke="url(#${u}rim)" stroke-width="5"/>
  <text x="315" y="${96 + nameSize * 0.34}" text-anchor="middle" font-family="Cinzel, Georgia, serif" font-weight="700" font-size="${nameSize}" fill="#f6e2a8">${esc(name)}</text>
  <!-- illustration -->
  <rect x="58" y="146" width="514" height="408" rx="22" fill="url(#${u}rim)"/>
  <g clip-path="url(#${u}clip)"><rect x="62" y="150" width="506" height="400" fill="url(#${u}scene)"/>
    <circle cx="315" cy="330" r="190" fill="url(#${u}halo)" opacity=".5"/>
    <g transform="translate(65 150)">${art}</g></g>
  <!-- type -->
  <path d="M120 540 h390 l-20 26 20 26 h-390 l20 -26z" fill="${tc}" stroke="#1a1008" stroke-width="4"/>
  <text x="315" y="576" text-anchor="middle" font-family="Cinzel, Georgia, serif" font-weight="700" font-size="${tl.length > 14 ? 21 : 26}" fill="#fff6dc" letter-spacing="${tl.length > 14 ? 1 : 3}">${esc(tl.toUpperCase())}</text>
  <!-- effet -->
  <rect x="62" y="608" width="506" height="196" rx="14" fill="#fff8e4" fill-opacity=".55" stroke="#8a6a3a" stroke-width="3"/>
  <text font-family="'EB Garamond', Georgia, serif" font-size="${fs}" fill="#2a1a0c" text-anchor="middle">${lines.map((l, i) => `<tspan x="315" y="${706 - (lines.length - 1) * fs * 0.62 + i * fs * 1.24}">${esc(l)}</tspan>`).join('')}</text>
  <!-- pied -->
  <text x="70" y="836" font-family="Cinzel, Georgia, serif" font-size="20" fill="#6a4a1a" letter-spacing="2">GRIMOIRE · BRUMEVAL</text>
  <rect x="452" y="812" width="116" height="34" rx="8" fill="#2a1a0c"/>
  <text x="510" y="837" text-anchor="middle" font-family="Cinzel, Georgia, serif" font-weight="700" font-size="24" fill="#f6e2a8">${esc(item.code || 'O-??')}</text>
</svg>`;
}

/** Verso commun des cartes d'objets */
export function cardBackSVG({ width = `${CARD_MM.w}mm`, height = `${CARD_MM.h}mm`, cls = 'item-card back' } = {}) {
  const u = `cb${++uid}_`;
  const rays = Array.from({ length: 16 }, (_, i) => { const a = i * Math.PI / 8, r1 = i % 2 ? 70 : 60, r2 = i % 2 ? 150 : 185; return `<path d="M${315 + Math.cos(a) * r1} ${440 + Math.sin(a) * r1} L${315 + Math.cos(a) * r2} ${440 + Math.sin(a) * r2}"/>`; }).join('');
  return `<svg class="${cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 630 880" width="${width}" height="${height}" role="img" aria-label="Verso carte objet">
  <defs>${defs(u)}<pattern id="${u}pat" width="60" height="60" patternUnits="userSpaceOnUse"><path d="M30 4 L56 30 L30 56 L4 30Z" fill="none" stroke="#c9963e" stroke-opacity=".18" stroke-width="3"/></pattern></defs>
  <rect width="630" height="880" rx="34" fill="#1a1008"/>
  <rect x="14" y="14" width="602" height="852" rx="26" fill="url(#${u}rim)"/>
  <rect x="26" y="26" width="578" height="828" rx="20" fill="url(#${u}leather)"/>
  <rect x="26" y="26" width="578" height="828" rx="20" fill="url(#${u}pat)"/>
  <rect x="52" y="52" width="526" height="776" rx="16" fill="none" stroke="url(#${u}rim)" stroke-width="5"/>
  <rect x="66" y="66" width="498" height="748" rx="12" fill="none" stroke="#c9963e" stroke-opacity=".5" stroke-width="2"/>
  <g stroke="url(#${u}rim)" stroke-width="7" stroke-linecap="round">${rays}</g>
  <circle cx="315" cy="440" r="118" fill="#1a0e06" stroke="url(#${u}rim)" stroke-width="10"/>
  <circle cx="315" cy="440" r="96" fill="none" stroke="#c9963e" stroke-opacity=".6" stroke-width="3"/>
  <g transform="translate(315 440)" fill="none" stroke="url(#${u}rim)" stroke-width="9" stroke-linecap="round" stroke-linejoin="round">
    <path d="M-40 -55 h80 v110 h-80z M-40 -55 c-25 0 -25 30 0 30 M-20 -30 h40 M-20 -5 h40 M-20 20 h30"/>
  </g>
  <text x="315" y="160" text-anchor="middle" font-family="Cinzel, Georgia, serif" font-weight="700" font-size="54" fill="#e8c06a" letter-spacing="8">OBJET</text>
  <text x="315" y="760" text-anchor="middle" font-family="Cinzel, Georgia, serif" font-size="30" fill="#c9963e" letter-spacing="6">GRIMOIRE</text>
</svg>`;
}
