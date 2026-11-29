#!/usr/bin/env python3
"""Cartes de l'Acte I : planches physiques (tuiles hexagonales codées) et cartes des étapes.

Une PLANCHE = un jeu de tuiles physiques (illustration découpée) : A Bas-Pays, B Haut-Pays,
C Château de Merlange, P Vieille-Ronce (tuiles du Prologue + extension « hiver »).
Chaque tuile a un code imprimé stable : <planche>-<lettre du terrain><numéro> (ex. A-F07),
le numéro est unique dans la planche (ordre ligne par ligne). Les tuiles du Prologue gardent
leur code d'origine (V-01…), avec un verso « hiver » pour l'Étape V.

Une ÉTAPE = un assemblage de morceaux de planches (décalage de lignes PAIR pour garder le
voisinage des lignes « odd-r »). Le script écrit :
  levels/maps/<étape>.map.json  : hexMap, tiles (terrain, code, label), cases des lieux
  docs/cartes/<nom>.svg         : plans pour l'auteur et l'illustrateur
Lancer : python3 tools/maps/acte1.py
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = {'V': 'village', 'F': 'forest', 'P': 'plains', 'R': 'rock', 'M': 'swamp', 'U': 'ruins', 'C': 'burned',
     'N': 'snow', 'X': 'crypt', 'E': 'water', 'G': 'ice'}
LETTER = {v: k for k, v in T.items()}
COLOR = {'village': '#b8a98c', 'forest': '#5c6b3d', 'plains': '#8d9a5a', 'rock': '#6d6a67', 'swamp': '#5f5a3a', 'ruins': '#9b9488',
         'burned': '#3b302a', 'snow': '#dfe3e8', 'crypt': '#4a4440', 'water': '#2f4a5c', 'ice': '#b9d3e0'}

# ------------------------------------------------------------------ planches
# Une lettre par case (colonne), '.' = pas de tuile. Lignes « odd-r » : les lignes impaires sont décalées d'une demi-case vers la droite.
SHEETS = {
 'A': {  # Le Bas-Pays : la Lente coule du nord (Vieille-Ronce) vers le sud (Merlange). Rive ouest jouable.
  'name': 'Le Bas-Pays',
  'rows': [
   '..FFPVE.',   # r0  berge sous Vieille-Ronce, moulins
   '.FFFPPE.',   # r1  forêt de la Berge
   '.FFRPME.',   # r2  calvaire des Noyés
   'FFPPPMEE',   # r3
   '.FPVVMEE',   # r4  Grève-Basse
   '.MMPVMEE',   # r5  maison de Ragnier, la Fosse
   'MMMMPMEE',   # r6  marais des Joncs
   '.PPPPMEE',   # r7  route des réfugiés
   '.PVVPPE.',   # r8  Merlange
   'RRVVUPE.',   # r9  château, Merlange, prieuré
   '.RRPUME.',   # r10 cimetière
   '..RPPME.',   # r11 bac de Merlange
  ],
  'places': {  # (col, row): (id, nom, rôle)
   (4, 0): ('berge', 'Berge sous Vieille-Ronce', 'Départ de l\'Étape I. Traces de pieds nus.'),
   (5, 0): ('moulins', 'Les moulins à eau', 'Roue prise par la glace ; le meunier témoin.'),
   (2, 1): ('foretBerge', 'Forêt de la Berge', 'Raccourci, loups d\'hiver.'),
   (1, 2): ('clairiere', 'Clairière aux loups', 'Tanière des loups d\'hiver.'),
   (3, 2): ('calvaire', 'Calvaire des Noyés', 'Croix aux vêtements des repêchés ; bonnet brodé H.'),
   (0, 3): ('rebouteux', 'Cabane du rebouteux', 'Soins, cataplasme contre le froid.'),
   (3, 4): ('greve', 'Grève-Basse', 'Village de passeurs sur pilotis.'),
   (4, 5): ('ragnier', 'Maison de Ragnier', 'Le chef des passeurs (père de Sélène).'),
   (4, 4): ('pontons', 'Les pontons', 'Barques ; départ par l\'eau.'),
   (2, 5): ('joncs', 'Marais des Joncs', 'Noyés debout dans l\'eau ; enlisement.'),
   (0, 6): ('tourbiere', 'La tourbière', 'Cache de la patrouille du baron.'),
   (6, 5): ('fosse', 'La Fosse aux Dames', 'Tourbillon qui ne gèle jamais. Fin du chemin de Lise. Vieux Silure.'),
   (3, 7): ('route', 'Route des réfugiés', 'Charrettes, réfugiés de la crue.'),
   (1, 8): ('campRefugies', 'Camp des réfugiés', 'Toiles, feux de tourbe.'),
   (2, 8): ('brochet', 'Taverne du Brochet', 'Taverne de Merlange ; Hamelin y recrute.'),
   (3, 8): ('marche', 'Marché de Merlange', 'Crieur, affiches du baron.'),
   (2, 9): ('pilori', 'Place du pilori', 'La potence neuve.'),
   (3, 9): ('porteBourg', 'Porte du bourg', 'Entrée de Merlange.'),
   (0, 9): ('chateau', 'Château de Merlange', 'Le baron. Entrée vers la planche C.'),
   (4, 9): ('prieure', 'Prieuré de Sainte-Aude', 'Mère Ide ; Aubrin caché dans la crypte.'),
   (4, 10): ('bibliotheque', 'Bibliothèque basse', 'Inondée au printemps ; chroniques.'),
   (5, 10): ('cimetiere', 'Cimetière de Merlange', 'Vidé par la crue : morts en suaire.'),
   (5, 11): ('bac', 'Bac de Merlange', 'Passage du fleuve, gardé.'),
  },
 },
 'B': {  # Le Haut-Pays : on remonte la Lente vers sa Source (en haut). Lit asséché en été.
  'name': 'Le Haut-Pays',
  'rows': [
   '..NEN...',   # r0  la Source
   '.NNGNN..',   # r1  glacier
   '.NGGNR..',   # r2  crevasses
   '..NNRRR.',   # r3  col / haut des gorges
   '.FNRRRR.',   # r4  gorges
   'FFNPRRR.',   # r5  refuge des bergers
   'FFFPRUR.',   # r6  cabane de la Rousse
   '.FFPRRR.',   # r7  carrière de Pierrefeu
   '.FFPVRR.',   # r8  village de Pierrefeu
   '.FFPPR..',   # r9
   '..FFPP..',   # r10 forêt de pins
   '...FP...',   # r11 route du Haut-Pays (départ)
  ],
  'places': {
   (4, 11): ('routeHaut', 'Route du Haut-Pays', 'Départ de l\'Étape III.'),
   (2, 10): ('pins', 'Forêt de pins', 'Chaleur, résine, serpents.'),
   (4, 8): ('pierrefeu', 'Pierrefeu', 'Village des carriers ; Douce (mère de Brann).'),
   (5, 7): ('carriere', 'La carrière', 'Silex noirs, treuils, éboulements.'),
   (5, 6): ('cabaneRousse', 'Cabane de la Rousse', 'Ruine d\'Aldegonde ; carnet sous l\'âtre.'),
   (3, 6): ('litSec', 'Lit asséché de la Lente', 'Le fleuve n\'est plus qu\'un filet d\'eau.'),
   (2, 5): ('refuge', 'Refuge des bergers', 'Repos ; chemin du col.'),
   (5, 4): ('gorges', 'Les gorges', 'Passerelles, éboulements ; raccourci.'),
   (2, 4): ('col', 'Col des Dents Grises', 'Neige, loups, froid.'),
   (6, 3): ('hautGorges', 'Haut des gorges', 'Sortie des gorges.'),
   (3, 2): ('glacier', 'Le glacier', 'Crevasses, morts pris dans la glace.'),
   (1, 1): ('grottes', 'Grottes de glace', 'Abri ; d\'autres sont montés avant vous.'),
   (4, 1): ('cirque', 'Le cirque noir', 'Hutte de Mabile.'),
   (3, 0): ('source', 'La Source', 'Bassin noir, pierre du marché, lavandières.'),
  },
 },
 'C': {  # Château de Merlange (intérieur) + souterrain vers le prieuré
  'name': 'Château de Merlange',
  'rows': [
   'XXU.',       # r0  archives, grande salle, poterne
   'XXXV',       # r1  tour des dames, chapelle castrale, cuisines, cour (touche le château)
   'XXX.',       # r2  chambre d'Ermeline, escalier des servantes, crypte
   'EX..',       # r3  citerne, souterrain
  ],
  'places': {
   (0, 0): ('archives', 'Les archives', 'Copie du marché, reçus d\'Odon, contrat des héros.'),
   (1, 0): ('salle', 'La grande salle', 'Le baron reçoit.'),
   (2, 0): ('poterne', 'La poterne', 'Petite porte des gardes (Gaspard ?). Accès secret depuis le dehors.'),
   (0, 1): ('tourDames', 'Tour des dames', 'Ermeline sur les marches.'),
   (1, 1): ('chapelleCastrale', 'Chapelle castrale', 'Tombeaux des barons : « Je compte ».'),
   (2, 1): ('cuisines', 'Les cuisines', 'Une servante qui ne dit rien.'),
   (3, 1): ('cour', 'La cour', 'Gardes, chiens. Touche la porte du château.'),
   (0, 2): ('chambre', 'Chambre d\'Ermeline', 'La fille du baron.'),
   (1, 2): ('escalier', 'Escalier des servantes', 'Descend vers la citerne.'),
   (2, 2): ('crypteChateau', 'Crypte du château', 'Arrivée du souterrain.'),
   (0, 3): ('citerne', 'La citerne', 'Eau noire reliée à la Lente. Fin du chemin de Lise (Étape IV).'),
   (1, 3): ('souterrain', 'Le souterrain', 'Muré, mal. Accès secret depuis la crypte du prieuré.'),
  },
 },
 'P': {  # Vieille-Ronce : tuiles du Prologue (lignes 2 à 6 ici) + extension pour l'hiver de l'Étape V
  'name': 'Vieille-Ronce (hiver)',
  'rows': [
   '...NG.F...',  # r0  bois du nord, Lente gelée, rive est
   '..NNG.FF..',  # r1
   '...FNGFF..',  # r2  tanière (prologue r0)
   '..FFNGFU..',  # r3  verger, camp (prologue r1) ; maison d'Hersende ; rive est
   '.VVVPMVUU.',  # r4  forge, hameau, plaine, gué, pont, ruines, tour (prologue r2)
   '..CPNGGFF.',  # r5  moulin (prologue r3)
   '..UURGGF..',  # r6  chapelle, cache (prologue r4) ; cimetière
   '...NNGG...',  # r7  champs gelés, grand bras
  ],
  'places': {
   (1, 4): ('maisonHersende', 'Maison d\'Hersende', 'Départ de Lise et d\'Hersende (Étape V).'),
   (3, 4): ('hameau', 'Hameau de Vieille-Ronce', 'Auberge de Berthe (prologue).'),
   (2, 4): ('forge', 'Forge de Mathilde', 'Lanterne du Gardien (prologue).'),
   (2, 3): ('verger', 'Verger de la Combe', 'Le pommier : tombe d\'Aldegonde (prologue).'),
   (3, 3): ('camp', 'Camp du chasseur', 'Cabane d\'Aubrin à l\'Étape V (prologue).'),
   (3, 2): ('taniere', 'Tanière des loups', 'Vide (prologue).'),
   (2, 5): ('moulin', 'Moulin brûlé', 'Prologue : moulin ; brûlé à l\'Étape V.'),
   (3, 6): ('chapelle', 'Chapelle de la Brume', 'Prologue ; cloche neuve à l\'épilogue.'),
   (4, 6): ('cache', 'Cache du contrebandier', 'Prologue.'),
   (2, 6): ('cimetiere', 'Cimetière', 'Tombe d\'Odon.'),
   (5, 4): ('gue', 'Gué des Noyés', 'Gelé (prologue).'),
   (6, 4): ('pont', 'Pont de Brume', 'Le Gardien, Aldegonde, la Dame Grise (prologue).'),
   (7, 4): ('ruines', 'Ruines du Péage', 'Prologue.'),
   (8, 4): ('tour', 'Tour du Guet', 'Le fanal ; la Garde de Gaspard (prologue).'),
   (4, 0): ('lenteNord', 'La Lente gelée (amont)', 'Glace épaisse ; noyés.'),
   (6, 6): ('grandBras', 'Le grand bras', 'Les dîmes debout sur la glace.'),
   (7, 3): ('riveEst', 'Rive est', 'Bois de l\'autre rive.'),
  },
  # tuiles reprises du Prologue : case de la planche P → case du prologue (codes d'origine conservés)
  'prologueOffset': (0, 2),
 },
}

# ------------------------------------------------------------------ codes
def prologue_codes():
    """Codes automatiques du Prologue (même calcul que scenario.js : ordre ligne par ligne, compteur par lettre)."""
    L = json.load(open(os.path.join(ROOT, 'levels/prologue.json')))
    terr = {tuple(p['cell']): p['terrain'] for p in L['places']}
    for k, t in (L.get('tiles') or {}).items():
        c, r = map(int, k.split(',')); terr.setdefault((c, r), t['terrain'])
    codes, cnt = {}, {}
    for r, row in enumerate(L['hexMap']):
        for c, ch in enumerate(row):
            if ch in ' .': continue
            t = terr.get((c, r), 'plains'); l = LETTER[t]; cnt[l] = cnt.get(l, 0) + 1
            codes[(c, r)] = (f'{l}-{cnt[l]:02d}', t)
    return codes

def sheet_cells(sid):
    """{(c,r): {terrain, code, place}} pour une planche."""
    sh, out, n = SHEETS[sid], {}, 0
    pro = prologue_codes() if sid == 'P' else {}
    oc, orr = sh.get('prologueOffset', (0, 0))
    for r, row in enumerate(sh['rows']):
        for c, ch in enumerate(row):
            if ch == '.': continue
            t = T[ch]; pc = (c - oc, r - orr)
            if pc in pro:
                code, t0 = pro[pc]; cell = {'terrain': t0, 'winter': t, 'code': code, 'prologue': list(pc)}
            else:
                n += 1; cell = {'terrain': t, 'code': f'{sid}-{LETTER[t]}{n:02d}'}
            p = sh['places'].get((c, r))
            if p: cell['place'], cell['name'], cell['role'] = p
            out[(c, r)] = cell
    return out

# ------------------------------------------------------------------ étapes (assemblages)
# (planche, lignes [r0, r1] incluses, colonnes [c0, c1] incluses, décalage (dc, dr) dans la carte de l'étape ; dr PAIR)
STEPS = {
 'etape1': {'title': 'Étape I — Le premier hiver', 'parts': [('A', (0, 7), (0, 7), (0, 0))], 'season': 'hiver',
            'terrain': {('A', 'water'): 'ice'}, 'keepWater': ['fosse']},
 'etape2': {'title': 'Étape II — La crue', 'parts': [('A', (2, 11), (0, 7), (0, -2))], 'season': 'printemps'},
 'etape3': {'title': 'Étape III — La Source', 'parts': [('B', (0, 11), (0, 7), (0, 0))], 'season': 'ete',
            'terrain': {('B', 'water'): 'rock'}, 'keepWater': ['source']},
 'etape4': {'title': 'Étape IV — Le deuxième hiver', 'parts': [('A', (6, 11), (0, 7), (4, -6)), ('C', (0, 3), (0, 3), (0, 2))], 'season': 'hiver',
            'terrain': {('A', 'water'): 'ice'}},
 'etape5': {'title': 'Étape V — Le troisième hiver', 'parts': [('P', (0, 7), (0, 9), (0, 0))], 'season': 'grandgel', 'winter': True},
}

def hex_neighbors(c, r):
    d = [[1, 0], [-1, 0], [0, -1], [1, -1], [0, 1], [1, 1]] if r & 1 else [[1, 0], [-1, 0], [-1, -1], [0, -1], [-1, 1], [0, 1]]
    return [(c + a, r + b) for a, b in d]

def build_step(sid):
    S = STEPS[sid]; cells = {}; places = {}
    for (sh, (r0, r1), (c0, c1), (dc, dr)) in S['parts']:
        assert dr % 2 == 0, 'décalage de lignes impair'
        for (c, r), cell in sheet_cells(sh).items():
            if not (r0 <= r <= r1 and c0 <= c <= c1): continue
            k = (c + dc, r + dr); assert k not in cells, f'{sid}: case {k} en double'
            cell = dict(cell, sheet=sh)
            if S.get('winter') and 'winter' in cell: cell['terrain'] = cell['winter']
            t = S.get('terrain', {}).get((sh, cell['terrain']))
            if t and cell.get('place') not in S.get('keepWater', []): cell['terrain'] = t
            cells[k] = cell
            if cell.get('place'): places[cell['place']] = list(k)
    # jonction planche C ↔ planche A (Étape IV) : vérifiée plus bas
    W = max(c for c, _ in cells) + 1; H = max(r for _, r in cells) + 1
    hexMap = [''.join('o' if (c, r) in cells else ' ' for c in range(W)).rstrip() for r in range(H)]
    tiles = {f'{c},{r}': {k: v for k, v in dict(terrain=cell['terrain'], code=cell['code'], **({'label': cell['name']} if cell.get('name') else {})).items()} for (c, r), cell in sorted(cells.items(), key=lambda x: (x[0][1], x[0][0]))}
    # connexité
    start = next(iter(cells)); seen = {start}; q = [start]
    while q:
        x = q.pop()
        for n in hex_neighbors(*x):
            if n in cells and n not in seen: seen.add(n); q.append(n)
    lost = [k for k in cells if k not in seen]
    return {'id': sid, 'title': S['title'], 'season': S['season'], 'hexMap': hexMap, 'tiles': tiles,
            'places': {pid: {'cell': cell, 'name': cells[tuple(cell)]['name'], 'terrain': cells[tuple(cell)]['terrain'], 'code': cells[tuple(cell)]['code'], 'role': cells[tuple(cell)]['role']} for pid, cell in places.items()},
            'count': len(cells), 'disconnected': lost}, cells

# ------------------------------------------------------------------ SVG
def svg(cells, title, path, size=34):
    w = math.sqrt(3) * size
    pts = {k: ((k[0] + 0.5 * (k[1] & 1)) * w + w, k[1] * 1.5 * size + size * 1.6) for k in cells}
    W = max(x for x, _ in pts.values()) + w * 1.2; H = max(y for _, y in pts.values()) + size * 1.6
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H + 30:.0f}" font-family="Georgia, serif">',
           f'<rect width="100%" height="100%" fill="#1d1a16"/>', f'<text x="12" y="22" fill="#e8dcc2" font-size="16">{title}</text>']
    for k, cell in cells.items():
        x, y = pts[k]; y += 18
        poly = ' '.join(f'{x + size * math.cos(math.pi / 6 + i * math.pi / 3):.1f},{y + size * math.sin(math.pi / 6 + i * math.pi / 3):.1f}' for i in range(6))
        dark = cell['terrain'] in ('snow', 'ice', 'village', 'ruins', 'plains')
        out.append(f'<polygon points="{poly}" fill="{COLOR[cell["terrain"]]}" stroke="#1d1a16" stroke-width="2"/>')
        fg = '#1d1a16' if dark else '#f3ead6'
        out.append(f'<text x="{x:.1f}" y="{y + 4 - (7 if cell.get("name") else 0):.1f}" text-anchor="middle" font-size="9" fill="{fg}">{cell["code"]}</text>')
        if cell.get('name'):
            words = cell['name'].replace('\'', '’').split(' ')
            lines, cur = [], ''
            for wd in words:
                if len(cur) + len(wd) > 11 and cur: lines.append(cur); cur = wd
                else: cur = (cur + ' ' + wd).strip()
            lines.append(cur)
            for i, ln in enumerate(lines[:3]):
                out.append(f'<text x="{x:.1f}" y="{y + 7 + i * 9:.1f}" text-anchor="middle" font-size="7.5" font-weight="bold" fill="{fg}">{ln}</text>')
    out.append('</svg>')
    open(path, 'w').write('\n'.join(out))

if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'levels/maps'), exist_ok=True); os.makedirs(os.path.join(ROOT, 'docs/cartes'), exist_ok=True)
    for sid in SHEETS:
        cells = sheet_cells(sid)
        svg(cells, f'Planche {sid} — {SHEETS[sid]["name"]} ({len(cells)} tuiles)', os.path.join(ROOT, f'docs/cartes/planche-{sid}.svg'))
        print(f'Planche {sid} : {len(cells)} tuiles')
    for sid in STEPS:
        data, cells = build_step(sid)
        json.dump(data, open(os.path.join(ROOT, f'levels/maps/{sid}.map.json'), 'w'), ensure_ascii=False, indent=1)
        svg(cells, f'{data["title"]} ({data["count"]} tuiles)', os.path.join(ROOT, f'docs/cartes/{sid}.svg'))
        print(f'{sid} : {data["count"]} tuiles, {len(data["places"])} lieux' + (f', NON CONNEXE : {data["disconnected"]}' if data['disconnected'] else ''))
