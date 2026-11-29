# Étape I — « de la vie sur chaque tuile » : exécuté par gen.py juste avant l'écriture du niveau.
# Textes propres aux tuiles, zones de menace (rôdeurs), ressources, rencontres mineures placées,
# butin, et le paquet saisonnier « Rencontres d'hiver » (partagé par les étapes d'hiver : I, IV, V).
# Utilise les aides de gen.py (act, test, toast, give, heal, boost, dmg, IF, HAS, NHAS…) et modifie L.

# ------------------------------------------------------------------ ressources (cartes R-xx, partagées par la campagne)
RES = {
 'fagot': {'name': 'Fagot de bois sec', 'icon': 'glow', 'code': 'R-01', 'type': 'conso', 'art': 'fagot',
           'desc': 'Pour un feu.', 'effect': "Utiliser : un feu. Héros de la case : +2 PV, guéris du poison.",
           'useCond': {'type': 'all', 'conds': []}, 'useEffects': [heal(2, 'here'), {'type': 'status', 'status': 'cure', 'who': 'here'}, toast("Le feu prend, petit et têtu. Vous tendez les mains : <b>+2 PV</b>.", 3500)]},
 'poisson': {'name': 'Poisson séché', 'icon': 'herb', 'code': 'R-02', 'type': 'conso', 'art': 'poisson',
           'desc': 'Ça se garde.', 'effect': "Utiliser : +2 PV au héros actif.", 'useCond': {'type': 'wounded'}, 'useNeed': "le héros actif n'a pas faim.",
           'useEffects': [heal(2), toast("Ça sent la saumure et la fumée. Ça tient au corps : <b>+2 PV</b>.", 3000)]},
 'corde': {'name': 'Corde de passeur', 'icon': 'shield', 'code': 'R-03', 'type': 'equip', 'art': 'corde',
           'desc': 'Encordés, on tombe moins fort.', 'effect': "Tant que le groupe la possède : une chute sur la glace ne coûte plus de PV."},
 'eaudevie': {'name': 'Flasque d\'eau-de-vie', 'icon': 'flask', 'code': 'R-04', 'type': 'conso', 'art': 'flasque',
           'desc': 'Pour le courage.', 'effect': "Utiliser : +1 boost à chaque héros de la case.",
           'useEffects': [boost(1, 'here'), toast("Une gorgée chacun. Ça brûle jusqu'aux genoux : <b>+1 boost</b>.", 3000)]},
 'croc': {'name': 'Croc du grand loup', 'icon': 'attack', 'code': 'O-18', 'type': 'conso', 'art': 'croc',
           'desc': 'Pris au chef de meute.', 'effect': "Utiliser : +2 boosts au héros actif. Les loups le sentent sur vous.",
           'useEffects': [boost(2), toast("Vous serrez le croc dans le poing. <b>+2 boosts</b>.", 3000)]},
}
for k, it in RES.items():
    if 'useCond' in it and not it['useCond'].get('conds', True): del it['useCond']
L['items'].update(RES)

# la corde évite les PV perdus en glissant
for r in L['terrainRules']:
    if r['id'] == 'glisse':
        fail = r['effects'][0]['fail']
        r['effects'][0]['fail'] = [IF(NHAS('corde'), [e], [toast("{héros} glisse, mais la corde le retient. Son déplacement s'arrête.", 3000)]) if e.get('type') == 'damage' else e for e in fail]

# ------------------------------------------------------------------ rencontres mineures placées (une par tuile, voir TILES)
def M(mid, name, icon, desc, acts): return {'id': mid, 'name': name, 'icon': icon, 'desc': desc, 'activities': acts}
MINORS = [
 M('coupes', 'Coupes de bois', 'glow', "Des bûches empilées sous la neige, et des fagots que personne n'est venu chercher.",
   [act('coupesF', 'glow', 'Prendre un fagot', 'Un fagot de bois sec (carte R-01).', [give('fagot'), toast("Un fagot sous le bras. <i>Un feu, ça se mérite, l'hiver.</i>", 3000)], once=True)]),
 M('cabane', 'Cabane de charbonnier', 'camp', "Une hutte de mottes et de branches, la porte bloquée par la neige. Dedans, il fait presque doux.",
   [act('cabaneR', 'camp', "S'abriter un moment", 'Héros présents : +1 PV, guéris du poison.', [heal(1, 'here'), {'type': 'status', 'status': 'cure', 'who': 'here'}, toast("Vous soufflez dans vos doigts jusqu'à les sentir de nouveau. <b>+1 PV</b>.", 3000)], once=True)]),
 M('pieges', 'Ronces et collets', 'lock', "Des ronces gelées, et entre elles des collets de braconnier, dont un a pris un renard il y a longtemps.",
   [act('piegesF', 'lock', 'Fouiller les collets', 'Agilité : du fil de laiton et un lièvre ; raté, la mâchoire d\'un piège à loup.',
     [test('agilite', 'normal', 'Fouiller les collets', [give('poisson'), toast("Un lièvre gelé, raide comme un bâton. Ça se mange : <b>carte R-02</b>.", 3500)],
           [dmg(1), {'type': 'status', 'status': 'stun', 'who': 'active'}, toast("Un piège à loup se referme sur votre botte : <b>−1 PV</b>, et vous êtes <b>étourdi</b> de douleur.", 4000)])], once=True)]),
 M('meules', 'Meules de foin', 'herb', "Trois meules sous un chapeau de neige. Quelqu'un y a dormi : le foin est creusé en forme de corps.",
   [act('meulesD', 'eye', 'Regarder qui a dormi là', 'Intelligence : indices.',
     [test('intelligence', 'facile', 'Lire la trace', [boost(1), toast("Une petite forme, des pieds nus, et des cailloux de rivière rangés en ligne. Elle s'est arrêtée ici, puis elle est repartie. <b>+1 boost</b> : vous êtes sur la bonne piste.", 5000)],
           [toast("Un renard, ou un chien. Ou rien.", 2500)])], once=True),
    act('meulesF', 'glow', 'Prendre du foin sec', 'Un fagot de bois sec (carte R-01).', [give('fagot')], once=True)]),
 M('nasse', 'Nasses prises dans la glace', 'eye', "Des nasses d'osier figées dans la glace du bord, avec des poissons dedans, gelés en plein mouvement.",
   [act('nasseF', 'attack', 'Casser la glace', 'Force : du poisson (R-02) ; raté, l\'eau glacée.',
     [test('force', 'normal', 'Casser la glace', [give('poisson', 2), toast("Deux poissons, durs comme des pierres. <b>2 cartes R-02</b>.", 3000)],
           [dmg(1), toast("La glace cède d'un coup et votre bras plonge jusqu'à l'épaule : <b>−1 PV</b>.", 3500)])], once=True)]),
 M('sechoir', 'Séchoir à filets', 'shield', "Des perches, des filets raidis, une corde goudronnée enroulée sur un piquet.",
   [act('sechoirC', 'shield', 'Prendre la corde', 'Une corde de passeur (carte R-03).', [give('corde'), toast("Une bonne corde, qui sent le goudron. <i>Encordés, on tombe moins fort.</i>", 3500)], once=True)]),
 M('autelDame', 'Niche de la Dame Grise', 'cross', "Une niche de pierre au bord de l'eau, avec une statuette sans visage. Des rubans, des pièces, une petite cuillère.",
   [act('autelO', 'cross', 'Laisser une offrande', 'Défaussez un objet consommable : +2 boosts à chaque héros présent.',
     [{'type': 'choose', 'title': 'Une offrande', 'text': "Les gens d'ici laissent quelque chose à la Dame. Que laissez-vous ?", 'options': [
        {'label': 'Un poisson séché', 'cond': HAS('poisson'), 'need': 'un poisson séché', 'effects': [take('poisson'), boost(2, 'here'), toast("Le vent tombe d'un coup. <b>+2 boosts</b>.", 3000)]},
        {'label': "La flasque d'eau-de-vie", 'cond': HAS('eaudevie'), 'need': "une flasque", 'effects': [take('eaudevie'), boost(2, 'here'), toast("L'eau-de-vie coule dans la neige et ne gèle pas. <b>+2 boosts</b>.", 3000)]},
        {'label': 'Des herbes de soin', 'cond': HAS('herbes'), 'need': 'des herbes', 'effects': [take('herbes'), boost(2, 'here'), toast("Les herbes tombent dans l'eau et la Lente les prend. <b>+2 boosts</b>.", 3000)]},
        {'label': 'Rien. Elle a déjà assez pris.', 'effects': [toast("Vous passez. Quelque chose, sous la glace, vous regarde passer.", 3000)]}]}], once=True)]),
 M('tourbe', 'Tourbe fendue', 'glow', "La tourbière a gelé en blocs noirs qu'on peut arracher à la pioche. Ça brûle longtemps.",
   [act('tourbeF', 'attack', 'Arracher un bloc', 'Force : un fagot (R-01) ; raté, rien que des ampoules.',
     [test('force', 'facile', 'Arracher la tourbe', [give('fagot')], [toast("La tourbe ne lâche rien. Vos mains, si.", 2500)])], once=True)]),
 M('corbeaux', 'Les corbeaux', 'skull', "Des corbeaux sur une forme sous la neige. Ils ne s'envolent pas quand vous approchez.",
   [act('corbeauxF', 'skull', 'Chasser les corbeaux et fouiller', 'Volonté : la flasque du mort (R-04) ; raté, ils vous en veulent.',
     [test('volonte', 'normal', 'Chasser les corbeaux', [give('eaudevie'), toast("Un colporteur, gelé assis, une flasque encore dans la main. Il n'en aura plus besoin. <b>Carte R-04</b>.", 4000)],
           [dmg(1), toast("Les corbeaux vous tombent dessus en criant : <b>−1 PV</b>. Vous reculez.", 3000)])], once=True)]),
]
L['minors'] = [m for m in L['minors'] if m['id'] not in {x['id'] for x in MINORS}] + MINORS
L['minorChance'] = 0

# ------------------------------------------------------------------ textes et contenu de chaque tuile sans lieu
# case : (nom, accroche vue de loin, description en entrant, contenu)  contenu = minor id | 'R' (rencontre) | None
TILES = {
 '2,0': ('Les coupes du bûcheron', 'Des troncs couchés, à moitié sous la neige.', "Le bûcheron est parti avant les neiges. Ses fagots sont restés.", 'coupes'),
 '3,0': ('Les Hêtres noirs', 'Des troncs sombres, serrés, et pas un bruit.', "La neige est piétinée en rond autour d'un hêtre. Des traces de pattes, larges comme une main. <i>Zone des loups.</i>", None),
 '6,0': ('La Lente sous Vieille-Ronce', 'Le fleuve, blanc d\'une rive à l\'autre.', "La glace craque sous le poids du silence. Au loin, vers le nord, la Tour du Guet et sa flamme jaune.", None),
 '1,1': ('Le chêne creux', 'Un chêne énorme, fendu par la foudre.', "Le tronc est creux, assez pour qu'un homme s'y tienne debout. Quelque chose y a laissé une odeur.", 'R'),
 '3,1': ('Le sentier des charbonniers', 'Une sente noire de suie entre les arbres.', "Une hutte de charbonnier, la porte bloquée par la neige.", 'cabane'),
 '4,1': ('Le bief gelé', 'Un canal d\'amenée, figé.', "Le canal qui nourrit les moulins est pris jusqu'au fond. Un vieux pêche dans un trou rond.", 'pecheur'),
 '5,1': ('Le chemin de halage', 'Un chemin plat le long de la rive.', "Les anneaux de fer où l'on attachait les cordes des chevaux de halage sont pris dans la glace.", 'R'),
 '6,1': ('La glace du moulin', 'La glace, grise et bosselée, devant les roues.', "Sous la glace, des ombres longues ondulent lentement. <i>Ne restez pas là.</i>", None),
 '2,2': ('Les ronciers', 'Des ronces gelées, hautes comme un homme.', "Les ronces cliquettent au vent. Des collets de braconnier, partout.", 'pieges'),
 '4,2': ('La croix des Rogations', 'Une croix de pierre au carrefour.', "Une croix de pierre usée, où l'on bénissait les champs au printemps. Quelqu'un y a noué un ruban rouge, ce matin.", 'R'),
 '5,2': ('Le fossé aux saules', 'Des saules têtards au bord d\'un fossé gelé.', "La glace du fossé est noire et transparente comme une vitre.", 'visage'),
 '6,2': ('Le grand miroir', 'Une plaque de glace lisse comme un miroir.', "Des traces de pieds nus partent d'ici sur la glace et descendent vers l'aval, sans un seul faux pas.", None),
 '1,3': ('La coulée des loups', 'Un passage étroit entre deux talus.', "La neige est marquée de traces qui vont et viennent. Ils passent par ici tous les soirs. <i>Zone des loups.</i>", None),
 '2,3': ('Les meules', 'Trois meules de foin sous la neige.', "Le foin de la troisième meule est creusé en forme de corps.", 'meules'),
 '3,3': ('Le pâtis gelé', 'Un pré commun, blanc et plat.', "Pas un arbre, pas un abri. Le vent vient de partout à la fois.", 'R'),
 '4,3': ('Les saules têtards', 'Une rangée de saules taillés en moignons.', "Les saules ont l'air d'hommes qui attendent. L'un d'eux a une lanterne accrochée, éteinte.", 'R'),
 '5,3': ('Le bief des Noyés', 'Un bras mort, gelé, où l\'eau ne coule plus.', "Sous la glace du bras mort, quelque chose est debout. <i>Zone des noyés.</i>", None),
 '6,3': ('Les glaces du milieu', 'Le milieu du fleuve, où la glace est la plus mince.', "On entend l'eau couler, dessous, très près.", None),
 '7,3': ('Les crêtes de glace', 'Des plaques soulevées, empilées comme des tuiles.', "Les glaçons se sont chevauchés en crêtes coupantes. Il faut grimper.", 'R'),
 '1,4': ('La lisière', 'La fin du bois, face aux marais.', "Des yeux brillent entre les troncs, puis disparaissent. <i>Zone des loups.</i>", None),
 '2,4': ('Le chemin creux', 'Un chemin encaissé entre deux haies.', "Les haies ferment le ciel. On n'entend plus le vent, seulement ses propres pas.", 'R'),
 '5,4': ('Les roselières', 'Des roseaux gelés jusqu\'à la Lente.', "Entre les roseaux, des nasses d'osier figées dans la glace.", 'nasse'),
 '6,4': ('Le chenal de Grève-Basse', 'La glace devant les pontons.', "Les passeurs ont taillé un chenal dans la glace. Il regèle chaque nuit.", None),
 '7,4': ('Le large', 'Rien que de la glace, jusqu\'à la brume.', "De l'autre côté, le Val, invisible. La glace chante sous les pieds.", None),
 '1,5': ('La mare aux grenouilles', 'Une mare noire au milieu des joncs.', "La mare n'a pas gelé. Elle fume légèrement, comme une soupe. <i>Zone des noyés.</i>", None),
 '3,5': ('Le séchoir', 'Des perches et des filets raidis.', "Le séchoir à filets des passeurs, au bout du village.", 'sechoir'),
 '5,5': ('La rive aux Dames', 'Une rive basse, face à la Fosse.', "Une niche de pierre au bord de l'eau, pleine d'offrandes.", 'autelDame'),
 '7,5': ('Le remous', 'Une glace fine et grise, qui bouge.', "Ici, la glace monte et descend, très lentement, comme une poitrine qui respire.", None),
 '1,6': ('La tourbe fendue', 'Des blocs noirs dans la glace.', "La tourbière a gelé en blocs qu'on peut arracher.", 'tourbe'),
 '2,6': ('Le marais noir', 'Une eau noire sous une glace trop fine.', "Des bulles montent sous la glace, une à une, comme si quelqu'un respirait au fond.", 'R'),
 '3,6': ('Les joncs morts', 'Des joncs gris, cassés par le gel.', "Des formes debout dans les joncs, immobiles, le visage vers l'aval. <i>Zone des noyés.</i>", None),
 '4,6': ('La digue de terre', 'Un talus de terre le long du marais.', "La vieille digue, qui ne sert plus depuis deux cents ans. Personne ne sait pourquoi on l'a bâtie.", 'R'),
 '5,6': ('Le bord de la Fosse', 'Une vase gelée qui descend vers le tourbillon.', "La glace s'arrête net. Au-delà, l'eau noire tourne sans bruit. <i>Zone des noyés.</i>", None),
 '6,6': ('L\'anneau de glace', 'La glace en dentelle autour de la Fosse.', "La glace fait le tour de la Fosse en dentelle fine. Elle ne vous portera pas longtemps.", None),
 '7,6': ('Les glaces du bas', 'La glace, en aval de la Fosse.', "Des ombres longues passent sous vos pieds.", None),
 '1,7': ('Le gibet', 'Un gibet vide au bord de la route.', "Un gibet, une corde qui se balance. La corde a été coupée récemment.", 'R'),
 '2,7': ('Le relais brûlé', 'Les murs noircis d\'un relais.', "Le relais de poste a brûlé l'été dernier. Dans l'âtre, des braises encore tièdes.", 'feuCamp'),
 '4,7': ('L\'ornière', 'Le chemin de Merlange, défoncé.', "Une charrette de colporteur est prise dans les ornières.", 'charrette'),
 '5,7': ('Les joncs du bas', 'Des joncs, et des corbeaux.', "Des corbeaux sur une forme sous la neige.", 'corbeaux'),
 '6,7': ('La glace de Merlange', 'Le fleuve, qui descend vers Merlange.', "Au loin, vers le sud, on devine les fumées du bourg.", None),
 '7,7': ('Le coude', 'Le fleuve tourne, vers l\'aval.', "La glace s'arrête dans une brume blanche. Plus loin, on ne voit rien.", None),
}
places = {tuple(p['cell']) for p in L['places']}
for k, (name, teaser, desc, what) in TILES.items():
    c, r = map(int, k.split(','))
    assert (c, r) not in places, k
    t = L['tiles'][k]; t.update({'name': name, 'teaser': teaser, 'desc': desc})
    if what == 'R': t['encounter'] = True
    elif what: t['minor'] = what
empty = [k for k in L['tiles'] if tuple(map(int, k.split(','))) not in places and k not in TILES]
assert not empty, f'tuiles sans texte : {empty}'

# ------------------------------------------------------------------ zones de menace : rôdeurs répartis sur plusieurs tuiles
def foe(cid, name, kind, fig, cell, hp, atk, df, desc, prowl=1, minParty=None, guard=None, undead=False, color='#8a1c1c'):
    c = {'id': cid, 'name': name, 'kind': kind, 'figurine': fig, 'color': color, 'base': '#6a1616', 'team': 'enemy',
         'place': 'berge', 'cell': cell, 'hp': hp, 'atk': atk, 'def': df, 'desc': desc}
    if prowl: c['prowl'] = prowl
    if minParty: c['minParty'] = minParty
    if guard is not None: c['guard'] = guard
    if undead: c['undead'] = True
    return c
LOUP = "Un loup d'hiver, maigre et gris, qui chasse en silence. Ils vous suivent depuis le bois."
NOYE = "Un noyé de la Lente, la peau verdie, de l'eau plein la bouche. Il vous prend par les chevilles."
ANG = "Une anguille de la Lente, longue comme un homme, qui frappe à travers les trous de la glace."
FOES = [
 # les bois (loups) : Hêtres noirs, coulée, lisière (+ forêt de la Berge et clairière déjà en place)
 foe('loupA', 'Loup', 'fox', 'Loup', '2,0', 3, 50, 5, LOUP),
 foe('loupB', 'Loup', 'fox', 'Loup', '1,3', 3, 50, 5, LOUP, minParty=2),
 foe('loupC', 'Loup', 'fox', 'Loup', '1,4', 3, 50, 5, LOUP, minParty=3),
 # les Joncs (noyés) : mare, joncs morts, bord de la Fosse, bief des Noyés (+ Joncs déjà en place)
 foe('noyeA', 'Noyé', 'drowned', 'Mort-vivant', '1,5', 3, 45, 5, NOYE, prowl=1, undead=True),
 foe('noyeB', 'Noyé', 'drowned', 'Mort-vivant', '3,6', 3, 45, 5, NOYE, prowl=1, undead=True),
 foe('noyeC', 'Noyé', 'drowned', 'Mort-vivant', '5,6', 3, 50, 5, NOYE, prowl=1, minParty=2, undead=True),
 foe('noyeD', 'Noyé', 'drowned', 'Mort-vivant', '5,3', 3, 45, 5, NOYE, prowl=1, minParty=3, undead=True),
 # la glace (anguilles) : elles restent près de leur trou
 foe('anguille1', 'Anguille de glace', 'wolf', 'Petite bête', '6,1', 2, 45, 10, ANG, prowl=1, guard=1),
 foe('anguille2', 'Anguille de glace', 'wolf', 'Petite bête', '7,6', 2, 45, 10, ANG, prowl=1, guard=1, minParty=2),
]
L['cast'] += FOES
for c in L['cast']:
    if c['id'] == 'loupF': c['prowl'] = 1
    if c['id'] == 'loup1': c['name'] = 'Grand loup'; c['hp'] = 4; c['desc'] = "Le chef de meute, gris presque blanc, une oreille déchirée. Les autres attendent qu'il bouge."

# ------------------------------------------------------------------ butin (certains monstres seulement)
def loot(cid, fx):
    L['onDefeat'].setdefault(cid, [])
    L['onDefeat'][cid] = L['onDefeat'][cid] + fx
loot('loup1', [give('croc'), toast("Le grand loup tombe. Vous lui arrachez un croc. <i>Les autres loups ne l'oublieront pas.</i>", 4000)])
loot('noyeC', [give('eaudevie'), toast("Le noyé avait une flasque à la ceinture, encore bouchée. <b>Carte R-04</b>.", 3500)])
loot('anguille1', [give('poisson'), toast("L'anguille, ça se mange. <b>Carte R-02</b>.", 3000)])

# ------------------------------------------------------------------ paquet saisonnier « Rencontres d'hiver » (H-01…H-20)
def E(n, cid, title, text, art, fx, cond=None):
    c = {'id': cid, 'code': f'H-{n:02d}', 'title': title, 'text': text, 'art': art, 'effects': fx}
    if cond: c['cond'] = cond
    return c
CH = lambda title, text, opts: {'type': 'choose', 'title': title, 'text': text, 'options': opts}
O = lambda label, fx, cond=None, need=None: {k: v for k, v in {'label': label, 'effects': fx, 'cond': cond, 'need': need}.items() if v is not None}
WINTER = [
 E(1, 'cri', 'Le cri sous la glace', "Un cri d'enfant, sous vos pieds. Volonté : réussite +1 boost ; échec −1 boost.", 'visageGlace',
   [test('volonte', 'normal', 'Ne pas écouter', [boost(1), toast("Vous continuez. Le cri se tait.", 2500)], [boost(-1), toast("Vous vous êtes mis à genoux pour écouter. Il n'y avait rien. <b>−1 boost</b>.", 3500)])]),
 E(2, 'colporteur', 'Le colporteur gelé', "Assis contre un arbre, les yeux ouverts, la bourse à la ceinture.", 'voyageur',
   [CH('Le colporteur gelé', "Il est mort de froid cette nuit. Il a encore sa bourse et sa flasque.", [
      O("Prendre la flasque", [give('eaudevie')]),
      O("Lui fermer les yeux et le couvrir", [boost(1, 'here'), toast("Vous lui fermez les yeux. Ça ne coûte rien et ça fait du bien. <b>+1 boost</b>.", 3500)])])]),
 E(3, 'tempete', 'Tempête de neige', "La neige tombe à l'horizontale. Sans abri, on y laisse des forces.", 'tempete',
   [CH('Tempête de neige', "Le vent vous arrache le souffle.", [
      O("Allumer un feu (défaussez un fagot)", [take('fagot'), heal(1, 'here'), toast("Vous vous serrez autour du feu jusqu'à ce que ça passe. <b>+1 PV</b>.", 3500)], HAS('fagot'), 'un fagot'),
      O("Serrer les dents", [boost(-1, 'here'), dmg(1, 'here'), toast("Le froid entre partout : <b>−1 boost et −1 PV</b> pour les héros présents.", 3500)])])]),
 E(4, 'traces', 'Des traces fraîches', "Des traces dans la neige, toutes neuves. Intelligence : savoir où elles mènent.", 'traces',
   [test('intelligence', 'normal', 'Lire les traces', [{'type': 'revealNearestPlace'}], [boost(-1), toast("Vous tournez en rond dans la neige : <b>−1 boost</b>.", 3000)])]),
 E(5, 'cloche', 'La cloche', "Très bas, sous la glace, une cloche sonne une fois. Tout le monde s'arrête.", 'visageGlace',
   [test('volonte', 'facile', 'Garder la tête froide', [toast("Vous repartez.", 2000)], [boost(-1, 'here'), toast("Le son vous reste dans les dents : <b>−1 boost</b> pour les héros présents.", 3500)])]),
 E(6, 'gamin', 'Un gamin de Grève-Basse', "Un gosse emmitouflé, une gaffe à la main : « Vous cherchez la petite ? Je sais où c'est plus court. »", 'voyageur',
   [{'type': 'revealNearestPlace'}, boost(1), toast("Il vous montre un raccourci, puis repart en courant. <b>+1 boost</b>.", 3000)]),
 E(7, 'glacePourrie', 'Glace pourrie', "Le sol craque sous vos pieds. Agilité : sauter à temps.", 'glaceFendue',
   [test('agilite', 'normal', 'Sauter', [toast("Vous sautez juste à temps.", 2000)], [dmg(1), {'type': 'stopMove'}, toast("Vous passez au travers jusqu'à la taille : <b>−1 PV</b>, et vous vous arrêtez là.", 3500)])]),
 E(8, 'feu', 'Un feu abandonné', "Des braises sous la cendre, encore tièdes. Quelqu'un est parti en hâte.", 'feu',
   [heal(1, 'here'), toast("Vous vous réchauffez les mains : <b>+1 PV</b> pour les héros présents.", 3000)]),
 E(9, 'corbeaux', 'Les corbeaux', "Des corbeaux sur une branche basse, qui vous regardent passer en penchant la tête.", 'corbeau',
   [CH('Les corbeaux', "Ils ne bougent pas. Ils attendent.", [
      O("Les chasser (Force)", [test('force', 'normal', 'Chasser les corbeaux', [boost(1), toast("Ils s'envolent en criant. Bon débarras. <b>+1 boost</b>.", 3000)], [dmg(1), toast("Ils vous tombent dessus : <b>−1 PV</b>.", 3000)])]),
      O("Passer sans les regarder", [toast("Ils vous suivent un moment, de branche en branche.", 2500)])])]),
 E(10, 'visage', 'Le visage dans la glace', "Sous la glace, un visage d'enfant, les yeux ouverts. Volonté difficile.", 'visageGlace',
   [test('volonte', 'difficile', 'Soutenir son regard', [boost(2), toast("Vous ne détournez pas les yeux. Il descend, lentement, et disparaît. <b>+2 boosts</b>.", 4000)],
         [boost(-1), {'type': 'status', 'status': 'stun', 'who': 'active'}, toast("Sa main se pose contre la vôtre, de l'autre côté. <b>−1 boost</b>, et vous êtes <b>étourdi</b>.", 4000)])]),
 E(11, 'patrouille', 'La patrouille', "Trois cavaliers aux couleurs de Merlange passent au trot sans s'arrêter. Le dernier se retourne.", 'voyageur',
   [toast("« On vous a à l'œil », dit le dernier cavalier. Il ne dit pas qui, « on ».", 3500)]),
 E(12, 'bourrasque', 'Bourrasque', "Le vent se lève d'un coup et vous jette de la neige plein les yeux.", 'tempete',
   [IF(HAS('fagot'), [toast("Vous vous abritez derrière votre fagot, ridicule mais efficace.", 3000)], [boost(-1), toast("Vous perdez le fil : <b>−1 boost</b>.", 2500)])]),
 E(13, 'poisson', 'Le poisson pris dans la glace', "Un gros brochet pris dans la glace, la gueule ouverte. Force : le dégager.", 'glaceFendue',
   [test('force', 'normal', 'Dégager le brochet', [give('poisson'), toast("Un brochet gelé. Ça fera un repas. <b>Carte R-02</b>.", 3000)], [toast("La glace ne lâche rien.", 2000)])]),
 E(14, 'niche', 'Une offrande', "Un ruban rouge noué à une branche au-dessus de l'eau, et une pièce posée sur la glace.", 'autelNiche',
   [CH('Une offrande', "Quelqu'un a laissé une pièce pour la Dame.", [
      O("Prendre la pièce", [boost(1), rnd(50, [dmg(1), toast("La glace se fend sous votre main : <b>−1 PV</b>. La Dame tient ses comptes.", 3500)], [toast("Rien ne se passe. Pour cette fois.", 2500)])]),
      O("Laisser la pièce", [toast("Vous la laissez. Ce n'est pas à vous.", 2000)])])]),
 E(15, 'marchand', 'Le marchand de cordes', "Un vieux marchand tire sa luge sur la glace. Il vend des cordes, des clous, du suif.", 'voyageur',
   [CH('Le marchand de cordes', "« Une corde, ça sauve un homme sur la glace. Je vous la donne contre un peu de compagnie. » Intelligence ou Volonté : le faire parler.", [
      O("Faire la conversation (Volonté)", [test('volonte', 'normal', 'Faire la conversation', [give('corde'), toast("Il vous raconte toute sa vie, et vous donne la corde. <b>Carte R-03</b>.", 3500)], [toast("Il vous trouve ennuyeux et repart.", 2500)])]),
      O("Le laisser passer", [])])], NHAS('corde')),
 E(16, 'chanson', 'La chanson', "De très loin, une voix de femme chante : « Al-de-gon-de, Al-de-gon-de, le pont tient bon… »", 'visageGlace',
   [boost(1, 'here'), toast("La chanson se tait. Vous ne savez pas pourquoi, mais ça vous donne du courage : <b>+1 boost</b>.", 3500)]),
 E(17, 'givre', 'Givre sur les armes', "Le givre a pris sur les lames et les cordes des arcs. Il faut les dégeler.", 'tempete',
   [IF(HAS('fagot'), [take('fagot'), toast("Vous brûlez un fagot pour dégeler les armes.", 3000)],
       [{'type': 'statBonus', 'stat': 'combat', 'n': -5, 'who': 'here', 'duration': 'level'}, toast("Les doigts gourds, les lames collées : <b>−5 Combat</b> pour les héros présents (jusqu'à la fin de l'étape).", 4000)])]),
 E(18, 'loupSeul', 'Le loup seul', "Un loup très maigre vous regarde depuis la lisière. Il ne fuit pas, il n'approche pas.", 'traces',
   [CH('Le loup seul', "Il a faim. Il est seul.", [
      O("Lui jeter un poisson séché", [take('poisson'), boost(1, 'here'), toast("Il prend le poisson et disparaît. Vous vous sentez moins seuls, bizarrement. <b>+1 boost</b>.", 3500)], HAS('poisson'), 'un poisson séché'),
      O("Le faire fuir (Force)", [test('force', 'facile', 'Faire fuir le loup', [], [dmg(1), toast("Il vous mord avant de fuir : <b>−1 PV</b>.", 3000)])])])]),
 E(19, 'calme', 'Le calme blanc', "Le vent tombe. La neige aussi. Pendant un moment, tout est parfaitement silencieux.", 'tempete',
   [boost(1), heal(1), toast("Vous reprenez votre souffle : <b>+1 boost, +1 PV</b>.", 3000)]),
 E(20, 'piege', 'Le piège à loup', "La neige cache quelque chose de métallique. Agilité.", 'glaceFendue',
   [test('agilite', 'normal', 'Éviter le piège', [toast("Vous l'avez vu à temps.", 2000)], [dmg(1), {'type': 'stopMove'}, toast("Les mâchoires se referment sur votre botte : <b>−1 PV</b>, et vous restez pris là.", 3500)])]),
]
L['encounters'] = {'id': 'hiver', 'name': "Rencontres d'hiver", 'cards': WINTER}
