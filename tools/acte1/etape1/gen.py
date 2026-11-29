# Générateur de levels/etape1.json (Étape I — Le premier hiver)
import json, copy

ROOT = '/home/user/Boardgame/'
MAP = json.load(open(ROOT + 'levels/maps/etape1.map.json'))
PRO = json.load(open(ROOT + 'levels/prologue.json'))

# ------------------------------------------------------------------ briques
def toast(t, ms=None):
    e = {'type': 'toast', 'text': t}
    if ms: e['ms'] = ms
    return e
def narrate(title, text, image='assets/bg/painting3.jpg'): return {'type': 'narrate', 'title': title, 'text': text, 'image': image}
def setf(f, v=True): return {'type': 'set', 'flag': f, 'value': v}
def give(i, n=1): return {'type': 'give', 'item': i, 'n': n}
def take(i): return {'type': 'take', 'item': i}
def rem(k, v='true'): return {'type': 'remember', 'key': k, 'value': v}
def rep(npc, n): return {'type': 'rep', 'npc': npc, 'n': n}
def boost(n, who='active'): return {'type': 'boost', 'n': n, 'who': who}
def heal(n, who='active'): return {'type': 'heal', 'n': n, 'who': who}
def dmg(n=1, who='active', lethal=False): return {'type': 'damage', 'n': n, 'who': who, 'lethal': lethal}
def IF(c, then, els=None): return {'type': 'if', 'cond': c, 'then': then, 'else': els or []}
def test(stat, diff, label, ok=None, ko=None, mod=0): return {'type': 'test', 'stat': stat, 'diff': diff, 'mod': mod, 'label': label, 'success': ok or [], 'fail': ko or []}
def rnd(ch, then, els=None): return {'type': 'random', 'chance': ch, 'then': then, 'else': els or []}
def qs(q): return {'type': 'questStart', 'quest': q}
def qd(q): return {'type': 'questDone', 'quest': q}
def wave(w): return {'type': 'spawnWave', 'wave': w}
def despawn(c): return {'type': 'despawn', 'cast': c}
def flip(cells, label='côté eau libre'): return {'type': 'flipTile', 'cells': cells, 'terrain': 'water', 'blocked': True, 'label': label}
def glas(n): return {'type': 'glas', 'n': n}
def xp(n, who='all'): return {'type': 'xp', 'n': n, 'who': who}
def counter(k, n=1): return {'type': 'counter', 'key': k, 'n': n}
STOP = {'type': 'stopMove'}

def F(f): return {'type': 'flag', 'flag': f}
def NF(f): return {'type': 'notFlag', 'flag': f}
def HAS(i): return {'type': 'has', 'item': i}
def NHAS(i): return {'type': 'notHas', 'item': i}
def HERO(h): return {'type': 'heroIs', 'hero': h}
def PARTY(h): return {'type': 'inParty', 'hero': h}
def MEM(k): return {'type': 'memory', 'key': k}
def NOT(c): return {'type': 'not', 'cond': c}
def ALL(*cs): return {'type': 'all', 'conds': list(cs)}
def ANY(*cs): return {'type': 'any', 'conds': list(cs)}
def GLAS(n): return {'type': 'glas', 'n': n}
def AT(cast, cell): return {'type': 'walkerAt', 'cast': cast, 'cell': cell}
def LEFT(cast, n): return {'type': 'walkerLeft', 'cast': cast, 'n': n}
def NOENEM(p): return {'type': 'noEnemiesAt', 'place': p}
def PSIZE(n): return {'type': 'partySize', 'n': n}
def ALIVE(c): return {'type': 'alive', 'cast': c}

def ch(t, nxt=None, **kw):
    c = {'t': t, 'next': nxt}
    c.update(kw)
    return c
def ctest(stat, diff, label, ok, ko, se=None, fe=None, mod=0):
    return {'stat': stat, 'diff': diff, 'mod': mod, 'label': label, 'success': ok, 'fail': ko, 'successEffects': se or [], 'failEffects': fe or []}
def node(s, t, nxt=None, **kw):
    n = {'s': s, 't': t, 'next': nxt}
    n.update(kw)
    return n
def V(cond, t): return {'cond': cond, 't': t}

# ------------------------------------------------------------------ Lise : chemin, horaire, position
LISE_PATH = ['6,2', '6,3', '7,3', '7,4', '7,5', '7,6', '7,7', '6,7', '6,6', '6,5']
LISE_T = [1, 4, 7, 10, 13, 16, 19, 21, 23]   # glas à partir duquel elle quitte la case i
LOC = {
    '6,2': ('sur la glace, juste en aval des moulins', 'A-E17'),
    '6,3': ('au milieu du fleuve, à hauteur des marais', 'A-E24'),
    '7,3': ('côté Val, en face de Grève-Basse', 'A-E25'),
    '7,4': ('côté Val, en face des pontons', 'A-E32'),
    '7,5': ('côté Val, juste derrière la Fosse aux Dames', 'A-E39'),
    '7,6': ('côté Val, en aval de la Fosse', 'A-E47'),
    '7,7': ('tout en aval, côté Val, là où la glace part vers Merlange', 'A-E54'),
    '6,7': ('en aval de la Fosse : elle revient vers notre rive', 'A-E53'),
    '6,6': ('elle remonte vers la Fosse, à un pas du bord', 'A-E46'),
    '6,5': ('au bord de la Fosse aux Dames', 'A-E38'),
}
def where(prefix):
    """Effet : dit où est Lise en ce moment (selon sa case), avec le code de la tuile."""
    chain = [toast(f'{prefix}… mais la brume a tout avalé. On ne voit plus rien.', 6000)]
    for cell in reversed(LISE_PATH):
        txt, code = LOC[cell]
        chain = [IF(AT('lise', cell), [toast(f'{prefix} : <b>{txt}</b> (tuile <b>{code}</b>).<br><i>Notez-le.</i>', 8000), setf('liseReperee'), counter('indices')], chain)]
    return IF(F('liseReveillee'), [toast('Lise est déjà avec vous.')], chain)

# l'horaire suit la difficulté : Facile +2 glas de répit, Difficile −1 ; et 2 glas de répit en solo
def DIFF(d): return {'type': 'difficulty', 'level': d}
LISE_OFF = {'facile': 2, 'normal': 0, 'difficile': -1}
lise_cond = ANY(*[c for i, cell in enumerate(LISE_PATH[:-1]) for d, off in LISE_OFF.items() for c in (
    ALL(AT('lise', cell), DIFF(d), GLAS(max(1, LISE_T[i] + off)), PSIZE(2)),
    ALL(AT('lise', cell), DIFF(d), GLAS(max(1, LISE_T[i] + off) + 2)))])

# ------------------------------------------------------------------ objets
items = {
    'herbes': copy.deepcopy(PRO['items']['herbes']),
    'medaillon': copy.deepcopy(PRO['items']['medaillon']),
    'bonnet': {'name': "Bonnet brodé d'un H", 'icon': 'person', 'code': 'O-10', 'type': 'relique', 'art': 'bonnet', 'keep': True,
               'desc': "Un bonnet d'enfant en toile fine, brodé au fil rouge d'une seule lettre : H. Trouvé au calvaire des Noyés.",
               'effect': "Brodé au fil rouge d'un H passé jusqu'au rose. Quelqu'un le reconnaîtra. Conservé."},
    'barque': {'name': 'Barque de Grève-Basse', 'icon': 'map', 'code': 'O-11', 'type': 'equip', 'art': 'barque',
               'desc': "Une barque de passeur, goudronnée, avec sa gaffe. Pour l'eau libre entre les glaces.",
               'effect': "Le groupe traverse l'eau libre (Agilité) et résiste au tourbillon de la Fosse. Rendue en fin d'étape."},
    'brindille': {'name': 'Brindille', 'icon': 'person', 'code': 'O-12', 'type': 'quete', 'art': 'brindille',
                  'desc': "La poupée de chiffon de Lise. Elle dort avec, d'habitude.",
                  'effect': "Mettez-la dans les mains de Lise endormie : elle se réveille, sans jet de dés."},
    'crampons': {'name': 'Crampons du meunier', 'icon': 'shield', 'code': 'O-13', 'type': 'equip', 'art': 'crampons',
                 'desc': "Deux paires de crampons de fer, à lacer sur les bottes.",
                 'effect': "Tant que le groupe les possède : plus aucun test d'Agilité pour marcher sur la glace."},
    'harpon': {'name': 'Harpon de Grève-Basse', 'icon': 'attack', 'code': 'O-14', 'type': 'equip', 'art': 'harpon',
               'desc': "Un harpon de passeur, la pointe en os de silure.",
               'effect': "Le héros qui prend la carte : +1 dégât jusqu'à la fin de l'étape. « Visez les yeux, il n'a que ça de mou. »"},
    'graisse': {'name': "Graisse de loup d'hiver", 'icon': 'flask', 'code': 'O-15', 'type': 'quete', 'art': 'graisse',
                'desc': "Un pot de graisse prélevée sur un loup d'hiver de la clairière.",
                'effect': "Pour le rebouteux : il en fera un cataplasme contre le froid."},
    'cataplasme': {'name': 'Cataplasme du rebouteux', 'icon': 'herb', 'code': 'O-16', 'type': 'equip', 'art': 'cataplasme',
                   'desc': "Moutarde, suif et graisse de loup. Ça sent le loup jusqu'au printemps.",
                   'effect': "Tant que le groupe le possède : le froid de la glace ne coûte plus de boost."},
    'ordre': {'name': 'Ordre de patrouille', 'icon': 'scroll', 'code': 'O-17', 'type': 'quete', 'art': 'ordre',
              'desc': "Un ordre scellé aux armes de Merlange, trouvé au bivouac de la patrouille.",
              'effect': "« Ramener l'enfant au château. Vivante. Sans témoins. » Montré au sergent Hamelin, il rend le refus plus facile."},
}
for k in ('herbes', 'medaillon'):
    pass

# ------------------------------------------------------------------ lieux
P = {k: v for k, v in MAP['places'].items()}
def place(pid, teaser, desc, acts, poi=None, start=False):
    p = {'id': pid, 'name': P[pid]['name'], 'terrain': P[pid]['terrain'], 'cell': P[pid]['cell'], 'teaser': teaser, 'desc': desc, 'activities': acts}
    if poi: p['poi'] = poi
    if start: p['start'] = True
    return p
def act(aid, icon, label, desc, effects, once=False, cond=None, need=None, hideIf=None, blocked=False):
    a = {'id': aid, 'icon': icon, 'label': label, 'desc': desc, 'once': once, 'effects': effects}
    if cond: a['cond'] = cond
    if need: a['need'] = need
    if hideIf: a['hideIf'] = hideIf
    if blocked: a['blockedByEnemies'] = True
    return a

places = [
    place('berge', "La berge sous Vieille-Ronce, blanche jusqu'au fleuve.",
          "Des traces de pieds nus descendent la pente et s'arrêtent là où la neige devient glace. Hersende se tient au bord, nu-pieds.",
          [act('cailloux', 'eye', 'Examiner les cailloux de l\'oreiller', 'Intelligence : d\'où viennent ces galets ?',
               [test('intelligence', 'normal', 'Lire les galets', [
                   toast("Noirs, lisses comme des œufs, polis par un courant qui ne s'arrête jamais. Ça ne vient pas d'une berge : ça vient du fond d'un tourbillon. Il n'y en a qu'un sur la Lente qui ne gèle pas : <b>la Fosse aux Dames</b>, en aval, au milieu du fleuve.", 8000),
                   setf('fosseConnue'), {'type': 'revealPlace', 'place': 'fosse'}],
                   [toast('Des cailloux de rivière. Vous les retournez dans vos doigts gelés sans rien en tirer. Hersende vous regarde faire.', 5000), boost(-1)])],
               cond=NF('fosseConnue')),
           act('traces', 'eye', 'Suivre les traces de pieds nus', 'Où sont-elles allées ?',
               [toast("Les traces descendent la berge et s'arrêtent net sur la glace, en aval des moulins. Plus loin, plus rien : comme si elle ne pesait rien. Elle a quatre bonnes heures d'avance.", 7000),
                where('Le premier soleil fait briller la glace. Au loin, une petite tache claire')], once=True)],
          poi={'icon': 'eye', 'label': 'Traces'}, start=True),
    place('moulins', "Des roues à aubes prises dans la glace.",
          "La grande roue est prise par la glace. Le meunier l'attaque à la hache en pleurant de rage.",
          [act('roue', 'force', 'Aider le meunier à libérer la roue', 'Force : réussite = le meunier parle, et vous prête ses crampons. Échec : −1 PV.',
               [IF(HERO('brann'),
                   [test('force', 'facile', 'Fendre la glace de la roue', [setf('meunierAide'), setf('brannFend'), qd('meunier'),
                       toast("Brann cherche la ligne de faille, frappe trois fois au même endroit, et la glace s'ouvre comme une bûche. La roue grince et se remet à tourner. Le meunier, assis dans la neige, vous tend <b>deux paires de crampons</b>. Il veut bien parler, maintenant.", 8000), give('crampons')],
                       [dmg(1), toast('La hache rebondit sur la glace et vous ouvre la paume : <b>−1 PV</b>.')])],
                   [test('force', 'normal', 'Libérer la roue', [setf('meunierAide'), qd('meunier'),
                       toast("La roue grince, hésite, et se remet à tourner. Le meunier s'assoit dans la neige, essoufflé, et vous tend <b>deux paires de crampons</b>. Il veut bien parler, maintenant.", 8000), give('crampons')],
                       [dmg(1), toast('La hache rebondit sur la glace et vous ouvre la paume : <b>−1 PV</b>. Le meunier crache par terre.')])])],
               hideIf=F('meunierAide')),
           act('toit', 'eye', 'Monter sur le toit du moulin', 'Agilité : voir loin sur le fleuve. Échec : −1 PV.',
               [test('agilite', 'normal', 'Grimper sur le toit gelé', [where('Du haut du toit, vous la voyez')],
                     [dmg(1), toast('Les bardeaux gelés cèdent sous vos pieds : vous glissez jusqu\'à la neige. <b>−1 PV</b>.')])])],
          poi={'icon': 'force', 'label': 'Roue'}),
    place('foretBerge', "Une forêt de chênes noirs, serrée contre la berge.",
          "Un raccourci entre la berge et la clairière. Des traces de pattes partout, énormes.",
          [act('pattes', 'eye', 'Lire les traces de pattes', 'Intelligence : que s\'est-il passé ici ?',
               [test('intelligence', 'normal', 'Lire les traces', [boost(1),
                   toast("Des traces de loups, énormes, tout autour de celles d'une enfant, en cercle. Comme une escorte. Puis les petits pas partent vers la glace, et les loups font demi-tour vers la <b>clairière</b>, au nord-ouest. Ils ne l'ont pas touchée. <b>+1 boost</b>.", 8000)],
                   [toast('Des pattes, des pattes, et encore des pattes. Vous tournez en rond.')])], once=True),
           act('source', 'herb', 'Casser la glace de la source', 'Force facile : de l\'eau qui ne gèle pas (+2 PV). Échec : −1 PV.',
               [test('force', 'facile', 'Briser la glace', [heal(2, 'here'), toast('Sous la glace, une eau qui fume. Elle a un goût de fer et vous remet du sang dans les doigts : <b>+2 PV</b>.')],
                     [dmg(1), toast('La glace tient bon, votre poignet moins : <b>−1 PV</b>.')])], once=True)],
          poi={'icon': 'eye', 'label': 'Traces'}),
    place('clairiere', "Une clairière blanche où rien ne bouge.",
          "La tanière des loups d'hiver. Des os rongés sous la neige, et une odeur de bête.",
          [act('graisse', 'flask', 'Prélever la graisse d\'un loup', 'Pour le cataplasme du rebouteux.',
               [give('graisse'), toast('Ce n\'est pas un travail propre. Vous en avez jusqu\'aux coudes, mais le pot est plein.')], once=True, cond=F('loupsMorts'), need='que les loups soient morts'),
           act('taniere', 'bag', 'Fouiller la tanière', 'Agilité : ce que les loups ont traîné ici. Échec : −1 PV.',
               [test('agilite', 'normal', 'Fouiller la tanière', [give('herbes'), toast('Sous les os, une besace de colporteur. Des herbes séchées, encore bonnes.')],
                     [dmg(1), toast('Un os pointu sous la neige vous entaille la main : <b>−1 PV</b>.')])], once=True, cond=F('loupsMorts'), need='que les loups soient morts')],
          poi={'icon': 'skull', 'label': 'Tanière'}),
    place('calvaire', "Une croix noire sur une butte, au-dessus du fleuve.",
          "Le calvaire des Noyés : une croix de bois noir où l'on accroche ce que la Lente rend. Des dizaines de vêtements, raidis par le gel.",
          [act('inscription', 'scroll', 'Lire l\'inscription à demi effacée', 'Intelligence facile.',
               [IF(HERO('ysolde'),
                   [toast("« Ce que la Lente rend, qu'on le pende ici, à la garde de la Dame. » Ysolde gratte la neige au pied de la croix. Le socle n'est pas du même âge : une pierre bien plus vieille, comme celle de l'autel de la chapelle. Une dame et de l'eau, gravées, puis martelées. Quelqu'un a voulu qu'on oublie.", 9000), boost(1)],
                   [test('intelligence', 'facile', 'Déchiffrer l\'inscription', [toast("« Ce que la Lente rend, qu'on le pende ici, à la garde de la Dame. » On accroche ici ce qu'on repêche.", 7000)],
                         [toast('Le gel a mangé les lettres. Vous ne lisez que « Dame ».')])])], once=True),
           act('vetements', 'eye', 'Examiner les vêtements des noyés', 'Ce que la Lente a rendu.',
               [setf('bonnetVu'), toast("Des chemises, des tabliers, des chausses, des bonnets, raidis par le gel. Entre une <b>écharpe verte</b> mangée par les mites et un tablier d'homme, il y a un <b>bonnet d'enfant</b> en toile fine, brodé au fil rouge d'une seule lettre : un <b>H</b>. Le fil a passé jusqu'au rose.", 9000)], once=True),
           act('bonnet', 'person', 'Décrocher le bonnet brodé d\'un H', 'Le prendre avec vous.',
               [give('bonnet'), setf('bonnetPris'), rem('acte1.bonnetAelis'),
                IF(PARTY('ysolde'), [toast("Ysolde le décroche sans savoir pourquoi, le plie et le met dans sa besace. <i>Ce bonnet n'a pas été pendu là par hasard.</i>", 6000)],
                   [toast("Vous le décrochez, le pliez, et le rangez. <i>Ce bonnet n'a pas été pendu là par hasard.</i>", 6000)])], once=True, cond=F('bonnetVu')),
           act('scruter', 'eye', 'Scruter le fleuve depuis la butte', 'Intelligence : retrouver Lise sur la glace.',
               [test('intelligence', 'normal', 'Scruter la glace', [where('Depuis la butte, vous la voyez')],
                     [toast('La brume monte du fleuve en nappes. Vous ne voyez que du blanc.')])]),
           act('prier', 'cross', 'Se recueillir au pied de la croix', 'Volonté : réussite = +1 boost pour les héros présents ; échec : −1 boost.',
               [test('volonte', 'normal', 'Se recueillir', [boost(1, 'here'), toast('Le vent tombe. Pendant un instant, les vêtements cessent de cliqueter. <b>+1 boost</b> pour les héros présents.')],
                     [boost(-1), toast("Sous la glace, très loin, une cloche sonne une seule fois. Vous n'arrivez plus à penser à autre chose. <b>−1 boost</b>.")])], once=True)],
          poi={'icon': 'cross', 'label': 'Calvaire'}),
    place('rebouteux', "Une cabane basse, de la fumée qui sent la camomille.",
          "La cabane du rebouteux, au fond du bois. Ça sent le suif, la camomille, et quelque chose de pire.",
          [act('soins', 'heart', 'Se faire remettre les os', 'Héros présents : +3 PV.', [heal(3, 'here'), toast('Il vous tâte, vous tord, vous fait crier, et ça va mieux : <b>+3 PV</b>.')], once=True),
           act('herbesR', 'herb', 'Acheter des herbes', 'Volonté facile : il n\'en donne pas à tout le monde.',
               [test('volonte', 'facile', 'Marchander', [give('herbes')], [toast('« Revenez quand vous aurez de quoi payer. Ou du respect. »')])], once=True),
           act('cataplasme', 'herb', 'Faire préparer le cataplasme', 'Contre le froid de la glace.',
               [take('graisse'), give('cataplasme'), qd('cataplasme'), toast("« Frottez-vous-en la poitrine et les pieds. Vous allez sentir le loup jusqu'au printemps. » <i>Le froid de la glace ne vous coûtera plus rien.</i>", 7000)],
               once=True, cond=HAS('graisse'), need="de la graisse de loup d'hiver")],
          poi={'icon': 'herb', 'label': 'Rebouteux'}),
    place('greve', "Des maisons sur pilotis, des barques retournées sous la neige.",
          "Grève-Basse, le village des passeurs, bâti sur l'eau. Une odeur de poisson et de goudron si forte qu'elle tient chaud.",
          [act('feu', 'camp', 'Se réchauffer au feu des passeurs', 'Héros présents : PV max et +1 boost.', [{'type': 'restHere'}, toast('Une soupe de poisson brûlante, un coin de banc, personne ne pose de question.')], once=True),
           act('gamins', 'person', 'Faire parler les gamins du village', 'Volonté facile : les enfants voient tout.',
               [test('volonte', 'facile', 'Amadouer les gamins', [where('« Elle marche comme les morts des Joncs ! » La petite')],
                     [toast('Les gamins s\'enfuient en riant sous les pilotis. Vous avez l\'air d\'un soldat du baron.')])])],
          poi={'icon': 'camp', 'label': 'Village'}),
    place('pontons', "Des pontons de bois noir qui s'avancent dans les glaces.",
          "Les pontons de Grève-Basse : des barques tirées sur la glace, des gaffes, des filets gelés. D'ici, on voit loin sur la Lente.",
          [act('chenal', 'map', 'Descendre la Lente en barque', 'Agilité : mener la barque entre les glaces jusqu\'à la Fosse. Échec : −1 PV.',
               [test('agilite', 'normal', 'Mener la barque', [toast('La barque file entre les glaçons, et la Fosse vient à vous.'), {'type': 'moveHero', 'place': 'fosse', 'who': 'here'}],
                     [dmg(1, 'here'), toast('La barque heurte un glaçon et vous jette contre le plat-bord : <b>−1 PV</b>. Vous restez à quai.')])],
               cond=HAS('barque'), need='une barque')],
          poi={'icon': 'map', 'label': 'Pontons'}),
    place('joncs', "Des roseaux gelés debout, qui cliquettent au vent.",
          "Les marais des Joncs. L'eau y est noire et tiède, d'une tiédeur de chose vivante. Des morts y sont debout jusqu'à la taille.",
          [act('observer', 'eye', 'Observer les noyés', 'Intelligence facile : que regardent-ils ?',
               [test('intelligence', 'facile', 'Observer les morts', [toast('Ils ne vous regardent pas. Ils sont debout dans l\'eau jusqu\'à la taille, immobiles, et ils ont tous le visage tourné du même côté : vers l\'aval. <b>Vers la Fosse.</b>', 7000)],
                     [toast('Vous ne pouvez pas soutenir leur regard plus d\'un instant.')])], once=True),
           act('roseaux', 'glow', 'Brûler les roseaux', 'Ysolde : la flamme pour y voir. Héros présents : +1 boost.',
               [boost(1, 'here'), toast('Ysolde souffle dans sa paume. Les roseaux gelés flambent d\'un coup, et pendant un instant on y voit, et on a chaud. <b>+1 boost</b>.')], once=True, cond=HERO('ysolde')),
           act('poches', 'bag', 'Fouiller ce que portaient les morts', 'Agilité facile.',
               [test('agilite', 'facile', 'Fouiller les noyés', [give('herbes'), toast('Une bourse de cuir pourri, un couteau, et des herbes enveloppées dans de la cire, intactes.')],
                     [toast('Rien que de la vase et des anneaux de cheveux.')])], once=True, cond=F('noyesJoncs'), need='que les morts soient couchés')],
          poi={'icon': 'skull', 'label': 'Joncs'}),
    place('ragnier', "Une maison qui penche sur ses pilotis.",
          "La maison de Ragnier, le chef des passeurs. Des filets, une lampe à huile de poisson, et une barque amarrée sous le plancher.",
          [], poi={'icon': 'person', 'label': 'Ragnier'}),
    place('fosse', "Au milieu du fleuve, une eau noire qui tourne.",
          "La Fosse aux Dames : un tourbillon large comme une place de marché, que la glace ne prend jamais. L'eau tourne lentement, sans bruit, avec une patience horrible.",
          [act('sonder', 'eye', 'Regarder au fond de l\'eau noire', 'Volonté : ce qui dort là-dessous. Réussite : +1 boost ; échec : −1 boost.',
               [test('volonte', 'normal', 'Soutenir le regard de la Fosse', [boost(1), toast('Quelque chose de très grand bouge au fond, se retourne, et se rendort. Vous savez à quoi vous attendre. <b>+1 boost</b>.')],
                     [boost(-1), toast("L'eau vous regarde. Vous reculez sans l'avoir décidé. <b>−1 boost</b>.")])], once=True)],
          poi={'icon': 'eye', 'label': 'Fosse'}),
    place('tourbiere', "Une fumée basse au fond de la tourbière.",
          "Le bivouac de la patrouille du baron : un feu couvert, des couvertures aux couleurs de Merlange, bleu et gris.",
          [act('bivouac', 'scroll', 'Fouiller le bivouac de la patrouille', 'Agilité (facile pour Sélène). Échec : on vous voit filer (−1 boost).',
               [IF(HERO('selene'),
                   [test('agilite', 'facile', 'Fouiller le bivouac', [give('ordre'), qd('ordre'), toast("Dans une sacoche de cuir, un ordre scellé aux armes de Merlange : <b>« Ramener l'enfant au château. Vivante. Sans témoins. »</b>", 8000)],
                         [boost(-1), rep('baron', -1), toast('Un soldat de garde vous voit filer entre les tourbes. Il ne vous suit pas, mais il racontera. <b>−1 boost</b>.')])],
                   [test('agilite', 'normal', 'Fouiller le bivouac', [give('ordre'), qd('ordre'), toast("Dans une sacoche de cuir, un ordre scellé aux armes de Merlange : <b>« Ramener l'enfant au château. Vivante. Sans témoins. »</b>", 8000)],
                         [boost(-1), rep('baron', -1), toast('Un soldat de garde vous voit filer entre les tourbes. Il ne vous suit pas, mais il racontera. <b>−1 boost</b>.')])])],
               hideIf=ANY(HAS('ordre'), F('decisionHamelin')))],
          poi={'icon': 'scroll', 'label': 'Bivouac'}),
    place('route', "Une route blanche, des charrettes arrêtées.",
          "La route des réfugiés. Des gens du Val, qui ont passé la Lente sur la glace, par l'est, là où personne ne passe.",
          [act('partager', 'herb', 'Donner des herbes aux réfugiés', 'Une carte Herbes de soin contre leur gratitude (+10 XP pour le groupe).',
               [take('herbes'), xp(10), toast("La femme met les herbes sous la langue de l'enfant qu'elle porte. Elle ne dit pas merci. Elle vous regarde partir. <b>+10 XP</b> pour le groupe.", 6000)],
               once=True, cond=HAS('herbes'), need='des herbes de soin')],
          poi={'icon': 'person', 'label': 'Réfugiés'}),
]
QUEST_ACT = {}

# ------------------------------------------------------------------ personnages
NPC = {'base': '#d4a84a', 'team': 'npc'}
EN = {'color': '#8a1c1c', 'base': '#6a1616', 'team': 'enemy'}
cast = [
    dict(id='hersende', name='Hersende', kind='oldwoman', color='#8a8f99', place='berge', role='Grand-mère de Lise', figurine='Vieille femme', **NPC),
    dict(id='lise', name='Lise', kind='child', color='#c9a45c', place='fosse', role='Elle marche en dormant', figurine='Enfant', **NPC,
         walk={'path': ';'.join(LISE_PATH), 'steps': 1, 'hidden': True, 'cond': lise_cond,
               'onStep': [counter('pasLise'),
                          IF(ALL(LEFT('lise', 3), NF('noyesFosse')), [setf('noyesFosse'), wave('noyesFosse'),
                             toast("Des noyés sortent de la Fosse aux Dames, un à un, et se tiennent en cercle sur la glace. Ils attendent quelqu'un.", 6000)])],
               'onArrive': [setf('liseAuBord'), {'type': 'bell'},
                            narrate('Au bord de la Fosse', "Lise est arrivée au bord de la Fosse aux Dames. Pieds nus, en chemise, les yeux ouverts. La glace sous ses pieds est fine comme du verre.<br><br>Autour d'elle, les noyés lui font de la place. Ils inclinent la tête, comme on le fait à l'église quand passe la bannière.<br><br><b>Au prochain glas, la Lente la prend.</b> Il reste un tour pour l'atteindre et la réveiller.", 'assets/bg/painting2.jpg')]}),
    dict(id='meunier', name='Le meunier', kind='npc', color='#9a8a6a', place='moulins', role='Meunier des moulins à eau', figurine='Vieil homme', **NPC),
    dict(id='gonthier', name='Gonthier', kind='hunter', color='#7a6a4a', place='rebouteux', role='Le rebouteux', figurine='Chasseur', **NPC),
    dict(id='bertille', name='Bertille', kind='npc', color='#a07a5a', place='greve', role='Passeuse, mère de cinq', figurine='Matrone', **NPC),
    dict(id='mahaut', name='Mahaut', kind='npc', color='#6a7a8a', place='pontons', role='Guetteuse des pontons', figurine='Villageois', **NPC),
    dict(id='ragnier', name='Ragnier', kind='ferryman', color='#5a6a6a', place='ragnier', role='Chef des passeurs de Grève-Basse', figurine='Passeur', **NPC),
    dict(id='refugie', name='Le vieux du Val', kind='npc', color='#8a7a6a', place='route', role='Réfugié du Val', figurine='Villageois', **NPC),
    dict(id='hamelin', name='Sergent Hamelin', kind='soldier', color='#5a6a8a', place='tourbiere', role='Sergent du baron, en patrouille', figurine='Sergent', **NPC,
         walk={'path': '0,6;1,6;2,6;3,6;3,5;3,4;4,4;4,5;5,5', 'steps': 1, 'cond': GLAS(4)}),
    dict(id='hamelinFosse', name='Sergent Hamelin', kind='soldier', color='#5a6a8a', place='fosse', spawnOn='hamelinArrive', role='Sergent du baron', figurine='Sergent', **NPC),
    # le baron n'apparaît pas : entrée de réputation seulement (rep baron)
    dict(id='baron', name='Baron Guérin de Merlange', kind='noble', color='#3a3a5a', place='route', spawnOn='jamais', role='Seigneur du Bas-Pays (absent)', figurine='Noble', **NPC),
    # ennemis
    dict(id='loupF', name="Loup d'hiver", kind='fox', place='foretBerge', hp=3, atk=50, def_=5, minParty=2, figurine='Loup', **EN,
         desc="Plus grand, plus maigre que les loups de Gaspard, gris comme la neige sale. Il ne hurle pas."),
    dict(id='loup1', name="Loup d'hiver", kind='fox', place='clairiere', hp=3, atk=50, def_=5, figurine='Loup', **EN,
         desc="Les loups d'hiver de la clairière. Ils ont escorté l'enfant jusqu'à la glace sans la toucher. Vous, ils vous toucheront."),
    dict(id='loup2', name="Loup d'hiver", kind='fox', place='clairiere', hp=3, atk=50, def_=5, minParty=3, figurine='Loup', **EN,
         desc="Les loups d'hiver de la clairière. Ils ont escorté l'enfant jusqu'à la glace sans la toucher. Vous, ils vous toucheront."),
    dict(id='noyeJ1', name='Noyé des Joncs', kind='drowned', place='joncs', hp=3, atk=45, def_=5, undead=True, figurine='Mort-vivant', **EN,
         desc="Un mort debout dans l'eau des Joncs, le visage tourné vers l'aval. Il frappe, puis il tire vers le fond."),
    dict(id='noyeJ2', name='Noyé des Joncs', kind='drowned', place='joncs', hp=3, atk=45, def_=5, undead=True, minParty=2, figurine='Mort-vivant', **EN,
         desc="Un mort debout dans l'eau des Joncs, le visage tourné vers l'aval. Il frappe, puis il tire vers le fond."),
    dict(id='noyeF1', name='Noyé de la Fosse', kind='drowned', place='fosse', spawnOn='noyesFosse', hp=3, atk=50, def_=5, undead=True, figurine='Mort-vivant', **EN,
         desc="Ils sont sortis de la Fosse pour faire cercle autour de l'enfant. Ils s'écartent devant elle. Pas devant vous."),
    dict(id='noyeF2', name='Noyé de la Fosse', kind='drowned', place='fosse', spawnOn='noyesFosse', hp=3, atk=50, def_=5, undead=True, minParty=3, figurine='Mort-vivant', **EN,
         desc="Ils sont sortis de la Fosse pour faire cercle autour de l'enfant. Ils s'écartent devant elle. Pas devant vous."),
    dict(id='silure', name='Le Vieux Silure', kind='silure', color='#b01e1e', base='#3a0808', team='boss', place='fosse', spawnOn='silure', hp=8, atk=55, def_=15, figurine='Grande bête',
         desc="Un poisson-chat de la taille d'une barque : une tête plate et grise, des barbillons longs comme des fouets, une gueule sans dents où un homme tiendrait debout. Il vit dans la Fosse depuis toujours. Il mange ce que la Dame lui laisse."),
    dict(id='soldat1', name='Soldat de Merlange', kind='soldier', place='fosse', spawnOn='combatHamelin', hp=3, atk=50, def_=10, figurine='Soldat', **EN,
         desc="Bleu et gris, l'arbalète à l'épaule. Il obéit au sergent, et le sergent obéit au baron."),
    dict(id='soldat2', name='Soldat de Merlange', kind='soldier', place='fosse', spawnOn='combatHamelin', hp=3, atk=50, def_=10, minParty=2, figurine='Soldat', **EN,
         desc="Bleu et gris, l'arbalète à l'épaule. Il obéit au sergent, et le sergent obéit au baron."),
    dict(id='hamelinCombat', name='Sergent Hamelin', kind='soldier', place='fosse', spawnOn='combatHamelin', hp=4, atk=50, def_=15, figurine='Sergent', **EN,
         desc="Un visage de bois et une armure entretenue. Il se bat comme il parle : sec, sans un geste de trop. Il ne se battra pas jusqu'à la mort pour un ordre. Jusqu'au sang, oui."),
]
for c in cast:
    if 'def_' in c: c['def'] = c.pop('def_')

# ------------------------------------------------------------------ dialogues
D = {}

# --- Hersende (long, ramifié)
D['hersende'] = {
 'scene': "Sur la berge, sous Vieille-Ronce, Hersende se tient au bord de la glace, toujours nu-pieds. Les traces de la petite descendent la pente devant elle et s'arrêtent là où la neige devient glace. Elle ne les suit pas. Dans son tablier, elle serre les cailloux qui étaient sur l'oreiller.",
 'start': 'a',
 'nodes': {
  'a': node('hersende', "Vous êtes encore là. Les traces vont à l'eau. Vous avez des yeux.", 'menu',
            variants=[V(F('hersendeVue'), 'Quoi, encore ?'),
                      V(HERO('brann'), "Vous, le grand. Vous avez une mère ? Elle sait où vous êtes, ce matin ?")],
            branches=[{'cond': ALL(HERO('brann'), NF('hersendeVue')), 'next': 'brann'}],
            effects=[setf('hersendeVue'), qs('lise')]),
  'brann': node('hersende', "Je vous ai posé une question.", None, choices=[
      ch("Elle sait que je suis parti.", 'brann2'),
      ch("Ça ne vous regarde pas.", 'brann3')]),
  'brann2': node('hersende', "Alors elle sait l'essentiel. Les mères savent toujours qu'on est parti. C'est le reste qu'elles ne savent pas.", 'menu'),
  'brann3': node('hersende', "Non. Et la petite ne vous regarde pas non plus, mais vous êtes là. Demandez ce que vous avez à demander.", 'menu'),
  'menu': node('hersende', "Demandez. Vite.", None, choices=[
      ch("Depuis quand est-elle partie ?", 'depuis', once=True),
      ch("Venez avec nous. Vous la connaissez mieux que personne.", 'venir', once=True),
      ch("Comment la réveille-t-on, quand elle est comme ça ?", None, onceSuccess=True, cond=NOT(HERO('ysolde')),
         test=ctest('volonte', 'normal', 'Faire parler Hersende', 'nom', 'nom_ko', fe=[boost(-1)])),
      ch("Les somnambules entendent les voix de l'enfance. Comment l'appelait-on, toute petite ?", None, onceSuccess=True, cond=HERO('ysolde'),
         test=ctest('intelligence', 'normal', 'Trouver la bonne question', 'nom', 'nom_ko', fe=[boost(-1)])),
      ch("Ces cailloux sur l'oreiller, d'où viennent-ils ?", 'cailloux', once=True),
      ch("Elle a une poupée, je crois. Brindille.", 'brindille', once=True, cond=MEM('prologue.liseAidee')),
      ch("Elle a un objet qu'elle aime ? Une poupée ?", 'poupee_non', once=True, cond=NOT(MEM('prologue.liseAidee'))),
      ch("Vous savez qui nous paie ?", 'baron', once=True),
      ch("Je vous la ramènerai. Je vous le promets.", 'promesse', once=True, cond=HERO('aldric')),
      ch("Nous y allons.", 'fin')]),
  'depuis': node('hersende', "La cloche a sonné une fois, avant le jour. J'ai entendu la porte. J'ai cru que c'était le vent. Le vent ne ferme pas les portes derrière lui.", 'depuis2'),
  'depuis2': node('hersende', "Elle a quatre heures d'avance, à peu près. Elle ne court pas. Elle n'a pas besoin.", 'menu'),
  'venir': node('hersende', "Cherchez, au lieu de causer.", 'venir2'),
  'venir2': node('narrator', "Elle se détourne. Puis, sans se retourner, si bas que vous n'êtes pas sûrs de l'avoir entendue :", 'venir3',
                 variants=[V(PARTY('selene'), "Elle se détourne. Puis, sans se retourner, si bas que seule Sélène l'entend :")]),
  'venir3': node('hersende', "<b>Pas déjà. Ce n'est pas encore l'heure.</b>", None, effects=[setf('pasLHeure')], choices=[
      ch("Quelle heure, Hersende ? L'heure de quoi ?", 'venir4'),
      ch("(Ne rien dire, et le noter.)", 'menu')]),
  'venir4': node('hersende', "J'ai dit : cherchez.", 'menu'),
  'nom': node('hersende', "On ne réveille pas une somnambule en criant. Elle n'entend pas son nom de baptême, pas dans cet état. Elle est trop loin.", 'nom2'),
  'nom2': node('hersende', "Sa mère l'appelait <b>Lison</b>. Personne ne l'appelle plus comme ça depuis qu'on a mis sa mère en terre. Elle, elle s'en souvient. Ne le criez pas. Dites-le comme on appelle pour la soupe.", 'menu',
               effects=[setf('nomLison'), toast('<i>Un nom à ne pas oublier.</i>')]),
  'nom_ko': node('hersende', "Vous lui parlerez. Elle vous entendra ou pas. Allez-vous-en, maintenant. Revenez quand vous aurez cherché.", None),
  'cailloux': node('hersende', "Elle en ramasse tout l'été, sur la berge. Ceux-là, je ne les connais pas. Noirs. Lisses comme des œufs. Ça ne vient pas d'ici.", 'cailloux2'),
  'cailloux2': node('hersende', "<b>Ragnier</b> saurait. Le passeur, à <b>Grève-Basse</b>, en aval. Il sait d'où sort tout ce que ce fleuve recrache.", 'menu'),
  'brindille': node('hersende', "Elle était par terre, au pied du lit. Elle dort avec depuis que vous la lui avez rendue, à l'automne. Cette nuit, elle l'a laissée tomber.", 'brindille2'),
  'brindille2': node('hersende', "Prenez-la. Si elle ne m'entend pas, moi, elle verra peut-être ça.", 'menu', effects=[give('brindille')]),
  'poupee_non': node('hersende', "Elle avait une poupée. Elle l'a perdue à l'automne, au vieux moulin, et personne ne l'a retrouvée. Depuis, elle dort avec rien. Elle dit qu'elle n'a pas besoin, que la dame chante.", 'menu'),
  'baron': node('hersende', "Tout le monde le sait. Il paie toujours quelqu'un. Il paie les passeurs pour les noyés, deux sous pièce. Il vous paie pour la lumière.", 'baron2'),
  'baron2': node('hersende', "Je me demande combien il donnerait pour la petite.", 'menu'),
  'promesse': node('hersende', "Vous avez promis à Berthe de lui ramener son frère. Vous lui avez ramené des os. Ne me promettez rien. Ramenez-la.", 'menu'),
  'fin': node('hersende', "Allez. Elle a de l'avance.", None),
 }}

# --- Lise endormie
reveil_fx = [setf('liseReveillee'), setf('liseTouchee'), {'type': 'walkerStop', 'cast': 'lise'}, qd('lise'), qd('reveil')]
D['lise_somnambule'] = {
 'start': 'a',
 'nodes': {
  'a': node('narrator', "Lise marche sur la glace, pieds nus, en chemise. Elle a les yeux ouverts. Elle ne vous regarde pas : elle regarde l'aval. Ses lèvres bougent.", 'b',
            variants=[V(F('liseAuBord'), "Lise est debout au bord de la Fosse aux Dames. La glace sous ses pieds est fine comme du verre. Autour d'elle, les noyés inclinent la tête. Elle lève un pied au-dessus de l'eau noire.")],
            effects=[qs('reveil')]),
  'b': node('lise', "Oui. Oui. J'arrive.", 'menu', variants=[V(F('liseAuBord'), "Oui. C'est mon tour. J'arrive.")]),
  'menu': node('narrator', "Que faites-vous ?", None, choices=[
      ch("« Lise ! Lise, c'est nous ! »", None, cond=NF('liseAuBord'),
         test=ctest('volonte', 'difficile', 'Appeler Lise', 'r_voix', 'sourde', fe=[boost(-1)])),
      ch("« LISE ! » (de toutes vos forces)", None, cond=F('liseAuBord'),
         test=ctest('volonte', 'heroique', 'Arracher Lise à la Lente', 'r_voix', 'sourde', fe=[boost(-1)])),
      ch("L'appeler par un autre nom…", 'noms'),
      ch("Lui mettre Brindille dans les mains.", 'r_poupee', cond=HAS('brindille'), effects=[take('brindille')]),
      ch("La prendre dans vos bras et l'emporter.", None, cond=NF('liseAuBord'), effects=[setf('liseTouchee')],
         test=ctest('force', 'normal', "Porter Lise malgré elle", 'r_force', 'echappe', se=[dmg(1)], fe=[dmg(1)])),
      ch("L'arracher au bord de l'eau.", None, cond=F('liseAuBord'), effects=[setf('liseTouchee')],
         test=ctest('force', 'difficile', "Arracher Lise au bord", 'r_force', 'echappe', se=[dmg(1)], fe=[dmg(1)])),
      ch("Allumer la flamme bleue au creux de votre main.", 'flamme', once=True, cond=HERO('ysolde')),
      ch("La laisser marcher. Pas encore.", 'laisser')]),
  'noms': node('narrator', "Quel nom ?", None, choices=[
      ch("« Lisette ! »", 'faux'),
      ch("« Lison… »", None, cond=NF('liseAuBord'), test=ctest('volonte', 'facile', 'Appeler Lison', 'r_nom', 'sourde', fe=[boost(-1)])),
      ch("« Lison… »", None, cond=F('liseAuBord'), test=ctest('volonte', 'difficile', 'Appeler Lison au bord du gouffre', 'r_nom', 'sourde', fe=[boost(-1)])),
      ch("« Lisou ! »", 'faux'),
      ch("« Colin ? »", 'colin', once=True),
      ch("(Réfléchir encore.)", 'menu')]),
  'faux': node('narrator', "Rien. Elle ne tourne même pas la tête. Ce n'est pas un nom qu'elle connaît.", None, effects=[boost(-1)]),
  'colin': node('lise', "Colin a froid.", 'colin2', effects=[setf('colinEntendu')]),
  'colin2': node('narrator', "Ce n'est pas sa voix. C'est une voix de garçon, enrouée, qui sort de sa bouche à elle.", 'colin3'),
  'colin3': node('lise', "Il dit que c'est mon tour. Il dit qu'après, ce sera fini pour trente hivers.", None, effects=[boost(-1, 'all'), {'type': 'bell'}]),
  'flamme': node('narrator', "La flamme d'Ysolde monte, bleue, sans chaleur. Lise s'arrête. Elle la regarde comme on regarde l'eau.", 'flamme2'),
  'flamme2': node('lise', "Elle est comme en bas.", 'flamme3'),
  'flamme3': node('narrator', "Puis elle repart. Mais pendant un instant, elle vous a vus. <i>Sa voix vous appartient un peu plus.</i>", 'menu',
                  effects=[{'type': 'statBonus', 'stat': 'volonte', 'n': 10, 'who': 'all', 'duration': 'level'}]),
  'r_voix': node('narrator', "Au troisième appel, Lise cligne des yeux. Une fois, deux fois. Ses yeux redeviennent des yeux d'enfant.", 'reveil', effects=reveil_fx),
  'r_nom': node('narrator', "« Lison. » Elle s'arrête net. Elle tourne la tête, lentement, comme si on l'appelait de la maison, et elle vous voit.", 'reveil', effects=reveil_fx),
  'r_poupee': node('narrator', "Lise baisse les yeux sur la poupée. Ses doigts se referment dessus, un par un. Et ses yeux redeviennent des yeux d'enfant.", 'reveil', effects=reveil_fx),
  'r_force': node('narrator', "Vous la soulevez. Elle se débat, vous griffe, crie dans une langue qu'elle ne connaît pas, une langue d'eau et de cailloux. Puis, d'un coup, elle se tait et se met à pleurer.", 'reveil', effects=reveil_fx),
  'reveil': node('lise', "J'ai froid… Ils disent que c'est mon tour.", 'reveil2'),
  'reveil2': node('narrator', "Elle grelotte contre vous. Et c'est à ce moment-là que la Fosse bouge.", None),
  'sourde': node('narrator', "Elle ne vous entend pas. Elle fait un pas de plus vers l'aval.", None),
  'echappe': node('narrator', "Elle vous glisse entre les bras comme une anguille, plus forte qu'une enfant ne devrait l'être, et reprend sa marche sans un regard.", None),
  'laisser': node('narrator', "Vous la regardez marcher. Elle ne laisse pas de traces.", None),
 }}
D['lise_reveillee'] = {
 'start': 'a',
 'nodes': {
  'a': node('lise', "Mémé va crier. J'ai mouillé ma chemise.", None, variants=[V(ALIVE('silure'), "Il y a quelque chose dans l'eau. Il est fâché. C'était pour lui, je crois.")], choices=[
      ch("Reste derrière nous, et ne regarde pas l'eau.", 'b'),
      ch("Qui t'a appelée, Lise ?", 'c', once=True)]),
  'b': node('lise', "D'accord.", None),
  'c': node('lise', "La dame. Elle chante mon nom. Pas Lise : mon vrai nom, celui de dessous. Elle a des cheveux comme du feu.", None),
 }}

# --- Le meunier
meunier_info = [
    ch("Qu'est-ce qu'elle chantait ?", 'chant', once=True),
    ch("Par où est-elle partie ?", 'parti', once=True),
    ch("Vous avez entendu la cloche, cette nuit ?", 'cloche', once=True),
    ch("Merci. Gardez votre roue au chaud.", 'fin')]
D['meunier'] = {
 'scene': "La grande roue du moulin est prise dans la glace jusqu'au moyeu. Un vieil homme voûté l'attaque à coups de hache, en pleurant de rage.",
 'start': 'a',
 'nodes': {
  'a': node('meunier', "Si vous ne m'aidez pas, poussez-vous de ma lumière ! Huit jours qu'elle ne tourne plus. Huit jours sans farine, en plein hiver.", 'b',
            variants=[V(F('meunierAide'), "Asseyez-vous. Je n'ai plus de jambes, mais j'ai de nouveau une roue.")],
            branches=[{'cond': F('meunierAide'), 'next': 'full'}], effects=[qs('meunier')]),
  'b': node('meunier', "Une petite ? Oui. À l'aube. Sur l'eau. Je n'ai pas le temps de vous raconter des histoires, j'ai ma roue.", None, choices=[
      ch("Et si on vous aide ?", 'aide'),
      ch("Brann prend la hache des mains du vieux.", None, once=True, cond=HERO('brann'),
         test=ctest('force', 'facile', 'Fendre la glace comme un carrier', 'brann_ok', 'brann_ko',
                    se=[setf('meunierAide'), qd('meunier'), give('crampons')], fe=[dmg(1)])),
      ch("Tant pis pour vous.", None)]),
  'aide': node('meunier', "Alors aidez. La hache est là. Après, on parlera.", None, effects=[toast('<i>Le moulin : aider le meunier à libérer sa roue.</i>')]),
  'brann_ok': node('narrator', "Brann regarde la glace, cherche la ligne de faille, et frappe trois fois au même endroit. La glace s'ouvre comme une bûche. La roue grince et se remet à tourner.", 'brann2'),
  'brann2': node('meunier', "Tu fends comme ceux de Pierrefeu, toi. Là-haut, ils fendent la pierre comme ça, en l'écoutant.", 'brann3'),
  'brann3': node('brann', "Mon père fendait comme ça.", 'brann4'),
  'brann4': node('meunier', "À l'automne, il est descendu une grande femme de là-haut, pour vendre ses silex. Une gueularde, large comme ma porte. Elle demandait à tout le monde si on avait vu passer un grand gars des montagnes, avec des bras comme les tiens. Elle disait : « S'il passe, ne lui dites pas que j'ai demandé. »", 'brann5',
                 effects=[rem('brann.douceACherche')]),
  'brann5': node('narrator', "Brann rend la hache sans un mot. Le meunier lui tend deux paires de crampons de fer, et s'assoit dans la neige.", 'full'),
  'brann_ko': node('narrator', "La hache rebondit sur la glace et revient frapper Brann au tibia. Le meunier récupère son outil d'un geste sec.", 'aide'),
  'full': node('meunier', "Une petite. Elle marchait sur l'eau. Sur les glaçons, d'un glaçon à l'autre, comme sur des pierres de gué. Elle ne tombait pas. Elle avait les yeux ouverts, et elle chantait.", None, choices=meunier_info),
  'chant': node('meunier', "Rien. Elle disait oui. <b>Oui, oui, j'arrive.</b> Comme quand on l'appelle pour la soupe. Mais personne ne l'appelait. Moi, je n'entendais personne.", None, choices=meunier_info),
  'parti': node('meunier', "Vers l'aval, au milieu du fleuve. Puis elle a obliqué <b>côté Val</b>, là où personne ne va : la glace est mauvaise de ce côté, elle cède sans prévenir. Elle, elle s'en moquait.", None, choices=meunier_info,
                effects=[toast("<i>Du toit du moulin, on doit voir loin sur la glace.</i>")]),
  'cloche': node('meunier', "Un coup. Il n'y a plus une cloche sur trois lieues. Mon père disait que c'est la Dame qui sonne pour dîner. Mon père disait beaucoup de bêtises. Celle-là, je ne sais plus.", None, choices=meunier_info),
  'fin': node('meunier', "Ramenez-la. Les enfants qui marchent sur l'eau, ça ne porte pas bonheur aux moulins.", None),
 }}

# --- Gonthier, le rebouteux
reb_menu = 'menu'
D['gonthier'] = {
 'scene': "Une cabane basse, au fond du bois. Le rebouteux, un homme maigre aux mains énormes, pile des racines sans lever la tête.",
 'start': 'a',
 'nodes': {
  'a': node('gonthier', "Entrez ou sortez, mais fermez. Le froid me coûte des herbes.", 'menu', variants=[V(F('gonthierVu'), "Encore vous. Fermez.")], effects=[setf('gonthierVu')]),
  'menu': node('gonthier', "Alors ?", None, choices=[
      ch("Vous avez vu une petite fille passer ?", 'lise', once=True),
      ch("Un remède contre le froid de la glace ?", 'froid', once=True, cond=NHAS('cataplasme')),
      ch("Les noyés de la Lente, vous les connaissez ?", 'noyes', once=True),
      ch("Vous, vous lisez. Ça se voit à vos étagères.", 'ysolde', once=True, cond=HERO('ysolde')),
      ch("Merci, Gonthier.", 'fin')]),
  'lise': node('gonthier', "Non. Mais Hersende est venue me voir à l'automne. Pour des herbes à dormir. <b>Pour la petite, qu'elle a dit. Pour qu'elle dorme sans rêver.</b>", 'lise2'),
  'lise2': node('gonthier', "Elle savait que ça allait venir, votre vieille. Elle a juste pas su combien d'herbes il fallait. Il n'y en a pas assez au monde.", 'menu'),
  'froid': node('gonthier', "Un cataplasme. Moutarde, suif, et <b>graisse de loup d'hiver</b>. Ceux de la <b>clairière</b>, au nord, derrière la forêt de la Berge : ils sont gras cette année, ils ont de quoi manger.", 'froid2'),
  'froid2': node('gonthier', "Ramenez-m'en un pot, et je vous fais de quoi tenir sur la glace toute une journée sans que le froid vous morde.", 'menu', effects=[qs('cataplasme')]),
  'noyes': node('gonthier', "Les noyés de la Fosse ne mordent pas. Ils tirent. Et le tourbillon tire avec eux. <b>Ne restez jamais au milieu de l'eau noire sans une barque sous les pieds.</b>", 'menu'),
  'ysolde': node('gonthier', "Le vieux prêtre aussi lisait. Aubrin. Il venait m'acheter de la jusquiame pour dormir. Il ne dormait plus depuis l'été. Il disait qu'il avait lu quelque chose qu'on ne devrait pas lire.", 'menu'),
  'fin': node('gonthier', "Fermez derrière vous.", None),
 }}

# --- Bertille (Grève-Basse) : le leurre
D['bertille'] = {
 'scene': "Une femme large comme une porte vide un seau d'entrailles dans un trou de la glace, sous les pilotis. Cinq gamins se cachent derrière ses jupes, ou font semblant.",
 'start': 'a',
 'nodes': {
  'a': node('bertille', "Si c'est pour Ragnier, il est au bout, la maison qui penche. Si c'est pour moi, j'ai cinq gosses et pas de mari, alors soyez brefs.", 'menu',
            variants=[V(F('bertilleVue'), "Vous revoilà. Les gosses vous ont surnommés les Bottes-Neuves.")], effects=[setf('bertilleVue')]),
  'menu': node('bertille', "Quoi ?", None, choices=[
      ch("Vous avez vu une petite fille, sur la glace ?", 'vu', once=True),
      ch("Les hommes du baron cherchent aussi une enfant.", 'baron', once=True, cond=NF('leurrePret')),
      ch("Pour Tiennot… vous êtes toujours d'accord ?", 'leurre_rappel', cond=F('leurrePret')),
      ch("À bientôt, Bertille.", 'fin')]),
  'vu': node('bertille', "Les gosses l'ont vue, eux. Ils voient tout. Mon Tiennot a dit : elle marche comme les morts des Joncs. Je lui ai mis une claque. Demandez-leur, ils vous diront où.", 'menu'),
  'baron': node('bertille', "Le baron. Il paie deux sous les noyés et rien les vivants. S'il voulait un gosse, j'en ai un de trop. Tiennot mange comme trois.", 'baron2', effects=[qs('leurre')]),
  'baron2': node('bertille', "Un hiver au château, nourri, au chaud. Il reviendrait avec des chaussures.", None, choices=[
      ch("Vous le confieriez au baron ?", 'confier'),
      ch("Ne dites pas ça.", 'nedites')]),
  'nedites': node('bertille', "Je dis ce que je veux, j'ai faim pour six. Bon. Autre chose ?", 'menu'),
  'confier': node('bertille', "Pour un hiver ? Je le confierais au diable s'il avait une cuisine.", None, choices=[
      ch("Et si on le présentait au sergent comme la petite de Vieille-Ronce ?", None, onceSuccess=True, cond=NOT(HERO('selene')),
         test=ctest('intelligence', 'normal', 'Monter la ruse avec Bertille', 'leurre_ok', 'leurre_ko', se=[setf('leurrePret'), qd('leurre')], fe=[boost(-1)])),
      ch("(En parler de passeur) « Un gosse pour une gosse, la marée pour la marée. »", None, onceSuccess=True, cond=HERO('selene'),
         test=ctest('volonte', 'facile', 'Parler comme ceux de Grève-Basse', 'leurre_selene', 'leurre_ko', se=[setf('leurrePret'), qd('leurre')], fe=[boost(-1)])),
      ch("Rien. Oubliez.", 'menu')]),
  'leurre_ok': node('bertille', "Elle vous regarde longtemps. Puis elle crie par-dessus son épaule : « Tiennot ! Viens ici. Tu sais garder ta bouche fermée jusqu'à Merlange ? »", 'leurre2'),
  'leurre_selene': node('bertille', "Elle s'arrête de vider son seau. « Toi, t'as pas appris à parler à Merlange. » Elle crie par-dessus son épaule : « Tiennot ! Viens ici. Tu sais garder ta bouche fermée jusqu'à Merlange ? »", 'leurre2'),
  'leurre2': node('narrator', "Un gamin de neuf ans, des yeux de chat, la morve gelée sous le nez, hoche la tête.", 'leurre3'),
  'leurre3': node('bertille', "Il a fait pire pour moins. Vous l'emmitouflerez, on ne verra que ses yeux. Et si on vous le rend, rendez-le-moi. Avec les chaussures.", 'menu',
                  effects=[toast('<i>Tiennot vous suivra. Le moment venu, il pourrait passer pour une autre.</i>', 6000)]),
  'leurre_ko': node('bertille', "Elle rit, d'un rire de pilotis. « Vous êtes drôles, vous. Allez demander ça à Ragnier, tiens. » Elle vous tourne le dos.", None),
  'leurre_rappel': node('bertille', "J'ai dit oui, j'ai pas dit que ça me plaisait. Il est derrière vous, regardez. Il vous suit depuis tout à l'heure.", 'menu'),
  'fin': node('bertille', "Fermez pas, il n'y a pas de porte.", None),
 }}

# --- Mahaut (pontons) : témoin, harpon
D['mahaut'] = {
 'scene': "Au bout du ponton, une passeuse sans âge, la gaffe à la main, surveille le fleuve comme on surveille un chien qui mord.",
 'start': 'a',
 'nodes': {
  'a': node('mahaut', "Vous cherchez la petite. Tout Grève-Basse le sait. On l'a vue passer au large, côté Val, là où personne ne va.", 'menu',
            variants=[V(F('mahautVue'), "La glace bouge. Faites vite.")], effects=[setf('mahautVue')]),
  'menu': node('mahaut', "Quoi d'autre ?", None, choices=[
      ch("Où est-elle, maintenant ?", 'ou'),
      ch("Il nous faudrait des harpons. Pour ce qui vit dans la Fosse.", None, onceSuccess=True, cond=ALL(NHAS('harpon'), NF('seleneRagnier')),
         test=ctest('volonte', 'normal', 'Convaincre Mahaut', 'harpon_ok', 'harpon_ko', se=[give('harpon'), {'type': 'dmgBonus', 'n': 1, 'who': 'active', 'duration': 'level'}], fe=[boost(-1)])),
      ch("Ragnier dit que vous gardez les harpons.", 'harpon_ragnier', once=True, cond=ALL(NHAS('harpon'), F('seleneRagnier')),
         effects=[give('harpon'), {'type': 'dmgBonus', 'n': 1, 'who': 'active', 'duration': 'level'}]),
      ch("Le Vieux Silure, vous l'avez vu ?", 'silure', once=True),
      ch("Merci, Mahaut.", 'fin')]),
  'ou': node('narrator', "Mahaut plisse les yeux vers la glace, longtemps.", 'menu', effects=[where('Mahaut tend sa gaffe. La petite est')]),
  'harpon_ok': node('mahaut', "Elle crache dans l'eau. « Quarante ans que je regarde ce fleuve manger. Tenez. <b>Visez les yeux, il n'a que ça de mou.</b> »", 'menu'),
  'harpon_ko': node('mahaut', "Personne ne va à la Fosse. Personne. Allez-y à mains nues, si ça vous chante.", None),
  'harpon_ragnier': node('mahaut', "Ragnier dit, Ragnier dit… Elle vous regarde, puis regarde Sélène. « Ah. C'est toi. » Elle décroche un harpon du mur. « <b>Visez les yeux, il n'a que ça de mou.</b> »", 'menu'),
  'silure': node('mahaut', "Une fois. J'avais dix ans. Il est monté prendre un veau qui buvait au bord. <b>Il ne sort que quand on lui prend quelque chose.</b> Le reste du temps, il dort, et il digère.", 'menu'),
  'fin': node('mahaut', "Et ne marchez pas côté Val.", None),
 }}

# --- Ragnier (long, ramifié ; scène de Sélène)
D['ragnier'] = {
 'scene': "La maison de Ragnier penche sur ses pilotis comme un ivrogne contre un mur. Dedans, des filets, une lampe à huile de poisson qui fume, et un homme carré, à la barbe en paillasson, qui ravaude une nasse. Il a un rire de tonneau et des yeux qui ne rient jamais.",
 'start': 'a',
 'nodes': {
  'a': node('ragnier', "Une gamine ? Ici ? Non. Mais si elle suit la Lente, elle va à la Fosse. <b>Ils vont tous à la Fosse.</b>", 'menu',
            variants=[V(F('ragnierVu'), "Encore vous. La Fosse n'a pas bougé, si c'est ce que vous demandez."),
                      V(HERO('selene'), "…Et toi, sous ton capuchon, t'as froid aux oreilles ? Bon. Une gamine ? Ici ? Non. Mais si elle suit la Lente, elle va à la Fosse. <b>Ils vont tous à la Fosse.</b>")],
            effects=[setf('ragnierVu')]),
  'menu': node('ragnier', "Alors ?", None, choices=[
      ch("Qui, tous ?", 'tous', once=True),
      ch("Vous avez vu passer quelqu'un d'autre, ces temps-ci ?", 'pretre', once=True),
      ch("Qu'y a-t-il au fond de la Fosse ?", 'silure', once=True),
      ch("Il nous faut une barque.", 'barque', cond=ALL(NHAS('barque'), NF('barqueDeal'))),
      ch("Les morts des Joncs sont couchés.", 'joncs_ok', cond=ALL(F('noyesJoncs'), NHAS('barque'), F('barqueDeal'))),
      ch("(Sélène) Pourquoi tu ne m'as jamais cherchée ?", 'selene_q', once=True, cond=ALL(F('seleneRagnier'), HERO('selene'))),
      ch("Vos passeurs viendraient avec nous, à la Fosse ?", 'passeurs', once=True, cond=NF('seleneRagnier')),
      ch("Vos passeurs viendraient avec nous, à la Fosse ?", 'passeurs_s', once=True, cond=F('seleneRagnier')),
      ch("Merci, Ragnier.", 'fin')]),
  'tous': node('ragnier', "Le baron de Merlange paie <b>deux sous par noyé</b> repêché. Pour qu'on les enterre chrétiennement, qu'il dit. Alors on repêche. Des ivrognes, des marchands, des filles qui ont fait une bêtise.", 'tous2'),
  'tous2': node('ragnier', "Et <b>tous les trente ans</b>, à peu près, un gamin, du côté de la Fosse. Le dernier, c'était un garçon. Avec une <b>écharpe verte</b>. <b>Colin</b>, qu'il s'appelait. C'est moi qui l'ai sorti. J'avais votre âge.", None,
                effects=[setf('colinConnu')], choices=[
      ch("Tous les trente ans ? Vous en êtes sûr ?", None, once=True, test=ctest('intelligence', 'normal', 'Faire compter Ragnier', 'tous_ok', 'tous_ko')),
      ch("Où est-il enterré, Colin ?", 'colin_tombe', once=True),
      ch("Autre chose…", 'menu')]),
  'tous_ok': node('ragnier', "Il pose sa nasse. « Mon père en a sorti une avant moi. Une petite fille, avec un <b>bonnet</b>. Mon grand-père, un autre, je sais plus. On ne compte pas, à Grève-Basse. On sait. »", 'menu', effects=[boost(1)]),
  'tous_ko': node('ragnier', "Je sais ce que je sais. Vous, vous savez compter jusqu'à vingt livres, c'est déjà pas mal.", 'menu'),
  'colin_tombe': node('ragnier', "À Vieille-Ronce. Sa mère est venue le chercher dans ma barque. Elle n'a pas pleuré. Elle a pris les deux sous du baron, et elle les a jetés dans la Lente. Une drôle de femme.", 'menu'),
  'pretre': node('ragnier', "Il y a six semaines, j'ai fait passer un prêtre. <b>En soutane, de nuit, avec un gros livre sous le bras.</b> Il m'a payé en argent, ce qui n'est pas courant pour un prêtre. <b>Il allait vers Merlange.</b>", 'pretre2',
                 effects=[setf('pretreMerlange')]),
  'pretre2': node('ragnier', "Il a prié tout le long. Pas pour lui, à ce qu'il disait. Pour une petite. Je n'ai pas demandé laquelle.", 'menu', effects=[toast('<i>Un prêtre, un livre, Merlange. Notez-le.</i>', 5000)]),
  'silure': node('ragnier', "Le <b>Vieux Silure</b>. Un poisson-chat de la taille de ma barque. Il vit là depuis toujours. Il mange ce que la Dame lui laisse.", 'silure2'),
  'silure2': node('ragnier', "<b>Il ne sort que quand on lui prend quelque chose.</b> Les harpons, c'est <b>Mahaut</b> qui les garde, aux pontons. Moi, je n'y touche plus.", 'menu'),
  'barque': node('ragnier', "Il y en a une à vendre, amarrée sous la maison. Vingt sous. C'est donné, avec la glace qui casse.", None, effects=[qs('barque')], choices=[
      ch("Sélène descend détacher la barque, sans attendre le prix.", 'selene1', once=True, cond=HERO('selene')),
      ch("Nous n'avons pas vingt sous.", 'prix'),
      ch("Vingt sous ? Pour une coque pourrie ?", None, once=True, test=ctest('volonte', 'difficile', 'Marchander avec Ragnier', 'marche_ok', 'marche_ko',
         se=[give('barque'), qd('barque'), rep('ragnier', -1)], fe=[boost(-1)])),
      ch("Plus tard.", 'menu')]),
  'prix': node('ragnier', "Alors faites-moi gagner les miens. Il y a des morts debout dans les <b>marais des Joncs</b>, à l'ouest. Le baron me les paiera deux sous pièce si je les sors. Couchez-les, et la barque est à vous.", 'menu', effects=[setf('barqueDeal')]),
  'marche_ok': node('ragnier', "Il rit, d'un rire de tonneau. « Vous êtes pires que le baron. Prenez-la, et ramenez-la entière. »", 'menu'),
  'marche_ko': node('ragnier', "Vingt sous. Et maintenant c'est vingt-cinq.", 'prix'),
  'joncs_ok': node('ragnier', "Je les ai vus passer à la gaffe tout à l'heure. Deux sous pièce. Une parole est une parole : la barque est à vous.", 'menu', effects=[give('barque'), qd('barque')]),
  'selene1': node('narrator', "Sous la maison, Sélène défait le nœud sans le regarder, d'un seul tour de poignet : le nœud de passeur qu'on fait à Grève-Basse et nulle part ailleurs. Là-haut, Ragnier s'est tu. Il regarde ses mains à elle.", None, choices=[
      ch("Baisser le capuchon.", 'selene2'),
      ch("Remonter sans un mot, le capuchon bas.", 'selene_tait')]),
  'selene2': node('narrator', "Sélène lève la tête. Puis elle baisse son capuchon. Il la regarde longtemps. Les autres attendent sans comprendre.", 'selene3'),
  'selene3': node('ragnier', "Tu as les mains de ta mère. Elle volait aussi.", 'selene4'),
  'selene4': node('narrator', "Il ne demande rien d'autre. Ni où elle a passé toutes ces années, ni ce qu'elle a fait de la barque qu'elle lui a prise, une nuit, à treize ans. Il remonte sur sa passerelle.", 'selene5'),
  'selene5': node('ragnier', "Prenez-la. Le prix ? <b>Ramenez la gamine vivante.</b> Ça fera une première, du côté de la Fosse.", 'menu',
                  effects=[give('barque'), qd('barque'), setf('seleneRagnier'), rem('acte1.seleneRagnier'), rep('ragnier', 2)]),
  'selene_tait': node('narrator', "Sélène remonte sur la passerelle, le capuchon bas, et passe derrière les autres. Ragnier la suit des yeux, puis se racle la gorge.", 'selene_tait2'),
  'selene_tait2': node('ragnier', "Vingt sous. Ou des noyés.", 'prix'),
  'selene_q': node('ragnier', "J'ai cherché. Je cherche toujours, c'est mon métier. Je regardais les visages de tous ceux que je sortais de l'eau.", 'selene_q2'),
  'selene_q2': node('ragnier', "Je suis content de ne jamais t'avoir trouvée.", 'menu'),
  'passeurs': node('ragnier', "Personne ne va à la Fosse. Personne de Grève-Basse, en tout cas.", None, choices=[
      ch("Même pour une enfant ?", 'passeurs_non'),
      ch("Tant pis.", 'menu')]),
  'passeurs_s': node('ragnier', "Pour elle ? Il regarde Sélène, puis la porte. « Mathieu ! Gauvin ! Prenez les lances. » Pour elle, oui. Pas pour vous.", 'passeurs_oui'),
  'passeurs_oui': node('narrator', "Quatre passeurs de Grève-Basse prennent leurs lances et vous suivront jusqu'à la Fosse. <i>+10 en Combat pour tous les héros, jusqu'à la fin de l'étape.</i>", 'menu',
                       effects=[{'type': 'statBonus', 'stat': 'combat', 'n': 10, 'who': 'all', 'duration': 'level'}, rep('ragnier', 1)]),
  'passeurs_non': node('ragnier', "Surtout pour une enfant. On sait ce que ça veut dire, à Grève-Basse, quand la Fosse appelle un gosse. Ça veut dire trente ans de paix.", 'menu'),
  'fin': node('ragnier', "Fermez derrière vous. Et ne marchez pas côté Val.", None),
 }}

# --- Le vieux du Val (route) : scène d'Aldric
D['refugie'] = {
 'scene': "Sur la route des réfugiés, une charrette à bras, une femme qui porte un enfant, un vieux qui pousse. Ils ont traversé la Lente sur la glace, par l'est, là où personne ne passe.",
 'start': 'a',
 'nodes': {
  'a': node('refugie', "On vient du Val. Par la glace. La brume est montée chez nous en une nuit, jusqu'aux toits. Ceux qui sont restés, on ne les entend plus.", 'menu'),
  'menu': node('refugie', "Vous voulez quoi ? On n'a rien.", None, choices=[
      ch("Vous avez vu une petite fille, sur la glace ?", 'lise'),
      ch("Le vieux dévisage Aldric depuis tout à l'heure.", 'aldric', once=True, cond=PARTY('aldric')),
      ch("Bonne route.", 'fin')]),
  'lise': node('refugie', "Une petite en chemise, côté Val. On a cru que c'était une des nôtres, perdue. Ma femme l'a appelée. Elle ne s'est pas retournée. Elle souriait.", 'menu',
               effects=[where('Le vieux tend le bras vers le fleuve. La petite est')]),
  'aldric': node('narrator', "Le vieux regarde Aldric longtemps, puis son épée, puis la façon dont il la porte, la garde à gauche, à la manière du Val.", 'aldric2'),
  'aldric2': node('refugie', "Chez nous, on raconte qu'un chevalier a refusé un ordre, une fois. Il y a six ans. Le seigneur l'a fait pendre en effigie à la porte du château. La paille y est encore, sous la neige. Les gosses lui jettent des pierres. Les vieilles lui portent des fleurs.", None, choices=[
      ch("(Aldric) Et vous, vous lui portez quoi ?", 'aldric3'),
      ch("Ne rien dire.", 'aldric_tait')]),
  'aldric3': node('refugie', "Moi ? Rien. Je ne sais pas s'il a bien fait. Je sais qu'on a payé l'impôt quand même. Deux fois.", 'aldric_tait'),
  'aldric_tait': node('narrator', "Aldric ne répond pas. Il regarde l'est, où la brume couvre le Val comme un drap sur un mort.", 'menu'),
  'fin': node('refugie', "Si vous allez vers Merlange, dites-leur qu'on arrive. Qu'ils ferment pas les portes.", None),
 }}

# --- Hamelin en route
D['hamelin_route'] = {
 'scene': "Une patrouille aux couleurs de Merlange, bleu et gris : quatre hommes en armure qui fouillent les roseaux à coups de lance. Devant eux, un visage de bois que vous connaissez. Le sergent Hamelin, qui vous a lu le contrat au Brochet.",
 'start': 'a',
 'nodes': {
  'a': node('hamelin', "Tiens. Mes gardiens de fanal. Qui le nourrit, pendant que vous vous promenez ?", 'menu',
            variants=[V(F('hamelinVu'), "Encore vous. Vous la cherchez aussi mal que nous, à ce que je vois."),
                      V(HERO('selene'), "Tiens. Mes gardiens de fanal. Et la demoiselle à la bourse, sous son capuchon. Qui nourrit le fanal, pendant que vous vous promenez ?")],
            effects=[setf('hamelinVu'), qs('hamelin')]),
  'menu': node('hamelin', "On cherche une enfant. Vous aussi, à ce qu'il paraît.", None, choices=[
      ch("Gaspard s'en occupe.", 'gaspard', once=True, cond=MEM('prologue.gaspardAmi')),
      ch("Personne. Le fanal tiendra bien une nuit.", 'personne', once=True, cond=NOT(MEM('prologue.gaspardAmi'))),
      ch("Pourquoi le baron cherche-t-il une gamine de Vieille-Ronce ?", 'pourquoi', once=True),
      ch("Vos hommes ont vu quelque chose ?", 'vu'),
      ch("(Sélène) Sergent. Ma dette, elle tient toujours ?", 'dette', once=True, cond=HERO('selene')),
      ch("Faisons route ensemble.", 'ensemble', once=True),
      ch("Bonne chasse, sergent.", 'fin')]),
  'gaspard': node('hamelin', "Le chasseur. Le baron sera ravi. Il paie toujours quelqu'un pour monter là-haut, vous savez. Il ne monte jamais lui-même.", 'menu'),
  'personne': node('hamelin', "Vous avez signé pour qu'il ne s'éteigne pas. Une nuit, c'est comme ça qu'il s'est éteint, la dernière fois.", 'menu', effects=[rep('baron', -1)]),
  'pourquoi': node('hamelin', "Le baron s'inquiète pour tout le monde. C'est son métier.", None, choices=[
      ch("Et le vôtre ?", 'metier'),
      ch("Pourquoi elle, et pas une autre ?", None, once=True, test=ctest('intelligence', 'difficile', 'Faire parler Hamelin', 'raisons_ok', 'raisons_ko'))]),
  'metier': node('hamelin', "Le mien, c'est de la ramener au château. <b>Vivante.</b> Il a insisté sur vivante. Le baron insiste rarement.", 'menu'),
  'raisons_ok': node('hamelin', "Il hésite, ce qui ne lui ressemble pas. « Le baron a ses raisons. Il en a toujours. <b>Il paie pour ne pas avoir à les dire.</b> Vous devriez le savoir, vous êtes payés aussi. »", 'menu', effects=[boost(1)]),
  'raisons_ko': node('hamelin', "Vous posez des questions, maintenant ? Ce n'était pas dans le contrat.", 'menu'),
  'vu': node('hamelin', "Des traces sur la glace, côté Val. On ne s'aventure pas côté Val, la glace y est pourrie.", 'menu', effects=[where("Le guetteur de Hamelin pointe son arbalète vers le fleuve. Il l'a vue")]),
  'dette': node('hamelin', "Effacée, demoiselle. <b>Tant que le contrat tient.</b> J'insiste : tant qu'il tient.", 'menu'),
  'ensemble': node('hamelin', "Si ça vous chante. On ne vous attendra pas.", 'menu', effects=[setf('routeEnsemble'), boost(1, 'all'), toast('Un soldat fait tourner une gourde de vin chaud : <b>+1 boost</b> pour tous.')]),
  'fin': node('hamelin', "On se reverra à la Fosse. Tout le monde finit à la Fosse, par ici.", None),
 }}

# --- Hamelin à la Fosse (long, ramifié : le contrat)
refus_fx = [setf('decisionHamelin'), setf('finRefus'), rem('acte1.hamelinRefuse'), rem('acte1.contratRompu'), rep('baron', -2), rep('hamelin', -1), rep('hersende', 1)]
D['hamelin_fosse'] = {
 'scene': "Des bottes sur la glace. Hamelin arrive par la berge avec deux hommes aux couleurs de Merlange, les arbalètes basses. Il attend qu'on ait enveloppé l'enfant dans une cape pour s'approcher.",
 'start': 'a',
 'nodes': {
  'a': node('hamelinFosse', "Joli travail. Le baron vous remercie. Je prends la petite. Elle sera mieux chez nous que dans un hameau où personne ne ferme ses portes.", 'b',
            variants=[V(NF('hamelinVu'), "Tiens. Mes gardiens de fanal. Qui nourrit le fanal, pendant que vous jouez sur la glace ? …Peu importe. Joli travail. Le baron vous remercie. Je prends la petite. Elle sera mieux chez nous que dans un hameau où personne ne ferme ses portes.")],
            effects=[setf('hamelinVu'), qs('hamelin')]),
  'b': node('narrator', "Lise s'est cachée derrière vous. Elle ne pleure pas. Elle regarde les arbalètes.", None, choices=[
      ch("Elle rentre chez sa grand-mère.", 'ordre'),
      ch("Pourquoi le baron la veut-il ?", 'pourquoi', once=True),
      ch("Montrer le médaillon d'Odon.", 'medaillon', once=True, cond=HAS('medaillon')),
      ch("Il faudra nous passer sur le corps.", 'combat')]),
  'pourquoi': node('hamelinFosse', "Pour la mettre en sûreté. C'est ce qu'on m'a dit, c'est ce que je vous dis. Le reste ne passe pas par moi.", 'b'),
  'medaillon': node('hamelinFosse', "Il regarde le médaillon sans le toucher. « Le capitaine Odon. Il avait signé, lui aussi. Et lui, il tenait parole. » Il détourne les yeux. « Rangez ça. Ça ne vous rend pas service. »", 'b'),
  'ordre': node('hamelinFosse', "Vous êtes payés par le baron. Moi aussi. Je ne vous demande pas un service : je vous transmets un ordre de votre employeur. <b>Vous avez signé.</b>", None, choices=[
      ch("Refuser. L'enfant rentre à Vieille-Ronce.", None, cond=NHAS('ordre'), test=ctest('volonte', 'difficile', 'Tenir tête au sergent', 'refus_ok', 'refus_ko')),
      ch("Refuser, l'ordre de patrouille à la main : « Vivante, et sans témoins. »", 'ordre_lu', cond=HAS('ordre')),
      ch("Aldric se place entre Hamelin et l'enfant.", 'aldric', cond=HERO('aldric')),
      ch("La lui confier. Le contrat tient.", 'laisse'),
      ch("(Sélène) Lui tendre l'enfant emmitouflé : Tiennot, sous la cape.", None, cond=ALL(F('leurrePret'), HERO('selene')), need="un autre enfant, prêt à jouer le jeu",
         test=ctest('agilite', 'normal', 'Échanger les enfants sous la cape', 'ruse_ok', 'ruse_ko')),
      ch("Lui tendre l'enfant emmitouflé : Tiennot, sous la cape.", None, cond=ALL(F('leurrePret'), NOT(HERO('selene'))), need="un autre enfant, prêt à jouer le jeu",
         test=ctest('intelligence', 'difficile', 'Tromper le sergent', 'ruse_ok', 'ruse_ko')),
      ch("Il faudra nous passer sur le corps.", 'combat')]),
  'ordre_lu': node('narrator', "Vous dépliez l'ordre scellé et vous le lisez à voix haute, assez fort pour que ses hommes entendent. Hamelin ne cille pas, mais ses soldats se regardent.", None,
                   test=ctest('volonte', 'normal', 'Tenir tête au sergent', 'refus_ok', 'refus_ko')),
  'aldric': node('narrator', "Aldric se place entre lui et l'enfant. Il ne met pas la main à l'épée. Il n'en a pas besoin.", 'aldric2'),
  'aldric2': node('aldric', "Elle rentre chez sa grand-mère.", 'aldric3'),
  'aldric3': node('hamelinFosse', "Vous avez signé, chevalier. Un chevalier, ça tient sa parole, non ?", 'aldric4'),
  'aldric4': node('aldric', "<b>J'ai déjà rompu un serment pour moins que ça.</b>", 'aldric5', effects=[rem('aldric.premierAveu')]),
  'aldric5': node('narrator', "Les autres se tournent vers lui. Aldric ne s'explique pas. Les deux hommes se regardent longtemps. Derrière Hamelin, ses soldats regardent Brann.", None,
                  variants=[V(NOT(PARTY('brann')), "Les autres se tournent vers lui. Aldric ne s'explique pas. Les deux hommes se regardent longtemps, et la glace craque entre eux.")],
                  test=ctest('volonte', 'normal', 'Soutenir le regard du sergent', 'refus_ok', 'refus_ko')),
  'refus_ok': node('hamelinFosse', "…Comme vous voudrez. Le contrat est rompu. Les vingt livres du printemps aussi. <b>Le baron a tout son temps.</b>", None, effects=refus_fx,
                   branches=[{'cond': PARTY('selene'), 'next': 'refus_selene'}]),
  'refus_selene': node('narrator', "Il fait trois pas, puis s'arrête, sans se retourner.", 'refus_selene2'),
  'refus_selene2': node('hamelinFosse', "Et pour la chapelle, demoiselle, <b>la mémoire me revient.</b>", None),
  'refus_ko': node('hamelinFosse', "Non. Je ne crois pas.", 'combat'),
  'combat': node('narrator', "Hamelin soupire, comme un homme à qui on fait perdre sa journée, et fait un signe. Les arbalètes se lèvent. « À l'ancienne, alors. Pas les têtes, les gars : le baron les a payés. »", None,
                 effects=[setf('combatHamelin')]),
  'laisse': node('hamelinFosse', "Sage décision. Le baron saura que vous savez compter.", 'laisse2'),
  'laisse2': node('narrator', "Un soldat soulève Lise comme un sac de grain. Elle ne pleure pas. Elle vous regarde par-dessus son épaule, jusqu'à ce que la brume la prenne.", None,
                  effects=[setf('decisionHamelin'), setf('finChateau'), rem('acte1.liseAuChateau'), rep('baron', 1), rep('hamelin', 1), rep('hersende', -2)]),
  'ruse_ok': node('narrator', "Sous la cape, l'enfant que vous tendez au sergent est plus lourd, et sent le goudron : Tiennot, de Grève-Basse, qui a promis de ne pas ouvrir la bouche avant Merlange. Hamelin le soupèse et hoche la tête.", 'ruse_ok2'),
  'ruse_ok2': node('hamelinFosse', "Vous voyez, quand on veut. Le baron vous remercie. Et le printemps vous paiera.", 'ruse_ok3'),
  'ruse_ok3': node('narrator', "Lise, cachée sous la cape de Brann ou de qui voudra, ne fait pas un bruit. Elle a compris avant vous qu'il ne fallait pas.", None,
                   variants=[V(NOT(PARTY('brann')), "Lise, cachée sous une cape, ne fait pas un bruit. Elle a compris avant vous qu'il ne fallait pas.")],
                   effects=[setf('decisionHamelin'), setf('finDupe'), rem('acte1.hamelinDupe'), rep('hamelin', 1), rep('hersende', 1)]),
  'ruse_ko': node('hamelinFosse', "Il soulève un coin de la cape. « Vous me prenez pour un passeur ? Celui-là a des bottes. Les gamines de Vieille-Ronce n'ont pas de bottes. » Tiennot détale sur la glace.", 'ruse_ko2',
                  effects=[setf('leurrePret', False), rep('hamelin', -1)]),
  'ruse_ko2': node('hamelinFosse', "Bon. On recommence. La petite.", 'ordre'),
 }}

# ------------------------------------------------------------------ séquences
HAMELIN_ARRIVE = [IF(NF('hamelinArrive'), [setf('hamelinArrive'),
    IF(ALIVE('hamelin'), [despawn('hamelin'), toast('Retirez la figurine <b>Sergent</b> de la table : Hamelin et ses hommes arrivent à la Fosse.', 6000)]),
    despawn('noyeF1'), despawn('noyeF2'),
    wave('hamelinArrive'),
    toast("Les arbalétriers de Merlange achèvent les noyés qui restaient (retirez leurs figurines). Le sergent Hamelin vous attend sur la glace : <b>parlez-lui</b>.", 8000)])]

FIN_SEQ = [qd('hamelin'), qd('lise'),
    IF(F('finChateau'),
       [narrate('Le château', "À Vieille-Ronce, Hersende vous attend sur le seuil. Elle regarde vos mains vides. Elle ne demande rien. Vous lui dites le château, le baron, une chambre chauffée, du pain blanc. Elle hoche la tête, comme on apprend qu'il a gelé.", 'assets/bg/painting2.jpg')],
       [IF(F('finDupe'),
           [narrate('Tiennot', "Sur la route de Merlange, une cape bleue s'éloigne avec un gamin de Grève-Basse qui sent le goudron et qui ne dira rien avant le château. Contre vous, sous une autre cape, Lise se réveille tout à fait, grelotte, et dit sans comprendre : « Ils disent que c'est mon tour. »<br><br>À Vieille-Ronce, Hersende la prend dans ses bras sur le seuil de sa maison et ne vous remercie pas.", 'assets/bg/painting1.jpg')],
           [narrate('Le retour', "Lise se réveille tout à fait contre vous, grelotte, et dit sans comprendre : « Ils disent que c'est mon tour. »<br><br>À Vieille-Ronce, Hersende la prend dans ses bras sur le seuil de sa maison et ne vous remercie pas.", 'assets/bg/painting1.jpg')])]),
    {'type': 'victory'}]

after_lise = [IF(ALL(F('liseTouchee'), NF('silureSorti')), [
    setf('silureSorti'), qs('silure'),
    narrate('Le Vieux Silure', "Ce qui sort de la Fosse a la taille d'une barque. Une tête plate et grise, des barbillons longs comme des fouets, une gueule sans dents où un homme tiendrait debout. Les passeurs l'appellent le Vieux Silure. Ils disent qu'il vit là depuis toujours, et qu'il mange ce que la Dame lui laisse.<br><br>Aujourd'hui, vous lui avez pris sa part.", 'assets/bg/painting2.jpg'),
    wave('silure'),
    IF(NF('noyesFosse'), [setf('noyesFosse'), wave('noyesFosse')])]),
    IF(ALL(F('liseReveillee'), F('silureParti')), HAMELIN_ARRIVE)]

on_defeat = {
    'silure': [qd('silure'), setf('silureParti'),
               narrate('Il part', "Le Vieux Silure plonge. Il ne meurt pas : il part, en emportant un pan de glace avec lui, et l'eau de la Fosse se remet à tourner, lentement, sans bruit. Il ne mourut pas. Il partit. Ce n'est pas la même chose, et les passeurs, plus tard, ne voudront pas en parler.", 'assets/bg/painting2.jpg'),
               xp(5), IF(F('liseReveillee'), HAMELIN_ARRIVE)],
    'hamelinCombat': [despawn('soldat1'), despawn('soldat2'),
               narrate('Assez', "Hamelin pose un genou sur la glace, la main sur une côte. « Assez. » Il se relève seul, fait signe à ses hommes de baisser les armes.<br><br>« Comme vous voudrez. Le contrat est rompu. Les vingt livres du printemps aussi. Le baron a tout son temps. »", 'assets/bg/painting2.jpg'),
               IF(PARTY('selene'), [narrate('Assez', "Il fait trois pas, puis s'arrête, sans se retourner. « Et pour la chapelle, demoiselle, la mémoire me revient. »", 'assets/bg/painting2.jpg')]),
               setf('decisionHamelin'), setf('finRefus'), rem('acte1.hamelinRefuse'), rem('acte1.contratRompu'), rep('baron', -2), rep('hamelin', -2), rep('hersende', 1)] + FIN_SEQ,
}
loups_fx = [IF(ALL(NOENEM('clairiere'), NF('loupsMorts')), [setf('loupsMorts'), toast("La clairière se tait. <i>Le rebouteux voulait de la graisse de loup d'hiver.</i>", 6000)])]
joncs_fx = [IF(ALL(NOENEM('joncs'), NF('noyesJoncs')), [setf('noyesJoncs'), toast("Les morts des Joncs se couchent dans l'eau noire. <i>Ragnier paiera deux sous chacun… ou une barque.</i>", 6000)])]
on_defeat.update({'loup1': loups_fx, 'loup2': loups_fx, 'noyeJ1': joncs_fx, 'noyeJ2': joncs_fx})

# ------------------------------------------------------------------ glas
LAST = IF(ALL(F('liseAuBord'), NF('liseReveillee')),
          [IF(F('derniereChance'), [narrate('La Fosse aux Dames', "Lise pose le pied sur l'eau noire, et l'eau la prend sans un bruit.", 'assets/bg/painting2.jpg'), {'type': 'defeat'}],
              [setf('derniereChance'), toast('⚠ Lise est au bord de la Fosse. <b>Au prochain glas, la Lente la prend.</b>', 8000)])])
glasEvents = {}
for n in range(1, 41):
    glasEvents[str(n)] = [LAST]
glasEvents['5'] += [IF(NF('hamelinVu'), [toast('Au loin, des casques bleu et gris sur la berge : une patrouille de Merlange sort de la tourbière et descend vers Grève-Basse.', 6000)])]
glasEvents['8'] += [toast("En amont des moulins, la glace se disloque avec un bruit de tonnerre. Le fleuve s'ouvre.", 6000), flip('6,0;6,1')]
glasEvents['12'] += [toast("Un chenal noir s'ouvre au milieu du fleuve, en face des marais. La glace côté Val se détache par plaques.", 6000), flip('6,3;7,3')]
glasEvents['14'] += [{'type': 'night'}, toast('La nuit tombe tôt, en hiver. La brume monte du fleuve.')]
glasEvents['18'] += [toast("En aval de la Fosse, la glace côté Val craque sur toute sa largeur et part à la dérive.", 6000), flip('7,6;7,7')]

# ------------------------------------------------------------------ règles de terrain
terrainRules = [
    {'id': 'glisse', 'label': 'Glace glissante', 'terrain': 'ice', 'when': 'enter', 'cond': NHAS('crampons'),
     'effects': [test('agilite', 'facile', 'Garder l\'équilibre sur la glace', [], [STOP, dmg(1), toast('{héros} glisse et tombe lourdement sur la glace : <b>−1 PV</b>, son déplacement s\'arrête.', 3500)])]},
    {'id': 'froid', 'label': 'Le froid de la Lente', 'terrain': 'ice', 'when': 'turnStart', 'cond': NHAS('cataplasme'),
     'effects': [boost(-1), toast('Le froid de la Lente mord {héros} jusqu\'aux os : <b>−1 boost</b>.', 3000)]},
    {'id': 'chenal', 'label': 'Ramer entre les glaces', 'terrain': 'water', 'cells': '6,0;6,1;6,3;7,3;7,6;7,7', 'when': 'enter',
     'effects': [test('agilite', 'normal', 'Passer entre les glaces', [], [STOP, toast('Un glaçon coince la barque : {héros} s\'arrête là.', 3000)])]},
    {'id': 'tourbillon', 'label': 'Le tourbillon de la Fosse', 'cells': '6,5', 'when': 'enter', 'cond': NHAS('barque'),
     'effects': [test('agilite', 'difficile', 'Résister au tourbillon', [], [STOP, dmg(1), toast('L\'eau noire vous prend aux jambes et tourne : <b>−1 PV</b>.', 3000)])]},
    {'id': 'tourbillon2', 'label': 'Le tourbillon tire', 'cells': '6,5', 'when': 'turnStart', 'cond': NHAS('barque'),
     'effects': [dmg(1), toast('Le tourbillon tire {héros} vers le fond : <b>−1 PV</b>.', 3000)]},
    {'id': 'vase', 'label': 'La vase des Joncs', 'terrain': 'swamp', 'cells': '0,6;1,5;2,5;1,6;2,6;3,6', 'when': 'enter',
     'effects': [rnd(40, [toast('La croûte de gel cède : {héros} s\'enfonce dans la vase.', 3000),
                          test('force', 'facile', 'S\'arracher à la vase', [], [STOP, dmg(1), toast('La vase garde une botte et un peu de vous : <b>−1 PV</b>, déplacement arrêté.', 3000)])])]},
]

# ------------------------------------------------------------------ rencontres mineures
minors = [
    {'id': 'pecheur', 'name': 'Un trou de pêche', 'icon': 'eye', 'terrains': ['ice'], 'desc': "Un trou rond dans la glace, et un vieux qui tient sa ligne sans bouger, comme s'il dormait.",
     'activities': [act('pecheurQ', 'eye', 'Demander au pêcheur', 'Il a vu passer quelque chose.', [where('Le vieux ne lève pas les yeux de son trou. « La petite ? Elle est passée sans faire craquer la glace. » Elle est')], once=True)]},
    {'id': 'visage', 'name': 'Glace noire', 'icon': 'skull', 'terrains': ['ice', 'swamp'], 'desc': 'Une plaque de glace noire et transparente, comme une vitre.',
     'activities': [act('visageV', 'skull', 'Regarder sous la glace', 'Volonté : réussite = +1 boost ; échec = −1 boost.',
         [test('volonte', 'normal', 'Regarder sous la glace', [boost(1), toast("Sous la glace, un visage d'enfant, les yeux ouverts. Vous ne détournez pas le regard. Il finit par descendre et disparaître. <b>+1 boost</b>.")],
               [boost(-1), toast("Sous la glace, un visage d'enfant vous regarde, la bouche ouverte, et sa main se pose contre la vôtre, de l'autre côté. <b>−1 boost</b>.")])], once=True)]},
    {'id': 'charrette', 'name': 'Charrette gelée', 'icon': 'bag', 'terrains': ['plains', 'forest', 'village'], 'desc': 'Une charrette de colporteur prise dans les ornières gelées, la bâche raide de givre.',
     'activities': [act('charretteF', 'bag', 'Fouiller la charrette', 'Agilité : quelque chose d\'utile, sans se blesser.',
         [test('agilite', 'normal', 'Fouiller la charrette', [give('herbes')], [rnd(50, [dmg(1), toast('Une planche gelée cède sous votre main, un clou vous écorche : <b>−1 PV</b>.')], [toast('Rien que des débris et des toiles gelées.')])])], once=True)]},
    {'id': 'feuCamp', 'name': 'Feu de bûcheron', 'icon': 'camp', 'terrains': ['forest', 'plains', 'rock'], 'desc': 'Des braises sous la cendre, encore tièdes. Quelqu\'un est passé il y a peu.',
     'activities': [act('feuB', 'camp', 'Raviver les braises', 'Héros présents : +2 PV.', [heal(2, 'here'), toast('Vous soufflez sur les braises jusqu\'à ce qu\'elles reprennent. <b>+2 PV</b>.')], once=True)]},
]

# ------------------------------------------------------------------ niveau
tiles = {k: dict(v) for k, v in MAP['tiles'].items()}
tiles['6,5']['label'] = 'La Fosse aux Dames'
L = {
 'format': 1, 'id': 'etape1', 'title': 'Étape I — Le premier hiver', 'tutorial': False, 'season': 'hiver',
 'glasBase': {'facile': 34, 'normal': 30, 'difficile': 26},
 'boost': {'start': 2, 'max': 5, 'perRound': 1},
 'rules': {'crossBlocked': HAS('barque')}, 'terrainRules': terrainRules,
 'hexMap': MAP['hexMap'], 'tiles': tiles, 'zones': [],
 'places': places, 'cast': cast, 'items': items,
 'minorChance': 0.2, 'minors': minors,
 'quests': {
    'lise': {'title': 'Retrouver Lise', 'hint': "Elle suit la Lente vers l'aval, en dormant, avec de l'avance. Les témoins savent où elle passe.", 'target': 'fosse'},
    'reveil': {'title': 'Réveiller Lise', 'hint': "L'appeler par son nom (le bon), Brindille, ou l'emporter de force.", 'target': 'fosse'},
    'silure': {'title': 'Repousser le Vieux Silure', 'hint': "Il sort quand on lui prend sa part.", 'target': 'fosse'},
    'hamelin': {'title': 'Répondre au sergent Hamelin', 'hint': "Il réclame l'enfant au nom du baron. Vous avez signé.", 'target': 'fosse'},
    'meunier': {'title': 'La roue du meunier', 'hint': "Libérer la roue prise par la glace ; il parlera, et prêtera ses crampons.", 'target': 'moulins'},
    'cataplasme': {'title': 'Le cataplasme du rebouteux', 'hint': "Graisse de loup d'hiver, de la clairière.", 'target': 'rebouteux'},
    'barque': {'title': 'La barque de Ragnier', 'hint': "Vingt sous, ou les morts des Joncs couchés.", 'target': 'ragnier'},
    'leurre': {'title': 'Un enfant de Grève-Basse', 'hint': "Tiennot, le fils de Bertille, pourrait passer pour une autre.", 'target': 'greve'},
    'ordre': {'title': 'Les ordres de la patrouille', 'hint': "Le bivouac de la tourbière.", 'target': 'tourbiere'},
 },
 'intro': [
    {'title': 'Étape I — Le premier hiver', 'image': 'assets/bg/painting1.jpg',
     'text': "Six semaines ont passé. On a enterré Odon, ou ce qu'on a pu redescendre de la Tour, par un matin si froid que la terre a sonné sous les pelles. Pas de prêtre : le père Aubrin n'est jamais revenu, et sa soutane de fête est encore pliée sur son lit. Berthe a lu le psaume elle-même, en se trompant de page.<br><br>Le contrat du baron court jusqu'au printemps. Chaque soir, l'un de vous monte nourrir le fanal. Les cols ont fermé une semaine après, de toute façon.<br><br>Cette nuit, une cloche a sonné. Un seul coup, très bas, très lent, comme si elle sonnait sous la glace. Il n'y a plus de cloche à la chapelle depuis l'été dernier."},
    {'title': 'Le lit trempé', 'image': 'assets/bg/painting2.jpg',
     'text': "Au matin, une vieille femme frappe à la porte de l'auberge, nu-pieds dans la neige. Hersende, la grand-mère de Lise. <i>« Elle n'est pas dans son lit. »</i> Elle le dit comme on annonce qu'il a gelé.<br><br>Le lit de la petite est trempé, comme sorti de l'eau. Sur l'oreiller, des cailloux de rivière rangés en ligne. Des traces de pieds nus descendent vers la Lente, prise par les glaces.<br><br><b>Retrouvez Lise et ramenez-la avant le dernier glas.</b> Elle marche en dormant, vers l'aval, et elle a de l'avance. On ne la voit pas de loin : écoutez ceux qui l'ont vue, et allez où ils disent.<br><br><b>Prenez des notes.</b> Un nom, un numéro de tuile, une phrase dite à voix basse : rien ne vous sera répété."},
    {'title': "L'hiver sur la Lente", 'image': 'assets/bg/painting3.jpg',
     'text': "<b>La glace</b> se traverse, mais elle glisse : à chaque pas sur une tuile de glace, un test d'Agilité ; raté, vous tombez (−1 PV) et votre déplacement s'arrête. <b>Le froid</b> mord ceux qui commencent leur tour sur la glace (−1 boost).<br><br><b>L'eau libre</b> ne se traverse pas sans barque, et la glace cède au fil des glas : l'application vous dira quelles tuiles retourner sur leur côté eau.<br><br>Au milieu du fleuve, <b>la Fosse aux Dames</b> ne gèle jamais."},
    {'title': 'Sélène', 'image': 'assets/bg/painting2.jpg', 'cond': PARTY('selene'),
     'text': "Grève-Basse est à une demi-journée en aval. Le village des passeurs, sur ses pilotis. Sélène n'y a pas remis les pieds depuis une nuit de ses treize ans, et une barque qui n'était pas à elle.<br><br>Son capuchon est bien enfoncé. Personne ne lui a jamais demandé d'où elle venait. Ce n'est pas aujourd'hui que ça va commencer."},
 ],
 'victoryText': {'title': 'Le premier hiver', 'image': 'assets/bg/painting4.jpg',
     'text': "Hersende vous regarde longtemps, de ses yeux gris de fleuve.<br><br>« C'était le premier hiver, dit-elle. <b>Il y en a trois.</b> »<br><br>Et elle ferme la porte.<br><br>Ce soir-là, au coin du feu de Berthe, quelqu'un se rappelle ce qu'a dit Ragnier, le passeur : il y a six semaines, il a fait passer un prêtre en soutane, de nuit, avec un gros livre sous le bras. <b>Il allait vers Merlange.</b><br><br><small>L'Étape I est terminée. Gardez vos notes : la campagne se souviendra de ce que vous avez fait de l'enfant, du contrat, et de ce que vous avez décroché au calvaire.</small>"},
 'defeatText': {'title': 'La Fosse aux Dames', 'image': 'assets/bg/painting2.jpg',
     'text': "Le dernier glas sonne sous la glace. Lise lève le pied au-dessus de l'eau noire, et l'eau la prend sans un bruit. Les noyés inclinent la tête. La glace se referme en dentelle sur le bord de la Fosse.<br><br>Ragnier la repêchera au printemps, deux sous pour le baron. Hersende accrochera la chemise au calvaire.<br><br><small>Recommencez l'étape : la Lente a tout son temps. Pas vous.</small>"},
 'dialogues': D,
 'talk': {
    'hersende': [{'dialogue': 'hersende'}],
    'lise': [{'cond': F('liseReveillee'), 'dialogue': 'lise_reveillee'}, {'dialogue': 'lise_somnambule'}],
    'meunier': [{'dialogue': 'meunier'}],
    'gonthier': [{'dialogue': 'gonthier'}],
    'bertille': [{'dialogue': 'bertille'}],
    'mahaut': [{'dialogue': 'mahaut'}],
    'ragnier': [{'dialogue': 'ragnier'}],
    'refugie': [{'dialogue': 'refugie'}],
    'hamelin': [{'dialogue': 'hamelin_route'}],
    'hamelinFosse': [{'cond': ALL(NF('decisionHamelin'), NF('combatHamelin')), 'dialogue': 'hamelin_fosse'}],
 },
 'idleLine': {'baron': "Le baron est à Merlange.", 'hamelinFosse': "Hamelin attend, les bras croisés, que ses hommes aient fini."},
 'afterTalk': {
    'lise_somnambule': after_lise,
    'hamelin_fosse': [IF(ALL(F('combatHamelin'), NF('combatLance')), [setf('combatLance'), despawn('hamelinFosse'), wave('combatHamelin'),
                         toast('Retirez la figurine <b>Sergent</b> et reposez-la avec ses <b>Soldats</b> : Hamelin et ses hommes attaquent. Faites-le plier.', 7000)]),
                      IF(F('decisionHamelin'), FIN_SEQ)],
 },
 'onReveal': {
    'clairiere': [toast('Des grognements sous la neige, entre les arbres.')],
    'joncs': [toast("Des silhouettes debout dans l'eau des marais, immobiles, tournées vers l'aval.")],
    'fosse': [toast("Au milieu du fleuve, une eau noire qui tourne et ne gèle pas.")],
    'tourbiere': [toast('La fumée d\'un feu couvert, au fond de la tourbière.')],
 },
 'onEnter': {
    'ragnier': [IF(ALL(HERO('selene'), NF('seleneCapuchon')), [setf('seleneCapuchon'), toast('Sélène a remonté son capuchon avant la première passerelle. Elle marche derrière les autres, ce qui ne lui ressemble pas.', 6000)])],
 },
 'glasEvents': glasEvents,
 'onDefeat': on_defeat,
 'remember': [
    {'key': 'acte1.premierHiver', 'value': 'true'},
    {'key': 'acte1.bonnetAelis', 'flag': 'bonnetPris'},
    {'key': 'acte1.pretreMerlange', 'value': 'true'},
    {'key': 'acte1.colinConnu', 'flag': 'colinConnu'},
 ],
}
exec(open(ROOT + 'tools/acte1/etape1/vie.py').read())  # de la vie sur chaque tuile
json.dump(L, open(ROOT + 'levels/etape1.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(json.dumps(L)))
