# Étape II — « de la vie sur chaque tuile » : exécuté par gen_level.py juste avant l'écriture du niveau.
# Textes propres aux tuiles, zones de menace (rôdeurs), ressources R-xx, rencontres mineures placées,
# butin, et le paquet saisonnier « Rencontres de crue » (C-01…C-16).
# Utilise les aides de gen_base.py (act, test, toast, give, heal, boost, dmg, IF, HAS, NHAS…) et modifie L.
import sys
sys.path.insert(0, '/home/user/Boardgame/tools/acte1')
from ressources import ressources

# ------------------------------------------------------------------ ressources (cartes R-01…R-04, partagées par la campagne)
L['items'].update(ressources())
# cartes partagées avec l'Étape I : définition identique (même carte imprimée)
import json as _json
_E1 = _json.load(open('/home/user/Boardgame/levels/etape1.json'))['items']
for _k in ('herbes', 'medaillon', 'bonnet', 'barque'): L['items'][_k] = _E1[_k]

# la corde de passeur évite les PV perdus dans le courant
for r in L['terrainRules']:
    if r['id'] == 'courant':
        r['effects'] = [test("agilite", "normal", "Tenir la barque dans le courant", [],
            [IF(NHAS("corde"), [dmg(1), toast("Le courant vous jette contre une souche : <b>−1 PV</b>, la barque s'arrête.")],
                [toast("Le courant vous jette contre une souche, mais la corde vous retient au bordage. La barque s'arrête.", 3500)]), stop()])]

# ------------------------------------------------------------------ rencontres mineures placées (une par tuile, voir TILES)
def M(mid, name, icon, desc, acts): return {"id": mid, "name": name, "icon": icon, "terrains": [], "desc": desc, "activities": acts}
MINORS = [
 M("boisFlotte", "Bois flotté", "glow", "La crue a coincé des branches dans les aulnes, à hauteur d'homme. Elles sont presque sèches.",
   [act("boisFlotteF", "glow", "Ramasser du bois", "Un fagot de bois sec (carte R-01).", [give("fagot"), toast("Un fagot sous le bras. <i>Du bois sec, cette semaine, ça vaut de l'or.</i>", 3000)], once=True)]),
 M("grenier", "Grenier sur pilotis", "camp", "Un grenier perché sur quatre poteaux, plein de foin sec. On y monte par une échelle.",
   [act("grenierR", "camp", "S'abriter un moment", "Héros présents : +1 PV, guéris du poison.", [heal(1, "here"), status("cure", "here"), toast("Au sec, dans le foin, avec la pluie qui tambourine. Vous fermez les yeux une minute : <b>+1 PV</b>.", 3500)], once=True),
    act("grenierF", "glow", "Prendre du foin sec", "Un fagot de bois sec (carte R-01).", [give("fagot")], once=True)]),
 M("amarres", "Séchoir des passeurs", "shield", "Des perches, des filets raidis, et une corde goudronnée enroulée sur un piquet, au-dessus de l'eau.",
   [act("amarresC", "shield", "Prendre la corde", "Une corde de passeur (carte R-03).", [give("corde"), toast("Une bonne corde, qui sent le goudron. <i>Encordés, on tombe moins fort, et on ne passe pas par-dessus bord.</i>", 3500)], once=True)]),
 M("clocher", "Le clocher noyé", "bell", "La chapelle de Grève-Basse a de l'eau jusqu'aux fenêtres. Le clocher dépasse, et la cloche est encore là.",
   [act("clocherS", "bell", "Sonner pour les noyés", "Héros présents : +1 boost. Les passeurs vous entendront.", [boost(1, "here"), rep("ragnier", 1),
     toast("Trois coups, lents. Sur les toits de Grève-Basse, les gens se signent. Ils savent que quelqu'un est venu. <b>+1 boost</b>.", 4000)], once=True)]),
 M("epave", "Le chaland échoué", "bag", "Un chaland de sel couché sur le flanc, à moitié plein d'eau. La cale est encore fermée.",
   [act("epaveF", "attack", "Forcer la cale", "Force : ce qui reste à bord ; raté, l'eau glacée.", [test("force", "normal", "Forcer la cale",
     [give("eaudevie"), give("poisson"), toast("Du sel fondu, et dans un coin sec, la réserve du patron : une flasque et un poisson fumé. <b>Cartes R-04 et R-02</b>.", 4000)],
     [dmg(1), toast("Le panneau cède d'un coup et vous tombez dans la cale pleine d'eau : <b>−1 PV</b>.", 3500)])], once=True)]),
 M("nasseCrue", "Les nasses de Ragnier", "eye", "Des nasses d'osier attachées aux saules, pleines à craquer : la crue a rabattu le poisson dans les roseaux.",
   [act("nasseCrueF", "eye", "Relever les nasses", "Agilité : du poisson (R-02) ; raté, la barque prend l'eau.", [test("agilite", "facile", "Relever les nasses depuis la barque",
     [give("poisson", 2), toast("Deux beaux poissons. Ragnier ne vous en voudra pas : il en a partout. <b>2 cartes R-02</b>.", 3500)],
     [boost(-1), toast("La barque penche, la nasse s'ouvre, le poisson repart. <b>−1 boost</b>.", 3000)])], once=True)]),
 M("tonneau", "Le tonneau échoué", "flask", "Un tonneau marqué d'un brochet, échoué contre une haie. Il a dû partir de la cave de Margot.",
   [act("tonneauF", "flask", "Le mettre en perce", "Intelligence : savoir ce qu'il y a dedans avant de boire.", [test("intelligence", "normal", "Goûter prudemment",
     [give("eaudevie"), toast("De l'eau-de-vie de prune. Vous en remplissez une flasque, et vous rendrez le tonneau à Margot. <b>Carte R-04</b>.", 3500)],
     [boost(-1), toast("Du vinaigre. Vous en avez bu une bonne gorgée avant de comprendre : <b>−1 boost</b>.", 3000)])], once=True)]),
 M("potager", "Le potager des sœurs", "herb", "Des carrés de simples sur la pente du prieuré, juste au-dessus de l'eau. Plus pour longtemps.",
   [act("potagerF", "herb", "Cueillir des simples", "Intelligence : des herbes de soin ; raté, du persil.", [test("intelligence", "facile", "Reconnaître les simples",
     [give("herbes"), toast("Consoude, sauge, millepertuis. Les sœurs savent ce qu'elles plantent. <b>Carte O-01</b>.", 3500)],
     [toast("Vous rapportez une brassée de persil et d'orties. Ça ne soigne personne.", 3000)])], once=True)]),
 M("lavoir", "Le lavoir de Merlange", "drop", "Des femmes battent le linge, l'eau aux chevilles, et parlent de tout le monde sans lever les yeux.",
   [act("lavoirE", "eye", "Écouter les lavandières", "Intelligence : ce qu'on dit au bourg.", [test("intelligence", "facile", "Écouter sans en avoir l'air",
     [boost(1), toast("« Les sœurs de Sainte-Aude achètent de l'écorce de saule tous les matins. De l'écorce de saule ! Pour qui, je vous le demande. » <b>+1 boost</b>.", 5000)],
     [toast("Elles se taisent quand vous approchez, et reprennent quand vous êtes passés.", 3000)])], once=True)]),
 M("embacle", "L'embâcle", "attack", "Des troncs, des portes, une charrette entière, coincés en travers du courant contre une pile de pont.",
   [act("embacleF", "attack", "Fouiller l'embâcle à la gaffe", "Force : du bois sec et ce que la crue a pris ; raté, −1 PV.", [test("force", "normal", "Dégager l'embâcle",
     [give("fagot"), xp(3), toast("Une porte de grange, un berceau vide, et dessous du bois sec. Vous prenez le bois. <b>Carte R-01</b>.", 4000)],
     [dmg(1), toast("Un tronc roule et vous coince la jambe contre le bordage : <b>−1 PV</b>.", 3500)])], once=True)]),
]
L['minors'] = [m for m in L['minors'] if m['id'] not in {x['id'] for x in MINORS}] + MINORS
L['minorChance'] = 0

# ------------------------------------------------------------------ textes et contenu de chaque tuile sans lieu
# case : (nom, accroche vue de loin, description en entrant, contenu)  contenu = minor id | 'R' (rencontre) | None
TILES = {
 # le nord : le bois des loups, le calvaire, Grève-Basse
 '2,0': ("Le bois du calvaire", "Des chênes dans l'eau jusqu'aux genoux.", "Des hurlements, tout près, puis plus rien. Les traces de pattes s'arrêtent au bord de l'eau et repartent ailleurs. <i>Zone des loups.</i>", None),
 '4,0': ("Le pré du calvaire", "Un pré en pente. L'eau monte déjà dans l'herbe.", "Des piquets de clôture dépassent de l'eau en lignes droites, comme des notes de musique. La Lente a pris le bas du pré.", 'R'),
 '5,0': ("Les aulnes noyés", "Des aulnes dans l'eau. L'eau monte vite, ici.", "Les aulnes ont de l'eau jusqu'aux premières branches. Des choses s'y sont prises : des branches, des paniers, un chapeau.", 'boisFlotte'),
 '6,0': ("La Lente sous le calvaire", "Le fleuve, brun et rapide.", "L'eau est brune, épaisse, pressée. Elle charrie des branches entières qui tournent sur elles-mêmes.", None),
 '1,1': ("Les fourrés", "Des ronces, des houx, et des yeux.", "Une odeur de chien mouillé. Quelque chose a couché ici cette nuit, en rond, et la place est encore tiède. <i>Zone des loups.</i>", None),
 '2,1': ("Le chemin du calvaire", "Un chemin creux qui descend vers Grève-Basse.", "Le chemin est devenu ruisseau. Des gens l'ont monté avant vous : une poupée de chiffon, un sabot, une marmite.", 'R'),
 '3,1': ("Les jardins de Grève-Basse", "Des jardins en terrasses, au-dessus des toits.", "Les gens d'en bas ont monté ici ce qu'ils ont pu sauver. Un grenier sur pilotis tient encore debout.", 'grenier'),
 '4,1': ("Le séchoir", "Des perches et des filets. L'eau vient lécher les poteaux.", "Le séchoir à filets des passeurs. L'eau monte entre les perches, mais le haut est encore au sec.", 'amarres'),
 '5,1': ("Les maisons du bord", "Des toits de chaume, au ras de l'eau.", "Les maisons du bord de Grève-Basse n'ont plus que leur toit hors de l'eau. Sur l'un d'eux, quelqu'un agite un tablier.", 'toit'),
 '6,1': ("Le grand courant", "Le milieu du fleuve, où l'eau gronde.", "Ici, la barque ne vous obéit plus qu'à moitié. Le courant décide, vous suggérez.", None),
 '7,1': ("La rive du Val", "L'autre rive, invisible dans la pluie.", "De l'autre côté, le Val, et des fumées. Personne n'a traversé depuis trois jours.", None),
 '1,2': ("Le bois des racines", "Des racines énormes, à nu dans la boue.", "La crue a déchaussé les arbres. Entre les racines, des os de mouton, rongés. <i>Zone des loups.</i>", None),
 '2,2': ("Le pré noyé", "Un pré où l'eau stagne, immobile.", "L'eau du pré ne bouge pas. Dessous, on devine des formes couchées dans l'herbe, qui ne sont pas des pierres. <i>Zone des noyés.</i>", None),
 '5,2': ("La chapelle de Grève-Basse", "Un clocher qui sort de l'eau.", "La chapelle a de l'eau jusqu'aux fenêtres. Les bancs flottent dans la nef. Le clocher dépasse, la cloche est encore là.", 'clocher'),
 '6,2': ("Le bras de la Fosse", "L'eau tourne, lentement, vers l'est.", "Le courant tourne ici vers la Fosse aux Dames. On sent la barque tirée de côté, doucement, comme par la manche.", None),
 '7,2': ("Les eaux mortes", "Une eau lisse, qui ne bouge pas.", "Pas une ride. Des bulles montent, une à une, du fond.", 'R'),
 '1,3': ("La vasière", "De la vase grise, et des roseaux cassés.", "Des empreintes de pieds nus dans la vase, des grands pieds, qui vont vers l'eau et n'en reviennent pas. <i>Zone des noyés.</i>", None),
 '3,3': ("La ruelle des filets", "Une ruelle de Grève-Basse. L'eau gagne les seuils.", "Des filets tendus d'une maison à l'autre, au-dessus de la ruelle, pour que les enfants ne tombent pas à l'eau. Ils sont tous dans les filets.", 'R'),
 '5,3': ("La cale du saunier", "Un chaland couché sur le flanc.", "Le chaland du saunier, arraché à son amarre, s'est couché sur le flanc contre la maison de Ragnier.", 'epave'),
 '7,3': ("L'aval de la Fosse", "Le fleuve repart, plus vite.", "Après la Fosse, la Lente repart d'un coup, comme soulagée. Des cercueils passent, couvercle ouvert.", None),
 '1,4': ("Le sentier de la tourbière", "Une passerelle de planches sur la tourbe.", "Des planches posées sur la tourbe, et au bout, un homme en armes qui regarde dans votre direction. <i>Patrouille du baron.</i>", None),
 '2,4': ("Les prés inondés", "Des prés couverts d'une eau peu profonde. Elle monte.", "L'eau arrive aux genoux. On marche sur des choses molles, et on préfère ne pas savoir.", 'R'),
 '3,4': ("Le gué des Vaches", "Un gué entre les marais. L'eau y monte vite.", "Le gué où l'on passait les vaches. Une d'elles est restée là, au milieu, et elle ne veut pas bouger.", 'vache'),
 '4,4': ("Le verger", "Des pommiers en fleur. L'eau est déjà au pied.", "Des pommiers en fleur, les pieds dans l'eau. Les pétales tombent et partent au fil du courant, très vite.", 'R'),
 '5,4': ("Les roselières", "Des roseaux, et des nasses attachées aux saules.", "Des nasses d'osier pendent aux saules, pleines à craquer. Ragnier les a posées avant la crue et n'est jamais revenu.", 'nasseCrue'),
 '6,4': ("Le tourbillon d'en bas", "L'eau tourne, et la barque avec.", "La Fosse aux Dames est juste au nord. Ici, l'eau hésite entre deux courants, et la barque aussi.", None),
 '7,4': ("Le large", "La Lente, à perte de vue.", "La Lente est si large qu'on ne voit plus la rive du Val. Rien que de l'eau brune et des arbres qui dépassent.", 'R'),
 # le milieu : la route, les marais du sud
 '1,5': ("Les jardins du bourg", "Des potagers derrière des murets.", "Les potagers de Merlange, derrière leurs murets de pierre sèche. Une charrette de réfugiés s'est arrêtée là, l'essieu cassé.", 'charrette'),
 '2,5': ("Le faubourg", "Des maisons basses, au bas du bourg. L'eau gagne.", "Le faubourg de Merlange, où vivent les tanneurs. Ils empilent leurs peaux sur les toits.", 'R'),
 '4,5': ("Le chemin creux", "Un chemin bas entre deux haies. L'eau y arrive.", "Le chemin est devenu un canal. Un cercueil de Merlange s'est échoué en travers, contre la haie.", 'cercueil'),
 '5,5': ("Les saulaies", "Des saules, et des barques amarrées aux branches.", "Des familles ont amarré leurs barques aux saules et attendent dedans, sous des bâches, que l'eau baisse.", 'R'),
 '6,5': ("Le courant de Merlange", "Le fleuve file vers le bourg.", "Le courant porte vers le sud, vers le bac. On voit le clocher de Sainte-Aude, au-dessus de l'eau.", None),
 '7,5': ("Les eaux du Val", "La rive opposée, noyée de brume.", "Une barque à la dérive, retournée, tourne lentement. Personne dessous.", None),
 '4,6': ("Le chemin de la butte", "Le chemin du prieuré. L'eau y gagne chaque heure.", "Le chemin qui monte au prieuré de Sainte-Aude. Un tonneau s'est échoué contre la haie.", 'tonneau'),
 '5,6': ("Le potager des sœurs", "Des carrés de simples sur la pente. L'eau monte.", "Le potager du prieuré, en terrasses sur la pente. Une sœur l'a quitté en hâte : il reste un panier et un sécateur.", 'potager'),
 '6,6': ("Le bras du prieuré", "Le fleuve, au pied de la butte.", "L'eau bat le pied de la butte de Sainte-Aude. On entend, en haut, des sœurs qui chantent l'office.", None),
 # le sud : Merlange, le prieuré, le cimetière
 '1,7': ("La montée du château", "Une rue en pente, pavée, au sec.", "La rue monte vers le château. Une fontaine coule, claire, la seule eau propre du bourg. Des gens font la queue avec des seaux.", 'sourceClaire'),
 '5,7': ("Le chemin des morts", "Le chemin du cimetière. L'eau le prendra bientôt.", "Le chemin par où passent les enterrements. Des croix arrachées flottent dans les fossés.", 'R'),
 '6,7': ("La pile du vieux pont", "Une pile de pierre au milieu du fleuve.", "Une pile de pont, seule au milieu de l'eau. Il n'y a plus de pont depuis deux cents ans. Personne ne sait qui l'a bâti.", 'embacle'),
 '1,8': ("Les douves", "Des douves pleines, au pied des tours.", "Les douves du château débordent. Des valets pêchent dedans, à la ligne, sous l'œil d'un garde qui ne dit rien.", 'R'),
 '2,8': ("Les ruelles hautes", "Des ruelles en escalier, sous les remparts.", "Les ruelles hautes du bourg, au sec. Une croix de pierre, à un carrefour, où l'on a posé des bougies pour les noyés.", 'croixChemin'),
 '3,8': ("Le lavoir", "Un lavoir couvert, et des voix de femmes.", "Le lavoir de Merlange, sous son toit de tuiles. L'eau du bassin est au ras du bord, et les femmes lavent quand même.", 'lavoir'),
 '6,8': ("Les cercueils", "Des caisses de bois qui flottent.", "Des cercueils tournent dans un remous, couvercle ouvert. Certains sont vides.", 'R'),
 '2,9': ("Les carrières", "Des fronts de taille, au-dessus du bourg.", "Les carrières d'où l'on a tiré la pierre de Merlange. Des centaines de rats s'y sont réfugiés, et ils ont faim. <i>Zone des rats.</i>", None),
 '3,9': ("Le jardin du cloître", "Un jardin clos, sous les murs du prieuré.", "Le mur du jardin a cédé. Dans les plates-bandes, des rats gros comme des chats se disputent un sac de grain. <i>Zone des rats.</i>", None),
 '4,9': ("La berge du bac", "Une berge de galets. L'eau monte.", "La berge du bac de Merlange, où l'on attendait le passeur. Des galets, des cordes, et des empreintes de bottes toutes fraîches.", 'R'),
 '6,9': ("La chaîne du bac", "Une chaîne tendue au ras de l'eau.", "La chaîne du bac traverse le fleuve d'une rive à l'autre. On peut s'y tenir, si on a de bons bras.", None),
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
assert {t['minor'] for t in L['tiles'].values() if t.get('minor')} <= {m['id'] for m in L['minors']}

# ------------------------------------------------------------------ zones de menace : rôdeurs répartis sur plusieurs tuiles
def foe2(cid, name, kind, fig, place, cell, hp, atk, df, desc, prowl=1, minParty=None, guard=None, undead=False, spawnOn=None):
    c = {'id': cid, 'name': name, 'kind': kind, 'color': '#8a1c1c', 'base': '#6a1616', 'team': 'enemy', 'figurine': fig,
         'place': place, 'cell': cell, 'hp': hp, 'atk': atk, 'def': df, 'desc': desc}
    if prowl: c['prowl'] = prowl
    if minParty: c['minParty'] = minParty
    if guard is not None: c['guard'] = guard
    if undead: c['undead'] = True
    if spawnOn: c['spawnOn'] = spawnOn
    return c
LOUP = "Un loup d'hiver que la crue a coincé dans le bois. Il a mangé tout ce qui flottait, et il a encore faim."
NOYE = "Un noyé de la Lente, que la crue a fait remonter dans les prés. Il marche dans l'eau comme on rentre chez soi."
RAT = "Un rat des carrières, gros comme un chat, chassé de son trou par l'eau. Ils sont des centaines, et ils mordent."
SOLD = "Le guetteur de la patrouille du baron, posté sur la passerelle. Il a ordre de ne laisser passer personne."
FOES = [
 # le bois des loups (avec les trois loups de la clairière, qui la gardent)
 foe2('loupA', "Loup d'hiver", 'fox', 'Loup', 'clairiere', '2,0', 3, 50, 10, LOUP),
 foe2('loupB', "Loup d'hiver", 'fox', 'Loup', 'clairiere', '1,2', 3, 50, 10, LOUP, minParty=2),
 foe2('loupC', "Loup d'hiver", 'fox', 'Loup', 'clairiere', '1,1', 3, 50, 10, LOUP, minParty=3),
 # les marais des noyés (avec le noyé et l'anguille des Joncs)
 foe2('noyeA', 'Noyé', 'drowned', 'Mort-vivant', 'joncs', '1,3', 3, 50, 10, NOYE, undead=True),
 foe2('noyeB', 'Noyé', 'drowned', 'Mort-vivant', 'joncs', '2,2', 3, 50, 10, NOYE, minParty=2, undead=True),
 # la patrouille de la tourbière : son guetteur, posé quand on entre sur la passerelle (sauf si la patrouille vous a laissé le camp)
 foe2('soldat5', 'Soldat du baron', 'soldier', 'Soldat', 'tourbiere', '1,4', 3, 50, 10, SOLD, prowl=None, guard=1, spawnOn='guetteur'),
 # les rats des carrières, au sud
 foe2('ratA', 'Rat des carrières', 'wolf', 'Petite bête', 'bibliotheque', '3,9', 2, 50, 10, RAT),
 foe2('ratB', 'Rat des carrières', 'wolf', 'Petite bête', 'bibliotheque', '2,9', 2, 50, 10, RAT, minParty=2),
 foe2('ratC', 'Rat des carrières', 'wolf', 'Petite bête', 'cimetiere', '5,8', 2, 50, 10, RAT, minParty=3),
]
L['cast'] += FOES
L['terrainRules'].append({"id": "guetteur", "label": "Le guetteur de la tourbière", "cells": "1,4", "when": "enter",
    "cond": ALL(NF("patrouilleAmie"), NF("guetteurVu")),
    "effects": [setf("guetteurVu"), wave("guetteur"), toast("Au bout de la passerelle, un soldat du baron lève son arbalète : « Halte ! On ne passe pas. »", 3500)]})
for p in L['places']:  # la chevalière : le guetteur part avec la patrouille
    if p['id'] == 'tourbiere':
        for a in p['activities']:
            if a['id'] == 'montrerBague':
                a['effects'].insert(2, despawn("soldat5"))
L['onDefeat']['soldat5'] = L['onDefeat'].get('soldat5', []) + [IF(NOENEM("tourbiere"), [toast("Le camp de la patrouille est à vous : fouillez-le.")])]

# ------------------------------------------------------------------ butin (certains monstres seulement)
def loot(cid, fx): L['onDefeat'][cid] = L['onDefeat'].get(cid, []) + fx
loot('anguille', [give('poisson'), toast("L'anguille, ça se mange. <b>Carte R-02</b>.", 3000)])
loot('noyeA', [give('eaudevie'), toast("Le noyé avait une flasque à la ceinture, encore bouchée. <b>Carte R-04</b>.", 3500)])
loot('soldat5', [give('pain'), toast("Dans la besace du guetteur, sa ration : le pain du baron. <b>Carte O-22</b>.", 3500)])

# ------------------------------------------------------------------ paquet saisonnier « Rencontres de crue » (C-01…C-16)
def E(n, cid, title, text, art, fx, cond=None):
    c = {'id': cid, 'code': f'C-{n:02d}', 'title': title, 'text': text, 'art': art, 'effects': fx}
    if cond: c['cond'] = cond
    return c
CRUE = [
 E(1, 'cercueil', "Le cercueil à la dérive", "Un cercueil passe, couvercle entrouvert. Volonté : regarder dedans ; échec −1 boost.", 'cercueilDerive',
   [test("volonte", "normal", "Regarder le mort", [give("herbes"), toast("Une vieille femme, les mains croisées sur un bouquet d'herbes de soin. Elle n'en a plus besoin. <b>Carte O-01</b>.", 4000)],
         [boost(-1), toast("Vous reculez trop vite. Le cercueil continue sa route vers Merlange. <b>−1 boost</b>.", 3000)])]),
 E(2, 'barqueVide', "La barque vide", "Une barque passe, vide, une gaffe en travers. Elle est à quelqu'un de Grève-Basse.", 'barqueVide',
   [choose("La barque vide", "Le nom de Ragnier est gravé sur le banc. Il compte ses barques comme ses enfants.", [
      opt("L'amarrer solidement pour les passeurs", [rep("ragnier", 1), boost(1), toast("Vous l'amarrez à un saule. Les passeurs la trouveront. <b>+1 boost</b>.", 3000)]),
      opt("La laisser filer", [toast("Elle tourne une fois sur elle-même et part vers le sud.", 2500)])])]),
 E(3, 'averse', "L'averse", "La pluie tombe si dru qu'on ne voit plus ses pieds. Sans feu, on y laisse des forces.", 'averse',
   [choose("L'averse", "L'eau tombe du ciel et monte du sol à la fois.", [
      opt("Allumer un feu à l'abri (défaussez un fagot)", [take("fagot"), heal(1, "here"), toast("Sous un auvent, autour d'un petit feu, vous attendez que ça passe. <b>+1 PV</b>.", 3500)], HAS("fagot"), "un fagot"),
      opt("Continuer sous la pluie", [boost(-1, "here"), toast("Trempés jusqu'aux os : <b>−1 boost</b> pour les héros présents.", 3000)])])]),
 E(4, 'chien', "Le chien sur le toit", "Un chien hurle sur un toit, l'eau aux pattes. Agilité : l'attraper ; échec −1 PV.", 'chienToit',
   [test("agilite", "normal", "Attraper le chien", [boost(1, "here"), toast("Il vous lèche la figure et ne vous quitte plus jusqu'au soir. <b>+1 boost</b>.", 3500)],
         [dmg(1), toast("Le toit cède, vous tombez dans l'eau, le chien saute tout seul sur la rive. <b>−1 PV</b>.", 3500)])]),
 E(5, 'anguilles', "Les anguilles", "L'eau grouille d'anguilles qui remontent la crue. Force : en attraper une (R-02).", 'anguilles',
   [test("force", "normal", "Attraper une anguille", [give("poisson"), toast("Une anguille longue comme le bras. Ça se fume. <b>Carte R-02</b>.", 3000)],
         [dmg(1), toast("Elle vous mord jusqu'au sang et file : <b>−1 PV</b>.", 3000)])]),
 E(6, 'digue', "La digue qui cède", "La levée de terre fond sous vos pieds. Agilité ; échec −1 PV et vous vous arrêtez.", 'digue',
   [test("agilite", "normal", "Sauter à temps", [toast("Vous sautez sur le sec juste avant que la digue parte.", 2500)],
         [dmg(1), stop(), toast("La digue part avec vous dessus : <b>−1 PV</b>, et vous restez là à reprendre votre souffle.", 3500)])]),
 E(7, 'sangsues', "Les sangsues", "Vous sortez de l'eau couverts de sangsues. Un fagot pour les brûler, sinon −1 PV.", 'sangsues',
   [choose("Les sangsues", "Elles sont partout : sous les manches, dans les bottes.", [
      opt("Les brûler une à une (défaussez un fagot)", [take("fagot"), toast("Un tison, de la patience, et elles tombent toutes seules.", 3000)], HAS("fagot"), "un fagot"),
      opt("Les arracher", [dmg(1), toast("Elles partent avec un bout de peau : <b>−1 PV</b>.", 3000)])])]),
 E(8, 'soeur', "La sœur quêteuse", "Une sœur de Sainte-Aude, un panier au bras, quête pour les réfugiés.", 'soeurQueteuse',
   [choose("La sœur quêteuse", "« Pour ceux qui ont tout perdu. Même un quignon. »", [
      opt("Lui donner votre pain", [take("pain"), boost(1, "here"), xp(3), toast("Elle bénit le pain, puis vous. « Le prieuré a besoin de bras. Et de gens qui savent se taire. » <b>+1 boost</b>.", 4500)], HAS("pain"), "du pain"),
      opt("Lui demander qui elle soigne", [toast("Elle baisse les yeux sur son panier : de l'écorce de saule, pour la fièvre. « Les réfugiés. » Elle s'en va très vite.", 4000)])])]),
 E(9, 'rats', "Les rats", "Des centaines de rats fuient l'eau en vous passant dessus. Agilité ; échec −1 PV, poison.", 'ratsFuite',
   [test("agilite", "facile", "Monter sur un muret", [toast("Vous les regardez passer depuis un muret. Ça dure longtemps.", 2500)],
         [dmg(1), status("poison"), toast("Ils mordent en passant : <b>−1 PV</b>, et la morsure s'infecte (<b>empoisonné</b>).", 3500)])]),
 E(10, 'cloche', "La cloche noyée", "Sous l'eau, une cloche sonne une fois. Volonté : réussite +1 boost ; échec −1 boost.", 'clocheNoyee',
   [test("volonte", "normal", "Ne pas écouter", [boost(1), toast("Vous continuez. L'eau se tait.", 2500)],
         [boost(-1), toast("Vous restez là, à attendre le deuxième coup. Il ne vient pas. <b>−1 boost</b>.", 3500)])]),
 E(11, 'pain', "Le sac de pain", "Un sac de la distribution du baron, tombé d'une charrette. Le pain est à peine mouillé.", 'painMouille',
   [give("pain"), toast("Une miche grise, marquée au fer du baron. <b>Carte O-22</b>.", 3000)]),
 E(12, 'vague', "La vague", "Une vague de crue déferle. Force : tenir bon ; échec −1 PV et +1 glas.", 'vague',
   [test("force", "normal", "Tenir bon", [toast("Accrochés à un arbre, vous laissez passer la vague.", 2500)],
         [dmg(1), glas(1), toast("La vague vous emporte vingt pas plus loin : <b>−1 PV</b>, et la Lente gagne du terrain (<b>+1 glas</b>).", 4000)])]),
 E(13, 'deserteur', "Le déserteur", "Un soldat du baron, sans casque, court vers les bois : « Vous m'avez pas vu. »", 'deserteur',
   [choose("Le déserteur", "Il a perdu son arbalète et sa veste. Il tremble.", [
      opt("Le laisser filer", [boost(1), toast("« Hamelin vous fait suivre depuis Grève-Basse. Je dis ça, je dis rien. » Il disparaît dans les haies. <b>+1 boost</b>.", 4500)]),
      opt("Accepter sa flasque contre votre silence", [give("eaudevie"), toast("Il vous la fourre dans les mains et file. <b>Carte R-04</b>.", 3000)])])]),
 E(14, 'heron', "Le héron", "Un héron pêche au milieu d'un champ devenu lac. Tout est calme. +1 boost, +1 PV.", 'heron',
   [boost(1), heal(1), toast("Vous le regardez pêcher un moment. Il prend son temps. Vous aussi. <b>+1 boost, +1 PV</b>.", 3500)]),
 E(15, 'bois', "Le bois flotté", "Des branches sèches prises dans une haie, au-dessus de l'eau. De quoi faire un feu (R-01).", 'boisFlotte',
   [give("fagot"), toast("Du bois sec, au-dessus de l'eau. <b>Carte R-01</b>.", 3000)]),
 E(16, 'lavandiere', "La lavandière", "Une femme lave du linge dans la crue en chantant. Elle n'a pas de visage. Volonté difficile.", 'lavandiere',
   [test("volonte", "difficile", "Passer sans répondre", [boost(2), toast("Vous passez sans un mot. Derrière vous, la chanson s'arrête net. <b>+2 boosts</b>.", 4000)],
         [boost(-1), status("stun"), toast("Elle vous tend un drap mouillé, et vous le prenez. Il est glacé. <b>−1 boost</b>, et vous êtes <b>étourdi</b>.", 4500)])]),
]
for c in CRUE: assert len(c['text']) <= 110, (c['code'], len(c['text']))
L['encounters'] = {'id': 'crue', 'name': 'Rencontres de crue', 'cards': CRUE}
