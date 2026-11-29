# Générateur de levels/etape5.json — Étape V « Le troisième hiver »
import json, copy, os

ROOT = '/home/user/Boardgame'
M = json.load(open(f'{ROOT}/levels/maps/etape5.map.json'))

# ------------------------------------------------------------------ briques
def toast(t, ms=None):
    e = {'type': 'toast', 'text': t}
    if ms: e['ms'] = ms
    return e
def narr(title, text, img='assets/bg/painting2.jpg'): return {'type': 'narrate', 'title': title, 'text': text, 'image': img}
def IF(c, then, els=None): return {'type': 'if', 'cond': c, 'then': then, 'else': els or []}
def test(stat, diff, label, ok, ko, mod=0): return {'type': 'test', 'stat': stat, 'diff': diff, 'mod': mod, 'label': label, 'success': ok, 'fail': ko}
def setf(f, v=True): return {'type': 'set', 'flag': f, 'value': v}
def cnt(k, n): return {'type': 'counter', 'key': k, 'n': n}
def boost(n, who='active'): return {'type': 'boost', 'n': n, 'who': who}
def dmg(n, who='active', lethal=False): return {'type': 'damage', 'n': n, 'who': who, 'lethal': lethal}
def heal(n, who='active'): return {'type': 'heal', 'n': n, 'who': who}
def glas(n): return {'type': 'glas', 'n': n}
def give(i): return {'type': 'give', 'item': i, 'n': 1}
def take(i): return {'type': 'take', 'item': i}
def rem(k, v='true'): return {'type': 'remember', 'key': k, 'value': v}
def rep(npc, n): return {'type': 'rep', 'npc': npc, 'n': n}
def qdone(q): return {'type': 'questDone', 'quest': q}
def qstart(q): return {'type': 'questStart', 'quest': q}
def spawn(c): return {'type': 'spawn', 'cast': c}
def wave(w): return {'type': 'spawnWave', 'wave': w}
def despawn(c): return {'type': 'despawn', 'cast': c}
def xp(n, who='all'): return {'type': 'xp', 'n': n, 'who': who}
def flip(cells, terrain='', blocked=False, label=''): return {'type': 'flipTile', 'cells': cells, 'terrain': terrain, 'blocked': blocked, 'label': label}
def wstop(c): return {'type': 'walkerStop', 'cast': c}
def wgo(c): return {'type': 'walkerGo', 'cast': c}
def status(s, who='active'): return {'type': 'status', 'status': s, 'who': who}
def reveal(p): return {'type': 'revealPlace', 'place': p}

F = lambda f: {'type': 'flag', 'flag': f}
NF = lambda f: {'type': 'notFlag', 'flag': f}
HAS = lambda i: {'type': 'has', 'item': i}
NHAS = lambda i: {'type': 'notHas', 'item': i}
MEM = lambda k: {'type': 'memory', 'key': k}
HERO = lambda h: {'type': 'heroIs', 'hero': h}
PARTY = lambda h: {'type': 'inParty', 'hero': h}
NOT = lambda c: {'type': 'not', 'cond': c}
ALL = lambda *c: {'type': 'all', 'conds': list(c)}
ANY = lambda *c: {'type': 'any', 'conds': list(c)}
CNT = lambda k, n: {'type': 'counter', 'key': k, 'n': n}
GLAS = lambda n: {'type': 'glas', 'n': n}
ALIVE = lambda c: {'type': 'alive', 'cast': c}
WAT = lambda c, cell: {'type': 'walkerAt', 'cast': c, 'cell': cell}
WLEFT = lambda c, n: {'type': 'walkerLeft', 'cast': c, 'n': n}
QACT = lambda q: {'type': 'quest', 'quest': q, 'state': 'active'}

GASPARD_AMI = MEM('prologue.gaspardAmi')
BARON_ALLIE = MEM('acte1.baronAllie')
AUBRIN_ICI = ANY(MEM('acte1.aubrinProtege'), MEM('acte1.aubrinJuge'))
BERTHE_SAIT = ANY(MEM('acte1.recuOdon'), MEM('acte1.bertheSait'), HAS('recuOdon'))
RAGNIER_VIENT = ANY(MEM('acte1.passeursSauves'), MEM('acte1.seleneRagnier'))
TOMBE_CONNUE = ANY(F('tombeConnue'), HAS('carnet'), MEM('acte1.carnetLu'))

# Lise et Hersende : ralenties d'une phase (une phase de Ténèbres sans pas)
def RETENIR(msg):
    return [wstop('hersende'), wstop('lise'), cnt('elan', -1), toast(msg, 5000)]

FRAGILE = '4,1;5,2;5,3;6,5;6,7'
FRAGILE_CODES = 'P-G06, P-G10, P-G14, P-G20 et P-G30'
PROLOGUE_CELLS = '2,4;3,4;4,4;6,4;7,4;8,4;2,5;3,5;3,6;4,6;3,2;2,3;3,3'
LISE_PATH = '1,4;2,4;2,3;3,4;3,5;3,6;4,6;5,6;5,5;5,4;6,4'

# ------------------------------------------------------------------ grandes séquences
DAME_LEVEE = [
    setf('dameLevee'),
    narr('La Lente se lève',
         "Sous le pont, la glace se bombe, se fend en étoile, et quelque chose en sort, qui monte, qui monte, plus haut que les parapets, plus haut que la Tour. "
         "Une femme faite d'eau et de brume, sans contours, au visage jamais tout à fait le même : celui d'une jeune fille, puis d'une vieille, puis d'une mère, puis de rien. "
         "L'eau ruisselle de ses épaules et gèle en tombant. Elle sent la vase, la neige et le fer.<br><br>"
         "Elle baisse son visage vers le pont et elle attend qu'on lui parle. Elle a tout son temps. Lise, elle, continue de marcher.", 'assets/bg/painting2.jpg'),
    wave('dame'),
    toast("<i>La Dame Grise attend au milieu du pont. Elle parle comme on compte : choisissez vos mots, elle ne les écoutera pas indéfiniment.</i>", 6000),
]

OS_EFFETS = [setf('osTrouves'), give('ossements'), qdone('os'), rem('acte1.osAldegonde'), xp(5)]
OS_LISE = [
    narr('Le vieux pommier',
         "Lise s'arrête au milieu du verger. Hersende ne la retient pas. L'enfant lâche la main de sa grand-mère, marche jusqu'au vieux pommier et pose la paume sur l'écorce, "
         "comme elle l'a fait cent fois, petite, quand elle venait pleurer ici sans savoir pourquoi.<br><br>"
         "Le sol bouge. On entend les racines craquer sous la neige, longuement, comme on étire des doigts engourdis. Puis la terre s'ouvre d'elle-même au pied de l'arbre, à la taille d'un corps.<br><br>"
         "Des os très bruns, très légers. Une tresse de cheveux restée rousse sous la terre, comme coupée la veille. Un anneau de bourgmestre, en bronze, avec un cercle et une flamme.<br><br>"
         "Lise reprend la main de sa grand-mère et repart vers le pont.", 'assets/bg/painting3.jpg'),
] + OS_EFFETS

FIN_COMMUNE = [setf('detteReglee'), wstop('hersende'), wstop('lise'), qdone('dette')]

EPILOGUE = [
    IF(ALL(MEM('prologue.berthePardon'), GASPARD_AMI), [
        narr('Au comptoir',
             "Le jour se lève sur Vieille-Ronce. À l'auberge, Berthe sert une soupe à Gaspard. Une vraie, chaude, avec du lard. Il la mange au comptoir, le chapeau sur les genoux, "
             "et ils ne se disent rien, et c'est très bien comme ça.", 'assets/bg/painting1.jpg'),
        IF(F('recrueMorte'), [narr('Au cimetière',
             "Le petit Mathieu, de la Garde, a été enterré la veille au cimetière de la chapelle, à côté d'Odon. Il avait douze ans et il tirait bien. "
             "Berthe a posé sur sa tombe la petite épée de bois que son frère lui avait taillée quand ils étaient enfants.", 'assets/bg/painting1.jpg')]),
    ], [IF(F('recrueMorte'), [narr('Au cimetière',
             "Le jour se lève sur Vieille-Ronce. Le petit Mathieu, de la Garde, a été enterré au cimetière de la chapelle, à côté d'Odon. Il avait douze ans et il tirait bien. "
             "Gaspard a creusé lui-même, et il n'a laissé personne l'aider.", 'assets/bg/painting1.jpg')])]),
    IF(ALL(AUBRIN_ICI, NF('aubrinParti')), [narr('La cloche neuve',
        "Quelques jours plus tard, le père Aubrin descend des bois. Il accroche à la chapelle une cloche neuve, petite, payée avec l'argent de Ragnier. "
        "Il la sonne une seule fois, pour qu'on entende la différence. Personne ne vient lui dire de partir.", 'assets/bg/painting1.jpg')]),
    IF(PARTY('aldric'), [rem('aldric.valRegarde'), narr("L'autre rive",
        "Avant de rentrer, Aldric reste un moment sur le pont, les mains sur le parapet froid, à regarder l'autre rive. Au-delà des bois, à trois jours de marche, il y a le Val. "
        "Il connaît cette direction : il l'a prise dans l'autre sens, de nuit, six ans plus tôt, sans se retourner.<br><br>Il ne dit rien. Le lendemain, il refait son paquetage, sans savoir encore pourquoi.", 'assets/bg/painting4.jpg')]),
]

def victoire(): return EPILOGUE + [xp(10), {'type': 'victory'}]

FIN_ALDEGONDE = FIN_COMMUNE + [
    setf('finFaite'), rem('acte1.fin', 'aldegonde'), qdone('mots'), take('ossements'),
    narr('Elle a dit moi',
         "Aldegonde cesse de chanter. Elle se tourne, pour la première fois, et elle voit son fils.<br><br>"
         "Ce qui se passe alors, ceux qui étaient sur le pont le raconteront chacun d'une façon différente. Aldegonde tend les bras. Le Gardien laisse tomber son capuchon, "
         "et sous le capuchon il y a un garçon de douze ans, maigre, avec des cheveux roux comme ceux de sa mère, et une lanterne allumée dans les mains. "
         "Elle le serre contre elle, et ils restent comme ça, sans parler.<br><br>"
         "Puis elle prend les os sur le parapet. Elle prend la main de son fils. Elle enjambe le parapet du pont qu'elle a bâti, et ils descendent tous les deux sur la glace, sans un bruit, sans laisser de traces dans la neige.", 'assets/bg/painting4.jpg'),
    narr('Sous la glace',
         "Ils marchent jusqu'au milieu du fleuve. La petite lanterne se balance dans la main du garçon. La glace s'ouvre devant eux, doucement, comme une porte, et ils y entrent. "
         "La lanterne brille encore un moment sous la glace, de plus en plus loin, de plus en plus bas. Puis plus rien.<br><br>"
         "Sur la glace, les enfants se couchent. Un par un, sans bruit, comme on se couche le soir quand on a beaucoup joué. La neige les recouvre, et quand elle les a recouverts, il n'y a plus rien sous la neige. "
         "Aélis se couche la dernière. Avant de fermer les yeux, elle regarde vers le pont, vers une vieille femme en robe de noces bleue, et elle sourit.", 'assets/bg/painting4.jpg'),
    narr('Il tient',
         "Hersende rattache les cordons de son bonnet. Lise cligne des yeux, regarde le pont, la neige, vous, et demande pourquoi elle est dehors en chemise.<br><br>"
         "La Dame Grise s'enfonce dans la glace, et la glace se referme sur elle comme on referme un livre. Le pont craque, une fois, d'un bout à l'autre. Des pierres tombent de la pile du milieu. Mais il tient. "
         "Il tient sur une parole, maintenant. Plus sur un enfant.<br><br>"
         "La Lente redevient un fleuve. Elle débordera au printemps, comme les fleuves. Il faudra des digues, des barques et du courage. Mais plus personne ne lui doit rien.", 'assets/bg/painting4.jpg'),
    despawn('dame'), despawn('aldegonde'), despawn('gardien'), despawn('aelis'), despawn('colin'),
    toast("Retirez du plateau la Dame Grise, le Gardien, Aldegonde et les jetons Dîme. Défaussez la carte <b>O-51 · Restes d'Aldegonde</b>.", 7000),
] + victoire()

FIN_HERSENDE = FIN_COMMUNE + [
    setf('finFaite'), rem('acte1.fin', 'hersende'), rep('hersende', 2),
    IF(HAS('bonnet'), [
        narr('Un bonnet pour un bonnet',
             "Hersende tend la main vers vous sans vous regarder. « Le bonnet. Celui du calvaire. » Vous le lui donnez. Elle le tourne une fois entre ses doigts, le H brodé vers elle. "
             "« C'est le mien. Aélis l'avait sur la tête, ce soir-là. Pour rire. »<br><br>"
             "Elle dénoue le bonnet de Lise et le glisse dans sa poche. Elle noue le sien sous son propre menton, serré, comme on se prépare à sortir par grand vent. "
             "« Vous avez été gentils. Laissez-moi faire, maintenant. Ça fait soixante ans que je dois ma place. »", 'assets/bg/painting2.jpg'),
        take('bonnet'),
    ], [
        narr('Un bonnet pour un bonnet',
             "Hersende défait les cordons de son bonnet. Elle enlève celui de Lise, le met sur sa propre tête, et noue le sien sous le menton de l'enfant, comme il y a soixante ans avec Aélis, pour rire.<br><br>"
             "Elle remet son châle sur ses épaules. Elle vous regarde, au passage, avec quelque chose qui ressemble à de la tendresse. "
             "« Vous avez été gentils. Laissez-moi faire, maintenant. Ça fait soixante ans que je dois ma place. »", 'assets/bg/painting2.jpg'),
    ]),
    narr('La robe bleue',
         "Elle descend sur la glace en robe de noces, sans se presser, du pas qu'on prend pour aller à la messe. La Dame Grise la regarde venir. Elle regarde le bonnet. "
         "Elle reconnaît les bonnets, pas les visages. Elle la prend.<br><br>"
         "Sur la glace, une petite fille au bonnet brodé tourne la tête, une seule fois. Puis il n'y a plus de robe bleue, et la glace est lisse comme avant.<br><br>"
         "Le marché continue. Le pont tient sur un enfant, et maintenant sur une vieille femme aussi. Le pays sera en paix pour trente hivers.", 'assets/bg/painting2.jpg'),
    narr('Trente-neuf ans',
         "Lise se réveille sur le pont, en chemise, avec un bonnet trop grand pour elle. Elle ne demande pas où est sa grand-mère. Elle le sait.<br><br>"
         "Elle garde le bonnet. Dans trente ans, quelqu'un d'autre de son sang sera le plus jeune. Elle le sait aussi. Elle aura trente-neuf ans.", 'assets/bg/painting2.jpg'),
    despawn('hersende'), despawn('dame'),
    toast("Retirez du plateau les figurines d'Hersende et de la Dame Grise.", 5000),
] + victoire()

ICE_ALL = '4,0;4,1;5,2;5,3;5,4;5,5;6,5;5,6;6,6;5,7;6,7'
FIN_PONT = FIN_COMMUNE + [
    setf('finFaite'), rem('acte1.fin', 'pont'),
    narr('La pile du milieu',
         "La pierre cède d'un coup, avec un bruit de grand arbre qui casse. La pile du milieu éclate. Dans le mortier, quelque chose de très petit et de très vieux se défait : "
         "Josse est libre, et la dette avec, puisqu'il n'y a plus de pont à tenir. Le capuchon du Gardien tombe sur les pavés, vide.<br><br>"
         "Aldegonde cesse de chanter au milieu d'un mot. La Dame Grise ne dit rien. Elle n'a plus rien à compter.<br><br>"
         "Et la Lente reprend tout ce qu'elle a porté. La glace se rompt d'un coup, d'une rive à l'autre, avec un bruit de tonnerre couché.", 'assets/bg/painting2.jpg'),
    {'type': 'choose', 'title': 'La glace se rompt', 'text': "Le pont s'effondre derrière vous. Lise et Hersende sont sur la berge, réveillées, trempées. Il faut courir, maintenant, et choisir de quel côté.",
     'options': [
         {'label': "Courir vers la rive est, de l'autre côté du fleuve", 'effects': [rem('acte1.pontFuite', 'est'), narr('La rive est',
             "Vous touchez la berge est au moment où la dernière plaque de glace se dresse derrière vous comme une porte qu'on claque. Le hameau est de l'autre côté, maintenant, "
             "et entre vous et lui il n'y a plus que de l'eau noire qui charrie des pierres taillées. Il faudra traverser. Plus tard. Autrement.", 'assets/bg/painting2.jpg')]},
         {'label': 'Courir vers le hameau, sur la rive ouest', 'effects': [rem('acte1.pontFuite', 'hameau'), narr('La rive ouest',
             "Vous remontez la berge vers Vieille-Ronce, les bottes pleines d'eau gelée, Lise sur l'épaule. Derrière vous, la Tour du Guet brûle toujours, seule, "
             "sur une rive qu'on ne peut plus atteindre. Le fanal n'a plus personne pour le nourrir. Il s'éteindra dans trois jours.", 'assets/bg/painting2.jpg')]},
     ]},
    narr('Au printemps',
         "Au printemps, la Lente prendra la plaine, Grève-Basse, Merlange, tout ce que le pont avait protégé. Il n'y aura plus de dîme. Il n'y aura plus de pont non plus.<br><br>"
         "Le baron de Merlange, s'il est en vie, comptera ses morts et ses péages perdus, et il saura à qui les envoyer.", 'assets/bg/painting2.jpg'),
    IF(ANY(BARON_ALLIE, MEM('acte1.baronNeutre'), MEM('acte1.baronVaincu')), [rem('acte1.baronEnnemi')]),
    despawn('dame'), despawn('aldegonde'), despawn('gardien'), despawn('aelis'), despawn('colin'),
    toast("Retirez du plateau la Dame Grise, le Gardien, Aldegonde et les jetons Dîme.", 5000),
] + victoire()

LISE_PRISE = [narr('Le milieu du pont',
    "Lise arrive au milieu du pont. Elle monte sur le parapet sans que personne l'aide, et elle regarde en bas. La Dame Grise se penche vers elle, "
    "et elle la prend, sans hâte, comme on prend ce qui vous est dû.<br><br>La glace se referme sur une enfant de neuf ans en chemise.", 'assets/bg/painting2.jpg'), {'type': 'defeat'}]

# ------------------------------------------------------------------ objets
ITEMS = {
    'herbes': {'name': 'Herbes de soin', 'icon': 'herb', 'desc': 'Toucher : soigne 3 PV au héros actif. Conservées entre les étapes.', 'keep': True,
               'useEffects': [heal(3)], 'useCond': {'type': 'wounded'}, 'useNeed': "le héros actif n'a pas besoin de soins.", 'code': 'O-01', 'type': 'conso', 'art': 'herbes',
               'effect': 'Utiliser : soigne 3 PV au héros actif et guérit le poison. Conservées entre les étapes.'},
    'medaillon': {'name': "Médaillon d'Odon", 'icon': 'coin', 'desc': 'Le médaillon du capitaine Odon, confié par sa sœur Berthe.', 'code': 'O-09', 'type': 'relique', 'art': 'medaillon', 'keep': True,
                  'effect': 'Montré à celui qui fut Odon, il réveille sa mémoire. Conservé dans la campagne.'},
    'bonnet': {'name': "Bonnet brodé d'un H", 'icon': 'person', 'desc': "Un bonnet d'enfant délavé, brodé d'un H, trouvé au calvaire des Noyés.", 'code': 'O-10', 'type': 'relique', 'art': 'poupee', 'keep': True,
               'effect': "Le bonnet d'Hersende, porté par Aélis le soir où elle a été prise. La Lente reconnaît les bonnets, pas les visages."},
    'carnet': {'name': "Carnet d'Aldegonde", 'icon': 'scroll', 'desc': 'Le carnet retrouvé sous le foyer de la cabane, au-dessus de Pierrefeu.', 'code': 'O-30', 'type': 'relique', 'art': 'lettre', 'keep': True,
               'effect': "« Qu'on m'enterre là où Josse jouait, sous le pommier de la Combe. » Conservé dans la campagne."},
    'silexPierrefeu': {'name': 'Sac de silex de Pierrefeu', 'icon': 'rune', 'desc': 'Les silex noirs de la carrière, donnés par Douce.', 'code': 'O-31', 'type': 'relique', 'art': 'silex', 'keep': True,
                       'effect': 'Des silex noirs de Pierrefeu, qui chantent sous l\'acier. Une forge en tire une flamme qui tient. Conservé dans la campagne.'},
    'recuOdon': {'name': 'Page des comptes du baron', 'icon': 'scroll', 'desc': '« Pour la Garde du Guet et pour le silence, au capitaine Odon, chaque saint Martin, dix livres. »', 'code': 'O-40', 'type': 'relique', 'art': 'lettre', 'keep': True,
                 'effect': 'Arrachée aux archives de Merlange. Ce que valait Odon, au prix du baron. Conservée dans la campagne.'},
    'lanterne': {'name': 'Lanterne de Josse', 'icon': 'glow', 'desc': 'La lanterne du Gardien, éteinte depuis deux cents ans.', 'code': 'O-50', 'type': 'quete', 'art': 'lanterne',
                 'effect': 'Rongée, éteinte. Reforgée par Mathilde, allumée au feu du fanal, elle se rend au Gardien qui dira son nom.'},
    'ossements': {'name': "Restes d'Aldegonde", 'icon': 'skull', 'desc': 'Des os très légers, une tresse restée rousse, un anneau de bourgmestre.', 'code': 'O-51', 'type': 'quete', 'art': 'anneau',
                  'effect': "Ce qui reste d'Aldegonde la Rousse, sorti de sous le pommier de la Combe. Ce que la Lente a acheté, et qu'on ne lui a jamais donné."},
    'ferGlace': {'name': 'Fers à glace', 'icon': 'shield', 'desc': 'Des crampons de fer à lacer sous les bottes.', 'code': 'O-52', 'type': 'equip', 'art': 'cle',
                 'effect': "Tant que le groupe les possède : quand la glace craque sous un héros, son test d'Agilité est facile."},
    'eauDeVie': {'name': "Eau-de-vie d'Odon", 'icon': 'flask', 'desc': "De l'eau-de-vie de prune qu'Odon cachait derrière les fagots.", 'code': 'O-53', 'type': 'conso', 'art': 'huile',
                 'useEffects': [heal(2), boost(1), toast("Ça brûle jusqu'aux genoux. <b>+2 PV, +1 boost</b>.")], 'consume': True,
                 'effect': 'Utiliser : le héros actif regagne 2 PV et 1 boost. Défaussez la carte.'},
    'planches': {'name': 'Planches de Grève-Basse', 'icon': 'map', 'desc': 'Des planches de passeur, goudronnées, à jeter sur la glace pourrie.', 'code': 'O-54', 'type': 'equip', 'art': 'pain',
                 'effect': 'Tant que le groupe les possède : la glace fragile ne cède pas sous les héros (aucun test).'},
    'motsFleuve': {'name': 'Les mots du fleuve', 'icon': 'quill', 'desc': 'Les mots que les bateliers disaient à la Lente avant de passer.', 'code': 'O-55', 'type': 'quete', 'art': 'lettre',
                   'effect': 'Une page de la main du père Aubrin. Face à la Dame Grise : une tentative de plus pour trouver les mots justes.'},
}

# ------------------------------------------------------------------ lieux
P = {k: v for k, v in M['places'].items()}
def place(pid, teaser, desc, acts, **kw):
    p = P[pid]
    d = {'id': pid, 'name': p['name'], 'terrain': p['terrain'], 'cell': p['cell'], 'teaser': teaser, 'desc': desc, 'activities': acts}
    d.update(kw); return d
def act(aid, icon, label, desc, effects, once=True, **kw):
    a = {'id': aid, 'icon': icon, 'label': label, 'desc': desc, 'once': once, 'effects': effects}
    a.update(kw); return a

PILE_OK = []
for h in ['aldric', 'ysolde', 'brann', 'selene']:
    PILE_OK.append(IF(ALL(HERO(h), NF('pile_' + h)), [setf('pile_' + h), cnt('pile', 1)]))
PILE_OK.append(IF(ANY(ALL({'type': 'partySize', 'n': 2}, CNT('pile', 2)), ALL(NOT({'type': 'partySize', 'n': 2}), CNT('pile', 1))),
                  FIN_PONT,
                  [toast("La pierre gémit et se fend sur une main de long. <i>Il faut d'autres bras : un autre héros doit frapper à son tour.</i>", 5000)]))

PLACES = [
    place('hameau', "Des fenêtres éclairées dans la neige.",
          "Trois maisons, l'auberge, le puits, sous un pied de neige. Toutes les fenêtres sont allumées : personne ne dort cette nuit. Berthe a ouvert sa porte à tout le hameau.",
          [act('feuBerthe', 'camp', 'Se réchauffer au feu de Berthe', 'Héros présents : PV max et +1 boost. Le temps passe : +1 glas.', [{'type': 'restHere'}, glas(1), toast("La chaleur vous rentre dans les os. Dehors, la cloche n'a pas attendu : <b>+1 glas</b>.")], once=False),
           act('puitsGele', 'force', 'Casser la glace du puits', 'Force : +1 boost aux héros présents ; échec : −1 PV.', [test('force', 'normal', 'Casser la glace du puits',
               [boost(1, 'here'), toast("La glace cède. Dessous, l'eau est noire et ne gèle pas. Vous buvez quand même : <b>+1 boost</b>.")],
               [dmg(1), toast("La masse rebondit, la glace aussi. Vous avez mal jusqu'à l'épaule : <b>−1 PV</b>.")])])],
          start=True, poi={'icon': 'camp', 'label': 'Auberge'}),
    place('maisonHersende', "La dernière maison, porte ouverte sur la nuit.",
          "La maison d'Hersende, la porte grande ouverte. Le feu est éteint, le lit de Lise défait. Sur la table, des ardoises couvertes de dessins. Le coffre au pied du lit est ouvert.",
          [act('dessinsLise', 'eye', 'Regarder les dessins de Lise', 'Intelligence ; échec : +1 glas (on peut recommencer).', [test('intelligence', 'normal', 'Lire les dessins de Lise',
               [setf('tombeConnue'), qstart('os'), narr('Les dessins de Lise',
                    "Toujours le même dessin, sur les ardoises, sur le dos des registres de sa grand-mère, sur une planche arrachée au lit : <b>un arbre tordu, des pommes rouges en plein hiver, et sous l'arbre, une dame couchée</b>.<br><br>"
                    "L'arbre a l'air de s'être retourné pour regarder derrière lui. Vous l'avez déjà vu : <b>le vieux pommier du verger de la Combe</b>. La dame couchée a les cheveux coloriés au charbon rouge.", 'assets/bg/painting3.jpg')],
               [glas(1), toast("Des gribouillis d'enfant, des arbres, des bonshommes. Vous tournez les ardoises sans rien y voir et la nuit avance : <b>+1 glas</b>.")])],
               once=False, hideIf=F('tombeConnue')),
           act('coffreHersende', 'eye', 'Regarder dans le coffre', 'Héros présents : +1 boost.', [setf('coffreVu'), boost(1, 'here'), narr('Le coffre',
               "Le coffre sent la lavande et le renfermé. La place de la robe de noces est encore marquée dans le linge. Au fond, plié avec soin, un bonnet d'enfant sans broderie, "
               "taillé dans la même toile qu'un autre, et un sifflet de bois taillé au couteau, avec un C gravé maladroitement.<br><br>"
               "Deux enfants qu'on n'a pas rendus. Une vieille femme qui a gardé leurs affaires soixante ans et trente ans, et qui vient de sortir sa plus belle robe.", 'assets/bg/painting3.jpg')])],
          poi={'icon': 'eye', 'label': "Maison d'Hersende"}),
    place('forge', "La seule cheminée qui fume fort.",
          "Il fait chaud chez Mathilde, et c'est bien le seul endroit. Le feu a été allumé à midi et n'a pas baissé depuis.",
          [act('meule', 'attack', "Aiguiser les armes à la meule", 'Héros présents : +1 boost.', [boost(1, 'here'), toast("Mathilde ne lève pas les yeux : « Pas sur le fil, malheureux. » Les lames chantent quand même : <b>+1 boost</b>.")])],
          poi={'icon': 'attack', 'label': 'Forge'}),
    place('verger', "Des arbres noirs, et des pommes rouges en plein hiver.",
          "Le verger est blanc. Le vieux pommier se tient au milieu, tordu, noir, et sur ses branches nues pendent des pommes rouges, intactes, parfaites, en plein hiver. La terre, dessous, est gelée sur deux pieds.",
          [act('creuserPommier', 'force', 'Briser la terre gelée sous le pommier', 'Force héroïque (Brann : +20) ; échec : −1 PV et +1 glas.', [
               IF(HERO('brann'), [test('force', 'heroique', 'Briser la terre gelée', [narr('Sous le pommier',
                    "Brann attaque la terre à la pioche. Elle rebondit comme sur une enclume. Il cogne jusqu'à s'ouvrir les paumes, et à la fin la terre lâche, d'un bloc, comme une porte qu'on enfonce. "
                    "Des os très bruns, très légers. Une tresse restée rousse. Un anneau de bourgmestre, en bronze, avec un cercle et une flamme.", 'assets/bg/painting3.jpg')] + OS_EFFETS,
                    [dmg(1), glas(1), toast("La pioche rebondit comme sur une enclume. Vos paumes s'ouvrent : <b>−1 PV, +1 glas</b>.")], mod=20)],
                  [test('force', 'heroique', 'Briser la terre gelée', [narr('Sous le pommier',
                    "La terre ne cède qu'éclat par éclat, puis d'un coup, sur une longueur de corps. Des os très bruns, très légers. Une tresse restée rousse sous la terre. "
                    "Un anneau de bourgmestre, en bronze, avec un cercle et une flamme.", 'assets/bg/painting3.jpg')] + OS_EFFETS,
                    [dmg(1), glas(1), toast("La pioche rebondit comme sur une enclume. Vos paumes s'ouvrent : <b>−1 PV, +1 glas</b>.")])])],
               once=False, cond=TOMBE_CONNUE, need="savoir ce qu'il y a sous l'arbre", hideIf=F('osTrouves')),
           act('pommeRouge', 'volonte', 'Cueillir une pomme rouge', 'Volonté difficile : +3 PV et +1 boost ; échec : poison.', [test('volonte', 'difficile', 'Mordre dans la pomme',
               [heal(3), boost(1), toast("Elle est sucrée et froide, et elle a le goût d'un été d'il y a très longtemps : <b>+3 PV, +1 boost</b>.")],
               [status('poison'), toast("Elle a un goût de vase et de racine. Vous la recrachez trop tard : <b>empoisonné</b>.")])])],
          poi={'icon': 'herb', 'label': 'Verger'}),
    place('camp', "La cabane du chasseur, et un feu trop petit.",
          "L'ancien camp de Gaspard. La cabane tient encore. Des pièges rouillés pendent aux branches, oubliés.",
          [act('piegesGaspard', 'agilite', 'Décrocher les vieux pièges de Gaspard', 'Agilité : herbes de soin ; échec : −1 PV.', [test('agilite', 'normal', 'Désarmer un vieux piège',
               [give('herbes'), toast("Dans le dernier piège, rien. Mais dans la cabane, une poignée d'herbes sèches pendues à la poutre.")],
               [dmg(1), toast("Le ressort rouillé claque encore très bien : <b>−1 PV</b>.")])])],
          poi={'icon': 'camp', 'label': 'Cabane'}),
    place('taniere', "Une tanière sous les racines, silencieuse.",
          "La tanière est vide. Des os rongés depuis longtemps, une odeur qui s'en va. Les traces partent vers le fleuve et s'arrêtent sur la glace.",
          [act('tracesLoups', 'eye', 'Suivre les traces des loups', 'Intelligence : révèle où est partie la meute ; échec : −1 boost.', [test('intelligence', 'normal', 'Suivre les traces des loups',
               [reveal('riveEst'), toast("Les traces traversent la glace en ligne droite, sans hésiter. <b>La meute est passée sur la rive est</b>, dans les bois de l'autre bord.")],
               [boost(-1), toast("Les traces se perdent sur la glace balayée par le vent : <b>−1 boost</b>.")])]),
           act('abriTaniere', 'heart', "S'abriter sous les racines", 'Héros présents : +2 PV.', [heal(2, 'here'), toast("Sous les racines, le vent ne passe pas. Vous reprenez votre souffle : <b>+2 PV</b>.")])],
          poi={'icon': 'eye', 'label': 'Tanière'}),
    place('lenteNord', "La Lente gelée, blanche jusqu'à l'horizon.",
          "La Lente en amont, prise jusqu'au fond. La glace est épaisse et grise. Par endroits, sous la surface, on devine des formes immobiles, la tête levée vers vous.",
          [act('ecouterGlace', 'bell', 'Écouter sous la glace', 'Volonté difficile (Sélène : sans jet) ; échec : +1 glas.', [
               IF(HERO('selene'), [rem('selene.cloche'), boost(1), narr('Sous la glace',
                    "Sélène se couche à plat ventre sur la glace, l'oreille contre le froid, comme son père le lui a appris à Grève-Basse pour entendre venir les crues. "
                    "Elle entend l'eau, très loin, qui ne bouge pas. Et sous l'eau, encore plus loin, une cloche. Qui sonne en même temps que celle du hameau, mais pas tout à fait.<br><br>"
                    "Elle se relève sans rien dire. Elle a l'oreille des gens du fleuve. <b>Ce n'est pas la même cloche.</b>", 'assets/bg/painting2.jpg')],
                  [test('volonte', 'difficile', 'Écouter sous la glace', [boost(1), narr('Sous la glace',
                    "L'oreille contre la glace, vous entendez l'eau, très loin, qui ne bouge pas. Et sous l'eau, une cloche, qui sonne avec celle qu'on entend depuis le crépuscule. "
                    "Pas tout à fait en même temps. Comme un écho qui serait parti le premier.", 'assets/bg/painting2.jpg')],
                    [glas(1), toast("Le froid vous monte dans la tête et vous restez là, sans savoir combien de temps : <b>+1 glas</b>.")])])])],
          poi={'icon': 'bell', 'label': 'La Lente'}),
    place('riveEst', "Les bois noirs de l'autre rive.",
          "La rive est, où personne n'allait jamais avant que la Lente gèle. Un bois de chênes, un poste de la Garde abandonné, et des traces de loups partout dans la neige.",
          [act('regarderVal', 'eye', 'Regarder vers le Val', 'Un moment à soi. Héros présents : +1 boost.', [
               IF(HERO('aldric'), [rem('aldric.valRegarde'), boost(2), narr("Vers l'est",
                    "Aldric monte sur un rocher et regarde vers l'est, au-delà des chênes. Le Val est là-bas, à trois jours de marche. On ne le voit pas. "
                    "Il sait exactement où il est, le gué, la route, le village qui ne voulait pas payer. Il reste longtemps, assez longtemps pour que les autres se demandent.<br><br>"
                    "« Rien, dit-il en redescendant. Du bois. »", 'assets/bg/painting4.jpg')],
                  [boost(1, 'here'), toast("Au-delà des chênes, la brume et la nuit. Quelque part par là, le Val. Il n'y a rien à voir, et vous regardez quand même : <b>+1 boost</b>.")])],
               blockedByEnemies=True),
           act('posteGarde', 'agilite', 'Fouiller le poste abandonné', "Agilité : herbes de soin ; échec : −1 PV.", [test('agilite', 'normal', 'Fouiller le poste de la Garde',
               [give('herbes'), toast("Sous le banc, une besace de la Garde, gelée : des herbes de soin, encore bonnes.")],
               [dmg(1), toast("Le toit du poste lâche une plaque de neige et une poutre : <b>−1 PV</b>.")])], blockedByEnemies=True)],
          poi={'icon': 'eye', 'label': 'Rive est'}),
    place('gue', "Le gué, lisse comme une vitre.",
          "Le Gué des Noyés n'est plus qu'une plaque de glace lisse où rien ne bouge. Dessous, l'eau noire, et ceux qui s'y tenaient debout. Ils attendent qu'on marche dessus.",
          [act('sonderGlace', 'intelligence', 'Sonder la glace', 'Intelligence : repérer la glace fragile ; échec : +1 glas.', [test('intelligence', 'normal', 'Sonder la glace du fleuve',
               [setf('glaceSondee'), toast(f"À coups de talon et d'oreille, vous repérez la glace pourrie : <b>{FRAGILE_CODES}</b>. Notez-les. Ailleurs, elle tient. <i>La glace fragile sera moins traîtresse pour vous (+20).</i>", 8000)],
               [glas(1), toast("Toute la glace sonne pareil sous vos talons. Vous y perdez du temps : <b>+1 glas</b>.")])])],
          poi={'icon': 'eye', 'label': 'Gué'}),
    place('pont', "Le pont de pierre, et sur la glace, des silhouettes.",
          "Le Pont de Brume, balayé par le vent, sans neige. Au milieu, le Gardien et sa lanterne éteinte. À dix pas de lui, une femme aux cheveux de braise chante à bouche fermée. Ils ne se voient pas.",
          [act('chansonAldegonde', 'intelligence', "Écouter la chanson d'Aldegonde", 'Intelligence : +1 boost.', [test('intelligence', 'normal', "Écouter la chanson",
               [boost(1), toast("<i>Al-de-gon-de, Al-de-gon-de, le pont tient bon…</i> Elle chante son propre nom, comme on se répète une promesse pour ne pas l'oublier. <b>Ce qu'elle a promis, elle l'a promis d'elle-même.</b> (+1 boost)", 7000)],
               [toast("Le vent emporte la moitié des paroles. Il ne reste qu'un air, qu'on a déjà entendu quelque part.")])]),
           act('pileMilieu', 'force', 'Briser la pile du milieu', 'Force héroïque (Brann : +20). Il faut que deux héros différents réussissent (un seul en solo). Échec : −1 PV et +1 glas.', [
               IF(HERO('brann'), [test('force', 'heroique', 'Briser la pile du milieu', PILE_OK, [dmg(1), glas(1), toast("La pierre d'Aldegonde ne bouge pas. Le choc vous remonte jusqu'aux dents : <b>−1 PV, +1 glas</b>.")], mod=20)],
                  [test('force', 'heroique', 'Briser la pile du milieu', PILE_OK, [dmg(1), glas(1), toast("La pierre d'Aldegonde ne bouge pas. Le choc vous remonte jusqu'aux dents : <b>−1 PV, +1 glas</b>.")])])],
               once=False, cond=F('dameLevee'), need="que la Dame Grise se soit levée", hideIf=F('detteReglee'))],
          poi={'icon': 'glow', 'label': 'Pont'}),
    place('ruines', "Les restes d'un ancien péage.",
          "Le péage effondré. Les barons y ont touché leur droit de passage pendant deux siècles. Il reste un tronc de chêne cerclé de fer, et des traces de bottes.",
          [act('troncPeage', 'agilite', 'Forcer le tronc du péage', "Agilité : eau-de-vie et herbes ; échec : −1 PV.", [test('agilite', 'normal', 'Forcer le tronc du péage',
               [give('herbes'), toast("Pas une pièce : le baron est passé avant vous. Mais un garde y a caché sa réserve d'herbes.")],
               [dmg(1), toast("Le cerclage de fer vous ouvre la main : <b>−1 PV</b>.")])])],
          poi={'icon': 'eye', 'label': 'Péage'}),
    place('tour', "La Tour du Guet, et sa flamme jaune au sommet.",
          "La Tour du Guet. Au sommet, le fanal brûle : il n'a pas manqué un soir depuis deux ans. En bas, on se bat.",
          [act('allumerLanterne', 'glow', 'Allumer la lanterne au feu du fanal', 'Il faut la lanterne reforgée par Mathilde.', [
               setf('lanterneAllumee'), rem('acte1.lanterneAllumee'), qstart('josse'),
               IF(HERO('selene'), [narr('Au feu du fanal',
                    "Sélène monte les marches quatre à quatre. En haut, le fanal brûle, énorme, jaune, tranquille. Elle ouvre la petite porte de corne de la lanterne et y fait entrer une mèche allumée au grand feu. "
                    "La flamme prend. Une petite flamme, jaune, tranquille, la même que celle du fanal.<br><br>Elle referme la porte de corne du bout des doigts, comme on referme une bourse qu'on n'a pas volée.", 'assets/bg/painting4.jpg')],
                  [narr('Au feu du fanal',
                    "En haut de la Tour, le fanal brûle, énorme, jaune, tranquille. Vous ouvrez la petite porte de corne de la lanterne et vous y faites entrer une mèche allumée au grand feu. "
                    "La flamme prend. Une petite flamme, jaune, tranquille, la même que celle du fanal.", 'assets/bg/painting4.jpg')]),
               IF(ALL(GASPARD_AMI, QACT('recrue'), NF('recrueSoignee')), [setf('recrueMorte'), rem('acte1.recrueMorte'), qdone('recrue'),
                    toast("Quand vous redescendez, l'un des gamins de Gaspard ne tire plus. Le petit Mathieu. Personne n'a eu le temps de s'occuper de lui.", 6000)]),
               toast("<i>La lanterne est allumée. Quelqu'un, sur le pont, attend qu'on la lui rende.</i>", 5000)],
               cond=ALL(HAS('lanterne'), F('lanterneForgee')), need='la lanterne de Josse, reforgée', hideIf=F('lanterneAllumee'), blockedByEnemies=True),
           act('soignerMathieu', 'intelligence', 'Soigner le gamin blessé', 'Intelligence (herbes de soin : sans jet).', [
               IF(HAS('herbes'), [take('herbes'), setf('recrueSoignee'), qdone('recrue'), rem('acte1.recrueSauvee'), rep('gaspard', 1), xp(5),
                    toast("Vous serrez le pansement d'herbes sur la cuisse du gamin. Il serre les dents, il ne pleure pas devant Gaspard. Il vivra. Défaussez une carte <b>Herbes de soin</b>.", 6000)],
                  [test('intelligence', 'normal', 'Recoudre la plaie', [setf('recrueSoignee'), qdone('recrue'), rem('acte1.recrueSauvee'), rep('gaspard', 1), xp(5),
                    toast("La flèche est sortie, la plaie est fermée, le gamin vous mord la manche jusqu'au sang mais il vivra.", 5000)],
                    [boost(-1), toast("La plaie saigne encore. Vous n'avez pas les mains assez sûres : <b>−1 boost</b>. Réessayez, ou trouvez des herbes.")])])],
               once=False, cond=ALL(ALIVE('gaspard'), QACT('recrue')), hideIf=ANY(F('recrueSoignee'), F('recrueMorte'))),
           act('hautTour', 'eye', 'Regarder le pays du haut de la Tour', 'Révèle le grand bras, la rive est et la Lente en amont.', [reveal('grandBras'), reveal('riveEst'), reveal('lenteNord'),
               toast("D'en haut, on voit tout : le fleuve blanc d'un bout à l'autre, les fumées du hameau, et deux silhouettes qui avancent, une grande, une petite, par le long chemin.", 6000)],
               blockedByEnemies=True)],
          poi={'icon': 'flag', 'label': 'Fanal'}),
    place('moulin', "Un squelette noir dans la neige.",
          "Le moulin a brûlé l'été dernier. Il n'en reste que la charpente noire et la meule fendue. Le meunier dit que l'eau a refusé d'éteindre.",
          [act('decombresMoulin', 'agilite', 'Fouiller les décombres', 'Agilité : des fers à glace ; échec : −1 PV.', [test('agilite', 'normal', 'Fouiller les décombres du moulin',
               [give('ferGlace'), toast("Sous une poutre calcinée, la caisse à outils du meunier : des crampons de fer, ceux qu'il mettait pour casser la glace de la roue.")],
               [dmg(1), toast("Une poutre noire se casse sous votre poids : <b>−1 PV</b>. Ce qu'il y avait dessous est maintenant dessous pour de bon.")])])],
          poi={'icon': 'eye', 'label': 'Moulin'}),
    place('cimetiere', "Des croix dans la neige, derrière la chapelle.",
          "Le petit cimetière de la chapelle. La tombe d'Odon est la plus fraîche, la seule qu'on ait déneigée. Plus loin, des tombes d'enfants, très vieilles, sans prénoms pour certaines.",
          [act('tombeOdon', 'volonte', "Se recueillir sur la tombe d'Odon", 'Volonté : +1 boost à tous ; échec : rien.', [test('volonte', 'normal', "Se recueillir",
               [boost(1, 'all'), toast("<i>Odon, capitaine de la Garde du Guet.</i> Quelqu'un a gratté le mot « capitaine », puis l'a regravé. Vous restez un moment : <b>+1 boost pour tous</b>.")],
               [toast("Le vent ne vous laisse pas penser. Vous repartez les mains vides.")])]),
           act('tombesEnfants', 'intelligence', "Lire les tombes d'enfants", 'Intelligence ; échec : −1 boost.', [test('intelligence', 'normal', 'Déchiffrer les tombes',
               [setf('colinTombe'), narr('Les tombes d\'enfants',
                    "Des pierres usées, une tous les trente ans, sans saint ni date. Les plus vieilles n'ont plus de nom. La plus récente dit : <b>COLIN, NEUF ANS, REPÊCHÉ À LA FOSSE</b>, et dessous, gravé plus petit, d'une autre main : <i>son écharpe était verte</i>.<br><br>"
                    "Il n'y a pas de tombe pour Aélis. On ne l'a jamais retrouvée.", 'assets/bg/painting1.jpg')],
               [boost(-1), toast("Le lichen a mangé les lettres. Vous vous gelez les doigts à gratter : <b>−1 boost</b>.")])])],
          poi={'icon': 'cross', 'label': 'Cimetière'}),
    place('chapelle', "Un petit clocheton sans cloche.",
          "La chapelle de la Brume. Toujours pas de cloche au clocheton. Les bancs ont été poussés contre les murs, comme si quelqu'un avait voulu faire de la place.",
          [act('autelPierre', 'intelligence', "Examiner la pierre de l'autel", 'Intelligence difficile (Ysolde : sans jet) ; échec : −1 boost.', [
               IF(HERO('ysolde'), [rem('ysolde.autelLu'), boost(1), narr("La pierre de l'autel",
                    "Ysolde revient à la pierre qu'elle a touchée deux ans plus tôt. Elle sait maintenant ce qu'elle cherche. Le visage a été effacé au marteau, les mains aussi, mais pas leur place : "
                    "la femme gravée tenait les mains ouvertes, paumes en l'air, devant elle. <b>Comme on reçoit un paiement.</b> Elle ne tient ni glaive ni cloche. Elle attend qu'on lui donne.<br><br>"
                    "« Elle ne prend pas, dit Ysolde. Elle reçoit. C'est nous qui avons mal payé. »", 'assets/bg/painting3.jpg')],
                  [test('intelligence', 'difficile', "Lire la pierre de l'autel", [narr("La pierre de l'autel",
                    "Sous la poussière, une femme gravée, effacée au marteau. Mais la place des mains est restée : elle les tenait ouvertes, paumes en l'air. <b>Comme on reçoit un paiement.</b> "
                    "Elle ne tient ni glaive ni cloche. Elle attend qu'on lui donne.", 'assets/bg/painting3.jpg')],
                    [boost(-1), toast("De la pierre, rien que de la pierre. <b>−1 boost</b>.")])])]),
           act('prierChapelle', 'volonte', 'Prier dans la chapelle sans cloche', 'Volonté : +1 boost aux héros présents.', [test('volonte', 'normal', 'Prier',
               [boost(1, 'here'), toast("Vous ne savez pas à qui vous parlez. Ça fait du bien quand même : <b>+1 boost</b>.")],
               [toast("Les mots ne viennent pas. Dehors, la cloche, elle, ne s'arrête pas.")])]),
           act('sacristie', 'quill', "Fouiller la sacristie d'Aubrin", 'Intelligence difficile ; échec : +1 glas.', [test('intelligence', 'difficile', 'Fouiller les papiers du prêtre',
               [give('motsFleuve'), cnt('tentatives', 1), toast("Entre deux pages de psautier, une feuille de la main d'Aubrin : <i>Les mots qu'on dit à la Lente avant de passer, d'après les bateliers.</i> Il les a recopiés trois fois, et raturés deux.", 6000)],
               [glas(1), toast("Des comptes de cierges, des sermons jamais finis. Rien. <b>+1 glas</b>.")])],
               cond=ALL(NHAS('motsFleuve'), NF('aubrinMots')), hideIf=ANY(HAS('motsFleuve'), F('aubrinMots')))],
          poi={'icon': 'cross', 'label': 'Chapelle'}),
    place('cache', "Un éboulis aux pierres trop bien rangées.",
          "La cache du contrebandier, sous la neige. La trappe a été recouverte d'une pierre plate, et la pierre est gelée au sol.",
          [act('trappeCache', 'agilite', 'Ouvrir la trappe gelée', 'Agilité difficile : eau-de-vie et herbes ; échec : −1 PV.', [test('agilite', 'difficile', 'Ouvrir la trappe gelée',
               [give('herbes'), give('eauDeVie'), toast("La trappe cède sans bruit. Dedans, ce qu'un contrebandier garde pour l'hiver : des herbes, et une gourde qui sent la prune.")],
               [dmg(1), toast("Le piège du contrebandier a gelé armé. Il marche encore très bien : <b>−1 PV</b>.")])])],
          poi={'icon': 'eye', 'label': 'Cache'}),
    place('grandBras', "Le grand bras, sous le pont.",
          "Le grand bras de la Lente, sous le pont. Sur la glace, des enfants sont debout, pieds nus, en chemise, les yeux ouverts, tournés vers le milieu du pont. On ne passe pas au milieu d'eux. On peut leur parler, d'à côté.", []),
]

# ------------------------------------------------------------------ personnages
NPCB = '#d4a84a'; EN = '#8a1c1c'; ENB = '#6a1616'
def npc(cid, name, kind, place, role, fig, color, **kw):
    d = {'id': cid, 'name': name, 'kind': kind, 'color': color, 'base': NPCB, 'team': 'npc', 'place': place, 'role': role, 'figurine': fig}
    d.update(kw); return d
def foe(cid, name, kind, place, hp, atk, df, desc, fig, **kw):
    d = {'id': cid, 'name': name, 'kind': kind, 'color': EN, 'base': ENB, 'team': 'enemy', 'place': place, 'hp': hp, 'atk': atk, 'def': df, 'desc': desc, 'figurine': fig}
    d.update(kw); return d

NOYE_DESC = "Un noyé de la Lente sorti par une fissure, la peau grise et lisse comme la glace. Il ne frappe pas fort, il agrippe, et il tire vers le bas."
CAST = [
    # les marcheurs (Hersende d'abord : elle avance la première, l'enfant à la main)
    npc('hersende', 'Hersende', 'oldwoman', 'maisonHersende', 'Grand-mère de Lise, en robe de noces', 'Vieille femme', '#6f8fc0',
        walk={'path': LISE_PATH, 'steps': 1, 'cond': CNT('elan', 2)}),
    npc('lise', 'Lise', 'child', 'maisonHersende', "L'appelée, neuf ans, qui marche les yeux ouverts", 'Enfant', '#c9a45c',
        walk={'path': LISE_PATH, 'steps': 1, 'cond': CNT('elan', 2),
              'onStep': [cnt('elan', -2),
                         IF(WAT('lise', '2,4'), [toast("<i>Lise et Hersende passent devant la forge, la main dans la main, sans regarder le feu.</i>", 5000)]),
                         IF(WAT('lise', '2,3'), [IF(ALL(CNT('auVerger', 1), NF('osTrouves')), OS_LISE,
                              [IF(NF('osTrouves'), [toast("<i>Au verger, Lise s'arrête et pose la main sur l'écorce du vieux pommier. Il n'y a personne près d'elle pour voir ce que la terre fait. Elle y restera un moment.</i>", 7000)])])]),
                         IF(WAT('lise', '3,6'), [toast("<i>Devant la chapelle de la Brume, Hersende fait un signe de croix, à l'ancienne, de la main gauche. Lise, non.</i>", 5000)]),
                         IF(WAT('lise', '5,6'), [toast("<i>Lise et Hersende descendent sur la glace. Devant elles, les enfants debout tournent la tête, tous ensemble.</i>", 5000)]),
                         IF(ALL(WLEFT('lise', 3), NF('dameLevee')), DAME_LEVEE),
                         IF(ALL(WLEFT('lise', 2), MEM('prologue.gardienAmi'), NF('gardienRetient'), NF('gardienFache')), [setf('gardienRetient'), cnt('elan', -1), narr('Le Gardien descend',
                              "Pour la première fois en deux cents ans, le Gardien quitte le milieu du pont. Il descend sur la glace, lentement, comme un vieil homme, et il se met devant Lise, les bras ouverts. "
                              "Elle s'arrête. Elle le regarde sans le voir. Il ne dit rien. Il reste là le temps qu'il peut.<br><br><i>Lise et Hersende perdent une phase.</i>", 'assets/bg/painting2.jpg')]),
                         IF(ALL(WLEFT('lise', 2), NOT(WLEFT('lise', 1)), NF('detteReglee')), [toast("⚠ <b>Plus que deux pas</b> avant le milieu du pont.", 5000)]),
                         IF(ALL(WLEFT('lise', 1), NOT(WLEFT('lise', 0)), NF('detteReglee')), [toast("⚠ <b>Plus qu'un pas.</b> À la prochaine phase des Ténèbres où elle marche, Lise sera au milieu du pont.", 6000)]),
                         ],
              'onArrive': [IF(NF('detteReglee'), LISE_PRISE)]}),
    npc('berthe', 'Berthe', 'npc', 'hameau', "Aubergiste, sœur d'Odon", 'Matrone', '#c9a45c'),
    npc('mathilde', 'Mathilde', 'smith', 'forge', 'Forgeronne du hameau', 'Artisan', '#b87a4a'),
    npc('gardien', 'Le Gardien', 'ghost', 'pont', 'Gardien du Pont de Brume', 'Spectre', '#5f7f8f', hidden=True),
    npc('aldegonde', 'Aldegonde', 'ghost', 'pont', 'La femme aux cheveux de braise', 'Spectre', '#d0582a', hidden=True),
    npc('dame', 'La Dame Grise', 'ghost', 'pont', 'La Lente, debout sur la glace', 'La Dame Grise', '#9fb4c4', spawnOn='dame',
        desc="Une femme faite d'eau et de brume, aussi haute que la Tour. Elle ne se combat pas."),
    npc('gaspard', 'Gaspard', 'hunter', 'tour', 'Chef de la Garde du Guet', 'Chasseur', '#7a8a4a', spawnOn='gaspard'),
    npc('aubrin', 'Père Aubrin', 'priest', 'camp', 'Le prêtre qui a soufflé le fanal', 'Prêtre', '#7a5a3a', spawnOn='aubrin'),
    npc('ragnier', 'Ragnier', 'ferryman', 'gue', 'Le passeur de Grève-Basse', 'Passeur', '#5a6a7a', spawnOn='ragnier'),
    npc('baron', 'Le baron Guérin', 'noble', 'pont', 'Seigneur de Merlange', 'Noble', '#3a3a5a', spawnOn='baron'),
    npc('aelis', 'Aélis', 'ghost', 'grandBras', 'Une dîme : sept ans, un bonnet brodé d\'un H', 'Jeton Dîme', '#a8c4d4',
        walk={'path': '6,6;6,7', 'cond': F('jamais')}),
    npc('colin', 'Colin', 'ghost', 'grandBras', 'Une dîme : neuf ans, une écharpe verte', 'Jeton Dîme', '#8fb89a',
        walk={'path': '6,6;6,7', 'cond': F('jamais')}),
    # ennemis
    foe('noye1', 'Noyé', 'drowned', 'gue', 3, 55, 15, NOYE_DESC, 'Mort-vivant', spawnOn='vague1', undead=True),
    foe('noye2', 'Noyé', 'drowned', 'lenteNord', 3, 55, 15, NOYE_DESC, 'Mort-vivant', spawnOn='vague1', undead=True, minParty=3),
    foe('noye3', 'Noyé', 'drowned', 'cache', 3, 55, 15, NOYE_DESC, 'Mort-vivant', spawnOn='vague2', undead=True),
    foe('noye4', 'Noyé', 'drowned', 'pont', 3, 60, 15, NOYE_DESC, 'Mort-vivant', spawnOn='vague2', undead=True, minParty=2),
    foe('gardeN1', 'Garde noyé du Guet', 'skelwarrior', 'tour', 4, 60, 15, "Un garde de l'ancienne Garde du Guet, remonté de la Lente avec sa pique et ses couleurs rongées. Il défend la Tour comme on le lui a appris : en ligne, sans un mot.", 'Mort-vivant guerrier', spawnOn='tour', undead=True, guard=2),
    foe('gardeN2', 'Garde noyé du Guet', 'skelwarrior', 'tour', 4, 60, 15, "Un garde de l'ancienne Garde du Guet, remonté de la Lente avec sa pique et ses couleurs rongées. Il défend la Tour comme on le lui a appris : en ligne, sans un mot.", 'Mort-vivant guerrier', spawnOn='tour', undead=True, guard=2, minParty=2),
    foe('loup1', "Loup d'hiver", 'fox', 'riveEst', 3, 55, 15, "Les loups de la tanière ont passé la glace. Ils ont faim depuis deux hivers, et ils ne reculent plus devant le feu.", 'Loup', hidden=True),
    foe('loup2', "Loup d'hiver", 'fox', 'riveEst', 3, 55, 15, "Les loups de la tanière ont passé la glace. Ils ont faim depuis deux hivers, et ils ne reculent plus devant le feu.", 'Loup', hidden=True),
    foe('loup3', "Loup d'hiver", 'fox', 'riveEst', 3, 55, 15, "Les loups de la tanière ont passé la glace. Ils ont faim depuis deux hivers, et ils ne reculent plus devant le feu.", 'Loup', hidden=True, minParty=3),
    foe('anguille1', 'Anguille de glace', 'wolf', 'pont', 3, 55, 15, "Des anguilles longues comme un bras, blanches, sorties des fissures au pied des piles. Elles montent aux pierres comme des lierres et mordent aux chevilles.", 'Petite bête', spawnOn='vague3'),
    foe('anguille2', 'Anguille de glace', 'wolf', 'pont', 3, 55, 15, "Des anguilles longues comme un bras, blanches, sorties des fissures au pied des piles. Elles montent aux pierres comme des lierres et mordent aux chevilles.", 'Petite bête', spawnOn='vague3', minParty=2),
]

# ------------------------------------------------------------------ dialogues
def node(s, t, nxt=None, **kw):
    d = {'s': s, 't': t, 'next': nxt}; d.update(kw); return d
def ch(t, nxt=None, **kw):
    d = {'t': t, 'next': nxt}; d.update(kw); return d
def ctest(stat, diff, label, ok=None, ko=None, okfx=None, kofx=None, mod=0):
    return {'stat': stat, 'diff': diff, 'mod': mod, 'label': label, 'success': ok, 'fail': ko, 'successEffects': okfx or [], 'failEffects': kofx or []}
V = lambda c, t: {'cond': c, 't': t}

D = {}
# ---- Hersende (marcheuse) : long dialogue ramifié
D['hersende'] = {'scene': "Hersende marche à côté de l'enfant, la main dans la sienne, sans presser le pas. Sa robe de noces est bleue, reprisée aux manches à points très fins. Elle a mis un châle par-dessus. Elle ne vous regarde pas tout de suite.",
 'start': 'a', 'nodes': {
  'a': node('hersende', "Ça ne sert à rien. Au troisième, on ne réveille plus. On l'accompagne, c'est tout.", 'menu',
            variants=[V(F('hersendeVue'), "Encore vous. Marchez, si vous voulez. Mais marchez à côté."),
                      V(HERO('aldric'), "Vous avez voulu la prendre, chevalier. Vos bras se sont refermés sur du froid. Ça ne sert à rien. Au troisième, on ne réveille plus. On l'accompagne, c'est tout."),
                      V(HERO('brann'), "Vous êtes grand. Ça ne sert à rien non plus. Au troisième, on ne réveille plus. On l'accompagne, c'est tout.")],
            effects=[setf('hersendeVue')]),
  'menu': node('hersende', "Quoi ?", None, choices=[
      ch("Votre robe…", 'robe', once=True),
      ch("Aélis.", 'aelis', once=True),
      ch("Colin.", 'colin', once=True),
      ch("Qu'est-ce que vous comptez faire, au bout du chemin ?", 'plan', once=True),
      ch("Nous savons ce qu'Aldegonde a vraiment promis. « Moi qui te parle. »", 'savoir', once=True, cond=ANY(MEM('acte1.pierreLue'), HAS('carnet'))),
      ch("Marchez moins vite. Laissez-nous le temps.", 'menu', onceSuccess=True, cond=F('hersendeSait'),
         test=ctest('volonte', 'normal', 'Convaincre Hersende de ralentir', 'lent_ok', 'lent_ko')),
      ch("Marchez moins vite. Laissez-nous le temps.", 'menu', onceSuccess=True, cond=NF('hersendeSait'),
         test=ctest('volonte', 'difficile', 'Convaincre Hersende de ralentir', 'lent_ok', 'lent_ko')),
      ch("La laisser faire.", 'laisser', cond=F('dameLevee')),
      ch("Rien. Allez.", 'fin'),
  ]),
  'robe': node('hersende', "Ma robe de noces. J'avais seize ans. Elle m'allait mieux. Je l'ai reprisée toute l'année. On ne va pas chez elle en guenilles.", 'robe2'),
  'robe2': node('hersende', "Mon mari disait qu'en bleu j'avais l'air d'une crue. Il ne savait pas ce qu'il disait. Personne ne savait, ici. Ça valait mieux.", 'menu'),
  'aelis': node('hersende', "Elle est là-bas. Sur la glace, sous le pont. Elle a mon bonnet. Elle l'aura toujours, maintenant.", 'aelis2',
                variants=[V(HAS('bonnet'), "Elle est là-bas. Sur la glace, sous le pont. …Vous l'avez toujours, ce bonnet ? Celui du calvaire ? Il est à moi. Elle l'avait sur la tête, ce soir-là.")]),
  'aelis2': node('hersende', "On avait échangé nos bonnets, pour rire. C'est moi qu'on appelait. <b>La Lente reconnaît les bonnets, pas les visages.</b> Soixante ans que je sais ça. Soixante ans que je mets des bonnets.", 'menu'),
  'colin': node('hersende', "Neuf ans. Une écharpe verte que je lui avais tricotée trop longue. Il marchait dessus.", 'colin2'),
  'colin2': node('hersende', "Je ne l'ai pas retenu. Cette fois, je ne la retiens pas non plus. Mais je vais avec elle. C'est toute la différence. Ce n'est pas grand-chose, une différence.", 'menu',
                 variants=[V(F('colinTombe'), "Je ne l'ai pas retenu. Vous avez vu sa tombe ? C'est Ragnier qui a fait graver l'écharpe. Il ne me l'a jamais dit. Je ne l'ai jamais remercié. Cette fois, je ne la retiens pas non plus. Mais je vais avec elle.")]),
  'plan': node('hersende', "Ce que j'aurais dû faire il y a soixante ans. Rendre ce que je dois.", 'plan2'),
  'plan2': node('hersende', "Comment ? Comme ce soir-là. <b>Un bonnet pour un bonnet.</b> Elle prendra le mien, elle croira prendre la petite. Elle ne regarde pas les visages. Elle compte.", 'menu', effects=[setf('hersendePlan')]),
  'savoir': node('hersende', "Moi qui te parle. Des mots. Ma mère aussi avait des mots, et sa mère avant elle. La Lente a toujours eu les siens, et c'est toujours les siens qui gagnent.", 'savoir2', effects=[setf('hersendeSait')]),
  'savoir2': node('hersende', "…Si vous avez raison, elle aura une dette envers nous, pour une fois. Je voudrais voir ça. Je ne marcherai pas plus vite pour vous faire plaisir. Je ne marcherai pas plus lentement non plus. Demandez.", 'menu'),
  'lent_ok': node('hersende', "…Bon. Le temps de quoi ? Elle n'est pas pressée, la Lente. Moi non plus. Ça fait soixante ans.", 'menu',
                  effects=RETENIR("<i>Hersende ralentit, l'enfant aussi.</i> Lise et Hersende perdent une phase.") + [rep('hersende', 1)]),
  'lent_ko': node('hersende', "Non. Vous lui laissez le temps à elle, avec vos histoires. Pas à nous.", 'menu', effects=[boost(-1)]),
  'laisser': node('hersende', "Vous êtes sûrs ? Moi, je le suis. Ça fait soixante ans que je le suis.", None, choices=[
      ch("Oui. Allez-y.", None, effects=[setf('finH')]),
      ch("Non. Pas encore. Attendez.", 'menu'),
  ]),
  'fin': node('hersende', "Allez. Ne restez pas dans le froid pour une vieille femme.", None),
 }}

# ---- Lise (marcheuse)
D['lise'] = {'scene': "Lise marche pieds nus dans la neige et ne laisse presque pas de traces. Elle a neuf ans, maintenant. Ses yeux sont ouverts, et ils ne vous voient pas.",
 'start': 'a', 'nodes': {
  'a': node('lise', "Ils disent que c'est mon tour.", 'menu',
            variants=[V(F('liseVue'), "La dame rousse chante mon nom, maintenant. Avant, elle chantait le sien.")], effects=[setf('liseVue')]),
  'menu': node('narrator', "L'enfant continue de marcher. Hersende ne la lâche pas.", None, choices=[
      ch("L'appeler par son nom, fort, devant elle.", None, onceSuccess=True, test=ctest('volonte', 'difficile', 'Appeler Lise', 'nom_ok', 'nom_ko')),
      ch("Lui parler de Brindille, sa poupée.", 'brindille', once=True, cond=MEM('prologue.liseAidee')),
      ch("La prendre dans vos bras.", 'bras', once=True),
      ch("« Le pommier, Lise ? Qu'est-ce qu'il y a sous le pommier ? »", 'pommier', once=True, cond=TOMBE_CONNUE),
      ch("La laisser passer.", None),
  ]),
  'nom_ok': node('narrator', "Lise tourne la tête vers vous. Elle ne s'arrête pas, mais son pas suivant est plus court que les autres, comme si elle avait buté sur quelque chose qu'elle ne voit pas.", None,
                 effects=RETENIR("<i>Lise a buté sur son nom.</i> Lise et Hersende perdent une phase.")),
  'nom_ko': node('narrator', "Elle ne vous entend pas. Vous criez son nom dans le vent, et le vent l'emporte vers le fleuve, comme tout le reste.", None, effects=[boost(-1)]),
  'brindille': node('lise', "Brindille dort à la maison. Elle n'aime pas le froid. Elle n'a qu'un bras, il faut qu'elle le garde au chaud.", None,
                    effects=RETENIR("<i>Lise hésite, un moment, comme si elle allait faire demi-tour.</i> Lise et Hersende perdent une phase.")),
  'bras': node('narrator', "Vous la soulevez. Vos bras se referment sur du froid. Elle est là, et elle est déjà ailleurs, un pas plus loin, la main dans celle de sa grand-mère.", None, effects=[boost(-1)],
               variants=[V(HERO('aldric'), "Aldric se met en travers du chemin et la prend dans ses bras, comme on ramasse un enfant tombé. Ses bras se referment sur du froid. Elle est déjà un pas plus loin. Il reste là, les bras vides, et il ne dit rien."),
                         V(HERO('brann'), "Brann la soulève d'une main, comme un fagot. Il n'y a rien dans sa main. Lise est un pas plus loin, et Brann regarde sa paume comme si elle l'avait trahi.")]),
  'pommier': node('lise', "La dame est couchée dessous. Elle a froid. Elle voudrait rentrer, mais il faut que quelqu'un lui ouvre. <b>L'arbre ouvre quand c'est moi.</b>", None),
 }}

# ---- Mathilde : la lanterne
D['mathilde'] = {'scene': "La forge est la seule maison du hameau où il fait vraiment chaud. Mathilde a deux ans de plus, les mêmes avant-bras, et un tablier neuf qui a déjà brûlé aux genoux.",
 'start': 'a', 'nodes': {
  'a': node('mathilde', "Vous voilà. Tout le monde est dehors à regarder le fleuve. Moi je regarde le feu. Lui, au moins, il fait ce qu'on lui dit.", 'menu',
            variants=[V(F('mathildeVue'), "Encore vous. Le feu tient. Et vous ?"),
                      V(HERO('brann'), "Tiens. Le gaillard de Pierrefeu. Tu as encore grandi, ou c'est moi qui rapetisse ?"),
                      V(HERO('ysolde'), "La magicienne. Vous allez encore me dire que l'acier, ça se chante ? Ce soir, chantez si vous voulez. Mais tenez le soufflet.")],
            effects=[setf('mathildeVue')]),
  'menu': node('mathilde', "Alors ?", None, choices=[
      ch("Que se passe-t-il, au hameau ?", 'news', once=True),
      ch("Pouvez-vous réparer cette lanterne ? C'est celle du Gardien.", 'lant1', cond=ALL(HAS('lanterne'), NF('lanterneForgee'))),
      ch("Il nous faudrait quelque chose pour marcher sur la glace.", 'fers', once=True, cond=NHAS('ferGlace')),
      ch("Ta grand-mère venait de Pierrefeu…", 'pierrefeu', once=True, cond=HERO('brann')),
      ch("Merci, Mathilde.", None),
  ]),
  'news': node('mathilde', "Le moulin a brûlé l'été dernier, et l'eau n'a pas voulu l'éteindre, si vous voulez l'avis du meunier. La tanière est vide depuis que les loups ont passé la glace. La moitié du hameau dort chez Berthe parce qu'elle a du bois.", 'news2'),
  'news2': node('mathilde', "Le gué ? Il n'y a plus de gué. Il y a de la glace, et dessous des gens qui attendent qu'on marche dessus. <b>Le Gardien, lui, n'a pas bougé du pont. Il a toujours sa lanterne. Éteinte.</b>", 'menu'),
  'lant1': node('narrator', "Mathilde prend la lanterne à deux mains et la tourne vers le feu. Elle est rongée jusqu'à la dentelle, le verre fendu, la poignée qui ne tient plus que par l'habitude.", 'lant2'),
  'lant2': node('mathilde', "Je peux la refaire. Mais une flamme qui doit tenir sur la glace, ça ne s'allume pas avec un caillou de rivière. <b>Il me faut un silex. Un vrai. Noir.</b>", None,
                branches=[{'cond': HAS('silexPierrefeu'), 'next': 'lant_silex'}], ),
  'lant_silex': node('mathilde', "Vous avez ça sur vous, on dirait. Ça se voit à la façon dont le sac tire sur l'épaule.", None, choices=[
      ch("Lui tendre le sac de silex de votre mère.", 'lant_brann', cond=HERO('brann')),
      ch("Lui donner un silex du sac de Pierrefeu.", 'lant_pierrefeu', cond=NOT(HERO('brann'))),
  ]),
  'lant_brann': node('mathilde', "Pierrefeu ?", 'lant_brann2'),
  'lant_brann2': node('hero', "Ma mère.", 'lant_brann3',
                      variants=[V(NOT(MEM('acte1.dousePardon')), "Ma mère. Elle me les a donnés sans me regarder.")]),
  'lant_brann3': node('narrator', "Brann a porté le sac depuis les Dents Grises sans l'ouvrir. Mathilde soupèse une pierre, la frappe sur le plat d'une lime, écoute. Elle n'en demande pas plus.", 'forge',
                      effects=[rem('brann.silexPorte')]),
  'lant_pierrefeu': node('mathilde', "Pierrefeu. Ma grand-mère en venait. Ça chante juste, ces pierres-là. Écoutez.", 'forge'),
  'lant_sans': node('mathilde', "Pas de silex de Pierrefeu ? Alors on fera avec le feu qu'on a. Il me faudra quelqu'un au soufflet, qui ne s'arrête pas quand ça brûle. Ou des yeux pour trouver mieux que ce que j'ai.", None, choices=[
      ch("Tenir le soufflet, aussi longtemps qu'il faudra.", None, onceSuccess=True, test=ctest('force', 'difficile', 'Tenir le soufflet à blanc', 'forge', 'lant_rate')),
      ch("Chercher dans les cendres un éclat de silex noir. Lise en ramassait, et elle venait jouer ici.", None, onceSuccess=True, test=ctest('intelligence', 'difficile', 'Trouver un silex noir', 'forge', 'lant_rate')),
      ch("Plus tard.", 'menu'),
  ]),
  'lant_rate': node('mathilde', "Le fer a craqué. Ça arrive. On recommence, mais pas tout de suite : il faut que le feu remonte.", 'menu',
                    effects=[dmg(1), glas(1), toast("Une brûlure jusqu'au coude, et du temps perdu : <b>−1 PV, +1 glas</b>. Revenez quand le feu sera remonté.")]),
  'forge': node('narrator', "Mathilde travaille deux heures. Elle reforge la cage, change la poignée, remplace le verre par une plaque de corne. Puis elle retourne la lanterne pour la regarder par en dessous, et elle s'arrête.", 'forge2'),
  'forge2': node('mathilde', "C'est le poinçon de la première forge. Le marteau et l'étoile. C'est ma famille. Mon arrière-arrière-je-ne-sais-quoi a forgé la lanterne de ce gamin.", 'forge3'),
  'forge3': node('mathilde', "On l'a forgée. On l'a vu partir avec. Et on a oublié pourquoi.", 'forge4'),
  'forge4': node('mathilde', "Ne l'allumez pas ici. <b>Elle doit prendre au feu du fanal</b>, en haut de la Tour, sinon elle ne saura pas qui elle est. Une lanterne, c'est bête, ça ne connaît que son feu.", 'menu',
                 effects=[setf('lanterneForgee'), rem('acte1.lanterneForgee'), toast("<i>La lanterne est reforgée. Reste à l'allumer au fanal de la Tour du Guet.</i>", 5000)]),
  'fers': node('mathilde', "Des crampons, comme les passeurs. Ça, je sais faire. Une heure et un bras au marteau.", None, choices=[
      ch("Prendre le marteau.", 'menu', test=ctest('force', 'normal', 'Frapper les crampons', None, None,
         [give('ferGlace'), toast("Quatre pointes par botte, tordues à chaud. Mathilde : « Pas mal. Pour quelqu'un qui n'est pas d'ici. »")],
         [boost(-1), glas(1), give('ferGlace'), toast("Vous avez soufflé comme un vieux chien et elle a fini toute seule : <b>−1 boost, +1 glas</b>. Les crampons sont bons quand même.")])),
      ch("Nous n'avons pas le temps.", 'menu'),
  ]),
  'pierrefeu': node('mathilde', "Elle disait qu'à Pierrefeu on taillait la nuit. Je n'ai jamais su ce que ça voulait dire.", 'pierrefeu2'),
  'pierrefeu2': node('hero', "La Rousse qui taillait la nuit. C'est une chanson. Les carriers la chantent encore.", 'pierrefeu3'),
  'pierrefeu3': node('mathilde', "Tu me la chanteras un jour. Pas aujourd'hui. Aujourd'hui, frappe.", 'menu', effects=[boost(1), toast("<b>+1 boost</b> pour Brann.")]),
 }}
D['mathilde']['nodes']['lant2']['branches'].append({'cond': NHAS('silexPierrefeu'), 'next': 'lant_sans'})

# ---- Le Gardien : la lanterne, puis « Qui suis-je ? »
D['gardien'] = {'scene': "Au milieu du pont, le Gardien. Deux hivers ont passé sur lui sans rien changer. La lanterne pend au bout de son bras, éteinte. À dix pas, une femme aux cheveux de braise chante, et il ne la voit pas.",
 'start': 'a', 'nodes': {
  'a': node('gardien', "Le pont se souvient de vous. Vous avez rallumé le fanal. La Lente aussi s'en souvient.", 'menu',
            variants=[V(F('gardienVu'), "Vous revenez. Le pont compte vos pas."),
                      V(MEM('prologue.gardienAmi'), "Vous êtes revenus. Le fanal brûle, la Lente est contente. …Moi, j'attends toujours.")],
            effects=[setf('gardienVu')]),
  'menu': node('gardien', "Que voulez-vous au pont ?", None, choices=[
      ch("Votre lanterne. Laissez-nous la faire réparer.", None, cond=ALL(NHAS('lanterne'), NF('lanterneDonnee')),
         effects=[], ),
      ch("Qui êtes-vous ?", 'qui', once=True),
      ch("La femme qui chante, là, à dix pas…", 'femme', once=True),
      ch("Votre lanterne est rallumée. Au feu du fanal.", 'rendre', cond=ALL(HAS('lanterne'), F('lanterneAllumee'))),
      ch("Rien. Nous repassons.", None),
  ]),
  'qui': node('gardien', "Le Gardien. Je garde. Avant, on m'appelait autrement. Je portais quelque chose, de l'eau, je crois. <b>Quelqu'un a écrit mon nom, une fois. Le premier.</b> Je ne sais pas où.", 'menu'),
  'femme': node('gardien', "Quelle femme ? Il n'y a personne. Il n'y a jamais personne sur ce pont. Seulement ceux qui passent.", 'femme2'),
  'femme2': node('narrator', "À dix pas, Aldegonde chante toujours, à bouche fermée. Elle ne le voit pas non plus. Ils se tournent le dos depuis deux cents ans.", 'menu'),
  'demande': node('gardien', "Ma lanterne. Elle est à moi. C'est tout ce qui est à moi.", None,
                  branches=[{'cond': MEM('prologue.gardienAmi'), 'next': 'donne'}], ),
  'refus': node('gardien', "Pourquoi vous la donnerais-je ?", None, choices=[
      ch("Nous vous la rendrons allumée. Nous le promettons.", None, onceSuccess=True, test=ctest('volonte', 'difficile', 'Promettre au Gardien', 'donne', 'refus_ko')),
      ch("Votre mère est sous le pommier de la Combe. Nous allons la chercher. Elle voudra vous voir avec une lumière.", 'donne', cond=TOMBE_CONNUE),
      ch("La lui prendre.", None, once=True, test=ctest('force', 'normal', 'Arracher la lanterne au Gardien', 'force_ok', 'force_ko')),
      ch("Plus tard.", None),
  ]),
  'refus_ko': node('gardien', "Des promesses. Le pont en est plein. Il en tombe dans la Lente chaque hiver.", None,
                   effects=[glas(1), toast("Le Gardien serre sa lanterne contre lui : <b>+1 glas</b>.")]),
  'force_ok': node('narrator', "Vous lui arrachez la lanterne. Elle ne pèse rien. Le Gardien ne se défend pas. Il regarde sa main vide, longtemps.", None,
                   effects=[setf('lanterneDonnee'), setf('gardienFache'), give('lanterne'), qstart('lanterne'), rep('gardien', -1),
                            toast("<i>Le Gardien ne vous aidera plus. La lanterne, elle, est à vous.</i>")]),
  'force_ko': node('narrator', "Vos doigts se referment sur l'anse et le froid vous prend jusqu'à l'épaule. Vous lâchez avant qu'il ne vous prenne le cœur.", None,
                   effects=[dmg(2), toast("Un froid qui n'est pas celui de l'hiver : <b>−2 PV</b>.")]),
  'donne': node('gardien', "Prenez-la. Elle ne sert plus à rien, de toute façon. Ramenez-la-moi. Personne ne m'a jamais rien ramené.", None,
                effects=[setf('lanterneDonnee'), give('lanterne'), qstart('lanterne'), toast("<i>Une lanterne rongée jusqu'à la dentelle. Il y a une forge au hameau.</i>", 5000)]),
  'rendre': node('gardien', "Alors dis-moi qui je suis. Celui qui la portait avait un nom.", None, choices=[
      ch("Colin.", 'faux'),
      ch("Josse.", 'vrai'),
      ch("Odon.", 'faux'),
      ch("Aldegonde.", 'faux_mere'),
      ch("Nous ne savons pas. Pas encore.", None),
  ]),
  'faux': node('gardien', "Ce n'est pas moi. Celui-là, je l'ai vu passer sous le pont. Il ne portait rien.", None,
               effects=[glas(1), boost(-1), toast("Le Gardien recule d'un pas, la lanterne reste dans vos mains : <b>+1 glas, −1 boost</b>.")]),
  'faux_mere': node('gardien', "C'est un nom qu'on chante, ici. Ce n'est pas le mien. …C'est celui de quelqu'un que j'attends.", None,
                    effects=[glas(1), toast("<b>+1 glas</b>. Le Gardien attend un autre nom.")]),
  'vrai': node('gardien', "Josse…", 'vrai2'),
  'vrai2': node('narrator', "Le Gardien ne bouge pas. Puis ses épaules tremblent, et vous comprenez qu'il pleure, sans larmes, sans bruit, comme on pleure quand on a oublié comment on fait.", 'vrai3'),
  'vrai3': node('gardien', "Josse. Fils d'Aldegonde. Je portais l'eau aux maçons. J'avais douze ans. …Donnez.", None,
                effects=[take('lanterne'), setf('josseNomme'), rem('acte1.josseNomme'), qdone('lanterne'), qdone('josse'), rep('gardien', 2), xp(5),
                         toast("Il prend la lanterne allumée à deux mains. Défaussez la carte <b>O-50</b> : elle est à lui, maintenant.", 6000)]),
 }}
# le premier choix mène à « demande » (branche selon l'amitié du prologue), puis au refus
D['gardien']['nodes']['menu']['choices'][0]['next'] = 'demande'
D['gardien']['nodes']['demande']['branches'].append({'cond': NOT(MEM('prologue.gardienAmi')), 'next': 'refus'})
D['gardien_fin'] = {'start': 'a', 'nodes': {
  'a': node('narrator', "Le Gardien tient sa lanterne allumée à deux mains. Il a relevé la tête. À dix pas, la femme aux cheveux de braise chante toujours. Il ne la voit pas encore. Il attend qu'on paie.", None)}}

# ---- La Dame Grise : le dialogue-énigme
SOURDE = IF(NOT(CNT('tentatives', 1)), [setf('dameSourde'), toast("<i>La Dame Grise ne vous écoute plus.</i> Il reste Hersende, et ce qu'elle a prévu. Ou la pile du milieu.", 7000)])
D['dame'] = {'scene': "Elle se penche sur le pont, si haute que la neige tombe à travers elle. Sa voix ne vient pas de sa bouche : elle vient de la glace, des piles, de l'eau dans vos bottes.",
 'start': 'a', 'nodes': {
  'a': node('dame', "Le pont a tenu. Le fanal a vu trente hivers. Dites-moi ce qui m'est dû.", 'q',
            variants=[V(F('dameSourde'), "J'ai assez entendu. Je compte, maintenant."),
                      V(CNT('erreurs', 1), "Je compte encore. Dites-moi ce qui m'est dû.")],
            branches=[{'cond': F('motsJustes'), 'next': 'attente'}]),
  'q': node('narrator', "Lise avance vers le parapet. Hersende, à côté d'elle, commence à défaire les cordons de son bonnet.", None, choices=[
      ch("« Le plus jeune de son sang. »", 'faux_page', cond=NF('dameSourde')),
      ch("« Ce qu'elle donne, tu le prends. »", 'faux_mabile', cond=NF('dameSourde')),
      ch("« Le plus jeune de mon sang, moi qui te parle. » Aldegonde s'est promise elle-même. Tu as pris son fils.", 'vrai', cond=ALL(NF('dameSourde'), NOT(HERO('ysolde')))),
      ch("Lire le marché mot pour mot, tel qu'il est gravé à la Source.", 'vrai_ysolde', cond=ALL(NF('dameSourde'), HERO('ysolde'))),
      ch("« Rien. Le marché est rompu. »", 'faux_rien', cond=NF('dameSourde')),
      ch("Se taire, et laisser Hersende défaire son bonnet.", 'hersende'),
      ch("Reculer. Revenir plus tard.", None),
  ]),
  'faux_page': node('dame', "C'est ce qui est écrit. Il en manque la moitié, mais c'est ce qui est écrit.", 'faux_page2'),
  'faux_page2': node('narrator', "Elle tend une main d'eau vers Lise, par-dessus le parapet. L'enfant presse le pas, et Hersende avec elle.", None,
                     effects=[cnt('erreurs', 1), cnt('tentatives', -1), cnt('elan', 2), wgo('hersende'), wgo('lise'), toast("<i>La Lente tire l'enfant :</i> Lise et Hersende gagnent un pas.", 5000), SOURDE]),
  'faux_mabile': node('dame', "Mabile me sert. Elle nettoie ma pierre, elle ne la lit pas. Elle ne compte pas pour moi.", None,
                      effects=[cnt('erreurs', 1), cnt('tentatives', -1), glas(2), toast("La Dame Grise se tait et compte : <b>+2 glas</b>.", 4000), SOURDE]),
  'faux_rien': node('dame', "Rompu ?", 'faux_rien2'),
  'faux_rien2': node('narrator', "La glace se fend sous le pont, d'une rive à l'autre, avec un bruit de grand arbre qui casse. Ceux qui étaient dessus tombent à genoux.", None,
                     effects=[cnt('erreurs', 1), cnt('tentatives', -1), setf('glaceFendue'), SOURDE]),
  'vrai_ysolde': node('hero', "« Gèle jusqu'au fond, Lente, et porte mes pierres jusqu'au dégel. Tiens-toi dans ton lit tant que le pont tiendra. Quand ton fanal aura vu trente hivers, prends le plus jeune de mon sang, moi qui te parle, et que le pont tienne. »", 'vrai_ysolde2',
                      effects=[rem('ysolde.marcheLu')]),
  'vrai_ysolde2': node('hero', "Moi qui te parle. Aldegonde s'est promise elle-même. Tu as pris son fils. Tu as pris des enfants qui ne te devaient rien. Ce qui t'est dû, c'est elle.", 'vrai'),
  'vrai': node('narrator', "La Dame Grise ne répond pas tout de suite. Elle reste penchée sur le pont, longtemps, si longtemps que la neige se met à tomber à gros flocons lents, et qu'il en vient sur ses épaules de brume sans qu'aucun ne fonde. Sur la glace, les noyés se sont arrêtés.", 'vrai2'),
  'vrai2': node('dame', "C'est vrai. Elle a dit <i>moi</i>.", None,
                effects=[setf('motsJustes'), qdone('mots'), rem('acte1.motsJustes'), xp(5)],
                branches=[{'cond': ALL(HAS('ossements'), F('josseNomme')), 'next': 'paie'}, {'cond': {'type': 'any', 'conds': []}, 'next': 'manque'}]),
  'manque': node('dame', "Où est-elle ? Je ne prends pas des mots. Les mots, c'est vous qui les mangez.", None,
                 variants=[V(ALL(HAS('ossements'), NF('josseNomme')), "Je vois ses os. Je ne vois pas son fils. Il n'a plus de nom, il n'a plus de lumière. Je ne prends pas une mère sans son fils."),
                           V(ALL(F('josseNomme'), NHAS('ossements')), "Le petit a retrouvé son nom et sa lumière. Mais elle ? Elle n'est pas dans mon lit. Elle est sous un arbre, en terre, là où vous l'avez mise.")],
                effects=[toast("<i>La Dame Grise attend ce qui lui est dû. Lise, elle, marche toujours.</i>", 6000)]),
  'attente': node('dame', "Elle a dit <i>moi</i>. Montrez-la-moi.", None, choices=[
      ch("Poser sur le parapet les os, la tresse et l'anneau. Près d'eux, le Gardien tient sa lanterne allumée.", 'paie', cond=ALL(HAS('ossements'), F('josseNomme'))),
      ch("Se taire, et laisser Hersende défaire son bonnet.", 'hersende'),
      ch("Pas encore.", None),
  ]),
  'paie': node('narrator', "Les os sur le parapet, très bruns, très légers. La tresse rousse. L'anneau de bronze, avec un cercle et une flamme. Le Gardien, à côté, sa petite lanterne allumée dans les mains.", None,
               effects=[setf('finA')]),
  'hersende': node('hersende', "Laissez. Vous avez été gentils. Ça fait soixante ans que je dois ma place.", None, effects=[setf('finH')]),
 }}
# « sinon » : la deuxième branche doit toujours être vraie
D['dame']['nodes']['vrai2']['branches'][1] = {'cond': {'type': 'not', 'cond': {'type': 'flag', 'flag': '__jamais__'}}, 'next': 'manque'}

# ---- Berthe : l'auberge, Odon, le médaillon
D['berthe'] = {'scene': "L'auberge est pleine. Des gens du hameau dorment sur les bancs, sous les tables, contre la cheminée, parce que Berthe a du bois et qu'elle ne ferme plus sa porte. Elle a deux ans de plus et la même louche.",
 'start': 'a', 'nodes': {
  'a': node('berthe', "Fermez cette porte. Le froid, c'est comme les barons : ça entre sans frapper et ça ne repart jamais.", 'menu',
            variants=[V(F('bertheVue'), "Encore vous. La soupe est sur le feu, la porte est ouverte, et ma patience est dehors."),
                      V(BERTHE_SAIT, "Fermez la porte. …Vous. Asseyez-vous. Je n'ai pas fini de vous en vouloir, mais j'ai de la soupe."),
                      V(HERO('brann'), "Baissez la tête, mon grand. Deux ans, et toujours pas compris pour la poutre ?")],
            effects=[setf('bertheVue')]),
  'menu': node('berthe', "Dites vite. J'ai trente personnes à nourrir et une nuit qui ne finit pas.", None, choices=[
      ch("Comment va le hameau ?", 'news', once=True),
      ch("Lise et Hersende sont passées par ici ?", 'passees', once=True),
      ch("Le médaillon d'Odon. Nous l'avons toujours.", 'med1', cond=ALL(BERTHE_SAIT, HAS('medaillon'), NF('medaillonOk'))),
      ch("Odon…", 'odon', once=True),
      ch("Vous auriez de quoi nous réchauffer, pour la glace ?", 'eau', once=True),
      ch("Et Aubrin ?", 'aubrin', once=True, cond=MEM('acte1.aubrinJuge')),
      ch("Nous y allons.", 'fin'),
  ]),
  'news': node('berthe', "Comme un hameau où une petite marche vers le fleuve en dormant. Personne ne dort. Tout le monde fait semblant, et moi je fais la soupe.", 'news2'),
  'news2': node('berthe', "<b>Hersende a mis sa robe de noces.</b> Si vous ne savez pas ce que ça veut dire, c'est que vous n'êtes toujours pas d'ici.", 'menu'),
  'passees': node('berthe', "Devant ma porte. Hersende m'a dit bonsoir, comme si elle allait à la messe. Je lui ai dit bonsoir aussi. Qu'est-ce que vous vouliez que je dise ?", 'passees2'),
  'passees2': node('berthe', "Elles vont au pont <b>par le long chemin : la forge, le verger, la chapelle, et puis la glace</b>. Hersende a toujours pris le long chemin. Elle dit que le court, c'est pour ceux qui ont quelque chose à faire en arrivant.", 'menu'),
  'odon': node('berthe', "Au cimetière, derrière la chapelle. Ce qu'on a pu redescendre de la Tour. J'y vais le dimanche. Il ne dit rien. C'est reposant.", 'menu',
               variants=[V(BERTHE_SAIT, "Dix livres par an. Mon frère valait dix livres par an. Je l'ai lue deux fois, votre page, et puis je l'ai lue une troisième fois pour être sûre que je savais encore lire. Il est au cimetière. Je n'y vais plus le dimanche.")]),
  'eau': node('berthe', "De l'eau-de-vie de prune. Celle d'Odon. Il la cachait derrière les fagots, il croyait que je ne savais pas. Buvez-la sur la glace, pas avant.", 'menu', effects=[give('eauDeVie')]),
  'aubrin': node('berthe', "Il laisse du bois devant ma porte. Je le brûle. Il est sec, son bois, il chauffe bien. C'est le pire.", 'menu'),
  'med1': node('narrator', "Berthe pose sa louche. Elle prend le médaillon de cuivre terni, avec la mèche de cheveux sous le verre, et le regarde longtemps, dans le creux de sa main, comme on regarde une pièce fausse.", 'med2'),
  'med2': node('berthe', "Je le lui pendais au cou les soirs de garde. Pour qu'il revienne. Il revenait, tiens. Il revenait toucher ses dix livres.", 'med3'),
  'med3': node('berthe', "Donnez-le-moi. <b>Je vais le rendre à qui de droit.</b> Gardez la soupe au chaud.", None, choices=[
      ch("Le lui donner.", None, effects=[setf('medaillonOk')]),
      ch("Le garder encore.", 'menu'),
  ]),
  'fin': node('berthe', "Ramenez-les. Toutes les deux. Et ne me ramenez pas de promesses, j'en ai une pleine cave.", None),
 }}

# ---- Gaspard : la Garde tient la Tour
D['gaspard'] = {'scene': "La porte de la Tour est barricadée avec des tonneaux. Derrière, trois gamins de Grève-Basse, deux arcs et une cloche à vache. Gaspard tient la porte avec un épieu, et il n'a pas l'air de quelqu'un qui va la lâcher.",
 'start': 'a', 'nodes': {
  'a': node('gaspard', "Monte. On tient.", 'menu',
            variants=[V(F('gaspardVu'), "Encore là ? Monte ou redescends, mais ne reste pas dans la porte."),
                      V(HERO('aldric'), "Chevalier. Monte. On tient. On tient mal, mais on tient.")], effects=[setf('gaspardVu')]),
  'menu': node('gaspard', "Vite.", None, choices=[
      ch("Vos gamins ?", 'gamins', once=True),
      ch("Vous avez relevé la Garde.", 'garde', once=True),
      ch("Nous devons allumer cette lanterne au fanal.", 'lanterne', once=True, cond=HAS('lanterne')),
      ch("Berthe a dit que la soupe serait chaude.", 'soupe', once=True, cond=MEM('prologue.berthePardon')),
      ch("On y va.", None),
  ]),
  'gamins': node('gaspard', "Trois. Ragnier me les a envoyés au printemps. Ils tirent bien. Ils ont peur. Moi aussi.", 'gamins2'),
  'gamins2': node('gaspard', "<b>Le petit Mathieu a pris un coup de pique dans la cuisse</b>. Il est là-haut, contre le mur, il ne tire plus. Je ne peux pas lâcher la porte pour m'occuper de lui.", 'menu',
                  effects=[qstart('recrue'), toast("<i>Quelqu'un saurait peut-être soigner le gamin, en haut de la Tour.</i>")]),
  'garde': node('gaspard', "Il fallait bien que quelqu'un nourrisse ce feu. Et quand on nourrit un feu toute une année, on finit par se demander ce qu'il mange.", 'garde2'),
  'garde2': node('gaspard', "Odon savait. Moi je savais qu'il savait quelque chose. C'est pour ça que je me suis enfui, la première fois. Pas cette fois.", 'menu', effects=[rep('gaspard', 1)]),
  'lanterne': node('gaspard', "Alors montez, et ne traînez pas en haut. Le fanal ne vous attendra pas, et la glace non plus.", 'menu'),
  'soupe': node('gaspard', "Une soupe. Après tout ça, une soupe. …Dites-lui qu'il faudra du lard.", 'menu', effects=[rep('gaspard', 1)]),
 }}

# ---- Aubrin : les mots, ou la glace
D['aubrin'] = {'scene': "La cabane de Gaspard, que Gaspard a laissée. Un feu trop petit, un bréviaire ouvert sur une souche, et le père Aubrin, maigre, qui se lève trop vite en vous voyant.",
 'start': 'a', 'nodes': {
  'a': node('aubrin', "Vous. Pardon. Asseyez-vous. Il n'y a rien pour s'asseoir. Pardon.", 'menu',
            variants=[V(F('aubrinVu'), "Vous revenez. Je n'ai pas bougé. Je ne sais pas faire autre chose, il faut croire."),
                      V(MEM('acte1.aubrinProtege'), "Mère Ide m'a laissé partir. Elle a dit : « Va payer, au moins une fois. » Elle a toujours eu le sens de la formule. Pardon, asseyez-vous.")],
            effects=[setf('aubrinVu')]),
  'menu': node('aubrin', "Que puis-je… enfin, si je peux quelque chose.", None, choices=[
      ch("Que faites-vous ici ?", 'ici', once=True),
      ch("Les mots qu'on dit au fleuve. Mère Ide dit que vous les connaissez.", 'mots', cond=ALL(MEM('acte1.aubrinProtege'), NHAS('motsFleuve'), NF('aubrinSacrifice'))),
      ch("Lise marche vers le pont. Il faut la ralentir.", 'sac1', cond=ALL(NF('aubrinMots'), NF('aubrinSacrifice'))),
      ch("Restez ici.", None),
  ]),
  'ici': node('aubrin', "J'attends. Comme tout le monde. Je prie aussi, mais ça, c'est pour m'occuper les mains. <i>Le Seigneur est mon berger…</i> Il n'y a pas de berger sur la glace. J'ai vérifié.", 'menu'),
  'mots': node('aubrin', "Les mots des bateliers d'autrefois. On les disait avant de passer, pour que la Lente sache qu'on lui parlait poliment. Ça ne sert à rien.", 'mots2'),
  'mots2': node('aubrin', "Ça sert à ce qu'elle écoute une fois de plus. <b>Une fois de plus</b>, c'est tout. Tenez. Je les ai écrits. Ne les dites pas trop tôt, elle n'aime pas qu'on se répète.", 'menu',
                effects=[give('motsFleuve'), cnt('tentatives', 1), setf('aubrinMots'), rem('acte1.aubrinMots'),
                         toast("<i>Face à la Dame Grise, vous aurez une chance de plus de trouver les mots justes.</i>", 5000)]),
  'sac1': node('aubrin', "Je sais. Je l'ai baptisée, vous savez. Je l'ai vue marcher avant de savoir marcher.", 'sac2'),
  'sac2': node('aubrin', "Je peux marcher devant elle. Sur la glace. <b>La glace s'ouvre devant les gens comme moi</b> ; elle doit en avoir assez de nous. Le temps qu'elle me prenne, l'enfant s'arrêtera pour regarder. Les enfants s'arrêtent toujours pour regarder.", None, choices=[
      ch("Oui. Allez-y.", 'sac_oui'),
      ch("Non. Restez.", 'menu'),
  ]),
  'sac_oui': node('aubrin', "Bien. Bien. Dites à Berthe… non. Ne lui dites rien. Elle aurait raison, quoi qu'elle réponde.", None, effects=[setf('aubrinSacrifice')]),
 }}

# ---- Ragnier : les passeurs sur la glace
RAG_SEL = ALL(MEM('acte1.seleneRagnier'), PARTY('selene'))
D['ragnier'] = {'scene': "Une file d'hommes en peaux de mouton descend la berge avec des planches sur l'épaule. Devant, une gaffe à la main, un homme large qui jure comme un charretier : Ragnier, le passeur de Grève-Basse.",
 'start': 'a', 'nodes': {
  'a': node('ragnier', "Écartez-vous, on pose ! La glace est pourrie du côté du grand bras, je la connais, je l'entends d'ici.", 'menu',
            variants=[V(F('ragnierVu'), "Encore vous ? Vous voyez bien qu'on pose."),
                      V(ALL(HERO('selene'), MEM('acte1.seleneRagnier')), "Toi. Tu croyais que j'allais rester à Grève-Basse à repriser des filets ? On pose, on pose !"),
                      V(RAG_SEL, "On pose, on pose ! …Où est-elle ? Ah. Là. Bon. On pose.")],
            effects=[setf('ragnierVu')]),
  'menu': node('ragnier', "Parlez en marchant, on n'a pas le temps de faire salon.", None, choices=[
      ch("Que faites-vous là ?", 'pourquoi', once=True),
      ch("Vos planches. Il nous en faudrait.", 'planches', cond=ALL(MEM('acte1.passeursSauves'), NHAS('planches'))),
      ch("Lise arrive par la glace. Pouvez-vous la retenir ?", 'retenir', cond=NF('ragnierRetient')),
      ch("Père.", 'pere', once=True, cond=ALL(HERO('selene'), MEM('acte1.seleneRagnier'))),
      ch("Colin, l'enfant à l'écharpe verte…", 'colin', once=True),
      ch("Bon courage.", None),
  ]),
  'pourquoi': node('ragnier', "Vous avez sorti mes voisins de l'eau, au printemps. On a compté, à Grève-Basse. On vous doit des planches.", 'menu',
                   variants=[V(MEM('acte1.seleneRagnier'), "Je viens pour ma fille. Le baron peut bien demander ce qu'un passeur vient faire sur la glace un soir pareil : c'est la réponse que je lui ferai, et il pourra l'écrire dans ses comptes.")]),
  'planches': node('ragnier', "Prenez celles-là, elles sont goudronnées. Jetez-les sur la glace qui chante, pas sur celle qui se tait. Celle qui se tait, c'est la bonne.", 'menu',
                   effects=[give('planches'), rep('ragnier', 1), rem('acte1.ragnierGlace')]),
  'retenir': node('ragnier', "Retenir une dormeuse ? J'ai repêché des gamins toute ma vie, je n'en ai jamais attrapé un qui marchait. …Je peux mettre ma gaffe en travers. Une fois. Après, elle passera dessous.", 'menu',
                  effects=[setf('ragnierRetient')] + RETENIR("<i>La gaffe de Ragnier, en travers de la glace.</i> Lise et Hersende perdent une phase.")),
  'pere': node('ragnier', "Ne dis rien. On a du travail.", 'pere2'),
  'pere2': node('ragnier', "Quand ce sera fini, tu viendras manger. Ou pas. Mais tu sauras qu'il y a une assiette. Il y en a toujours eu une, tu sais. Ta mère la mettait. Moi aussi, après.", 'menu',
                effects=[rem('selene.ragnierGlace'), rep('ragnier', 1), boost(2), toast("<b>+2 boosts</b> pour Sélène.")]),
  'colin': node('ragnier', "L'écharpe verte. Je l'ai repêché du côté de la Fosse. Le baron m'a donné deux sous. Je les ai bus le soir même.", 'colin2'),
  'colin2': node('ragnier', "Il est là-bas, sous le pont, debout avec les autres. Je ne regarde pas. Trente ans que je ne regarde pas les visages. C'est mon métier.", 'menu'),
 }}

# ---- Le baron (allié)
D['baron'] = {'scene': "Trente hommes en armes en travers de la chaussée, face à la glace. Le baron Guérin de Merlange se tient devant eux, sans épée, le chapeau sur la tête, comme on attend une diligence.",
 'start': 'a', 'nodes': {
  'a': node('baron', "Je ne sais pas si vous avez raison. Je suis venu compter.", 'menu',
            variants=[V(F('baronVu'), "Je compte toujours. Vous avez du nouveau ?"),
                      V(HERO('aldric'), "Chevalier. Je ne sais pas si vous avez raison. Je suis venu compter.")], effects=[setf('baronVu')]),
  'menu': node('baron', "Je vous écoute.", None, choices=[
      ch("Que comptez-vous ?", 'compte', once=True),
      ch("Vos hommes peuvent-ils barrer le chemin de l'enfant, sur la glace ?", 'menu', onceSuccess=True, cond=NF('baronRetient'),
         test=ctest('volonte', 'normal', 'Convaincre le baron', 'retient_ok', 'retient_ko')),
      ch("Vous vous êtes renseigné sur moi, autrefois.", 'aldric', once=True, cond=HERO('aldric')),
      ch("Tenez le pont.", None),
  ]),
  'compte': node('baron', "Les noyés qui montent aux piles. Mes hommes. L'enfant. Vous. Je compte tout, c'est mon défaut. <b>Mes hommes tiennent le pont</b> : ce qui monte des piles ne passera pas.", 'compte2'),
  'compte2': node('baron', "Si vous vous trompez, c'est tout le pays qui paiera. Si vous avez raison, c'est moi. Le péage, les moulins, la paix. Vous voyez que je n'ai aucun intérêt à ce que vous ayez raison. Je suis là quand même.", 'menu', effects=[rep('baron', 1)]),
  'retient_ok': node('baron', "Six hommes. Pas plus. Et s'ils passent à travers la glace, c'est vous qui écrirez aux veuves. Sergent ! Six, en ligne, devant l'enfant. Sans la toucher.", 'menu',
                     effects=[setf('baronRetient')] + RETENIR("<i>Six soldats en ligne sur la glace, devant l'enfant.</i> Lise et Hersende perdent une phase.")),
  'retient_ko': node('baron', "Non. Je ne mettrai pas d'hommes sur une glace que je ne connais pas pour une enfant que je n'ai pas su garder. Trouvez autre chose.", 'menu', effects=[boost(-1)]),
  'aldric': node('baron', "Au Val. Je sais. On m'écrit que ça brûle, là-bas, ces temps-ci. Rien de sûr. Des fumées. Je vous le dis pour que vous ne l'appreniez pas d'un autre.", 'aldric2'),
  'aldric2': node('narrator', "Aldric ne répond pas. Il regarde l'autre rive un moment, puis la glace, puis l'enfant qui marche.", 'menu'),
 }}

# ---- Les dîmes
def dime(cid, nom, scene, txt, ok_txt, extra=None, cond_easy=None):
    nodes = {
      'a': node('narrator', txt, None, choices=[
          ch(f"L'appeler : « {nom}. »", None, onceSuccess=True, cond=NOT(cond_easy) if cond_easy else None,
             test=ctest('volonte', 'difficile', f'Appeler {nom}', 'ok', 'ko')),
          ch(f"L'appeler : « {nom}. »", None, onceSuccess=True, cond=cond_easy,
             test=ctest('volonte', 'normal', f'Appeler {nom}', 'ok', 'ko')) if cond_easy else None,
      ] + (extra or []) + [ch("La laisser." if cid == 'aelis' else "Le laisser.", None)]),
      'ok': node('narrator', ok_txt, None, effects=[setf(cid + 'Nomme'), cnt('dimes', 1), boost(1, 'all'), rem(f'acte1.{cid}Nomme'),
              IF(ALL(CNT('dimes', 2), NF('dimesFait')), [setf('dimesFait'), qdone('dimes'), cnt('tentatives', 1), xp(5),
                 toast("<i>Sous le pont, les dîmes tournent la tête vers la Dame Grise, toutes ensemble.</i> Elle les a entendues : vous aurez une chance de plus face à elle.", 7000)])]),
      'ko': node('narrator', "Rien. Le froid vous monte aux genoux, et la glace sous vos pieds se met à chanter.", None, effects=[dmg(1), toast("<b>−1 PV</b>.")]),
    }
    for c in nodes['a']['choices']:
        if c and c.get('cond') is None: c.pop('cond', None)
    nodes['a']['choices'] = [c for c in nodes['a']['choices'] if c]
    return {'scene': scene, 'start': 'a', 'nodes': nodes}

D['aelis'] = dime('aelis', 'Aélis',
    "Une petite fille pieds nus sur la glace, en chemise, les yeux ouverts, tournés vers le milieu du pont. Sur sa tête, un bonnet brodé d'un H. Sous ses pieds, la glace est lisse comme un miroir.",
    "Elle ne vous regarde pas. Elle ne bouge pas. Elle a sept ans, et elle les aura toujours.",
    "La petite fille tourne la tête. Pas vers vous : vers la vieille femme en robe bleue, sur le chemin. Elle la regarde longtemps. Puis elle regarde de nouveau le pont.",
    extra=[ch("Lui tendre le bonnet trouvé au calvaire.", 'bonnet', once=True, cond=HAS('bonnet'))])
D['aelis']['nodes']['bonnet'] = node('narrator', "Elle ne le prend pas. Elle touche le sien, celui qu'elle a sur la tête, brodé du même H. Puis elle regarde vers le chemin, vers Hersende. <b>Ce bonnet-là n'a jamais été le sien.</b>", None)
D['colin'] = dime('colin', 'Colin',
    "Un garçon de neuf ans, pieds nus sur la glace, une écharpe verte trop longue qui traîne jusqu'à ses chevilles. Il ne marche pas dessus : il ne marche plus.",
    "Il ne vous regarde pas. Il regarde le milieu du pont, comme on attend que sa mère vienne le chercher à la sortie de l'église.",
    "Le garçon baisse les yeux sur son écharpe, comme si on venait de lui dire qu'elle était trop longue. Puis il cherche quelqu'un, sur le chemin. Il la trouve.",
    cond_easy=ANY(F('colinTombe'), F('ragnierVu')))

# ------------------------------------------------------------------ PNJ : qui dit quoi
TALK = {
    'hersende': [{'dialogue': 'hersende'}],
    'lise': [{'dialogue': 'lise'}],
    'berthe': [{'dialogue': 'berthe'}],
    'mathilde': [{'dialogue': 'mathilde'}],
    'gardien': [{'cond': F('josseNomme'), 'dialogue': 'gardien_fin'}, {'dialogue': 'gardien'}],
    'dame': [{'cond': NF('detteReglee'), 'dialogue': 'dame'}],
    'gaspard': [{'dialogue': 'gaspard'}],
    'aubrin': [{'dialogue': 'aubrin'}],
    'ragnier': [{'dialogue': 'ragnier'}],
    'baron': [{'dialogue': 'baron'}],
    'aelis': [{'cond': NF('aelisNomme'), 'dialogue': 'aelis'}],
    'colin': [{'cond': NF('colinNomme'), 'dialogue': 'colin'}],
}
IDLE = {
    'aldegonde': "Elle chante, à bouche fermée, toujours le même air : <i>Al-de-gon-de, Al-de-gon-de, le pont tient bon…</i> Elle ne vous voit pas.",
    'aelis': "Aélis regarde le pont. Elle ne vous entend plus.",
    'colin': "Colin regarde le pont. Il ne vous entend plus.",
    'dame': "La Dame Grise s'enfonce lentement dans la glace. Elle n'a plus rien à dire.",
}

AFTER = {
    'dame': [IF(ALL(F('glaceFendue'), NF('glaceFendueFaite')), [setf('glaceFendueFaite'), dmg(1, 'all'),
                 flip('5,3;6,5', 'water', True, 'glace rompue'), toast("La glace s'est rompue sous le pont : <b>−1 PV pour tous</b>. On ne passe plus par P-G14 ni par P-G20.", 6000)]),
             IF(ALL(F('finA'), NF('finFaite')), FIN_ALDEGONDE),
             IF(ALL(F('finH'), NF('finFaite')), FIN_HERSENDE)],
    'hersende': [IF(ALL(F('finH'), NF('finFaite')), FIN_HERSENDE)],
    'gardien': [IF(ALL(F('josseNomme'), NF('dameLevee')), DAME_LEVEE)],
    'berthe': [IF(ALL(F('medaillonOk'), NF('medaillonJete')), [setf('medaillonJete'), take('medaillon'), rem('acte1.medaillonJete'), rep('berthe', 2), setf('gardeCouchee'),
                 narr("Ce qui m'est dû",
                      "Berthe prend sa lanterne et sort, sans châle. Vous la voyez, petite, monter sur le pont au milieu des hommes et des morts. Elle s'arrête au parapet et lance le médaillon dans le fleuve, "
                      "par une fissure de la glace, comme on jette un os à un chien.<br><br>« Prends-le, lui aussi. Il t'a assez servie. »<br><br>"
                      "Sur la glace et au pied de la Tour, ceux qui portent encore les couleurs rongées de la Garde du Guet s'arrêtent. Ils posent leurs piques. Ils se couchent.", 'assets/bg/painting2.jpg'),
                 despawn('gardeN1'), despawn('gardeN2'),
                 toast("Défaussez la carte <b>O-09 · Médaillon d'Odon</b>. Retirez du plateau les gardes noyés du Guet.", 6000)])],
    'aubrin': [IF(ALL(F('aubrinSacrifice'), NF('aubrinParti')), [setf('aubrinParti'), rem('acte1.aubrinNoye'), despawn('aubrin'),
                 narr('Le prêtre sur la glace',
                      "Aubrin descend sur la glace devant l'enfant, en soutane, les bras un peu écartés comme pour garder l'équilibre. Il ne prie pas. Il marche droit vers le milieu du fleuve, là où la glace chante.<br><br>"
                      "Elle s'ouvre sous lui sans bruit. Il ne crie pas. Lise s'arrête au bord du trou, et elle regarde, longtemps, comme regardent les enfants.<br><br>"
                      "<i>Lise et Hersende perdent deux phases.</i>", 'assets/bg/painting2.jpg'),
                 wstop('hersende'), wstop('lise'), cnt('elan', -3), toast("Retirez la figurine du père Aubrin.", 4000)])],
}

# ------------------------------------------------------------------ règles de terrain
DEBUT = [
    setf('debut'), {'type': 'night'},
    flip(PROLOGUE_CELLS, '', False, 'côté hiver'),
    flip('5,4', 'ice', False, 'côté hiver : gelé'),
    flip('6,6', '', True, 'des dîmes debout sur la glace'),
    cnt('tentatives', 1), IF(PARTY('ysolde'), [cnt('tentatives', 1)]),
    IF(BARON_ALLIE, [narr('Cette année-là · Merlange',
        "Le baron a fait construire des digues tout l'été. Il n'y croit pas, disait-on à Merlange. Il les a fait construire quand même. "
        "Ce soir, trente cavaliers aux couleurs de Merlange sont passés au galop sur la route du pont. Il avait dit qu'il serait là, le troisième hiver.", 'assets/bg/painting3.jpg')]),
    IF(MEM('acte1.aubrinProtege'), [narr('Cette année-là · Sainte-Aude',
        "Une lettre de Mère Ide est arrivée hier, de son écriture sèche : <i>« Je vous renvoie votre prêtre. Il dit qu'il connaît les mots. Faites-en bon usage, il n'en a pas d'autres. »</i> "
        "Aubrin attend dans l'ancienne cabane du chasseur.", 'assets/bg/painting3.jpg')]),
    IF(ALL(MEM('acte1.aubrinJuge'), NOT(MEM('acte1.aubrinProtege'))), [narr('Cette année-là · Les bois',
        "Le père Aubrin vit dans les bois, dans l'ancienne cabane de Gaspard. Il laisse parfois du bois coupé devant l'auberge. Berthe le brûle sans dire merci.", 'assets/bg/painting3.jpg')]),
    IF(BERTHE_SAIT, [narr("Cette année-là · L'auberge",
        "Berthe a rouvert l'auberge à la Chandeleur. Elle n'a plus parlé d'Odon. Elle a décroché du mur la petite épée de bois qu'il lui avait taillée quand ils étaient enfants, et personne ne sait ce qu'elle en a fait.", 'assets/bg/painting3.jpg')]),
    reveal('maisonHersende'),
    toast("Les 14 tuiles du Prologue se posent <b>côté hiver</b>. Lise et Hersende partent de chez elles : elles avancent d'un pas toutes les deux phases des Ténèbres. <b>Prenez des notes.</b>", 8000),
]
GLACE_CRAQUE = [{'type': 'random', 'chance': 25, 'then': [
    IF(HAS('ferGlace'), [test('agilite', 'facile', 'La glace craque', [toast("La glace craque sous vos pas. Les crampons mordent : vous tenez.")], [dmg(1), {'type': 'stopMove'}, toast("La glace craque, vos pieds partent : vous tombez à plat. <b>−1 PV</b>, vous restez là.")])],
       [test('agilite', 'normal', 'La glace craque', [toast("La glace craque sous vos pas. Vous restez debout.")], [dmg(1), {'type': 'stopMove'}, toast("La glace craque, vos pieds partent : vous tombez à plat. <b>−1 PV</b>, vous restez là.")])])], 'else': []}]
FRAGILE_FX = [IF(HAS('planches'), [toast("Les planches des passeurs couvrent la glace pourrie. Elle chante, mais elle tient.")],
    [IF(F('glaceSondee'),
        [test('agilite', 'difficile', 'La glace fragile', [toast("La glace pourrie gémit sous vous, mais vous l'aviez repérée : vous passez à plat ventre.")],
              [dmg(2, 'active', True), {'type': 'stopMove'}, toast("La glace cède. L'eau noire vous prend jusqu'à la taille et des mains vous tirent par les bottes : <b>−2 PV</b>.")], mod=20)],
        [test('agilite', 'difficile', 'La glace fragile', [toast("La glace pourrie gémit sous vous. Vous passez, de justesse.")],
              [dmg(2, 'active', True), {'type': 'stopMove'}, toast("La glace cède. L'eau noire vous prend jusqu'à la taille et des mains vous tirent par les bottes : <b>−2 PV</b>.")])])])]
TERRAIN_RULES = [
    {'id': 'debut', 'label': 'Mise en place du troisième hiver (nuit, tuiles côté hiver)', 'when': 'turnStart', 'cond': NF('debut'), 'effects': DEBUT},
    {'id': 'fragile', 'label': 'Glace fragile', 'when': 'enter', 'cells': FRAGILE, 'cond': NF('detteReglee'), 'effects': FRAGILE_FX},
    {'id': 'craque', 'label': 'La glace craque', 'when': 'enter', 'terrain': 'ice', 'cond': NF('detteReglee'), 'effects': GLACE_CRAQUE},
    {'id': 'froid', 'label': 'Le froid de la glace', 'when': 'turnStart', 'terrain': 'ice', 'cond': NF('detteReglee'),
     'effects': [boost(-1), toast("Le froid de la glace vous mord à travers les semelles : <b>−1 boost</b>.")]},
    {'id': 'vergerIn', 'label': 'Au verger (présence)', 'when': 'enter', 'cells': '2,3', 'effects': [cnt('auVerger', 1),
        IF(ALL(WAT('lise', '2,3'), NF('osTrouves')), OS_LISE)]},
    {'id': 'vergerOut', 'label': 'Quitter le verger', 'when': 'leave', 'cells': '2,3', 'effects': [cnt('auVerger', -1)]},
]

# ------------------------------------------------------------------ glas (une fois par phase des Ténèbres)
TICK = [
    cnt('elan', 1),
    IF(CNT('elan', 2), [wgo('hersende'), wgo('lise')], [wstop('hersende'), wstop('lise')]),
    IF(ALL(GLAS(6), NF('v1')), [setf('v1'), toast("La glace se fend en étoile au gué et en amont : <b>des noyés se hissent hors de l'eau</b>, comme des hommes qui sortent d'une barque.", 5000), wave('vague1')]),
    IF(ALL(GLAS(12), NF('v2')), [setf('v2'), toast("Les fissures s'ouvrent partout. <b>D'autres noyés sortent</b>, près de la cache et au pied du pont.", 5000), wave('vague2')]),
    IF(ALL(GLAS(17), NF('v3')), [setf('v3'), IF(BARON_ALLIE,
        [toast("Quelque chose monte aux piles du pont. <b>Les hommes du baron le repoussent</b> à coups de pique : rien ne passe.", 5000)],
        [toast("Des choses blanches montent aux piles du pont comme du lierre : <b>des anguilles de glace</b>.", 5000), wave('vague3')])]),
    IF(ALL(ANY(ALL(MEM('acte1.seleneRagnier'), GLAS(2)), ALL(MEM('acte1.passeursSauves'), GLAS(7))), NF('ragnierVenu')),
       [setf('ragnierVenu'), spawn('ragnier'), toast("Des hommes descendent la berge vers le gué avec des planches sur l'épaule : <b>les passeurs de Grève-Basse</b>, Ragnier en tête.", 5000)]),
]
GLAS_EVENTS = {str(n): copy.deepcopy(TICK) for n in range(1, 46)}

ONREVEAL = {
    'tour': [IF(GASPARD_AMI, [spawn('gaspard'), toast("Des flèches partent du haut de la Tour. <b>La Garde de Gaspard tient la porte.</b>", 4500)],
                [IF(F('gardeCouchee'), [toast("Devant la porte enfoncée de la Tour, deux gardes noyés gisent dans la neige, couchés sur leurs piques. Ils ne se relèveront pas.", 5000)],
                    [wave('tour'), toast("La porte de la Tour est enfoncée. <b>Les morts de l'ancienne Garde l'ont reprise</b> : il faudra passer à travers eux pour monter au fanal.", 5000)])])],
    'camp': [IF(AUBRIN_ICI, [spawn('aubrin')])],
    'pont': [IF(BARON_ALLIE, [spawn('baron'), toast("Trente hommes aux couleurs de Merlange tiennent la chaussée du pont. <b>Le baron est venu.</b>", 4500)])],
    'gue': [IF(ALL(MEM('acte1.seleneRagnier'), NF('ragnierVenu')), [setf('ragnierVenu'), spawn('ragnier'), toast("Sur le gué gelé, un homme pose déjà des planches. <b>Ragnier est venu le premier.</b>", 4500)])],
    'riveEst': [toast("Des yeux jaunes entre les chênes : <b>la meute de la tanière</b> a passé la glace.", 4000)],
    'grandBras': [toast("Sous le pont, sur la glace, des enfants sont debout. Ils ne bougent pas. Parmi eux, une petite fille au bonnet brodé, et un garçon avec une écharpe verte.", 6000)],
}
def loup_mort():
    return [IF(ALL({'type': 'noEnemiesAt', 'place': 'riveEst'}, NF('loupsMorts')), [setf('loupsMorts'), qdone('loups'), rem('acte1.loupsRiveEst'),
               toast("La meute ne reviendra pas sur cette rive. <i>Le poste de la Garde est libre.</i>", 4000)])]
def garde_mort():
    return [IF({'type': 'noEnemiesAt', 'place': 'tour'}, [toast("La porte de la Tour est libre. Le fanal est en haut.", 3500)])]
ONDEFEAT = {'loup1': loup_mort(), 'loup2': loup_mort(), 'loup3': loup_mort(), 'gardeN1': garde_mort(), 'gardeN2': garde_mort()}

QUESTS = {
    'dette': {'title': 'Régler la dette de la Lente', 'hint': "Arriver au milieu du pont avant Lise, avec ce qui est dû.", 'target': 'pont'},
    'os': {'title': "Les restes d'Aldegonde", 'hint': 'Sous le pommier de la Combe.', 'target': 'verger'},
    'lanterne': {'title': 'La lanterne de Josse', 'hint': "La prendre au Gardien, la faire reforger par Mathilde, l'allumer au fanal.", 'target': 'forge'},
    'josse': {'title': 'Rendre son nom au Gardien', 'hint': 'Le premier nom du registre.', 'target': 'pont'},
    'mots': {'title': 'Les mots justes', 'hint': 'Ce que la pierre de la Source disait vraiment.', 'target': 'pont'},
    'recrue': {'title': 'Le gamin de la Garde', 'hint': 'Mathieu, blessé en haut de la Tour.', 'target': 'tour'},
    'dimes': {'title': 'Les noms des dîmes', 'hint': 'Appeler Aélis et Colin par leur nom.', 'target': 'grandBras'},
    'loups': {'title': "La meute de l'autre rive", 'hint': 'Les loups de la tanière ont passé la glace.', 'target': 'riveEst'},
}

MINORS = [
    {'id': 'traineau', 'name': 'Traîneau renversé', 'icon': 'eye', 'terrains': ['snow', 'plains', 'burned'], 'desc': 'Un traîneau de bois couché dans la neige, les brancards en l\'air.',
     'activities': [act('fouillerTraineau', 'agilite', 'Fouiller le traîneau', 'Agilité : herbes de soin ; échec : −1 PV.', [test('agilite', 'normal', 'Fouiller le traîneau',
         [give('herbes')], [dmg(1), toast("Le brancard gelé se détend d'un coup et vous cueille à la hanche : <b>−1 PV</b>.")])])]},
    {'id': 'feuPasseurs', 'name': 'Feu de passeurs', 'icon': 'camp', 'terrains': ['forest', 'snow'], 'desc': 'Les braises d\'un feu de passeurs, encore tièdes sous la cendre.',
     'activities': [act('braises', 'heart', 'Souffler sur les braises', 'Héros présents : +1 PV.', [heal(1, 'here'), toast("Une minute de chaleur volée à la nuit : <b>+1 PV</b>.")])]},
    {'id': 'fissure', 'name': 'Fissure qui chante', 'icon': 'bell', 'terrains': ['ice'], 'desc': 'Une longue fissure dans la glace, qui chante quand le vent passe dessus.',
     'activities': [act('fissureChante', 'volonte', 'Écouter la fissure', 'Volonté : +1 boost ; échec : +1 glas.', [test('volonte', 'normal', 'Écouter la fissure',
         [boost(1), toast("Elle chante l'air d'Aldegonde, à l'envers. Vous ne savez pas pourquoi ça vous donne du courage : <b>+1 boost</b>.")],
         [glas(1), toast("Vous restez là trop longtemps, à écouter : <b>+1 glas</b>.")])])]},
    {'id': 'corbeaux', 'name': 'Corbeaux sur un pieu', 'icon': 'eye', 'terrains': ['forest', 'ruins', 'snow'], 'desc': 'Trois corbeaux sur un pieu de clôture, qui regardent tous dans la même direction.',
     'activities': [act('suivreCorbeaux', 'intelligence', 'Regarder où regardent les corbeaux', 'Intelligence : révèle le lieu le plus proche ; échec : −1 boost.', [test('intelligence', 'normal', 'Suivre le regard des corbeaux',
         [{'type': 'revealNearestPlace'}], [boost(-1), toast("Les corbeaux s'envolent. Vous avez froid aux yeux : <b>−1 boost</b>.")])])]},
]

INTRO = [
    {'title': "L'année d'attente", 'image': 'assets/bg/painting3.jpg', 'text':
     "Toute une année, la Lente n'a rien fait. Elle est restée dans son lit, polie, tranquille. Au printemps, elle est montée juste ce qu'il fallait pour arroser les prés. En été, elle a coulé. "
     "On a rebâti Grève-Basse sur des pilotis neufs, plus hauts. Les gens ont recommencé à dire que le fleuve, c'est le fleuve.<br><br>"
     "Lise a eu neuf ans. Elle ne dort plus sans lumière, et elle dessine sur tout ce qui lui tombe sous la main, les ardoises, les planches, le dos des registres de sa grand-mère, toujours le même dessin : "
     "un arbre tordu, des pommes rouges en plein hiver, et sous l'arbre, une dame couchée.<br><br>"
     "Hersende a sorti du coffre sa robe de noces. Le soir, à la chandelle, elle l'a reprisée à points très fins. Elle n'a dit à personne pourquoi. Tout le monde le savait."},
    {'title': 'La Garde du Guet', 'image': 'assets/bg/painting3.jpg', 'cond': GASPARD_AMI, 'text':
     "Gaspard a relevé la Garde du Guet. Il n'en restait rien, alors il l'a refaite : trois gamins de Grève-Basse que Ragnier lui a envoyés, deux arcs, et une cloche à vache pendue au sommet de la Tour pour donner l'alarme. "
     "Le fanal n'a pas manqué un soir.<br><br>Gaspard dit qu'à force de nourrir un feu toute une année, on finit par se demander ce qu'il mange. Il ne dit pas à qui il pose la question."},
    {'title': 'La Tour du Guet', 'image': 'assets/bg/painting3.jpg', 'cond': NOT(GASPARD_AMI), 'text':
     "Personne n'a relevé la Garde du Guet. Le baron a payé deux hommes de Merlange pour monter chaque soir nourrir le fanal ; l'un a déserté à la Saint-Jean, l'autre boit. "
     "Le fanal a tenu, à peu près. Gaspard est parti du côté de Merlange et personne au hameau ne prononce plus son nom.<br><br>"
     "Ce soir, de la Tour, on n'entend plus personne. On voit seulement la flamme, tout en haut, qui brûle sans qu'on sache qui la nourrit."},
    {'title': 'Le troisième hiver', 'image': 'assets/bg/painting2.jpg', 'text':
     "La nuit du solstice, la Lente a gelé jusqu'au fond, comme l'hiver d'Aldegonde. On l'a entendue venir des Dents Grises comme un grondement de chariots. Au crépuscule, la cloche a sonné, et elle ne s'est plus arrêtée.<br><br>"
     "Lise s'est levée, les yeux ouverts, et elle est sortie. Hersende est sortie avec elle, en robe de noces, et ne l'a pas retenue. Elles vont vers le pont par le long chemin. "
     "Sur le pont, une femme aux cheveux de braise attend. Sous le pont, sur la glace, des enfants sont debout. Ils attendent aussi.<br><br>"
     "<b>Arrivez au milieu du pont avant Lise, avec ce qu'il faut pour régler la dette.</b> Depuis deux ans, vous avez noté un nom, des mots gravés, un arbre : ressortez vos notes. "
     "Vous connaissez chaque case de Vieille-Ronce. <b>Retournez les tuiles du Prologue côté hiver</b> : rien n'est plus pareil."},
    {'title': 'Le sac de Brann', 'image': 'assets/bg/painting3.jpg', 'cond': ALL(PARTY('brann'), HAS('silexPierrefeu')), 'text':
     "Brann porte depuis Pierrefeu un sac de silex noirs qu'il n'a jamais ouvert. Sa mère a resserré la courroie sur son épaule avant qu'il parte, comme quand il était petit. Il ne l'a pas desserrée depuis."},
]

VICTORY = {'title': 'Fin de l\'Acte I', 'image': 'assets/bg/painting4.jpg', 'text':
    "Et pourtant.<br><br>Trois nuits plus tard, à la fenêtre de l'auberge, l'un de vous ne dormait pas. La lune éclairait le fleuve gelé, le pont, la Tour et sa flamme. Tout était calme. "
    "Alors, de très loin, de très profond sous la glace, une cloche a sonné. Un seul coup. Puis rien.<br><br>"
    "Au matin, en beurrant son pain, comme on parle du temps : « La Dame n'a jamais eu de cloche. » Personne n'a répondu.<br><br>"
    "À l'est, de l'autre côté du fleuve, une colonne de fumée montait du Val dans le ciel blanc. Puis une deuxième. Puis une troisième. Personne à Vieille-Ronce ne se souvenait d'avoir jamais vu brûler le Val.<br><br>"
    "<small>Fin de l'Acte I. La campagne se souviendra de la fin que vous avez choisie.</small>"}
DEFEAT = {'title': 'Le troisième appel', 'image': 'assets/bg/painting2.jpg', 'text':
    "La Dame Grise a pris ce qu'elle croyait lui être dû. Hersende ne crie pas. Elle ne crie jamais. Elle reste au bord du pont, en robe de noces, jusqu'au matin, et au matin elle rentre seule.<br><br>"
    "Le marché continue. Le pays sera en paix pour trente hivers, et personne ne vous remerciera.<br><br>"
    "<small>Recommencez. Vous savez maintenant combien de pas il y a de la maison d'Hersende au milieu du pont.</small>"}

# ------------------------------------------------------------------ assemblage
L = {
    'format': 1, 'id': 'etape5', 'title': 'Étape V — Le troisième hiver', 'tutorial': False,
    'season': 'grandgel', 'rules': {'wounds': True},
    'glasBase': {'facile': 32, 'normal': 28, 'difficile': 24}, 'boost': {'start': 2, 'max': 5, 'perRound': 1},
    'hexMap': M['hexMap'], 'tiles': M['tiles'], 'zones': [],
    'places': PLACES, 'cast': CAST, 'items': ITEMS, 'quests': QUESTS,
    'minors': MINORS, 'minorChance': 0.2,
    'intro': INTRO, 'victoryText': VICTORY, 'defeatText': DEFEAT,
    'dialogues': D, 'talk': TALK, 'idleLine': IDLE, 'afterTalk': AFTER,
    'onReveal': ONREVEAL, 'onEnter': {}, 'glasEvents': GLAS_EVENTS, 'onDefeat': ONDEFEAT,
    'terrainRules': TERRAIN_RULES,
    'remember': [{'key': 'acte1.etape5', 'value': 'true'}, {'key': 'acte1.lanterneRendue', 'flag': 'josseNomme'}, {'key': 'acte1.dameSourde', 'flag': 'dameSourde'}],
}
out = os.environ.get('OUT', f'{ROOT}/levels/etape5.json')
# cartes partagées : définition identique à celle des étapes qui les créent (même carte imprimée)
_SH = {**{k: v for k, v in json.load(open(f'{ROOT}/levels/etape1.json'))['items'].items() if k in ('herbes', 'medaillon', 'bonnet')},
       **{k: v for k, v in json.load(open(f'{ROOT}/levels/etape3.json'))['items'].items() if k in ('carnet', 'silexPierrefeu', 'ordreBaron')}}
for _k in _SH:
    if _k in L['items']: L['items'][_k] = copy.deepcopy(_SH[_k])
json.dump(L, open(out, 'w'), ensure_ascii=False, indent=1)
print('écrit', out, os.path.getsize(out))
