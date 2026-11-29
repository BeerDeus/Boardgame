# Générateur de levels/etape4.json — Étape IV « Le deuxième hiver »
import json, copy

ROOT = '/home/user/Boardgame'
MAP = json.load(open(f'{ROOT}/levels/maps/etape4.map.json'))
PRO = json.load(open(f'{ROOT}/levels/prologue.json'))

# ------------------------------------------------------------------ briques
def T(text, ms=None):
    e = {'type': 'toast', 'text': text}
    if ms: e['ms'] = ms
    return e
def N(title, text, image='assets/bg/painting2.jpg'): return {'type': 'narrate', 'title': title, 'text': text, 'image': image}
def SET(f, v=True): return {'type': 'set', 'flag': f, 'value': v}
def IF(c, then, els=None): return {'type': 'if', 'cond': c, 'then': then, 'else': els or []}
def RND(ch, then, els=None): return {'type': 'random', 'chance': ch, 'then': then, 'else': els or []}
def TEST(stat, diff, label, ok, ko, mod=0): return {'type': 'test', 'stat': stat, 'diff': diff, 'mod': mod, 'label': label, 'success': ok, 'fail': ko}
def CNT(k, n=1): return {'type': 'counter', 'key': k, 'n': n}
def GIVE(i, n=1): return {'type': 'give', 'item': i, 'n': n}
def TAKE(i): return {'type': 'take', 'item': i}
def QS(q): return {'type': 'questStart', 'quest': q}
def QD(q): return {'type': 'questDone', 'quest': q}
def REM(k, v='true'): return {'type': 'remember', 'key': k, 'value': v}
def REP(n, d): return {'type': 'rep', 'npc': n, 'n': d}
def DMG(n, who='active', lethal=False): return {'type': 'damage', 'n': n, 'who': who, 'lethal': lethal}
def HEAL(n, who='active'): return {'type': 'heal', 'n': n, 'who': who}
def BOOST(n, who='active'): return {'type': 'boost', 'n': n, 'who': who}
def GLAS(n): return {'type': 'glas', 'n': n}
def SB(stat, n, who='active'): return {'type': 'statBonus', 'stat': stat, 'n': n, 'who': who, 'duration': 'level'}
def SPAWN(c): return {'type': 'spawn', 'cast': c}
def WAVE(w): return {'type': 'spawnWave', 'wave': w}
def DESPAWN(c): return {'type': 'despawn', 'cast': c}
def MOVE(p, who='here'): return {'type': 'moveHero', 'place': p, 'who': who}
def DLG(d, npc): return {'type': 'dialogue', 'dialogue': d, 'npc': npc}
def XP(n, who='all'): return {'type': 'xp', 'n': n, 'who': who}
BELL = {'type': 'bell'}

flag = lambda f: {'type': 'flag', 'flag': f}
nflag = lambda f: {'type': 'notFlag', 'flag': f}
mem = lambda k: {'type': 'memory', 'key': k}
has = lambda i: {'type': 'has', 'item': i}
nhas = lambda i: {'type': 'notHas', 'item': i}
hero = lambda h: {'type': 'heroIs', 'hero': h}
party = lambda h: {'type': 'inParty', 'hero': h}
cnt = lambda k, n: {'type': 'counter', 'key': k, 'n': n}
alive = lambda c: {'type': 'alive', 'cast': c}
psize = lambda n: {'type': 'partySize', 'n': n}
walkerAt = lambda c, cell: {'type': 'walkerAt', 'cast': c, 'cell': cell}
def ALL(*c): return {'type': 'all', 'conds': list(c)}
def ANY(*c): return {'type': 'any', 'conds': list(c)}
def NOT(c): return {'type': 'not', 'cond': c}

# Gaspard est passé au baron : clé volée, ou pas ami au prologue (fâché)
GASPARD_BARON = ANY(mem('prologue.cleVolee'), NOT(mem('prologue.gaspardAmi')))
PREUVE = ANY(mem('acte1.pierreLue'), mem('acte1.ordreBaron'), has('ordreBaron'))
LISE_EAU = walkerAt('lise', '0,5')

def bonus(fl, cond, stat, n, msg):
    """Bonus temporaire avant un jet (retiré après) : statBonus + drapeau"""
    return IF(cond, [SET(fl), SB(stat, n), T(msg, 3200)])
def unbonus(fl, stat, n): return IF(flag(fl), [SB(stat, -n), SET(fl, False)])

# ------------------------------------------------------------------ jauge d'alerte
ALERT_STEPS = [
    (2, 'a1', [T("<b>Alerte !</b> Une cloche de garde tinte dans la cour. Un soldat descend aux cuisines.", 4500), WAVE('alerte1')]),
    (4, 'a2', [IF(ANY(mem('acte1.hamelinDupe'), mem('acte1.hamelinRefuse'), mem('acte1.contratRompu')),
                  [T("<b>Le château s'éveille.</b> Le sergent Hamelin entre dans la chapelle castrale, l'épée au clair : « Mes gardiens de fanal. Vous avez une dette envers moi, et je tiens mes comptes aussi bien que mon maître. »", 6500)],
                  [T("<b>Le château s'éveille.</b> Le sergent Hamelin entre dans la chapelle castrale, l'épée au clair : « Mes gardiens de fanal. On ne vous a pas payés pour ça. »", 6000)]),
               WAVE('alerte2')]),
    (6, 'a3', [T("<b>Tout le château est debout.</b> Les portes claquent, on court dans les escaliers, des torches partout : <b>la limite de glas baisse de 2</b>.", 6000), {'type': 'glasMax', 'n': -2}]),
]
def check_alerte():
    inner = [IF(ALL(cnt('alerte', n), nflag(f)), [SET(f)] + fx) for n, f, fx in ALERT_STEPS]
    return IF(flag('dedans'), inner)
def alerte_toast():
    # « Alerte du château : N / 6 » (les joueurs la notent)
    chain = [T("Alerte du château : <b>6 / 6</b> — notez-la.", 3200)]
    for n in range(5, 0, -1):
        chain = [IF(cnt('alerte', n + 1), chain, [T(f"Alerte du château : <b>{n} / 6</b> — notez-la.", 3200)])]
    return chain[0]
def alert(n=1, why=None):
    out = []
    if why: out.append(T(why, 3800))
    out += [CNT('alerte', n), alerte_toast(), check_alerte()]
    return out
def alert_down(n=2):
    return [IF(cnt('alerte', n), [CNT('alerte', -n)], [IF(cnt('alerte', 1), [CNT('alerte', -1)])]), alerte_toast()]

def entrer(place, msg):
    """Entrée au château : déverrouille la planche C, déplace les héros de la case"""
    return [SET('dedans'), {'type': 'unlockZone', 'zone': 'chateau'}, T(msg, 5000), MOVE(place, 'here'), QD('entrer'), check_alerte()]

# ------------------------------------------------------------------ fin de l'étape (sortie avec Lise)
def fin(how):
    route_brann = "Sur la route de Vieille-Ronce, Lise dort contre l'épaule de Brann, et pour la première fois depuis un an elle dort vraiment. La neige tombe droit. Personne ne parle."
    route = "Sur la route de Vieille-Ronce, Lise dort contre l'épaule de {héros}, et pour la première fois depuis un an elle dort vraiment. La neige tombe droit. Personne ne parle."
    gue = "<br><br>Au passage du gué, elle ouvre les yeux, regarde le fleuve gelé, et dit :<br>« La dame aux cheveux rouges, elle pleure. Elle veut voir son petit garçon et elle ne peut pas. »<br><br>Puis elle se rendort."
    return [
        IF(ALL(nflag('baronAllieF'), nflag('baronVaincuF'), nflag('baronMortF')), [REM('acte1.baronNeutre'), REP('baron', -1)]),
        QD('lise'),
        T(how, 4500),
        IF(party('brann'), [N('La route de Vieille-Ronce', route_brann + gue, 'assets/bg/painting1.jpg')],
           [N('La route de Vieille-Ronce', route + gue, 'assets/bg/painting1.jpg')]),
        IF(has('recuOdon'),
           [N("Devant l'auberge", "Berthe vous attend devant l'auberge, une lanterne à la main. On lui tend la page des comptes sans rien dire.<br><br>Elle la lit sous la lanterne. Deux fois.<br><br>« Dix livres, dit-elle. Mon frère valait dix livres par an. »<br><br>Elle rentre et ferme la porte. Le lendemain, l'auberge est fermée.", 'assets/bg/painting2.jpg'),
            ],
           [N("Devant l'auberge", "Berthe vous attend devant l'auberge, une lanterne à la main. Elle regarde l'enfant endormie, puis vous.<br><br>« Vous avez trouvé quelque chose, là-bas, sur mon frère ? »<br><br>Personne ne répond assez vite. Elle hoche la tête comme si c'était une réponse, et vous ouvre la porte. La soupe est chaude.", 'assets/bg/painting2.jpg')]),
        {'type': 'victory'},
    ]

# ------------------------------------------------------------------ objets
items = {
    'herbes': copy.deepcopy(PRO['items']['herbes']),
    'medaillon': copy.deepcopy(PRO['items']['medaillon']),
    'ordreBaron': {'name': 'Ordre signé du baron', 'icon': 'scroll', 'code': 'O-32', 'type': 'relique', 'art': 'lettre', 'keep': False,
                   'desc': "L'ordre trouvé sur Hamelin : détruire la pierre de la Source.",
                   'effect': "« Détruire la pierre, et n'en rien rapporter. » Signé Guérin de Merlange. Preuve contre le baron (Étape IV)."},
    'recuOdon': {'name': 'Page des comptes du baron', 'icon': 'scroll', 'code': 'O-40', 'type': 'relique', 'art': 'lettre', 'keep': True,
                 'desc': "Arrachée au livre de comptes des barons, avec le contrat des héros plié dedans.",
                 'effect': "« Pour la Garde du Guet, et pour le silence, au capitaine Odon de Vieille-Ronce, dix livres. » Une ligne par an. Conservée dans la campagne."},
    'planChateau': {'name': 'Plan du château', 'icon': 'map', 'code': 'O-41', 'type': 'quete', 'art': 'lettre',
                    'desc': "Un plan de moines, tracé avant que les barons ne prennent le château.",
                    'effect': "Au prieuré : descendre dans la crypte et prendre le souterrain muré jusqu'au château (C-X12)."},
    'roleGarde': {'name': 'Rôle de la garde de nuit', 'icon': 'scroll', 'code': 'O-42', 'type': 'quete', 'art': 'lettre',
                  'desc': "Les tours de garde de la nuit, et le mot du guet.",
                  'effect': "Devant la grande porte du château : se présenter comme la relève (Volonté)."},
    'caillou': {'name': 'Caillou noir de Lise', 'icon': 'rune', 'code': 'O-43', 'type': 'quete', 'art': 'silex',
                'desc': "Trouvé sous l'oreiller de Lise. Sa grand-mère dit qu'il chasse la brume.",
                'effect': "Pour tirer Lise de l'eau : +20 au jet."},
    'trousseau': {'name': "Trousseau de l'intendant", 'icon': 'key', 'code': 'O-44', 'type': 'quete', 'art': 'cle',
                  'desc': "Neuf clés sur un anneau de fer, dont une plus usée que les autres.",
                  'effect': "Ouvre la porte des archives du château sans jet de dés."},
    'copieMarche': {'name': 'Copie du marché des barons', 'icon': 'scroll', 'code': 'O-45', 'type': 'quete', 'art': 'lettre',
                    'desc': "Le marché d'Aldegonde en entier, avec une note en marge.",
                    'effect': "« Il n'y a pas lieu de le lui faire remarquer. » Preuve : +10 pour convaincre le baron."},
    'cierge': {'name': 'Cierge de Sainte-Aude', 'icon': 'glow', 'code': 'O-46', 'type': 'conso', 'art': 'lanterne',
               'desc': "Un cierge de l'ossuaire, resté sec malgré la crue.",
               'effect': "Allumé dans la citerne, il fait reculer les noyés : +10 pour tirer Lise de l'eau. Défaussez-le ensuite."},
    'motJacquette': {'name': 'Mot de Jacquette', 'icon': 'scroll', 'code': 'O-47', 'type': 'quete', 'art': 'lettre',
                     'desc': "Un bout de toile brodé d'un J, pour Perrine, aux cuisines du château.",
                     'effect': "À montrer à Perrine, la servante des cuisines : elle ne donnera pas l'alarme."},
}

# ------------------------------------------------------------------ carte
tiles = {}
for k, t in MAP['tiles'].items():
    d = {'terrain': t['terrain'], 'code': t['code']}
    if t.get('label'): d['label'] = t['label']
    if t['code'].startswith('C-'): d['zone'] = 'chateau'
    if t['terrain'] == 'water': d['blocked'] = True
    tiles[k] = d
tiles['0,5']['label'] = "La citerne (eau noire)"

P = {pid: p for pid, p in MAP['places'].items()}
def place(pid, teaser, desc, acts=None, **kw):
    p = P[pid]
    d = {'id': pid, 'name': p['name'], 'terrain': p['terrain'], 'cell': p['cell'], 'teaser': teaser, 'desc': desc, 'activities': acts or []}
    d.update(kw); return d
def act(aid, icon, label, desc, effects, once=False, cond=None, need=None, hideIf=None, blocked=False):
    a = {'id': aid, 'icon': icon, 'label': label, 'desc': desc, 'effects': effects}
    if once: a['once'] = True
    if cond: a['cond'] = cond
    if need: a['need'] = need
    if hideIf: a['hideIf'] = hideIf
    if blocked: a['blockedByEnemies'] = True
    return a

places = []
# --- Bas-Pays
places.append(place('route', "Des charrettes sous la neige, en file vers Merlange.",
    "La route des réfugiés. Des charrettes chargées de ce que la crue a laissé : un lit, une chèvre, un buffet sans portes. Personne ne regarde personne.",
    [act('route_partage', 'bag', 'Partager vos provisions', "Une fois. +1 boost aux héros présents.", [BOOST(1, 'here'), T("Un vieux charretier accepte votre pain sans un mot, puis vous tend sa gourde. Elle sent la prune. <b>+1 boost</b>.")], once=True),
     act('route_ecoute', 'eye', 'Écouter les charretiers', "Intelligence (facile).", [TEST('intelligence', 'facile', 'Démêler les rumeurs',
        [T("« Le baron donne du pain à la porte du château, chaque matin. » « La petite de Vieille-Ronce ? Elle dort chez la demoiselle, à ce qu'on dit, dans la <b>chambre d'Ermeline</b>. » « Les moines de <b>Sainte-Aude</b> ont bâti ce château, avant. » Prenez-en note.", 7000), QS('entrer'), {'type': 'revealPlace', 'place': 'prieure'}],
        [T("Ils parlent de la crue, du prix du sel et d'un prêtre qu'on a pendu, ou pas. Vous n'en tirez rien. <b>+1 glas</b>."), GLAS(1)])], once=True)],
    start=True))
places.append(place('tourbiere', "Une cabane de tourbier, une odeur de chien mouillé.",
    "La tourbière gelée. La patrouille qui a enlevé Lise a laissé ici ses chevaux et son barda, sous un appentis. Des loups ont trouvé les sacs de lard avant vous.",
    [act('tourb_fouille', 'bag', 'Fouiller le barda de la patrouille', "Les loups doivent être partis.", [
        GIVE('roleGarde'), QD('tourbiere'),
        T("Des manteaux encore crottés de la boue de Vieille-Ronce, une couverture d'enfant, et dans une sacoche le <b>rôle de la garde de nuit</b> : les tours de garde du château, et le mot du guet. Avec ça, on peut se présenter à la grande porte comme <b>la relève</b>.", 7000)], once=True, blocked=True),
     act('tourb_vol', 'agilite', 'Fouiller sous le nez des loups', "Agilité (difficile). Échec : morsure.", [TEST('agilite', 'difficile', 'Fouiller sans réveiller les loups',
        [GIVE('roleGarde'), QD('tourbiere'), T("Vos doigts trouvent la sacoche sous un manteau. Les loups mâchent leur lard et ne lèvent pas la tête. Le <b>rôle de la garde de nuit</b> : les tours de garde, et le mot du guet, pour se présenter à la grande porte comme <b>la relève</b>.", 7000)],
        [DMG(2), T("Une gueule se referme sur votre poignet. <b>−2 PV</b>.")])], cond=ALL(nhas('roleGarde'), {'type': 'enemiesAt', 'place': 'tourbiere'}))]))
places.append(place('campRefugies', "Des toiles tendues, des feux de tourbe qui fument plus qu'ils ne chauffent.",
    "Le camp des réfugiés de la crue, au pied du château. On y dort à vingt sous une bâche. Un enfant tousse quelque part, sans arrêt.",
    [act('camp_feu', 'camp', 'Se chauffer à un feu', "Une fois. +2 PV aux héros présents.", [HEAL(2, 'here'), T("On vous fait une place au feu sans vous demander qui vous êtes. Ici, ça ne se demande plus.")], once=True),
     act('camp_aide', 'force', 'Couper de la tourbe pour le camp', "Force (normal). Une fois.", [TEST('force', 'normal', 'Couper la tourbe gelée',
        [BOOST(1, 'here'), XP(3), T("Une heure de bêche dans la tourbe gelée. Quand vous revenez, une femme vous donne du lait chaud et une bénédiction qu'elle invente sur le moment. <b>+1 boost</b>."), REP('ragnier', 1)],
        [DMG(1), T("La bêche ricoche sur la tourbe gelée et vous ouvre le tibia. <b>−1 PV</b>.")])], once=True)]))
places.append(place('brochet', "Une enseigne en forme de poisson, des voix fortes.",
    "La taverne du Brochet, où Hamelin vous a lu le contrat, il y a deux hivers. Même table, même chandelle. Les gens ne sont plus les mêmes.",
    [act('brochet_dormir', 'camp', 'Prendre une chambre', "Héros présents : PV max et +1 boost. Coûte 1 glas.", [{'type': 'restHere'}, GLAS(1), T("Le patron prend vos pièces du bout des doigts, comme si elles étaient mouillées. La chambre est froide, le lit est bon. <b>+1 glas</b>.")])]))
places.append(place('marche', "Des affiches neuves sur tous les murs.",
    "Le marché de Merlange, sous la neige. Sur chaque mur, la même affiche, de la main d'un clerc, sous les armes du baron.",
    [act('marche_affiche', 'scroll', "Lire l'affiche", "", [T("<i>« La Dame Grise a pris nos enfants ce printemps. Rendons-lui ce qu'elle demande, et elle nous rendra la paix. »</i> Sous les armes du baron, une devise qu'on lit sur toutes ses portes : <b>« Je compte. »</b>", 7000)], once=True),
     act('marche_arracher', 'force', "Arracher l'affiche", "Force (normal). Les gens regardent.", [TEST('force', 'normal', "Arracher l'affiche d'un coup",
        [BOOST(1, 'here'), T("Le papier part d'un seul morceau. Personne ne bouge. Une vieille femme crache par terre, mais pas sur vous. <b>+1 boost</b> : ça soulage.")],
        [DMG(1), SET('fouleHostile'), T("L'affiche se déchire à moitié. Un homme vous pousse, un autre frappe. <b>−1 PV</b>. Le bourg vous a remarqués : <i>la foule de Merlange vous cherchera</i>.", 5000)])], once=True)]))
places.append(place('chateau', "Des murs gris, une grande porte, une poterne sous le rempart.",
    "Le château de Merlange. La grande porte donne sur la cour ; plus loin sous le rempart, une petite poterne pour les gardes. Aux fenêtres, une seule lumière.",
    [act('ch_poterne', 'key', 'Entrer par la poterne', "Les héros de la case passent ensemble.", entrer('poterne', "La poterne s'ouvre sur un couloir voûté. <b>Placez vos figurines sur C-U03</b>."), cond=flag('poterneOuverte')),
     act('ch_crocheter', 'agilite', 'Crocheter la poterne', "Agilité (difficile). Échec : bruit.", [
        bonus('bSel', hero('selene'), 'agilite', 20, "Sélène connaît cette serrure : elle l'a déjà ouverte, une nuit, pour une bourse. <b>+20</b>."),
        bonus('bAst', flag('astucePoterne'), 'agilite', 20, "Le conseil de Mahaut : la clé de secours sous la pierre de gauche. <b>+20</b>."),
        TEST('agilite', 'difficile', 'Ouvrir la poterne en silence',
            [unbonus('bSel', 'agilite', 20), unbonus('bAst', 'agilite', 20), SET('poterneOuverte')] + entrer('poterne', "Le pêne recule sans un bruit. Couloir voûté, odeur de cire. <b>Placez vos figurines sur C-U03</b>."),
            [unbonus('bSel', 'agilite', 20), unbonus('bAst', 'agilite', 20), DMG(1), T("Le crochet casse dans la serrure et vous ouvre le pouce. <b>−1 PV</b>. Quelque part derrière le mur, un chien aboie deux fois."), CNT('alerte', 1)])],
        cond=ALL(nflag('poterneOuverte'), nflag('poterneBarree'), NOT(alive('gaspard'))), need="que la poterne ne soit plus gardée"),
     act('ch_releve', 'volonte', 'Se présenter comme la relève', "Volonté (normal). Il faut le mot du guet.", [
        bonus('bAld', hero('aldric'), 'volonte', 10, "Aldric sait parler comme un officier. <b>+10</b>."),
        TEST('volonte', 'normal', 'Donner le mot du guet sans trembler',
            [unbonus('bAld', 'volonte', 10), SET('bluffOK')] + entrer('cour', "« Je compte », dites-vous. Le portier ouvre en bâillant : « Vous êtes en avance. » Les chiens reniflent vos bottes et retournent à leur paille. <b>Placez vos figurines sur C-V07</b>."),
            [unbonus('bAld', 'volonte', 10), SET('assaut')] + entrer('cour', "« La relève ? Elle est passée il y a une heure. » Le portier crie. La porte s'ouvre sur des chiens et des hommes armés. <b>Placez vos figurines sur C-V07</b>.") + alert(1))],
        cond=ALL(nflag('dedans'), has('roleGarde')), need="le mot du guet"),
     act('ch_assaut', 'attack', "Forcer la grande porte", "L'assaut : combat lourd dans la cour, alerte +2.", [SET('assaut'), SET('dedans'), {'type': 'unlockZone', 'zone': 'chateau'},
        T("Le vantail cède sous les coups. Derrière, on crie déjà. <b>La cour (C-V07) est ouverte</b> : entrez, ils vous attendent.", 5000)] + alert(2), cond=nflag('dedans')),
     act('ch_observer', 'intelligence', 'Observer les rondes depuis le fossé', "Intelligence (normal). Une fois.", [TEST('intelligence', 'normal', 'Compter les rondes',
        [T("Une ronde par glas sur le chemin de ronde, deux chiens dans la cour, et <b>un homme seul à la poterne</b>. La grande salle est gardée. <i>Mieux vaut ne pas se battre à l'intérieur : chaque combat réveille le château.</i>", 7000), QS('entrer')],
        [GLAS(1), T("Le froid vous engourdit avant que vous ayez compris le manège des torches. <b>+1 glas</b>.")])], once=True)]))
places.append(place('pilori', "Une potence neuve au milieu de la place.",
    "La place du pilori. Une potence de bois neuf, encore blond, et des gens qui ne la regardent pas. Contre le pilori, une vieille femme se tient droite dans le froid.",
    []))
places.append(place('porteBourg', "La porte de Merlange, ouverte, une ordonnance clouée au vantail.",
    "La porte du bourg. On y a cloué l'ordonnance du baron, sous un auvent pour qu'elle ne prenne pas la neige.",
    [act('porte_ordo', 'scroll', "Lire l'ordonnance", "Une fois.", [T("<i>« Lise, fille de feu Guillaume de Vieille-Ronce, est déclarée pupille de Monseigneur, pour sa protection et celle du pays. Elle est gardée au château, en la <b>chambre de demoiselle Ermeline</b>. »</i> Plus bas, d'une encre plus fraîche : <i>« Quiconque tenterait de l'en ôter répondra de tous les morts du printemps. »</i>", 8000), QS('entrer')], once=True)]))
places.append(place('prieure', "Un clocher trapu sur une butte, au-dessus de la boue gelée.",
    "Le prieuré de Sainte-Aude. Le parloir sent la cire et le chou. La crue s'est arrêtée au pied de la butte, comme si elle n'osait pas.",
    [act('prieure_crypte', 'map', 'Descendre dans la crypte du prieuré', "Le souterrain vers le château. Les héros de la case passent ensemble.", [
        IF(flag('aubrinGuide'), [SET('murOuvert')]),
        ] + entrer('souterrain', "Un escalier sous l'autel, un couloir bas, une odeur de terre. <b>Placez vos figurines sur C-X12</b>, le souterrain."),
        cond=ANY(has('planChateau'), flag('aubrinGuide')), need="le plan du château, ou quelqu'un qui connaît le passage"),
     act('prieure_soin', 'herb', "L'infirmerie des sœurs", "Une fois. PV max aux héros présents et guérit les Blessures du héros actif.", [
        HEAL(10, 'here'), {'type': 'healWounds', 'who': 'active'}, T("Une sœur aux mains rouges vous recoud sans rien demander et vous fait boire quelque chose d'amer. « Ne remerciez pas. Ça coûte un cierge. »")], once=True)]))
places.append(place('bibliotheque', "Une porte basse, des livres pris dans la glace.",
    "La bibliothèque basse. La crue y est entrée au printemps ; l'hiver l'a figée. Des pages dépassent de la glace comme des feuilles mortes.",
    [act('bib_plan', 'intelligence', 'Chercher le livre des fondations', "Intelligence (normal). Échec : froid et temps perdu.", [
        bonus('bYso', hero('ysolde'), 'intelligence', 20, "Ysolde sait sur quelle étagère chercher : elle y lisait en cachette, à quinze ans. <b>+20</b>."),
        TEST('intelligence', 'normal', 'Trouver le bon livre sous la glace',
            [unbonus('bYso', 'intelligence', 20), GIVE('planChateau'), QS('entrer'), T("Le <b>livre des fondations</b>, collé de givre. Entre deux pages, un plan du château tracé par les moines : <b>un souterrain relie la crypte du prieuré à celle du château</b>. Et une note sur la citerne : <i>« fontaine qui boit à la Dame, à ne pas creuser plus bas »</i>.", 7500)],
            [unbonus('bYso', 'intelligence', 20), DMG(1), GLAS(1), T("Vos doigts collent à la glace ; les pages se déchirent. <b>−1 PV, +1 glas</b>.")])], cond=nhas('planChateau'), hideIf=has('planChateau')),
     act('bib_sauver', 'scroll', 'Sauver ce qui peut l\'être', "Une fois. Dégager les registres pour les sœurs.", [REP('ide', 1), XP(3), T("Vous dégagez une brassée de registres et les portez au prieuré. Mère Ide les compte deux fois. « Il en manque un. » Elle dit merci quand même, à sa façon.")], once=True)]))
places.append(place('cimetiere', "Des tombes ouvertes, des suaires qui bougent.",
    "Le cimetière de Merlange. La crue a vidé les tombes au printemps ; on a repêché les cercueils, pas tous les morts. Ceux qui restent se lèvent la nuit, dans leur suaire.",
    [act('cim_terre', 'cross', 'Remettre les morts en terre', "Quand ils ne bougent plus.", [QD('cimetiere'), REP('ide', 1), XP(5), GIVE('cierge'),
        T("Vous refermez ce que vous pouvez. Dans l'ossuaire, au sec, un <b>cierge de Sainte-Aude</b> que personne n'est venu chercher. Les sœurs disent que les noyés n'aiment pas cette lumière.", 6000)], once=True, blocked=True)]))
places.append(place('bac', "Une cabane de passeur, un bac pris dans la glace.",
    "Le bac de Merlange, pris dans la glace jusqu'au printemps. Le vieux passeur garde quand même sa cabane, par habitude.",
    [act('bac_feu', 'camp', 'Se réchauffer au brasero', "Une fois. +1 PV et +1 boost au héros actif.", [HEAL(1), BOOST(1), T("Le brasero du passeur sent la résine. Vos mains se souviennent qu'elles sont des mains.")], once=True)]))
# --- Château (planche C)
places.append(place('poterne', "Une petite porte basse sous le rempart.",
    "La poterne des gardes. Un couloir voûté, une barre de chêne, un tabouret où personne n'est assis.",
    [act('pot_sortir', 'key', 'Sortir par la poterne avec Lise', "Fin de l'étape.", fin("Vous sortez par la poterne, Lise dans les bras, et vous refermez derrière vous."),
        cond=ALL(flag('lisePortee'), ANY(nflag('poterneBarree'), flag('baronAllieF'))), need="Lise")]))
places.append(place('salle', "Une longue table, des chandelles éteintes.",
    "La grande salle, où le baron vous a reçus au souper du printemps. La table est mise pour le matin. Au bout, l'intendant dort sur ses comptes, la joue sur une page.",
    [act('salle_trousseau', 'agilite', "Prendre le trousseau de l'intendant", "Agilité (difficile). Échec : il se réveille.", [TEST('agilite', 'difficile', "Défaire l'anneau de sa ceinture",
        [GIVE('trousseau'), T("L'intendant ronfle sur la colonne des dépenses. Neuf clés. L'une est plus usée que les autres : <b>celle des archives</b>, sans doute.")],
        [T("L'intendant ouvre un œil, puis l'autre, puis la bouche."), ] + alert(1))], cond=nhas('trousseau'), hideIf=has('trousseau'))]))
places.append(place('archives', "Une porte ferrée, trois serrures.",
    "Les archives des barons de Merlange. Des registres reliés, par siècles, sur des étagères de chêne. C'est tenu comme un livre de comptes, parce que c'en est un.",
    [act('arc_cle', 'key', 'Ouvrir avec le trousseau', "", [SET('archivesOuvertes'), QS('archives'), T("La clé usée tourne trois fois. La porte s'ouvre sur l'odeur du parchemin et de la cire froide.")],
        cond=has('trousseau'), hideIf=flag('archivesOuvertes')),
     act('arc_crocheter', 'agilite', 'Crocheter les trois serrures', "Agilité (difficile). Échec : bruit.", [
        bonus('bSel2', hero('selene'), 'agilite', 20, "Sélène a déjà ouvert pire. <b>+20</b>."),
        TEST('agilite', 'difficile', 'Ouvrir trois serrures dans le noir',
            [unbonus('bSel2', 'agilite', 20), SET('archivesOuvertes'), QS('archives'), T("La première cède, la deuxième résiste, la troisième est celle des archives.")],
            [unbonus('bSel2', 'agilite', 20), T("Le crochet dérape et cogne le fer.")] + alert(1))], cond=nhas('trousseau'), hideIf=flag('archivesOuvertes')),
     act('arc_enfoncer', 'force', 'Enfoncer la porte', "Force (normal). Bruyant : alerte +2.", [TEST('force', 'normal', 'Enfoncer une porte ferrée',
        [SET('archivesOuvertes'), QS('archives'), T("La porte cède avec un bruit qu'on entend jusqu'aux cuisines.")] + alert(2),
        [DMG(1), T("L'épaule d'abord, la porte ensuite, peut-être. <b>−1 PV</b>.")] + alert(1))], hideIf=flag('archivesOuvertes')),
     act('arc_marche', 'intelligence', 'Lire la copie du marché', "Intelligence (normal). Échec : du temps perdu.", [
        bonus('bYso2', hero('ysolde'), 'intelligence', 20, "Ysolde lit les chartes deux fois plus vite que les autres. <b>+20</b>."),
        TEST('intelligence', 'normal', 'Trouver la copie du marché',
            [unbonus('bYso2', 'intelligence', 20), SET('margeLue'), GIVE('copieMarche'),
             N('La copie du marché', "Une copie de la main d'un clerc, datée de l'hiver du pont. Intégrale. Au bas, les mots qui manquaient au registre de la paroisse :<br><br><i>« …quand ton fanal aura vu trente hivers, prends le plus jeune de mon sang, <b>moi qui te parle</b>, et que le pont tienne. »</i><br><br>Et dans la marge, d'une autre main, deux cents ans plus tôt :<br><br><i>« La bourgmestre s'était promise elle-même. Le fleuve ne l'a pas entendu ainsi. <b>Il n'y a pas lieu de le lui faire remarquer.</b> »</i><br><br>Ils savaient. Depuis le début.", 'assets/bg/painting3.jpg'),
             IF(flag('recuLu'), [QD('archives')])],
            [unbonus('bYso2', 'intelligence', 20), GLAS(1), T("Des comptes de moulins, des dots, des procès pour un pré. Le marché n'est pas là. <b>+1 glas</b>.")])],
        cond=flag('archivesOuvertes'), hideIf=flag('margeLue')),
     act('arc_comptes', 'coin', 'Chercher le livre de comptes', "Intelligence (normal). Échec : du temps perdu.", [
        bonus('bYso3', hero('ysolde'), 'intelligence', 20, "Ysolde sait où un baron range ce qu'il ne montre pas. <b>+20</b>."),
        bonus('bMed', has('medaillon'), 'intelligence', 10, "Le médaillon d'Odon : vous cherchez son sceau. <b>+10</b>."),
        TEST('intelligence', 'normal', 'Trouver le nom d\'Odon dans les comptes',
            [unbonus('bYso3', 'intelligence', 20), unbonus('bMed', 'intelligence', 10), SET('recuLu'),
             N('Le livre de comptes', "Un registre récent. À l'année de la saint Martin d'il y a trois ans, entre une ligne pour l'entretien des digues et une autre pour la dot d'une cousine :<br><br><i>« Pour la Garde du Guet, et pour le silence, au capitaine Odon de Vieille-Ronce, <b>dix livres</b>. »</i><br><br>La même ligne, chaque année, à la même date, sur vingt ans.", 'assets/bg/painting3.jpg'),
             IF(has('medaillon'), [T("Sous chaque ligne, un sceau de cire brune : le même poinçon que sur le <b>médaillon d'Odon</b>. Il a signé ses reçus.", 5500)]),
             IF(psize(4), [N('Sous la dernière page', "Une feuille pliée est glissée entre les pages. Vous la reconnaissez avant de l'ouvrir : <b>votre contrat</b>. Vos noms, ou vos croix, sous celui du capitaine. Et en marge du registre, de la même encre brune que les reçus d'Odon, de la même main :<br><br><i>« Pour le fanal de la Tour du Guet, et pour le silence, à quatre épées de passage, vingt livres. Vingt autres au printemps, <b>s'il y a lieu</b>. »</i>", 'assets/bg/painting3.jpg')],
                [IF(psize(3), [N('Sous la dernière page', "Une feuille pliée est glissée entre les pages. Vous la reconnaissez avant de l'ouvrir : <b>votre contrat</b>. Vos noms, ou vos croix, sous celui du capitaine. Et en marge du registre, de la même encre brune que les reçus d'Odon, de la même main :<br><br><i>« Pour le fanal de la Tour du Guet, et pour le silence, à trois épées de passage, vingt livres. Vingt autres au printemps, <b>s'il y a lieu</b>. »</i>", 'assets/bg/painting3.jpg')],
                    [IF(psize(2), [N('Sous la dernière page', "Une feuille pliée est glissée entre les pages. Vous la reconnaissez avant de l'ouvrir : <b>votre contrat</b>. Vos noms, ou vos croix, sous celui du capitaine. Et en marge du registre, de la même encre brune que les reçus d'Odon, de la même main :<br><br><i>« Pour le fanal de la Tour du Guet, et pour le silence, à deux épées de passage, vingt livres. Vingt autres au printemps, <b>s'il y a lieu</b>. »</i>", 'assets/bg/painting3.jpg')],
                        [N('Sous la dernière page', "Une feuille pliée est glissée entre les pages. Vous la reconnaissez avant de l'ouvrir : <b>votre contrat</b>. Votre nom, ou votre croix, sous celui du capitaine. Et en marge du registre, de la même encre brune que les reçus d'Odon, de la même main :<br><br><i>« Pour le fanal de la Tour du Guet, et pour le silence, à une épée de passage, vingt livres. Vingt autres au printemps, <b>s'il y a lieu</b>. »</i>", 'assets/bg/painting3.jpg')])])]),
             IF(mem('acte1.contratRompu'), [T("Sous la ligne du printemps, plus récent, un seul mot : <i>« Rompu. »</i> Rien d'autre. Il tient bien ses comptes.", 5000)]),
             IF(party('selene'), [T("Sélène : « <i>S'il y a lieu.</i> Au moins, il tient bien ses comptes. »", 4500)]),
             IF(party('aldric'), [T("Aldric arrache la page, la plie avec le contrat et range le tout contre sa poitrine, sous sa cotte, comme on range une lettre.", 5000)]),
             GIVE('recuOdon'), REM('acte1.recuOdon'), IF(flag('margeLue'), [QD('archives')])],
            [unbonus('bYso3', 'intelligence', 20), unbonus('bMed', 'intelligence', 10), GLAS(1), T("Des colonnes de chiffres à la chandelle, jusqu'à ce qu'elles dansent. Rien. <b>+1 glas</b>.")])],
        cond=flag('archivesOuvertes'), hideIf=flag('recuLu'))]))
places.append(place('tourDames', "Un escalier en colimaçon, une petite silhouette sur les marches.",
    "La tour des dames. Un escalier en colimaçon, froid comme un puits. Les marches mènent aux chambres et, de l'autre côté, à l'escalier des servantes.", []))
places.append(place('chapelleCastrale', "Des gisants de pierre, une odeur de cire.",
    "La chapelle castrale. Les barons de Merlange y dorment en pierre, les mains jointes, l'épée sur la poitrine. Sous chaque nom, la même devise : <i>« Je compte. »</i>",
    [act('chap_prier', 'volonte', 'Prier sous les gisants', "Volonté (facile). Une fois.", [TEST('volonte', 'facile', 'Trouver quoi dire à ces gens-là',
        [BOOST(1, 'here'), T("Vous ne priez pas pour eux. Vous priez pour une enfant de huit ans, et ça suffit à tenir debout. <b>+1 boost</b>.")],
        [T("Les gisants vous regardent avec leurs yeux de pierre. Vous ne trouvez rien à leur dire.")])], once=True),
     act('chap_tronc', 'coin', 'Le tronc des pauvres', "Sélène seulement. Une fois.", [{'type': 'choose', 'title': 'Le tronc des pauvres', 'text': "Le tronc est neuf. Cadenassé, cerclé de fer. Sélène reconnaît l'endroit exact où elle a pris la bourse, il y a trois ans. On a appris, ici.", 'options': [
        {'label': "Y glisser une pièce. Pour la bourse.", 'effects': [REM('selene.chapelle', 'rendu'), T("La pièce tombe au fond avec un bruit de rien. Sélène : « Voilà. On est quittes, Monseigneur. Moi, je ne compte pas. »", 5000)]},
        {'label': "Le crocheter. Pour l'honneur.", 'effects': [TEST('agilite', 'facile', 'Crocheter le cadenas neuf', [BOOST(2), REM('selene.chapelle', 'vole'), T("Le cadenas neuf tient quatre secondes. Sélène prend une pièce, une seule, et referme. « Pour qu'ils sachent que je suis revenue. » <b>+2 boosts</b>.", 5000)],
            alert(1))]}]}], once=True, cond=hero('selene'))]))
places.append(place('cuisines', "Des chaudrons, un feu qu'on ne laisse jamais mourir.",
    "Les cuisines. Une servante remue un chaudron pour le pain du matin. Elle vous voit, vous regarde, et ne dit rien.",
    [act('cui_manger', 'herb', 'Voler du pain et du lard', "Une fois. +2 PV au héros actif.", [HEAL(2), T("Le pain est d'hier, le lard est épais. C'est le meilleur repas de l'hiver.")], once=True)]))
places.append(place('cour', "Des pavés gelés, une niche, une guérite.",
    "La cour du château. Des pavés gelés, la niche des chiens, la guérite du portier. Elle touche la grande porte, et derrière, Merlange.", []))
places.append(place('chambre', "Une chambre d'enfant, deux lits, un seul défait.",
    "La chambre d'Ermeline. Deux lits sous les courtines. L'un est défait, les draps trempés comme au premier hiver, et il y a des cailloux de rivière sur l'oreiller.",
    [act('chambre_lit', 'rune', 'Le lit de Lise', "Une fois.", [GIVE('caillou'), T("Sous l'oreiller, au milieu des cailloux mouillés, un <b>caillou noir</b>, poli comme un œil. Hersende disait qu'il chasse la brume. Lise ne s'en sépare jamais. Cette nuit, elle l'a laissé.", 6500)], once=True)]))
places.append(place('escalier', "Un escalier étroit qui descend vers une porte basse.",
    "L'escalier des servantes. Il descend vers une porte basse, et derrière, on entend de l'eau qui ne coule pas.", []))
places.append(place('crypteChateau', "Des dalles de moines, plus vieilles que les barons.",
    "La crypte du château. Les moines qui ont bâti l'endroit y dorment sous des dalles usées. Les barons, eux, ont préféré la chapelle, plus haut, où on les voit.",
    [act('crypte_dalles', 'intelligence', 'Lire les dalles des moines', "Intelligence (normal). Une fois.", [TEST('intelligence', 'normal', 'Déchiffrer le latin usé',
        [XP(3), T("<i>« Ici repose frère Anseau, qui creusa la citerne pour que la maison ne manque jamais d'eau, et qui le regretta. »</i> La citerne boit à la Lente. Les moines le savaient, et ils ont écrit qu'ils le regrettaient.", 6500)],
        [T("Le latin est trop usé. Il reste un nom, Anseau, et le mot <i>aqua</i>.")])], once=True),
     act('crypte_pierre', 'force', 'Reconnaître la pierre', "Brann seulement. Une fois.", [BOOST(1), T("Brann pose la main sur un pilier. Un trait et deux points, gravés à la pointe : <b>la marque des carriers de Pierrefeu</b>, la même depuis deux siècles. Son père la gravait aussi. Brann ne dit rien, mais il se tient plus droit. <b>+1 boost</b>.", 6000)], once=True, cond=hero('brann'))]))
places.append(place('citerne', "Une eau noire, immobile, sous une voûte.",
    "La citerne. Une salle immense, voûtée, soutenue par des piliers trapus, presque entièrement remplie d'une eau noire et immobile. Un escalier de pierre y descend jusqu'à disparaître sous la surface. Elle boit à la Lente.", []))
places.append(place('souterrain', "Un couloir bas, un mur de moellons au bout.",
    "Le souterrain des moines, entre le prieuré et le château. Il a été muré il y a cent ans. Mal.",
    [act('sout_mur', 'force', 'Abattre le mur', "Force (normal). Échec : bruit.", [
        bonus('bBra', hero('brann'), 'force', 20, "Brann a grandi dans une carrière. Un mur mal fait, c'est presque une insulte. <b>+20</b>."),
        TEST('force', 'normal', 'Desceller les moellons',
            [unbonus('bBra', 'force', 20), SET('murOuvert'), T("Le mur était muré mal ; vous le démurez bien. Derrière, l'escalier des servantes et la crypte du château.")],
            [unbonus('bBra', 'force', 20), DMG(1), T("Une pierre vous tombe sur le pied. <b>−1 PV</b>."), IF(party('selene'), [T("Sélène retient la pierre suivante avant qu'elle touche le sol. Personne n'a rien entendu.")], alert(1))])],
        cond=nflag('murOuvert'), hideIf=flag('murOuvert')),
     act('sout_remonter', 'back', 'Remonter au prieuré', "Les héros de la case.", [MOVE('prieure', 'here'), T("Vous remontez par la crypte du prieuré. <b>Placez vos figurines sur A-U65</b>.")], cond=nflag('lisePortee')),
     act('sout_sortir', 'map', 'Emporter Lise par le souterrain', "Fin de l'étape.", fin("Vous emportez Lise par le souterrain des moines, jusqu'à la crypte du prieuré."),
        cond=ALL(flag('lisePortee'), flag('murOuvert')), need="Lise")]))

# ------------------------------------------------------------------ personnages
NPCB = '#d4a84a'
def npc(cid, name, kind, color, pl, role, fig, **kw):
    d = {'id': cid, 'name': name, 'kind': kind, 'color': color, 'base': NPCB, 'team': 'npc', 'place': pl, 'role': role, 'figurine': fig}; d.update(kw); return d
def foe(cid, name, kind, pl, hp, atk, df, fig, desc, team='enemy', **kw):
    d = {'id': cid, 'name': name, 'kind': kind, 'color': '#8a1c1c', 'base': '#6a1616', 'team': team, 'place': pl, 'hp': hp, 'atk': atk, 'def': df, 'desc': desc, 'figurine': fig}; d.update(kw); return d

cast = [
    npc('ragnier', 'Ragnier', 'ferryman', '#5a6a7a', 'brochet', 'Chef des passeurs de Grève-Basse', 'Passeur'),
    npc('ide', 'Mère Ide', 'priest', '#d8d0c0', 'prieure', 'Prieure de Sainte-Aude', 'Religieuse'),
    npc('aubrin', 'Père Aubrin', 'priest', '#7a5a3a', 'prieure', 'Le prêtre caché au prieuré', 'Prêtre', spawnOn='aubrin'),
    npc('jacquette', 'Jacquette', 'npc', '#9a7a5a', 'campRefugies', 'Réfugiée de Grève-Basse', 'Villageois'),
    npc('crieur', 'Le crieur', 'noble', '#6a5a8a', 'marche', 'Crieur public de Merlange', 'Bourgeois'),
    npc('mahaut', 'Mahaut', 'oldwoman', '#7a6a6a', 'pilori', 'Veuve de la crue', 'Vieille femme'),
    npc('fouque', 'Le vieux Fouque', 'npc', '#8a8a7a', 'bac', 'Passeur du bac de Merlange', 'Vieil homme'),
    npc('gaspard', 'Gaspard', 'hunter', '#5a7a3a', 'chateau', 'Sergent de la garde de nuit', 'Chasseur', spawnOn='gaspardPoterne'),
    npc('perrine', 'Perrine', 'npc', '#b08a6a', 'cuisines', 'Servante des cuisines', 'Villageois'),
    npc('ermeline', 'Ermeline', 'child', '#c9b0d8', 'tourDames', 'Fille du baron, neuf ans', 'Enfant', idle='sit'),
    npc('ermeline2', 'Ermeline', 'child', '#c9b0d8', 'escalier', 'Fille du baron, neuf ans', 'Enfant', spawnOn='ermelineDescend'),
    npc('lise', 'Lise', 'child', '#c9a45c', 'chambre', 'Pupille du baron, endormie', 'Enfant', walk={
        'path': '0,4;0,3;1,4;0,5', 'steps': 1,
        'cond': ALL(flag('cloche'), nflag('liseRetenue'), nflag('lisePortee')),
        'onStep': [SET('cloche', False), T("<i>Quelque part au château, Lise descend d'un pas vers la citerne.</i>", 4000)],
        'onArrive': [SET('liseDansLeau'), T("<b>Lise est entrée dans l'eau de la citerne.</b> Elle descend les marches noyées, les yeux ouverts. Les noyés remontent par le puits. <i>Il reste deux glas, pas plus.</i>", 7000), WAVE('noyes')]}),
    npc('baron', 'Le baron Guérin', 'noble', '#3a3a5a', 'escalier', 'Seigneur de Merlange', 'Noble'),
    # ennemis
    foe('loup1', "Loup d'hiver", 'fox', 'tourbiere', 3, 55, 10, 'Loup', "Maigres, hardis, ils ont goûté au lard de la patrouille et ne comptent pas s'arrêter là.", guard=1),
    foe('loup2', "Loup d'hiver", 'fox', 'tourbiere', 3, 55, 10, 'Loup', "Maigres, hardis, ils ont goûté au lard de la patrouille et ne comptent pas s'arrêter là.", guard=1, minParty=3),
    foe('mort1', 'Mort en suaire', 'skeleton', 'cimetiere', 3, 50, 10, 'Mort-vivant', "Un mort que la crue a sorti de sa tombe, enroulé dans un linge boueux. Il cherche sa place.", guard=1, undead=True),
    foe('mort2', 'Mort en suaire', 'skeleton', 'cimetiere', 3, 50, 10, 'Mort-vivant', "Un mort que la crue a sorti de sa tombe, enroulé dans un linge boueux. Il cherche sa place.", guard=1, undead=True, minParty=3),
    foe('chien1', 'Chien de garde', 'wolf', 'cour', 3, 55, 10, 'Petite bête', "Un mâtin du château, nourri pour mordre d'abord.", guard=1, spawnOn='courChiens'),
    foe('chien2', 'Chien de garde', 'wolf', 'cour', 3, 55, 10, 'Petite bête', "Un mâtin du château, nourri pour mordre d'abord.", guard=1, spawnOn='courChiens', minParty=3),
    foe('soldat1', 'Soldat de Merlange', 'soldier', 'cour', 4, 55, 15, 'Soldat', "Livrée bleue et grise, arbalète, et la conviction tranquille de défendre trente-et-un morts.", guard=1, spawnOn='courSoldats'),
    foe('soldat2', 'Soldat de Merlange', 'soldier', 'cour', 4, 55, 15, 'Soldat', "Livrée bleue et grise, arbalète, et la conviction tranquille de défendre trente-et-un morts.", guard=1, spawnOn='courSoldats', minParty=3),
    foe('soldat3', 'Soldat de Merlange', 'soldier', 'salle', 4, 55, 15, 'Soldat', "Le garde de la grande salle. Il ne dormait pas.", guard=1),
    foe('soldat4', 'Soldat de Merlange', 'soldier', 'cuisines', 4, 55, 15, 'Soldat', "Réveillé par l'alerte, il a encore la marque du traversin sur la joue.", guard=2, spawnOn='alerte1'),
    foe('hamelin', 'Sergent Hamelin', 'soldier', 'chapelleCastrale', 5, 55, 20, 'Sergent', "Le sergent du baron. Sec, efficace, et il tient parole, y compris quand il a promis de vous le faire payer.", guard=2, spawnOn='alerte2'),
    foe('noye1', 'Noyé de la citerne', 'drowned', 'escalier', 3, 55, 10, 'Mort-vivant', "Un noyé de la Lente, remonté par le puits. Il ne touche pas Lise. Vous, si.", guard=1, undead=True, spawnOn='noyes'),
    foe('noye2', 'Noyé de la citerne', 'drowned', 'escalier', 3, 55, 10, 'Mort-vivant', "Un noyé de la Lente, remonté par le puits. Il ne touche pas Lise. Vous, si.", guard=1, undead=True, spawnOn='noyes', minParty=3),
    foe('baronBoss', 'Le baron Guérin', 'noble', 'escalier', 7, 55, 20, 'Noble', "Il a pris l'épée d'un de ses gardes. Il se bat comme il compte : sans colère, sans une erreur.", team='boss', spawnOn='baronCombat', guard=1),
    foe('garde1', 'Garde du baron', 'soldier', 'escalier', 3, 55, 15, 'Soldat', "La garde personnelle du baron. Ils ont vu Lise descendre et n'ont rien dit non plus.", guard=1, spawnOn='gardesBaron'),
    foe('garde2', 'Garde du baron', 'soldier', 'escalier', 3, 55, 15, 'Soldat', "La garde personnelle du baron. Ils ont vu Lise descendre et n'ont rien dit non plus.", guard=1, spawnOn='gardesBaron', minParty=2),
    foe('garde3', 'Garde du baron', 'soldier', 'escalier', 3, 55, 15, 'Soldat', "La garde personnelle du baron. Ils ont vu Lise descendre et n'ont rien dit non plus.", guard=1, spawnOn='gardesBaron', minParty=3),
    foe('garde4', 'Garde du baron', 'soldier', 'escalier', 3, 55, 15, 'Soldat', "La garde personnelle du baron. Ils ont vu Lise descendre et n'ont rien dit non plus.", guard=1, spawnOn='gardesBaron', minParty=4),
]
CASTLE_FOES = ['chien1', 'chien2', 'soldat1', 'soldat2', 'soldat3', 'soldat4', 'hamelin', 'garde1', 'garde2', 'garde3', 'garde4']
SOLDATS = ['soldat1', 'soldat2', 'soldat3', 'soldat4']

# ------------------------------------------------------------------ dialogues
def node(s, t, nxt=None, **kw):
    d = {'s': s, 't': t, 'next': nxt}; d.update(kw); return d
def ch(t, nxt=None, **kw):
    d = {'t': t, 'next': nxt}; d.update(kw); return d
def V(c, t): return {'cond': c, 't': t}
def tst(stat, diff, label, ok, ko, okfx=None, kofx=None, mod=0):
    return {'stat': stat, 'diff': diff, 'mod': mod, 'label': label, 'success': ok, 'fail': ko, 'successEffects': okfx or [], 'failEffects': kofx or []}

D = {}
# ---------- Ragnier (Brochet)
D['brochet'] = {'start': 'a', 'nodes': {
    'a': node('narrator', "Au Brochet, les conversations baissent d'un ton quand vous entrez. Un homme crache par terre, à vos pieds, sans se lever. Un autre vous dit, sans méchanceté :<br>« Vous avez des enfants, vous ? Non ? Alors taisez-vous. »", 'b',
              variants=[V(party('aldric'), "Au Brochet, les conversations baissent d'un ton quand vous entrez. Un homme crache aux pieds d'Aldric, sans se lever. Un autre lui dit, sans méchanceté :<br>« Vous avez des enfants, vous ? Non ? Alors taisez-vous. »")]),
    'b': node('narrator', "Dans un coin, devant une chope, un homme aux épaules de rameur vous fait signe de venir. Ragnier, le passeur de Grève-Basse. Il est le seul à sourire, et ses yeux ne suivent pas.", None),
}}
D['ragnier'] = {'scene': "Ragnier pousse un tabouret du pied. Sa chope est vide depuis longtemps ; il la tient pour avoir quelque chose dans les mains.", 'start': 'a', 'nodes': {
    'a': node('ragnier', "Les gardiens de fanal. On m'avait dit que vous viendriez. Pas pour la bière, j'imagine.", 'b', variants=[
        V(ALL(hero('selene'), mem('acte1.seleneRagnier')), "Ma fille. Assieds-toi, tu as les mains bleues. Ta mère aussi avait toujours froid aux mains. Elle disait que c'était à force de les mettre dans les poches des autres."),
        V(mem('acte1.passeursSauves'), "Mes sauveurs du printemps ! Asseyez-vous. Ici, au moins, il y en a un qui ne vous crachera pas dessus : moi. Ha !"),
    ], branches=[{'cond': flag('ragnierVu'), 'next': 'menu'}]),
    'b': node('ragnier', "La moitié du bourg veut qu'on donne la gamine, dit-il à voix basse. L'autre moitié ne dit rien, ce qui revient au même. Mais à Grève-Basse, on a repêché assez d'enfants.", 'menu', effects=[SET('ragnierVu'), QS('ragnier')]),
    'menu': node('ragnier', "Alors ? Je vous écoute. Je n'ai que ça à faire jusqu'au dégel.", None, choices=[
        ch("Il nous faut une diversion pour entrer au château.", 'div_ok', cond=ANY(mem('acte1.passeursSauves'), mem('acte1.seleneRagnier'), flag('ragnierConfiance')), once=True),
        ch("Il nous faut une diversion. Vous nous devez bien ça.", 'menu', once=True, cond=ALL(NOT(mem('acte1.passeursSauves')), NOT(mem('acte1.seleneRagnier')), nflag('ragnierConfiance')),
           test=tst('volonte', 'difficile', 'Convaincre Ragnier', 'div_conv', 'div_non', kofx=[BOOST(-1)])),
        ch("Le baron vous paie toujours deux sous par noyé ?", 'sous', once=True),
        ch("Que savez-vous de la citerne du château ?", 'citerne', once=True),
        ch("Retirer son capuchon.", 'capuchon', once=True, cond=ALL(hero('selene'), NOT(mem('acte1.seleneRagnier')))),
        ch("Vous avez quelque chose contre le froid ?", 'herbes', once=True),
        ch("Merci, Ragnier.", 'fin'),
    ]),
    'div_ok': node('ragnier', "Une diversion. Ha ! Mes gars s'ennuient. Quand vous serez prêts, ils mettront le feu à la cabane du <b>bac</b>. Les soldats du château descendront voir. Pas tous. Mais <b>moins de monde dans la cour</b>, c'est toujours ça.", 'menu',
        effects=[SET('diversion'), QD('ragnier'), REP('ragnier', 1), T("<i>Les passeurs feront diversion au bac : si vous forcez la grande porte, la cour sera moins gardée.</i>", 5000)]),
    'div_conv': node('ragnier', "…Vous parlez comme le prêtre, avant qu'on le cherche pour le pendre. Bon. Mes gars mettront le feu à la cabane du <b>bac</b> quand vous serez sous les murs. <b>Moins de soldats dans la cour</b>. Et si ça tourne mal, je ne vous connais pas.", 'menu',
        effects=[SET('diversion'), SET('ragnierConfiance'), QD('ragnier'), T("<i>Les passeurs feront diversion au bac : si vous forcez la grande porte, la cour sera moins gardée.</i>", 5000)]),
    'div_non': node('ragnier', "Je repêche des morts, moi. Les vivants, c'est votre partie. Revenez quand vous aurez une meilleure raison qu'une chope vide.", 'menu'),
    'sous': node('ragnier', "Deux sous par noyé. Il en a payé trente-et-un au printemps. Soixante-deux sous. Il compte bien, le baron. Moi aussi : je compte ceux qu'on ne m'a pas payés, parce qu'on ne les a pas retrouvés.", 'menu'),
    'citerne': node('ragnier', "Elle boit à la Lente, c'est connu. Les vieux disent qu'au château on entend le fleuve sous les cuisines. Si la petite tombe là-dedans, ne comptez pas sur moi pour la repêcher au dégel. <b>L'eau de puits est plus froide que la glace : deux glas, pas plus</b>, et on ne remonte rien.", 'menu',
        effects=[T("<i>Si Lise entre dans la citerne, il restera deux glas pour l'en tirer. Notez-le.</i>", 5000)]),
    'capuchon': node('ragnier', "…", 'capuchon2'),
    'capuchon2': node('narrator', "Ragnier pose sa chope. Il regarde Sélène longtemps, comme on regarde l'eau pour savoir si elle va geler.", 'capuchon3'),
    'capuchon3': node('ragnier', "Treize ans. Tu avais treize ans et ma meilleure barque. Elle avait une voie d'eau à l'avant, la barque ; je me suis toujours demandé si tu t'en étais aperçue. …Bon. Tu as les mains de ta mère. Elle volait aussi. Assieds-toi, Sélène.", 'menu',
        effects=[REM('acte1.seleneRagnier'), SET('ragnierConfiance'), REP('ragnier', 2), T("<i>Ragnier vous fera confiance, maintenant.</i>")]),
    'herbes': node('ragnier', "Du genièvre et des herbes de ma femme, qui guérissaient tout sauf elle. Prenez.", 'menu', effects=[GIVE('herbes')]),
    'fin': node('ragnier', "Allez. Et si vous la sortez de là, passez par Grève-Basse. On lui fera une barque à sa taille.", None),
}}
# ---------- Mère Ide (prieuré) — dialogue long
IDE_CONF = ANY(hero('ysolde'), mem('acte1.aubrinProtege'), flag('ideConfiance'), {'type': 'rep', 'npc': 'ide', 'n': 2})
D['ide'] = {'scene': "Le parloir du prieuré. Mère Ide écrit dans un registre, à la lueur d'une chandelle de suif. Elle finit sa ligne avant de lever les yeux.", 'start': 'a', 'nodes': {
    'a': node('ide', "Je sais pourquoi vous êtes là. Tout Merlange le sait. La pupille du baron.", 'b', variants=[
        V(hero('ysolde'), "Ysolde. Tu reviens toujours quand il fait froid. Assieds-toi ; tu as encore de l'encre sur les doigts, je ne sais pas où tu en trouves."),
        V(mem('acte1.aubrinPendu'), "Vous. Le baron vous a remerciés pour le père Aubrin, j'imagine. Il remercie bien. Il a payé la corde."),
        V(mem('acte1.aubrinProtege'), "Entrez. Fermez. Le père Aubrin est en bas, il tousse moins. Il demande de vos nouvelles tous les jours, ce qui est fatigant."),
    ], branches=[{'cond': flag('ideVue'), 'next': 'menu'}]),
    'b': node('ide', "Le baron finance ce toit, et la moitié de mes sœurs viennent de familles qui pensent comme ses affiches. Alors parlez bas.", 'menu', effects=[SET('ideVue')]),
    'menu': node('ide', "Qu'est-ce que vous voulez savoir ?", None, choices=[
        ch("Il nous faut entrer au château.", 'entrer', cond=nhas('planChateau'), once=True),
        ch("Que savez-vous de la citerne ?", 'citerne', once=True),
        ch("Le père Aubrin connaît-il un passage ?", 'aubrin', once=True, cond=mem('acte1.aubrinProtege')),
        ch("Le cimetière, en bas…", 'cimetiere', once=True),
        ch("Mère, la bibliothèque basse. Le livre des fondations.", 'bib', once=True, cond=ALL(hero('ysolde'), nhas('planChateau'))),
        ch("Faites-nous confiance. Nous ne travaillons plus pour lui.", 'menu', once=True, cond=ALL(NOT(IDE_CONF), nhas('planChateau')),
           test=tst('volonte', 'normal', 'Gagner la confiance de Mère Ide', 'conf_ok', 'conf_ko', okfx=[SET('ideConfiance')], kofx=[REP('ide', -1)])),
        ch("Les archives du baron ?", 'archives', once=True),
        ch("Merci, Mère.", 'fin'),
    ]),
    'entrer': node('ide', "Le château a été bâti par des moines, avant que les barons ne le prennent. La crypte de la chapelle castrale communique avec la nôtre par un <b>souterrain</b>. On l'a muré il y a cent ans. Mal.", None, effects=[QS('entrer')], branches=[{'cond': IDE_CONF, 'next': 'plan'}, {'cond': {'type': 'any', 'conds': []}, 'next': 'plan_non'}], nextIf=None),
    'plan': node('ide', "Tenez. Le <b>plan du château</b>, de la main d'un frère qui avait de meilleurs yeux que moi. Descendez par notre crypte. Et si on vous prend, vous ne m'avez jamais vue : je suis vieille, on me croira.", 'menu', effects=[GIVE('planChateau'), REP('ide', 1)],
        variants=[V(hero('ysolde'), "Tiens. Le <b>plan du château</b>. Tu sais lire un plan de moines mieux que moi, tu as passé quatre ans à recopier ceux qu'il ne fallait pas. Descendez par notre crypte. Et rends-le-moi : c'est le seul.")]),
    'plan_non': node('ide', "Le plan existe. Je ne le donne pas à des gens qui ont touché vingt livres du baron et rallumé son fanal. Prouvez-moi que vous n'êtes plus à lui. Ou cherchez-le vous-mêmes : il est dans le <b>livre des fondations</b>, à la <b>bibliothèque basse</b>, sous la glace. Bonne chance avec la glace.", 'menu', effects=[{'type': 'revealPlace', 'place': 'bibliotheque'}]),
    'conf_ok': node('ide', "…Vous avez la tête de gens qui ont mal dormi pour de bonnes raisons. Bon. Demandez-moi le plan, je vous le donnerai.", 'menu'),
    'conf_ko': node('ide', "Les gens qui ne travaillent plus pour quelqu'un ont rarement besoin de le dire. Le plan est à la <b>bibliothèque basse</b>, si vous savez lire.", 'menu', effects=[{'type': 'revealPlace', 'place': 'bibliotheque'}]),
    'citerne': node('ide', "Il y a une citerne sous le château. Une grande. Elle est alimentée par une source qui vient de la Lente. Le baron le sait. Tout le monde, au château, le sait.", 'citerne2'),
    'citerne2': node('hero', "Il l'a prise pour la mettre au bord de l'eau.", 'citerne3', variants=[V(hero('ysolde'), "Il l'a prise pour la mettre au bord de l'eau, Mère.")]),
    'citerne3': node('ide', "Il l'a prise pour ne pas avoir à la pousser. Ce n'est pas la même chose, pour lui. Pour moi non plus, d'ailleurs, et c'est bien ce qui m'ennuie. Quand la cloche sonnera, la petite descendra : <b>de sa chambre à la tour des dames, puis l'escalier des servantes, puis l'eau</b>.", 'menu',
        effects=[T("<i>Le chemin de Lise : chambre d'Ermeline, tour des dames, escalier des servantes, citerne. Notez-le.</i>", 5500)]),
    'aubrin': node('ide', "Il le connaît. Il dit qu'il l'a pris à seize ans pour aller boire le vin du baron, et qu'il a descellé lui-même les pierres du fond. Je le crois : c'est la seule chose de sa vie qu'il ait faite sans demander pardon. Parlez-lui.", 'menu'),
    'cimetiere': node('ide', "La crue a ouvert les tombes. On a repêché les cercueils, pas tous ceux qui étaient dedans. Ceux-là se lèvent la nuit et cherchent leur place. <b>Remettez-les en terre</b>, si vous passez par là. Les sœurs ont laissé des cierges dans l'ossuaire ; prenez-en un. Les noyés n'aiment pas cette lumière.", 'menu', effects=[QS('cimetiere'), {'type': 'revealPlace', 'place': 'cimetiere'}]),
    'bib': node('ide', "L'étagère des fondations. Celle que tu lisais en cachette, avec une chandelle volée à la sacristie. Elle est sous la glace, maintenant. Tu sauras où gratter.", 'menu', effects=[{'type': 'revealPlace', 'place': 'bibliotheque'}]),
    'archives': node('ide', "Les barons tiennent leurs comptes comme d'autres tiennent leurs prières : tous les jours, et sans y croire. Les <b>archives</b> sont derrière la <b>grande salle</b>. Si quelqu'un a jamais écrit ce que vaut un enfant, c'est là.", 'menu', effects=[QS('archives')]),
    'fin': node('ide', "Allez. Je prierai, puisque c'est mon métier. Ne comptez pas trop dessus : c'est le sien, à lui, de compter.", None),
}}
# corrige le nœud « entrer » (branches : confiance → plan, sinon plan_non)
D['ide']['nodes']['entrer'] = node('ide', "Le château a été bâti par des moines, avant que les barons ne le prennent. La crypte de la chapelle castrale communique avec la nôtre par un <b>souterrain</b>. On l'a muré il y a cent ans. Mal.", 'plan_non', effects=[QS('entrer')], branches=[{'cond': IDE_CONF, 'next': 'plan'}])
D['ide']['nodes']['menu']['choices'].insert(1, ch("Le plan, Mère. S'il vous plaît.", 'plan', cond=ALL(IDE_CONF, nhas('planChateau'), flag('ideEntrer')), once=True))
D['ide']['nodes']['entrer']['effects'].append(SET('ideEntrer'))

D['aubrin'] = {'scene': "Dans la crypte du prieuré, le père Aubrin est assis sur un banc de pierre, une couverture sur les épaules. Il a maigri. Il se lève trop vite et se cogne au linteau.", 'start': 'a', 'nodes': {
    'a': node('aubrin', "Vous ! Pardon. Pardon, je ne voulais pas crier. Le Seigneur est mon berger, je ne manquerai de rien, sauf de sommeil. C'est pour Lise ? C'est pour Lise.", 'menu'),
    'menu': node('aubrin', "Demandez. Je sais très peu de choses, mais je les sais bien.", None, choices=[
        ch("Le souterrain vers le château.", 'sout', once=True),
        ch("Vous auriez dû la laisser au fond du registre, père ?", 'remords', once=True),
        ch("Restez ici, père.", None),
    ]),
    'sout': node('aubrin', "Je l'ai pris à seize ans, pour aller boire le vin du baron. Il y a un mur au bout. Les pierres du bas, à gauche, sont descellées : <b>je les ai descellées moi-même</b>. Je vous montre. Je vous montre jusqu'au mur, pas plus loin. Je suis lâche, mais je suis précis.", 'menu',
        effects=[SET('aubrinGuide'), QS('entrer'), T("<i>Avec Aubrin, on passe le mur du souterrain sans le démolir. Le passage part de la crypte du prieuré.</i>", 5000)]),
    'remords': node('aubrin', "J'ai baptisé cette enfant. J'ai soufflé la flamme. Un homme est mort, une crue a noyé trente-et-une personnes, et la petite est quand même au bord de l'eau. Alors non, je n'aurais pas dû. Et je le referais. Les psaumes ne disent rien là-dessus, j'ai cherché.", 'menu'),
}}
# ---------- Jacquette (camp)
D['jacquette'] = {'scene': "Sous une bâche, une femme frotte la poitrine d'un petit garçon qui tousse. Elle ne lève pas la tête.", 'start': 'a', 'nodes': {
    'a': node('jacquette', "Si c'est pour le pain, c'est à la porte du château, le matin. Si c'est pour la petite, je n'ai rien à vous dire. Si c'est pour mon fils, asseyez-vous.", 'menu', branches=[{'cond': flag('fievreSoignee'), 'next': 'apres'}]),
    'menu': node('jacquette', "Il tousse depuis la crue. Il a dormi trois nuits sur un toit. Les sœurs n'ont plus d'herbes.", None, choices=[
        ch("Lui donner des herbes de soin.", 'soigne', cond=has('herbes'), effects=[TAKE('herbes')]),
        ch("Examiner l'enfant.", 'menu', onceSuccess=True, test=tst('intelligence', 'normal', 'Soigner la fièvre', 'soigne', 'rate', kofx=[GLAS(1)])),
        ch("Vous êtes de Grève-Basse ?", 'greve', once=True),
        ch("Nous reviendrons.", None),
    ]),
    'rate': node('narrator', "Vous faites ce que vous pouvez : un linge mouillé, de la vapeur, de la patience. La toux ne cède pas. Une heure est passée. <b>+1 glas</b>.", 'menu'),
    'greve': node('jacquette', "De Grève-Basse, oui. Ragnier nous a sortis de l'eau au printemps, mon fils et moi, et mon mari non. Ma sœur Perrine est servante au château, aux cuisines. Elle m'apporte le pain du baron. On le mange quand même.", 'menu'),
    'soigne': node('jacquette', "…Il respire. Il respire, regardez. Bon.", 'merci', effects=[SET('fievreSoignee'), QD('refugies'), REP('ragnier', 1), XP(5)]),
    'merci': node('jacquette', "Ma sœur Perrine monte le lait à la chambre de la demoiselle, chaque soir. La petite de Vieille-Ronce dort là, dans le lit d'à côté. Perrine dit qu'elle dort les yeux ouverts. Tenez : montrez-lui ça. <b>Perrine ne criera pas.</b>", None, effects=[GIVE('motJacquette'), T("<i>Aux cuisines du château, Perrine ne donnera pas l'alarme.</i>", 4500)]),
    'apres': node('jacquette', "Il dort. Allez la chercher, votre petite. Et ne dites pas à ma sœur que j'ai pleuré.", None),
}}
# ---------- Crieur (marché)
D['crieur'] = {'start': 'a', 'nodes': {
    'a': node('crieur', "Oyez ! Par ordre de Monseigneur, la pupille de Vieille-Ronce est gardée au château pour la protection du pays ! Quiconque… ah, c'est vous.", 'b'),
    'b': node('crieur', "On m'a donné un autre texte, pour le cas où vous passeriez. Je vous le lis, ou vous le prenez comme une indication ?", None, choices=[
        ch("Lisez.", 'texte'),
        ch("Combien, pour la voleuse aux doigts fins ?", 'prime', cond=ALL(hero('selene'), mem('acte1.contratRompu')), once=True),
        ch("Nous le prenons comme une indication.", 'fin'),
    ]),
    'texte': node('crieur', "« Les épées de passage engagées par Monseigneur pour le fanal de la Tour du Guet sont priées de ne pas troubler la paix du château. Leur contrat est connu. Leurs noms aussi. » …C'est tout. C'est assez, je trouve.", None),
    'prime': node('crieur', "Vingt livres. Ils ont doublé depuis le printemps.", 'prime2'),
    'prime2': node('selene', "Vingt. Il apprend.", None),
    'fin': node('crieur', "Sage. Le bourg est nerveux. Moi aussi, mais je suis payé pour.", None),
}}
# ---------- Mahaut (pilori)
D['mahaut'] = {'scene': "Une vieille femme se tient contre le pilori, droite dans le froid, un châle noir sur la tête. Elle vous regarde venir comme on regarde venir la pluie.", 'start': 'a', 'nodes': {
    'a': node('mahaut', "C'est vous, les étrangers qui veulent garder la petite.", 'b', branches=[{'cond': flag('mahautFin'), 'next': 'apres'}],
        variants=[V(mem('acte1.aubrinPendu'), "C'est vous qui avez ramené le prêtre, au printemps. On l'a pendu là. J'y étais. Ça n'a rien rendu.")]),
    'b': node('mahaut', "J'avais trois petits-fils. La crue en a pris deux. Le troisième, je le garde à la maison, attaché au pied du lit les nuits de cloche. Vous avez des enfants, vous ?", None, choices=[
        ch("Non.", 'non'),
        ch("Lise a huit ans. Elle n'a rien vendu à personne.", 'huit'),
        ch("Ce n'est pas la Dame qui a fait la crue. C'est le fanal éteint, et un marché truqué.", 'truque'),
    ]),
    'non': node('mahaut', "Alors taisez-vous. Une enfant tous les trente ans, et la Lente reste dans son lit. Deux cents ans, ça a marché. Ce printemps, on a essayé autrement, et j'ai enterré deux cercueils vides.", 'menu'),
    'huit': node('mahaut', "Les miens en avaient six et neuf. Eux non plus n'avaient rien vendu.", 'menu'),
    'truque': node('mahaut', "Truqué. Vous parlez comme le prêtre avant qu'on le pende. Peut-être que c'est vrai. Ça ne me rend personne.", 'menu'),
    'menu': node('mahaut', "Dites ce que vous avez à dire, et partez. Les gens regardent.", None, choices=[
        ch("Si on vous rendait votre petit-fils sans qu'on noie celle des autres ?", 'menu', once=True,
           test=tst('volonte', 'difficile', 'Toucher Mahaut sans lui mentir', 'ok', 'ko', kofx=[SET('fouleHostile'), DMG(1)])),
        ch("Vous connaissez le château ?", 'chateau', once=True),
        ch("Partir.", None),
    ]),
    'chateau': node('mahaut', "J'y ai lavé le linge quarante ans. Je n'y retournerai pas. Le baron paie bien, c'est ce qu'on dit de lui, et c'est vrai.", 'menu'),
    'ok': node('mahaut', "…Vous ne pouvez pas. Personne ne peut. Mais vous le dites comme quelqu'un qui va essayer, et ça, je ne l'avais pas entendu depuis longtemps.", 'ok2'),
    'ok2': node('mahaut', "Écoutez. À la <b>poterne des gardes</b>, il y a une <b>clé de secours sous la pierre de gauche</b>. Quarante ans que le portier l'oublie. Et je dirai aux autres de vous laisser passer. Ils m'écoutent, parce que j'ai enterré plus de monde qu'eux.", None,
        effects=[SET('astucePoterne'), SET('fouleCalmee'), SET('mahautFin'), XP(3), T("<i>La foule de Merlange vous laissera tranquilles. Et la poterne se crochète plus facilement (+20).</i>", 5500)]),
    'ko': node('mahaut', "Allez-vous-en ! ALLEZ-VOUS-EN ! Ils veulent garder la petite, vous entendez ? Ils veulent qu'on recommence !", None,
        effects=[SET('mahautFin'), T("Quelqu'un vous jette une pierre. <b>−1 PV</b>. <i>La foule de Merlange vous cherchera.</i>", 4500)]),
    'apres': node('mahaut', "Je vous ai assez parlé. Allez faire ce que vous avez à faire.", None),
}}
# ---------- Fouque (bac)
D['fouque'] = {'start': 'a', 'nodes': {
    'a': node('fouque', "Le bac ne passe pas. La Lente est prise jusqu'au printemps. Vous pouvez marcher dessus, si vous aimez nager.", 'menu', variants=[V(flag('diversion'), "Ragnier m'a dit de laisser brûler ma cabane, cette nuit. Je lui ai dit que je la laisserais brûler. À mon âge, on ne se dispute plus avec les passeurs.")]),
    'menu': node('fouque', "Vous voulez quoi, à un vieux qui garde un bac gelé ?", None, choices=[
        ch("La citerne du château boit au fleuve ?", 'cit', once=True),
        ch("Rien. Bonne nuit.", None),
    ]),
    'cit': node('fouque', "Quand la Lente gèle, l'eau de la citerne monte. Quand elle dégèle, l'eau descend. Les moines ont creusé jusqu'au fleuve, et le fleuve est monté voir. Si vous sortez quelqu'un de là-dedans, frottez-le, ne le réchauffez pas d'un coup, et ne lui demandez pas ce qu'il a vu.", 'menu'),
}}
# ---------- Gaspard (poterne) — dialogue long
LETTRE_OK = [IF(mem('prologue.berthePardon'), [SET('bBer'), SB('volonte', 10), T("Berthe avait dit que la soupe serait chaude. <b>+10</b> de plus.", 3500)])]
LETTRE_UN = [IF(flag('bBer'), [SB('volonte', -10), SET('bBer', False)])]
D['gaspard'] = {'scene': "Sous le rempart, devant la poterne, un sergent en livrée bleue et grise tient une lanterne et un arc. Les galons sont neufs. Le visage, vous le connaissez : Gaspard, le chasseur de Vieille-Ronce.", 'start': 'a', 'nodes': {
    'a': node('gaspard', "Halte. …Vous. Évidemment. Vous rallumez des fanals, vous enlevez des enfants. Moi, je garde une porte. Chacun son métier.", 'menu', variants=[
        V(ALL(hero('selene'), mem('prologue.cleVolee')), "Halte. …Tiens. La voleuse. Tu veux la clé de celle-là aussi ? Elle est à ma ceinture. Essaie, pour voir."),
        V(hero('aldric'), "Halte. …Le chevalier. Les chevaliers sont partis quand on avait besoin d'eux, je vous l'ai dit, au hameau. Moi aussi, je suis parti. Je suis revenu ici. Il paie."),
    ], branches=[{'cond': flag('gaspardVu'), 'next': 'menu2'}]),
    'menu2': node('gaspard', "Encore vous. Je n'ai pas bougé. Je ne bouge jamais, c'est le principe d'une porte.", 'menu'),
    'menu': node('gaspard', "Parlez vite. La ronde passe à chaque glas.", None, effects=[SET('gaspardVu')], choices=[
        ch("Pourquoi le baron, Gaspard ?", 'pourquoi', once=True),
        ch("Ils vont la laisser se noyer, Gaspard. Tu le sais.", 'noyer', once=True),
        ch("Ouvre-nous la poterne.", 'menu', onceSuccess=True,
           test=tst('volonte', 'difficile', 'Retourner Gaspard', 'ouvre', 'alarme')),
        ch("Tu as écrit à Berthe, un jour. Tu te souviens de ce que tu lui disais ?", 'menu', onceSuccess=True, hint="Volonté, +10 : la lettre",
           effects=LETTRE_OK, test=tst('volonte', 'difficile', 'Rappeler la lettre à Berthe', 'ouvre', 'alarme', mod=10, okfx=LETTRE_UN, kofx=LETTRE_UN)),
        ch("L'assommer avant qu'il siffle.", 'menu', onceSuccess=True,
           test=tst('force', 'difficile', 'Assommer Gaspard', 'assomme', 'alarme')),
        ch("S'éloigner sans rien dire.", None),
    ]),
    'pourquoi': node('gaspard', "Après le fanal, après Odon, il n'y avait plus de Garde du Guet. Rien. Un vieux chasseur et une clé. Le baron m'a fait chercher, comme vous. Une livrée, des galons, du pain tous les jours. Il paie toujours quelqu'un pour monter là-haut, je vous l'avais dit. Cette fois, c'était moi.", 'menu',
        variants=[V(mem('prologue.cleVolee'), "On m'a volé ma clé, au hameau. La clé de la Tour, la seule chose qui me restait de la Garde. Après ça, qu'est-ce que je gardais ? Le baron m'a fait chercher. Une livrée, des galons, du pain. Il paie toujours quelqu'un, je vous l'avais dit. Cette fois, c'était moi.")]),
    'noyer': node('gaspard', "Je sais ce qu'il y a dans la citerne. Les soldats ne descendent plus au puits, ils remontent l'eau des cuisines. On entend des pas dans l'eau, la nuit. Des pas qui ne remontent pas. …Je garde une porte, j'ai dit.", 'menu'),
    'ouvre': node('narrator', "Gaspard regarde la poterne, puis vous, puis la lanterne. Il souffle la lanterne.", 'ouvre2'),
    'ouvre2': node('gaspard', "Si on me demande, je dormais. Je dors très bien depuis un an, tout le monde le sait. Allez. Et ramenez-la à Berthe d'abord : c'est la seule qui me parle encore.", None,
        effects=[SET('poterneOuverte'), SET('gaspardOuvre'), REM('acte1.gaspardRetourne'), REP('gaspard', 2), T("<i>Gaspard ouvre la poterne et part au-devant de la ronde pour l'occuper.</i>", 4500)]),
    'assomme': node('narrator', "Le coup part avant qu'il ait porté le sifflet à sa bouche. Gaspard s'assoit contre le mur, très doucement, comme un homme qui a sommeil. Vous prenez la clé à sa ceinture.", None,
        effects=[SET('poterneOuverte'), SET('gaspardAssomme'), REP('gaspard', -2), T("<i>La poterne est ouverte. Gaspard dormira jusqu'à la relève.</i>")]),
    'alarme': node('gaspard', "Non. Non, pas cette fois.", 'alarme2'),
    'alarme2': node('narrator', "Il recule d'un pas et souffle dans son sifflet. Trois coups. Sur le rempart, des torches s'allument l'une après l'autre. La poterne claque, la barre tombe.", None,
        effects=[SET('poterneBarree'), SET('gaspardAlarme'), REM('acte1.gaspardAlarme'), REP('gaspard', -1)]),
}}
# ---------- Perrine (cuisines)
D['perrine'] = {'start': 'a', 'nodes': {
    'a': node('perrine', "…", 'b', variants=[V(has('motJacquette'), "…Ce J, c'est moi qui l'ai brodé. Jacquette va bien ? Le petit ?")]),
    'b': node('narrator', "La servante ne vous quitte pas des yeux. Sa louche s'est arrêtée au-dessus du chaudron.", None, choices=[
        ch("Montrer le mot de Jacquette.", 'jac', cond=has('motJacquette'), once=True),
        ch("Un doigt sur les lèvres.", 'chut', once=True, cond=nhas('motJacquette')),
        ch("Partir sans un mot.", None),
    ]),
    'jac': node('perrine', "Il respire ? Bon. Bon. La petite… je lui ai monté son lait ce soir, elle ne l'a pas bu. Le baron est descendu à la cloche, en robe de chambre, <b>devant la porte de la citerne</b>. Il n'a pas pris son épée. Prenez du pain, vous avez des têtes de noyés.", None, effects=[HEAL(2, 'here'), XP(2)]),
    'chut': node('narrator', "Perrine vous regarde, regarde la porte, et retourne à son chaudron sans un mot. Dans cette maison, on apprend tôt à ne rien avoir vu.", None),
}}
# ---------- Ermeline (tour des dames)
D['ermeline'] = {'scene': "Sur les marches de la tour des dames, une fillette en chemise est assise, pieds nus sur la pierre glacée, les bras autour des genoux. Elle n'a pas peur de vous. Elle a trop peur d'autre chose.", 'start': 'a', 'nodes': {
    'a': node('ermeline', "Vous n'êtes pas des gardes.", 'choix', variants=[V(mem('acte1.liseAuChateau'), "Vous êtes les amis de Lise. Elle m'a parlé de vous, au printemps, quand elle était ici. Elle dit que vous sentez le feu de bois.")],
        branches=[{'cond': flag('ermelineParle'), 'next': 'menu'}]),
    'choix': node('narrator', "Elle vous regarde sans bouger, le menton sur les genoux.", None,
        choices=[
            ch("S'accroupir à sa hauteur, et parler doucement.", 'doux'),
            ch("Où est Lise ? Vite !", 'brusque'),
        ]),
    'brusque': node('ermeline', "…", 'brusque2'),
    'brusque2': node('narrator', "Elle se met à pleurer, sans bruit d'abord, puis très fort. Une porte s'ouvre quelque part dans la tour.", 'brusque3', effects=alert(1)),
    'brusque3': node('narrator', "Il faut un long moment pour qu'elle se calme. Vous vous accroupissez, enfin.", 'doux'),
    'doux': node('ermeline', "Elle est descendue. Je l'ai vue. Elle s'est levée de son lit et elle est descendue. Je l'ai appelée et elle ne m'a pas entendue. Je suis allée chercher mon père. Il m'a dit d'aller me coucher.", 'menu',
        variants=[V(walkerAt('lise', '0,4'), "Elle dort dans mon lit. Elle dort les yeux ouverts. Quand la cloche sonne, elle se lève, et elle va vers l'escalier. Papa a dit de la laisser. Papa est en bas, devant l'eau."),
                  V(walkerAt('lise', '0,3'), "Elle est là, sur les marches, au-dessus. Elle ne me répond pas. À la prochaine cloche, elle descendra. Papa a dit de la laisser. Papa est en bas, devant l'eau.")],
        effects=[SET('ermelineParle'), QS('ermeline')]),
    'menu': node('ermeline', "Vous allez la chercher ?", None, choices=[
        ch("Ton père, il est où ?", 'pere', once=True),
        ch("Tu peux nous cacher, si les gardes viennent ?", 'cache', once=True),
        ch("Tu nous montres le chemin ?", 'guide', once=True),
        ch("Reste ici, au chaud. Ne descends pas.", 'reste'),
    ]),
    'pere': node('ermeline', "En bas, à l'escalier des servantes, devant la porte de la citerne. Il a mis sa robe de chambre, pas son épée. Les gardes sont derrière lui. Il compte, je crois. Il compte toujours quand il a peur.", 'menu'),
    'cache': node('ermeline', "Dans le coffre aux draps. On y tient à deux, je l'ai essayé avec Lise. …À trois, si vous ne respirez pas.", 'menu',
        effects=[T("Ermeline vous cache le temps qu'une ronde passe. <b>Alerte −2</b>.", 4000)] + alert_down(2)),
    'guide': node('ermeline', "Par l'escalier des servantes. C'est plus court, et les gardes n'y vont pas : ils ont peur de l'eau. Moi aussi, mais moins que de rester toute seule.", None,
        effects=[SET('ermelineSuit'), SET('ermelineGuide'), QD('ermeline'), REM('acte1.ermelineAmie')]),
    'reste': node('ermeline', "D'accord. Mais si vous ne remontez pas, je descendrai.", None),
}}
D['ermeline2'] = {'start': 'a', 'nodes': {
    'a': node('ermeline2', "Je reste avec vous. Papa ne criera pas : il ne crie jamais.", None),
}}
# ---------- Lise (somnambule)
LISE_PORTEE_FX = [SET('lisePortee')]
D['lise'] = {'scene': "Lise est debout, en chemise, pieds nus. Elle a les yeux ouverts et ne vous voit pas. Elle a l'air d'écouter quelque chose sous le plancher.", 'start': 'a', 'nodes': {
    'a': node('lise', "Elle compte. Elle dit que c'est mon tour, et qu'on ne discute pas les comptes.", None, variants=[
        V(mem('prologue.liseAidee'), "Brindille est restée à la maison. Il ne faut pas qu'elle mouille ses habits. …Elle compte, la dame. Elle dit que c'est mon tour.")],
        choices=[
            ch("L'appeler doucement par son nom.", 'retenue', cond=flag('cloche'), onceSuccess=True,
               test=tst('volonte', 'normal', 'Retenir Lise par son nom', 'retenue', 'pas_entendu', okfx=[SET('liseRetenue')], kofx=[BOOST(-1)])),
            ch("L'appeler par son nom.", 'attend', cond=nflag('cloche')),
            ch("Lui parler de Brindille, sa poupée.", 'brindille', cond=ALL(mem('prologue.liseAidee'), flag('cloche')), once=True, effects=[SET('liseRetenue')]),
            ch("La prendre dans vos bras et l'emporter.", 'portee', hint="Elle se débattra.",
               effects=[bonus('bBraL', hero('brann'), 'force', 10, "Brann a porté plus lourd, et moins fragile. <b>+10</b>.")],
               test=tst('force', 'difficile', 'Porter Lise qui se débat', 'portee', 'echappe', okfx=[unbonus('bBraL', 'force', 10)] + LISE_PORTEE_FX, kofx=[unbonus('bBraL', 'force', 10), DMG(1)])),
            ch("La laisser pour l'instant.", None),
        ]),
    'attend': node('narrator', "Elle ne répond pas. Elle attend la cloche. Entre deux cloches, rien ne la fera bouger, et rien ne la réveillera.", None),
    'retenue': node('narrator', "Elle cligne des yeux. Une fois. Elle reste où elle est, la tête penchée, comme si on l'avait appelée de très loin. <i>Elle ne fera pas de pas à cette cloche-ci.</i>", None),
    'brindille': node('lise', "…Brindille ? Elle a froid, Brindille. Il faut lui mettre son bonnet.", 'retenue'),
    'pas_entendu': node('narrator', "Elle ne vous entend pas. Ou elle entend autre chose, de plus fort. <b>−1 boost</b>.", None),
    'portee': node('narrator', "Elle se débat sans se réveiller et crie des mots que personne ici ne connaît. Puis elle se tait d'un coup, raide comme un bâton, la tête tournée vers l'escalier. Elle est légère. C'est ce qui fait le plus peur.", None, effects=alert(1)),
    'echappe': node('narrator', "Elle glisse entre vos bras comme une anguille, griffe, mord, et reprend sa place sans un regard. <b>−1 PV</b>. Quelque part, un garde a entendu.", None, effects=alert(1)),
}}
D['lise_eau'] = {'scene': "Lise est dans la citerne, sur les marches noyées. L'eau noire lui monte à la poitrine. Autour d'elle, entre les piliers, les noyés inclinent la tête.", 'start': 'a', 'nodes': {
    'a': node('narrator', "Elle descend encore. Elle ne se retourne pas. L'eau ne fait aucune vague autour d'elle.", None, choices=[
        ch("Plonger et la ramener.", 'sauvee', hint="Tout ce que vous avez sur vous peut compter.",
           effects=[bonus('bCail', has('caillou'), 'force', 20, "Vous lui glissez le caillou noir dans la main. Ses doigts se referment dessus. <b>+20</b>."),
                    bonus('bCie', has('cierge'), 'force', 10, "Le cierge de Sainte-Aude brûle au bord de l'eau : les noyés reculent. <b>+10</b>."),
                    bonus('bYsoL', party('ysolde'), 'force', 10, "La flamme bleue d'Ysolde danse sur l'eau ; les noyés hésitent, comme s'ils la reconnaissaient. <b>+10</b>."),
                    bonus('bBraE', hero('brann'), 'force', 10, "Les bras de la carrière. <b>+10</b>.")],
           test=tst('force', 'heroique', "Arracher Lise à l'eau noire", 'sauvee', 'coule',
                    okfx=[unbonus('bCail', 'force', 20), unbonus('bCie', 'force', 10), unbonus('bYsoL', 'force', 10), unbonus('bBraE', 'force', 10), IF(has('cierge'), [TAKE('cierge')])] + LISE_PORTEE_FX,
                    kofx=[unbonus('bCail', 'force', 20), unbonus('bCie', 'force', 10), unbonus('bYsoL', 'force', 10), unbonus('bBraE', 'force', 10), DMG(2), {'type': 'wound', 'who': 'active'}])),
        ch("L'appeler, de toutes vos forces.", None, onceSuccess=True,
           test=tst('volonte', 'heroique', "Appeler Lise par-dessus l'eau", 'remonte', 'perdu', okfx=[IF(cnt('noyade', 1), [CNT('noyade', -1)])], kofx=[BOOST(-1)])),
        ch("Reculer.", None),
    ]),
    'remonte': node('narrator', "Lise s'arrête. Elle remonte d'une marche, une seule, comme si elle avait oublié quelque chose en haut. <i>Un glas de gagné.</i>", None),
    'perdu': node('narrator', "Votre voix se perd sous la voûte. L'eau ne renvoie même pas l'écho. <b>−1 boost</b>.", None),
    'sauvee': node('narrator', "L'eau est si froide qu'elle brûle. Vous trouvez une main, puis un bras, et vous tirez. Lise remonte avec vous, sans un cri, les yeux toujours ouverts. Les noyés ne vous retiennent pas. Ils vous regardent partir, la tête inclinée, comme des créanciers polis.", None),
    'coule': node('narrator', "L'eau noire vous prend jusqu'aux os. Des mains vous repoussent, ou c'est le froid. Vous remontez seul, à quatre pattes sur les marches. <b>−2 PV et une carte Blessure</b>.", None),
}}
# ---------- Le baron — dialogue long
BARON_BONUS = [
    bonus('pPreuve', PREUVE, 'volonte', 20, "La preuve : la pierre de la Source dit « moi qui te parle ». <b>+20</b>."),
    bonus('pMarge', flag('margeLue'), 'volonte', 10, "La copie du marché de ses propres archives, avec la note de son aïeul. <b>+10</b>."),
    bonus('pErm', flag('ermelineSuit'), 'volonte', 10, "Ermeline est là, pieds nus, les yeux rouges. <b>+10</b>."),
    bonus('pEpee', flag('epeePosee'), 'volonte', 20, "L'épée d'Aldric est posée sur la marche, la poignée vers le baron. <b>+20</b>."),
]
BARON_UNBONUS = [unbonus('pPreuve', 'volonte', 20), unbonus('pMarge', 'volonte', 10), unbonus('pErm', 'volonte', 10), unbonus('pEpee', 'volonte', 20)]
D['baron'] = {'start': 'intro', 'nodes': {
    'intro': node('narrator', "En bas de l'escalier des servantes, devant la porte basse de la citerne, un homme en robe de chambre est assis sur une marche, une chandelle à ses pieds. Le baron Guérin de Merlange. Pas d'épée. Ses gardes se tiennent dans l'ombre du couloir. Lise n'est pas encore descendue.", 'a', variants=[
        V(flag('lisePortee'), "Au bas de l'escalier des servantes, la porte de la citerne est ouverte. Le baron Guérin de Merlange se tient sur la première marche, en robe de chambre, sans épée. Il regarde l'enfant que vous portez, puis vous. Ses gardes attendent dans l'ombre du couloir."),
        V(LISE_EAU, "C'est une salle immense, voûtée, presque entièrement remplie d'une eau noire et immobile. Un escalier de pierre y descend, marche après marche. Lise le descend. L'eau lui arrive à la taille ; elle a les yeux ouverts, les mains le long du corps. Entre les piliers, des noyés se tiennent debout, la tête inclinée.<br><br>En haut des marches, seul, en robe de chambre, sans épée, le baron Guérin de Merlange la regarde faire. Ses gardes attendent derrière lui. Il leur fait signe de ne pas bouger."),
        V(walkerAt('lise', '1,4'), "Lise est là, pieds nus sur la dernière marche de l'escalier des servantes, face à la porte de la citerne, comme devant une porte qu'on lui aurait dit d'attendre. À côté d'elle, en robe de chambre, sans épée, le baron Guérin de Merlange la regarde. Ses gardes attendent dans l'ombre du couloir. Il leur fait signe de ne pas bouger."),
    ], effects=[SET('baronVu')]),
    'a': node('baron', "Je ne vais pas la pousser. Je vais juste ne pas la retenir. Comme Odon. Comme tous mes pères. Dites-moi pourquoi j'aurais tort.", 'b', variants=[
        V(flag('lisePortee'), "Vous l'avez prise. Je ne vous en empêcherai pas : je n'ai jamais empêché personne de rien, c'est une tradition de famille. Mais avant de remonter, dites-moi pourquoi j'aurais tort. J'aimerais le savoir, pour mes comptes."),
        V(walkerAt('lise', '0,4'), "Elle descendra cette nuit. Je ne la pousserai pas. Je ne la retiendrai pas non plus. Comme Odon. Comme tous mes pères. Asseyez-vous, si vous voulez, et dites-moi pourquoi j'aurais tort."),
        V(walkerAt('lise', '0,3'), "Elle descendra cette nuit. Je ne la pousserai pas. Je ne la retiendrai pas non plus. Comme Odon. Comme tous mes pères. Asseyez-vous, si vous voulez, et dites-moi pourquoi j'aurais tort."),
    ]),
    'b': node('baron', "Vous avez rallumé mon fanal. Vingt livres, et pour le silence. Vous savez ce que c'était, maintenant, ce silence.", 'menu', variants=[
        V(hero('aldric'), "Chevalier. Vous avez refusé un ordre, au Val, et vous voilà à refuser le mien. Vous êtes constant, au moins. C'est rare, et ça ne rapporte rien."),
        V(mem('acte1.contratRompu'), "Vous étiez mes employés. Vous avez rompu au premier hiver ; je n'ai pas payé le printemps, nous sommes quittes. Je ne vous en veux pas. On n'en veut pas à une pierre de tomber."),
    ]),
    'menu': node('baron', "Je vous écoute. Elle a tout son temps. Vous, moins.", None, variants=[V(LISE_EAU, "Je vous écoute. Elle a de l'eau jusqu'à la poitrine. Parlez vite, ou ne parlez pas.")], choices=[
        ch("Combien sont morts au printemps ?", 'crue', once=True),
        ch("Vos pères savaient que la Lente avait triché.", 'marge', once=True, cond=flag('margeLue'), need="avoir lu la copie du marché, aux archives"),
        ch("La pierre de la Source dit « moi qui te parle ». Aldegonde s'était promise elle-même.", 'pierre', once=True, cond=mem('acte1.pierreLue')),
        ch("Montrer l'ordre signé trouvé sur Hamelin.", 'ordre', once=True, cond=ANY(has('ordreBaron'), mem('acte1.ordreBaron'))),
        ch("Odon était payé. Dix livres par an.", 'odon', once=True, cond=has('recuOdon')),
        ch("Votre fille a vu Lise descendre.", 'fille', once=True, cond=nflag('ermelineSuit')),
        ch("Laisser parler Ermeline.", 'erm1', once=True, cond=flag('ermelineSuit')),
        ch("Poser son épée sur la marche, la poignée vers le baron.", 'epee', once=True, cond=ALL(hero('aldric'), nflag('epeePosee'))),
        ch("Il existe un autre moyen. Écoutez-nous.", 'oui', once=True, hint="Tout ce que vous avez appris peut compter.",
           effects=BARON_BONUS, test=tst('volonte', 'heroique', 'Convaincre le baron', 'oui', 'non', okfx=BARON_UNBONUS, kofx=BARON_UNBONUS + [BOOST(-1)])),
        ch("Le combattre.", 'combat'),
        ch("Ne rien lui répondre, et s'occuper de Lise.", 'part'),
    ]),
    'crue': node('baron', "Trente-et-un. Je les ai comptés, j'ai leurs noms, je peux vous les lire. Un enfant tous les trente ans contre trente-et-un en une nuit. Je ne vous demande pas d'aimer ça. Je vous demande de compter.", 'menu'),
    'marge': node('baron', "« Il n'y a pas lieu de le lui faire remarquer. » Mon arrière-grand-père avait une jolie main. …Oui. Ils savaient. La bourgmestre s'était promise elle-même, le fleuve a pris son fils, et le pont a tenu. Quand une dette est mal comptée mais qu'elle vous arrange, on ne réclame pas. C'est la première chose qu'on apprend dans cette maison.", 'menu'),
    'pierre': node('baron', "Je sais ce qu'elle dit. J'ai envoyé Hamelin la casser pour ne pas avoir à le savoir. Ce n'est pas très courageux, je vous l'accorde. Mais vous remarquerez que je ne vous demande pas de me croire courageux.", 'menu'),
    'ordre': node('baron', "C'est ma main. « Détruire la pierre, et n'en rien rapporter. » Hamelin aurait dû le brûler ; il garde tout, c'est un défaut de sergent. Oui. J'ai voulu qu'on ne puisse plus me la lire. Vous me la lisez quand même.", 'menu'),
    'odon': node('baron', "Dix livres, à la saint Martin, pendant vingt ans. Pour la Garde, et pour le silence. Il ne les a jamais refusées. Mais ne vous y trompez pas : Odon ne se taisait pas pour dix livres. Il se taisait parce qu'il avait fait le compte, comme moi. Les dix livres, c'était pour qu'il ne se sente pas seul à le faire.", 'menu'),
    'fille': node('baron', "Ermeline dort dans cette maison parce que la petite de Vieille-Ronce va dans l'eau à sa place, et à la place de tous les enfants du Bas-Pays. Ne me parlez pas de ma fille comme si je ne l'avais pas comptée. Je l'ai comptée la première.", 'menu'),
    'erm1': node('ermeline2', "Papa. Elle ne m'entend pas. Je l'ai appelée et elle ne m'entend pas.", 'erm2'),
    'erm2': node('baron', "Va te coucher, Ermeline.", 'erm3'),
    'erm3': node('ermeline2', "Non.", 'erm4'),
    'erm4': node('narrator', "Le baron regarde sa fille longtemps. Il ne lui dit pas d'aller se coucher une deuxième fois.", 'menu'),
    'epee': node('narrator', "Aldric défait son baudrier. Il pose son épée sur la marche, entre le baron et lui, la poignée tournée vers le baron. Puis il se redresse, les mains vides.", 'epee2', effects=[SET('epeePosee'), REM('aldric.epeePosee')]),
    'epee2': node('baron', "Je n'ai pas d'épée à vous rendre, chevalier. …C'est la deuxième fois que vous posez une épée devant un seigneur, si je compte bien. Je commence à croire que vous le faites exprès.", 'menu'),
    'oui': node('narrator', "Le baron regarde les papiers, puis l'épée à ses pieds, puis vous, puis l'eau. Personne ne parle. Quelque part sous la voûte, une goutte tombe.", 'oui2',
        variants=[V(flag('ermelineSuit'), "Le baron regarde les papiers, puis vous, puis sa fille qui se tient derrière vous, pieds nus, les yeux rouges. Personne ne parle. Quelque part sous la voûte, une goutte tombe.")]),
    'oui2': node('baron', "Si vous vous trompez, dit-il très lentement, c'est tout le pays qui paiera.", 'oui3'),
    'oui3': node('hero', "Si on ne fait rien, c'est elle.", 'oui4'),
    'oui4': node('narrator', "Le baron Guérin de Merlange ferme les yeux. Quand il les rouvre, il fait un signe à ses gardes.", 'oui5'),
    'oui5': node('baron', "Allez la chercher.", 'oui6', variants=[V(flag('lisePortee'), "Raccompagnez-les. Par où ils voudront.")]),
    'oui6': node('narrator', "Ce sont ses gardes à lui qui descendent dans l'eau noire, au milieu des noyés qui se retournent, et qui remontent Lise dans une couverture. Deux ne remontent pas. Le baron les nomme à voix haute, l'un après l'autre, et vous comprenez qu'il les ajoutera à ses comptes.", 'oui7',
        variants=[V(NOT(LISE_EAU), "Deux gardes prennent Lise dans une couverture, avec des gestes de nourrice, et vous la confient. Elle ne se réveille pas. Le baron la regarde passer sans la toucher.")]),
    'oui7': node('baron', "Je serai sur le pont, le troisième hiver. Avec mes hommes. Si vous vous trompez, je veux être là pour le voir.", None,
        effects=[SET('baronAllieF'), REM('acte1.baronAllie'), REP('baron', 2), SET('lisePortee')]),
    'non': node('baron', "Non. Vous avez des papiers et de la colère. Moi, j'ai trente-et-un noms. Ce n'est pas assez, et je le regrette, croyez-le ou non.", None, choices=[
        ch("Alors on la prendra sans vous. Le combattre.", 'combat'),
        ch("Alors on la prendra sans vous, et sans vous toucher.", 'part'),
    ], effects=[SET('baronRefus')]),
    'combat': node('baron', "Comme vous voudrez. Je ne suis pas un homme d'épée, mais j'ai des gens pour ça, et je sais tenir celle d'un autre.", None,
        effects=[SET('baronCombat')]),
    'part': node('baron', "Faites. Je ne vous retiendrai pas. Je ne vous aiderai pas non plus. Le troisième hiver, je resterai chez moi, et nous verrons qui avait raison.", None, effects=[SET('baronEcarte')]),
}}
D['baron_apres'] = {'start': 'a', 'nodes': {
    'a': node('baron', "Nous avons fini de compter, vous et moi.", None, variants=[
        V(flag('baronAllieF'), "Allez. Avant que je change d'avis. Je ne change jamais d'avis, mais allez quand même."),
        V(flag('baronEcarte'), "Je vous ai dit ce que je ferais : rien. Je suis un homme de parole, c'est même tout ce que je suis."),
    ]),
}}

talk = {
    'ragnier': [{'dialogue': 'ragnier'}], 'ide': [{'dialogue': 'ide'}], 'aubrin': [{'dialogue': 'aubrin'}], 'jacquette': [{'dialogue': 'jacquette'}],
    'crieur': [{'dialogue': 'crieur'}], 'mahaut': [{'dialogue': 'mahaut'}], 'fouque': [{'dialogue': 'fouque'}],
    'gaspard': [{'dialogue': 'gaspard'}], 'perrine': [{'dialogue': 'perrine'}], 'ermeline': [{'dialogue': 'ermeline'}], 'ermeline2': [{'dialogue': 'ermeline2'}],
    'lise': [{'cond': flag('lisePortee'), 'dialogue': ''}, {'cond': LISE_EAU, 'dialogue': 'lise_eau'}, {'dialogue': 'lise'}],
    'baron': [{'cond': ANY(flag('baronAllieF'), flag('baronEcarte'), flag('baronRefus')), 'dialogue': 'baron_apres'}, {'dialogue': 'baron'}],
}
idleLine = {'lise': "Lise dort contre vous. Elle ne se réveille pas."}

after_lise_portee = IF(ALL(flag('lisePortee'), nflag('liseEnlevee')), [
    SET('liseEnlevee'), {'type': 'walkerStop', 'cast': 'lise'}, DESPAWN('lise'),
    T("<b>Retirez la figurine de Lise</b> et couchez-la contre celle du héros qui la porte. Sortez du château avec elle : <b>la poterne, le souterrain ou la grande porte</b>.", 7000)])
afterTalk = {
    'lise': [after_lise_portee],
    'lise_eau': [after_lise_portee],
    'ermeline': [IF(ALL(flag('ermelineGuide'), nflag('ermelineMene')), [
        SET('ermelineMene'), DESPAWN('ermeline'), T("Ermeline vous prend la main et vous mène par l'escalier des servantes. <b>Placez vos figurines et celle d'Ermeline sur C-X09</b>.", 5000),
        WAVE('ermelineDescend'), MOVE('escalier', 'here'),
        IF(nflag('baronVu'), [DLG('baron', 'baron')])])],
    'gaspard': [IF(ALL(flag('poterneOuverte'), nflag('gaspardParti')), [SET('gaspardParti'), DESPAWN('gaspard'), T("<b>Retirez la figurine de Gaspard.</b> La poterne est ouverte : entrez par le point d'intérêt du château.", 5000)]),
                IF(ALL(flag('poterneBarree'), nflag('gaspardParti')), [SET('gaspardParti'), DESPAWN('gaspard'), T("<b>Retirez la figurine de Gaspard</b> : il est rentré donner l'alarme. La poterne est barrée.", 5000), CNT('alerte', 2), alerte_toast()])],
    'baron': [
        after_lise_portee,
        IF(ALL(flag('baronAllieF'), nflag('allieFait')), [SET('allieFait')] + [DESPAWN(c) for c in SOLDATS + ['hamelin', 'noye1', 'noye2']] +
           [T("Le baron rappelle sa garde. <b>Retirez de la table les soldats et les noyés.</b> Personne ne vous arrêtera plus dans le château.", 6000)]),
        IF(ALL(flag('baronCombat'), nflag('combatLance')), [SET('combatLance'), DESPAWN('baron'),
           IF(ANY(*[alive(c) for c in SOLDATS]), [T("Les soldats du château accourent autour du baron : <b>retirez leurs figurines</b>, ils reviennent avec lui.", 5000)] + [DESPAWN(c) for c in SOLDATS]),
           WAVE('baronCombat'), WAVE('gardesBaron'), T("<b>Le baron prend l'épée d'un de ses gardes.</b> Placez la figurine Noble (boss) et sa garde sur C-X09.", 5000)] + alert(1)),
    ],
}
onReveal = {
    'chateau': [IF(GASPARD_BARON, [WAVE('gaspardPoterne'), T("Devant la poterne, un sergent de la garde de nuit fait les cent pas. Vous connaissez cette démarche : <b>Gaspard</b>.", 5000)],
                   [T("Devant la poterne, personne. Le tabouret du garde est vide, la lanterne éteinte.", 4000)])],
    'prieure': [IF(mem('acte1.aubrinProtege'), [WAVE('aubrin')])],
    'pilori': [IF(mem('acte1.aubrinPendu'), [T("La corde de la potence pend encore. On a pendu un prêtre ici, au printemps. Personne ne l'a décrochée.", 5000)],
                  [T("Une potence neuve, vide, qui attend.", 3500)])],
    'cour': [IF(ALL(nflag('bluffOK'), nflag('baronAllieF')), [WAVE('courChiens'), IF(nflag('diversion'), [WAVE('courSoldats')],
                [T("Au loin, la cabane du bac flambe : la moitié de la garde de la cour est descendue voir. Merci, Ragnier.", 5000)])] + alert(1, "Les chiens de la cour aboient."))],
    'escalier': [],
    'tourbiere': [T("Des grognements sous l'appentis : les loups ont trouvé le lard de la patrouille.", 3500)],
    'cimetiere': [T("Entre les tombes ouvertes, deux suaires se redressent.", 3500)],
    'archives': [IF(nflag('archivesOuvertes'), [T("Une porte ferrée, trois serrures. Il faudra l'ouvrir.", 3000)])],
}
onEnter = {
    'brochet': [IF(nflag('brochetVu'), [SET('brochetVu'), DLG('brochet', 'ragnier')])],
    'escalier': [IF(nflag('baronVu'), [DLG('baron', 'baron')])],
    'chateau': [IF(ALL(flag('lisePortee'), flag('dedans')), fin("Vous passez la grande porte avec Lise dans les bras. Personne ne referme derrière vous."))],
}
# morts de garde : jauge d'alerte
onDefeat = {c: alert(1) for c in CASTLE_FOES}
onDefeat['mort2'] = [IF({'type': 'noEnemiesAt', 'place': 'cimetiere'}, [T("Les morts du cimetière ne bougent plus. <i>On pourrait les remettre en terre.</i>")])]
onDefeat['mort1'] = onDefeat['mort2']
onDefeat['loup1'] = [IF({'type': 'noEnemiesAt', 'place': 'tourbiere'}, [T("Les loups ne bougeront plus. <i>Le barda de la patrouille est sous l'appentis.</i>")])]
onDefeat['loup2'] = onDefeat['loup1']
onDefeat['baronBoss'] = [
    {'type': 'choose', 'title': 'Le baron est à terre', 'text': "Le baron Guérin de Merlange est assis sur une marche, l'épée de son garde à ses pieds, la main sur le flanc. Il ne demande rien. Il attend que vous ayez fini de compter.", 'options': [
        {'label': "L'épargner.", 'effects': [SET('baronVaincuF'), REM('acte1.baronVaincu'), REP('baron', -1),
            N('Épargné', "« Vous comptez mal, dit-il. Mais vous comptez. » Il ne se relève pas. Ses gardes jettent leurs armes sur les marches, un par un, avec le bruit d'une vaisselle qu'on range.", 'assets/bg/painting2.jpg')]},
        {'label': "L'achever.", 'effects': [SET('baronMortF'), REM('acte1.baronMort'), REP('baron', -5),
            N('Le dernier compte', "Il ne se défend pas. Quand c'est fini, ses gardes reculent dans le couloir sans vous quitter des yeux. Quelque part au-dessus, une enfant crie le mot « papa », une fois, et plus rien.<br><br>À Merlange, le baron a un fils aîné. Il apprendra la nouvelle demain, et il n'oubliera pas vos visages.", 'assets/bg/painting2.jpg')]},
    ]},
    DESPAWN('garde1'), DESPAWN('garde2'), DESPAWN('garde3'), DESPAWN('garde4'),
    T("<b>Retirez les figurines de la garde du baron.</b> Il reste Lise.", 4500),
]
for c in ['garde1', 'garde2', 'garde3', 'garde4']: onDefeat[c] = alert(1)

# ------------------------------------------------------------------ événements de glas
glas = {}
def add(n, fx): glas.setdefault(str(n), []).extend(fx)
add(6, [{'type': 'night'}, T("La nuit tombe sur Merlange. Au château, une seule fenêtre reste allumée.", 3500)])
add(8, [IF(nflag('fouleCalmee'), [SET('fouleHostile'), T("Le crieur a relu l'ordonnance sur la place. <b>Les gens de Merlange cherchent les étrangers</b> : dans le bourg, la foule peut s'en prendre à vous.", 6000)])])
porte_cloche = IF(flag('lisePortee'), [T("Lise se raidit dans vos bras et tend la main vers le bas, vers l'eau. Elle crie. <b>Chaque héros perd 1 boost.</b>", 5500), BOOST(-1, 'all')] + alert(1))
for n, txt in [(10, "Une cloche sonne sous la glace de la Lente, très bas. <b>Premier coup.</b> Au château, Lise se lève de son lit."),
               (16, "La cloche sonne sous la glace. <b>Deuxième coup.</b> Lise descendra encore d'un pas."),
               (22, "La cloche sonne sous la glace. <b>Troisième coup.</b> Lise va atteindre l'eau.")]:
    add(n, [BELL, T(txt, 6000), SET('cloche'), SET('liseRetenue', False), porte_cloche])
noyade = IF(ALL(flag('liseDansLeau'), nflag('lisePortee')), [CNT('noyade', 1),
    IF(cnt('noyade', 3), [N("L'eau noire", "La cloche sonne une dernière fois sous la glace. Dans la citerne, Lise descend la dernière marche, et l'eau se referme sur elle sans une vague. Les noyés inclinent la tête. Quelqu'un, en haut des marches, prononce son nom à voix basse, comme on note une ligne dans un registre.", 'assets/bg/painting2.jpg'), {'type': 'defeat'}],
       [IF(cnt('noyade', 2), [T("<b>L'eau arrive au menton de Lise.</b> Dernier glas pour la tirer de là.", 6000)],
           [T("<b>L'eau arrive à la poitrine de Lise.</b> Plus que deux glas pour la tirer de la citerne.", 6000)])])])
for n in range(1, 41): add(n, [noyade])

# ------------------------------------------------------------------ règles de terrain
terrainRules = [
    {'id': 'glace', 'label': 'La Lente gelée', 'terrain': 'ice', 'when': 'enter', 'effects': [
        TEST('agilite', 'facile', 'Garder l\'équilibre sur la glace', [], [{'type': 'stopMove'}, DMG(1), T("La glace craque, vous glissez. <b>−1 PV</b>, vous vous arrêtez ici.")])]},
    {'id': 'foule', 'label': 'La foule de Merlange', 'cells': '6,2;7,2;6,3;7,3', 'when': 'turnStart', 'cond': ALL(flag('fouleHostile'), nflag('fouleCalmee')), 'effects': [
        RND(35, [T("Des gens du bourg vous entourent. « C'est eux. Ceux qui veulent garder la petite. »", 3500),
                 TEST('volonte', 'normal', 'Tenir tête à la foule', [T("Vous ne baissez pas les yeux. Ils s'écartent, en crachant.")],
                      [DMG(1), BOOST(-1), T("Une bourrade, un coup de bâton, une pierre. <b>−1 PV, −1 boost</b>.")])])]},
    {'id': 'mur', 'label': 'Le mur du souterrain', 'cells': '1,5', 'when': 'leave', 'cond': nflag('murOuvert'), 'effects': [
        {'type': 'stopMove'}, T("Un mur de moellons bouche le souterrain. Il faut l'abattre d'abord (point d'intérêt).", 4000)]},
    {'id': 'perrine', 'label': 'La servante des cuisines', 'cells': '2,3', 'when': 'enter', 'cond': ALL(nflag('servanteVue'), nhas('motJacquette'), nflag('baronAllieF')), 'effects': [
        SET('servanteVue'), TEST('agilite', 'normal', 'Traverser les cuisines sans être vu', [T("La servante vous voit, vous regarde, et retourne à ses chaudrons sans un mot.")],
            [T("La servante laisse tomber sa louche. Le bruit roule jusqu'à la cour.")] + alert(1))]},
]

# ------------------------------------------------------------------ rencontres mineures
minors = [
    {'id': 'charrette', 'name': 'Charrette embourbée', 'icon': 'force', 'terrains': ['plains', 'swamp'], 'desc': "Une charrette de réfugiés, prise dans la boue gelée jusqu'aux moyeux.", 'activities': [
        act('charrette', 'force', 'Pousser la charrette', "Force (normal). Une fois.", [TEST('force', 'normal', 'Désembourber la charrette', [BOOST(1, 'here'), T("La roue sort avec un bruit de baiser. La famille vous remercie trois fois. <b>+1 boost</b>.")], [DMG(1), T("La charrette retombe dans son ornière, et vous avec. <b>−1 PV</b>.")])], once=True)]},
    {'id': 'feu', 'name': 'Feu de tourbe', 'icon': 'camp', 'terrains': ['plains', 'swamp', 'rock'], 'desc': "Un feu de tourbe abandonné, encore chaud sous la cendre.", 'activities': [
        act('feu', 'camp', 'Souffler sur les braises', "Une fois. +1 PV aux héros présents.", [HEAL(1, 'here'), T("Les braises reprennent. Le temps d'un Pater, vous avez chaud.")], once=True)]},
    {'id': 'corbeaux', 'name': 'Corbeaux', 'icon': 'eye', 'terrains': ['rock', 'plains'], 'desc': "Des corbeaux tournent au-dessus de quelque chose.", 'activities': [
        act('corbeaux', 'intelligence', 'Suivre les corbeaux du regard', "Intelligence (facile). Une fois.", [TEST('intelligence', 'facile', 'Lire le vol des corbeaux', [{'type': 'revealNearestPlace'}], [T("Ce n'était qu'une charogne de chèvre.")])], once=True)]},
    {'id': 'peche', 'name': 'Trou de pêche', 'icon': 'drop', 'terrains': ['ice'], 'desc': "Un trou dans la glace, une ligne oubliée.", 'activities': [
        act('peche', 'agilite', 'Relever la ligne', "Agilité (normal). Une fois.", [TEST('agilite', 'normal', 'Relever la ligne sans tomber', [HEAL(2), T("Une perche, grillée sur la glace. <b>+2 PV</b>.")], [T("La ligne casse. La Lente garde son poisson.")])], once=True)]},
]

# ------------------------------------------------------------------ quêtes
quests = {
    'lise': {'title': 'Ramener Lise du château de Merlange', 'hint': "La tirer du château avant que le deuxième appel ne la mène dans la citerne, puis sortir avec elle.", 'target': 'chateau'},
    'entrer': {'title': 'Entrer au château', 'hint': "La poterne (Gaspard ?), le souterrain des moines (Mère Ide, Aubrin), ou la grande porte.", 'target': 'chateau'},
    'ermeline': {'title': 'La fille du baron', 'hint': "Ermeline, sur les marches de la tour des dames. Lui parler doucement.", 'target': 'tourDames'},
    'archives': {'title': 'Les archives du baron', 'hint': "Derrière la grande salle : la copie du marché, et le livre de comptes.", 'target': 'archives'},
    'refugies': {'title': 'Le fils de Jacquette', 'hint': "Au camp des réfugiés, un enfant tousse depuis la crue.", 'target': 'campRefugies'},
    'ragnier': {'title': 'Les passeurs de Grève-Basse', 'hint': "Ragnier, au Brochet, peut faire diversion.", 'target': 'brochet'},
    'cimetiere': {'title': 'Les morts de la crue', 'hint': "Remettre en terre les morts du cimetière de Merlange.", 'target': 'cimetiere'},
    'tourbiere': {'title': 'Le barda de la patrouille', 'hint': "Les cavaliers qui ont enlevé Lise ont laissé leurs affaires à la tourbière.", 'target': 'tourbiere'},
}

# ------------------------------------------------------------------ introduction et fins
intro = [
    {'title': 'Étape IV — Le deuxième hiver', 'image': 'assets/bg/painting1.jpg', 'text':
     "La neige est tombée avant la Toussaint, et la Lente a gelé en une semaine. Une nuit de novembre, la cloche a sonné sous la glace. Vous vous êtes levés tous ensemble, sans un mot, et vous avez couru chez Hersende dans le noir.<br><br>Lise n'était pas partie vers le fleuve. La porte avait été forcée. Il y avait de la boue de bottes sur le plancher et, sur la table, un papier scellé de cire bleue et grise : Lise, fille de feu Guillaume de Vieille-Ronce, est déclarée <b>pupille du baron de Merlange</b>, <i>pour sa protection et celle du pays</i>.<br><br>« Six cavaliers, a dit Hersende. Avant que la cloche ait fini de sonner. Elle dormait. Elle ne s'est pas réveillée. »<br>Elle n'avait pas crié. Quand on lui a demandé pourquoi, elle a répondu : « Pour quoi faire ? »"},
    {'title': 'Le deuxième appel', 'image': 'assets/bg/painting3.jpg', 'text':
     "Au premier hiver, Lise marchait vers le fleuve en dormant. Au deuxième, dit-on, l'appelé ne se réveille plus vraiment. <b>Chaque fois que la cloche sonnera sous la glace, Lise fera un pas vers l'eau</b>, où qu'elle soit. On dit que le château a une citerne.<br><br>But : <b>ramener Lise hors du château de Merlange</b>. Merlange vous attend, et ne vous aime pas : la crue a pris trente-et-une vies au printemps, et le bourg pense que la Dame Grise rendra la paix si on lui rend son dû. Ragnier boit au Brochet. Mère Ide veille au prieuré de Sainte-Aude. Et le château a été bâti par des moines, bien avant d'être à un baron.<br><br>À l'intérieur, <b>chaque combat réveille la garnison</b> : l'appli tient une jauge d'alerte, notez-la."},
    {'title': 'Pour Sélène', 'image': 'assets/bg/painting2.jpg', 'cond': party('selene'), 'text':
     "Tu connais ce château. Il y a trois ans, une nuit, tu y es entrée pour une bourse posée dans la chapelle castrale, et tu en es ressortie par la poterne des gardes, sous le nez d'un portier qui ronflait. C'est pour ça que Hamelin t'a engagée : on effaçait ta dette, tu montais au fanal.<br><br>Tu te souviens de la serrure de la poterne. Tu te souviens aussi des gisants de la chapelle, et de ce qui est écrit sous leurs noms."},
    {'title': 'Ce qu\'on dit de Gaspard', 'image': 'assets/bg/painting2.jpg', 'cond': GASPARD_BARON, 'text':
     "À Vieille-Ronce, on dit que Gaspard le chasseur a quitté ses bois l'hiver dernier. On dit qu'il porte maintenant la livrée bleue et grise de Merlange, et des galons de sergent. On dit qu'il garde une porte du château, la nuit.<br><br>On ne dit pas laquelle. On ne dit pas non plus s'il a oublié la lettre qu'il avait écrite à Berthe."},
    {'title': 'Prenez des notes', 'image': 'assets/bg/painting2.jpg', 'text':
     "Personne ne tiendra vos comptes à votre place. Un chemin, un nom, une phrase en marge d'un registre : ce que vous lisez cette nuit peut convaincre un homme qui ne s'est jamais laissé convaincre.<br><br>Un héros qui tombe prend une <b>carte Blessure</b> pour cette étape et la suivante. Et souvenez-vous que le baron ne hausse jamais la voix. Ce n'est pas une raison pour le croire inoffensif."},
]
victoryText = {'title': 'Le deuxième hiver', 'image': 'assets/bg/painting4.jpg', 'text':
    "Lise a passé la nuit hors de l'eau. Hersende l'a recouchée sans un mot et a laissé la chandelle allumée jusqu'au matin, ce qu'elle ne fait jamais : la chandelle coûte cher.<br><br>Lise a huit ans et deux appels derrière elle. Il en reste un. Au troisième hiver, dit-on, la Lente gèle jusqu'au fond et vient chercher elle-même ce qu'on lui doit.<br><br><small>L'étape IV est terminée. La campagne se souviendra de ce que vous avez choisi devant la citerne.</small>"}
defeatText = {'title': 'La citerne', 'image': 'assets/bg/painting2.jpg', 'text':
    "Le château de Merlange garde ce qu'il a pris. Au matin, le baron fait porter un mot à Vieille-Ronce, de sa belle écriture : la pupille est rappelée à la Dame Grise, le pays est en paix, et Monseigneur partage la peine de la famille.<br><br>Hersende lit le mot, le plie en quatre et le range dans le coffre, avec le bonnet d'Aélis et l'écharpe de Colin.<br><br><small>Vous pouvez recommencer l'étape.</small>"}

# cartes partagées : définition identique à celle des étapes qui les créent (même carte imprimée)
_SH = {**{k: v for k, v in json.load(open(f'{ROOT}/levels/etape1.json'))['items'].items() if k in ('herbes', 'medaillon', 'bonnet')},
       **{k: v for k, v in json.load(open(f'{ROOT}/levels/etape3.json'))['items'].items() if k in ('carnet', 'silexPierrefeu', 'ordreBaron')}}
for _k in _SH:
    if _k in items: items[_k] = copy.deepcopy(_SH[_k])

level = {
    'format': 1, 'id': 'etape4', 'title': 'Étape IV — Le deuxième hiver', 'tutorial': False, 'season': 'hiver',
    'rules': {'wounds': True},
    'glasBase': {'facile': 34, 'normal': 30, 'difficile': 26}, 'boost': {'start': 2, 'max': 5, 'perRound': 1},
    'hexMap': MAP['hexMap'], 'tiles': tiles, 'zones': [{'id': 'chateau', 'label': 'Château de Merlange (planche C)'}],
    'places': places, 'cast': cast, 'items': items, 'minors': minors, 'minorChance': 0.2,
    'quests': quests, 'intro': intro, 'victoryText': victoryText, 'defeatText': defeatText,
    'dialogues': D, 'talk': talk, 'idleLine': idleLine, 'afterTalk': afterTalk, 'onReveal': onReveal, 'onEnter': onEnter,
    'glasEvents': glas, 'onDefeat': onDefeat, 'terrainRules': terrainRules,
    'remember': [{'key': 'acte1.etape4', 'value': 'true'}],
}
# nettoyage : nœuds sans clés parasites
for d in D.values():
    for n in d['nodes'].values():
        n.pop('nextIf', None)
json.dump(level, open(f'{ROOT}/levels/etape4.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(places), 'lieux', len(cast), 'personnages', len(D), 'dialogues')
