# Génère levels/etape3.json — Étape III, La Source.  python3 gen.py
import json, os
ROOT = '/home/user/Boardgame'
MAP = json.load(open(f'{ROOT}/levels/maps/etape3.map.json'))

# ------------------------------------------------------------------ briques
def toast(t): return {"type": "toast", "text": t}
def narr(title, text, img='assets/bg/painting3.jpg'): return {"type": "narrate", "title": title, "text": text, "image": img}
def setf(f, v=True): return {"type": "set", "flag": f, "value": v}
def flag(f): return {"type": "flag", "flag": f}
def nflag(f): return {"type": "notFlag", "flag": f}
def has(i): return {"type": "has", "item": i}
def nhas(i): return {"type": "notHas", "item": i}
def mem(k): return {"type": "memory", "key": k}
def NOT(c): return {"type": "not", "cond": c}
def ALL(*c): return {"type": "all", "conds": list(c)}
def ANY(*c): return {"type": "any", "conds": list(c)}
def hero(h): return {"type": "heroIs", "hero": h}
def party(h): return {"type": "inParty", "hero": h}
def alive(c): return {"type": "alive", "cast": c}
def IF(c, then, els=None): return {"type": "if", "cond": c, "then": then, "else": els or []}
def test(stat, diff, label, ok, ko, mod=0): return {"type": "test", "stat": stat, "diff": diff, "mod": mod, "label": label, "success": ok, "fail": ko}
def rnd(ch, then, els=None): return {"type": "random", "chance": ch, "then": then, "else": els or []}
def dmg(n, who='active', lethal=False): return {"type": "damage", "n": n, "who": who, "lethal": lethal}
def heal(n, who='active'): return {"type": "heal", "n": n, "who": who}
def boost(n, who='active'): return {"type": "boost", "n": n, "who": who}
def give(i, n=1): return {"type": "give", "item": i, "n": n}
def take(i): return {"type": "take", "item": i}
def qs(q): return {"type": "questStart", "quest": q}
def qd(q): return {"type": "questDone", "quest": q}
def glas(n): return {"type": "glas", "n": n}
def glasMax(n): return {"type": "glasMax", "n": n}
def rem(k, v='true'): return {"type": "remember", "key": k, "value": v}
def rep(npc, n): return {"type": "rep", "npc": npc, "n": n}
def reveal(p): return {"type": "revealPlace", "place": p}
def wave(w): return {"type": "spawnWave", "wave": w}
def despawn(c): return {"type": "despawn", "cast": c}
def dlg(d, npc): return {"type": "dialogue", "dialogue": d, "npc": npc}
def wound(who='active'): return {"type": "wound", "who": who}
def xp(n, who='all'): return {"type": "xp", "n": n, "who": who}
def move(p, who='active'): return {"type": "moveHero", "place": p, "who": who}
def counter(k, n=1): return {"type": "counter", "key": k, "n": n}
def cnt(k, n): return {"type": "counter", "key": k, "n": n}
def ccond(k, n): return {"type": "counter", "key": k, "n": n}
def status(s, who='active'): return {"type": "status", "status": s, "who": who}
def choose(title, text, options): return {"type": "choose", "title": title, "text": text, "options": options}
def opt(label, effects, cond=None, need=None):
    o = {"label": label, "effects": effects}
    if cond: o["cond"] = cond
    if need: o["need"] = need
    return o
def act(id, icon, label, desc, effects, once=False, cond=None, need=None, hideIf=None, blocked=False):
    a = {"id": id, "icon": icon, "label": label, "desc": desc, "once": once, "effects": effects}
    if cond: a["cond"] = cond
    if need: a["need"] = need
    if hideIf: a["hideIf"] = hideIf
    if blocked: a["blockedByEnemies"] = True
    return a
def N(s, t, next=None, **kw):
    n = {"s": s, "t": t, "next": next}
    n.update(kw)
    return n
def C(t, next=None, **kw):
    c = {"t": t, "next": next}
    c.update(kw)
    return c
def T(stat, diff, label, success, fail, sE=None, fE=None, mod=0):
    return {"stat": stat, "diff": diff, "mod": mod, "label": label, "success": success, "fail": fail, "successEffects": sE or [], "failEffects": fE or []}
def V(cond, t): return {"cond": cond, "t": t}

BR = '<br><br>'

# ------------------------------------------------------------------ objets
_E1 = json.load(open(f'{ROOT}/levels/etape1.json'))['items']
items = {k: _E1[k] for k in ('herbes', 'medaillon', 'bonnet')}   # cartes partagées : définition identique (même carte imprimée)
items.update({
 "carnet": {"name": "Carnet d'Aldegonde", "icon": "scroll", "desc": "Un carnet de peau roussi, trouvé sous l'âtre de la cabane de la Rousse.", "code": "O-30", "type": "relique", "art": "carnet", "keep": True,
            "effect": "« Qu'on m'enterre là où Josse jouait, sous le pommier de la Combe. » Conservé dans la campagne."},
 "silexPierrefeu": {"name": "Sac de silex de Pierrefeu", "icon": "rune", "desc": "Des silex noirs du banc du bas, donnés par Douce.", "code": "O-31", "type": "relique", "art": "sacSilex", "keep": True,
                    "effect": "Des silex noirs du banc du bas, qui chantent sous l'acier. Une forge saura quoi en faire. Conservé."},
 "ordreBaron": {"name": "Ordre signé du baron", "icon": "scroll", "desc": "L'ordre de détruire la pierre de la Source, signé et scellé aux armes de Merlange.", "code": "O-32", "type": "relique", "art": "ordreBaron", "keep": True,
                "effect": "« Détruire la pierre, et n'en rien rapporter. » Signé Guérin de Merlange. Une preuve. Conservé."},
 "outre": {"unique": True, "name": "Outre de Pierrefeu", "icon": "flask", "desc": "Une outre de peau, pleine d'une eau qui sent la pierre.", "code": "O-33", "type": "equip", "art": "outre",
           "effect": "Tant que le groupe la possède : en bas, un test de Force raté ne coûte plus de boost (chaleur)."},
 "couvertures": {"unique": True, "name": "Couvertures des bergers", "icon": "bag", "desc": "Des couvertures de laine brute qui sentent le mouton et la fumée.", "code": "O-34", "type": "equip", "art": "couvertures",
                 "effect": "Tant que le groupe les possède : le froid (neige, glace) ne fait plus perdre de PV."},
 "cordeMorel": {"unique": True, "name": "Corde des Morel", "icon": "key", "desc": "Trente brasses de chanvre goudronné, prêtées par Jacquet Morel.", "code": "O-35", "type": "equip", "art": "cordeMorel",
                "effect": "Tant que le groupe la possède : les tests d'Agilité des crevasses et des passerelles sont faciles."},
 "baume": {"name": "Baume de résine", "icon": "herb", "desc": "Un pot de résine de pin cuite avec de la graisse.", "code": "O-36", "type": "conso", "art": "baume",
           "useEffects": [heal(2), status('cure')], "useCond": {"type": "wounded"}, "useNeed": "le héros actif n'a pas besoin de soins.",
           "effect": "Utiliser : soigne 2 PV au héros actif et guérit le poison. Défaussez la carte."},
 "masse": {"unique": True, "name": "Masse du banc du bas", "icon": "attack", "desc": "La masse de Garin, le père de Brann. Le manche est poli par deux mains différentes.", "code": "O-37", "type": "equip", "art": "masse",
           "effect": "Brann la porte : +1 dégât à ses attaques pendant cette étape."},
 "clocheMeneuse": {"name": "Cloche de la meneuse", "icon": "bell", "desc": "Une cloche de bronze cabossée, au collier de cuir rongé.", "code": "O-38", "type": "quete", "art": "clocheMeneuse",
                   "effect": "La cloche de la brebis meneuse d'Anseau, retrouvée dans la combe aux loups. À rapporter au refuge."},
})

# ------------------------------------------------------------------ carte
tiles = {k: {kk: vv for kk, vv in v.items() if kk in ('terrain', 'code', 'label', 'blocked', 'zone')} for k, v in MAP['tiles'].items()}
mp = MAP['places']
def cell(pid): return mp[pid]['cell']

SNOW_ICE = [k for k, v in tiles.items() if v['terrain'] in ('snow', 'ice')]
FROID = [k for k in SNOW_ICE if k not in ('1,1', '2,5')]          # grottes et refuge : à l'abri
GORGES = ['5,2', '4,3', '5,3', '6,3', '3,4', '4,4', '5,4', '6,4', '4,5', '5,5', '6,5']
HAUT = [k for k in tiles if int(k.split(',')[1]) <= 3 and k != '3,0']   # retour de la Source : embuscade
ENSEVELIS = [k for k in tiles if int(k.split(',')[1]) <= 4]           # sous l'avalanche
for k in GORGES: assert tiles[k]['terrain'] == 'rock', k

HEROS = ['aldric', 'ysolde', 'brann', 'selene']

# ------------------------------------------------------------------ lieux
places = []
def place(pid, teaser, desc, activities, name=None, terrain=None, cell_=None, **kw):
    p = {"id": pid, "name": name or mp[pid]['name'], "terrain": terrain or mp[pid]['terrain'], "cell": cell_ or mp[pid]['cell'], "teaser": teaser, "desc": desc, "activities": activities}
    p.update(kw)
    places.append(p)

LETTRE_IDE = ("<i>Ma fille,</i> (elle écrit ainsi à tout le monde, même au baron)<br><br>"
  "<i>Voici la page de la chronique, recopiée au propre : « L'hiver du pont, la bourgmestre est montée à la Source, dans les Dents Grises, pour parler à la Dame. Elle en est redescendue seule et n'a plus parlé à personne. »<br><br>"
  "La Source est sous la glace dix mois sur douze. Cette année, il n'y a pas de glace. Si vous voulez savoir ce que votre bourgmestre a promis, c'est maintenant ou dans trente ans.<br><br>"
  "Le chemin passe par Pierrefeu. Les carriers savent le reste. Ne buvez pas l'eau de la Source sans y être invités.</i><br><br>— Ide, prieure de Sainte-Aude")

place('routeHaut', "Une route de pierres sèches qui monte vers les Dents Grises.",
      "La route du Haut-Pays, poussiéreuse, entre deux murets écroulés. En contrebas, la plaine. En haut, la montagne. C'est ici qu'il faudra revenir.",
      [act('lettreIde', 'scroll', "Relire la lettre de Mère Ide", "Ce qu'elle a recopié de la chronique.", [narr("La lettre de Mère Ide", LETTRE_IDE, 'assets/bg/painting3.jpg'), toast("<i>Le chemin passe par Pierrefeu, au nord.</i>")], once=True),
       act('borne', 'eye', "Lire la borne du chemin", "Intelligence facile : une vieille borne gravée.", [
           test('intelligence', 'facile', "Déchiffrer la borne", [toast("Sous la mousse : <b>PIERREFEU · II LIEUES</b>, et plus bas, presque effacé, <b>SOURCE</b>, avec un cercle et une flamme. Quelqu'un a gratté le mot avec une pointe, il y a longtemps."), boost(1)],
                [toast("Les lettres sont mangées par le lichen. Vous perdez un moment à gratter : <b>−1 boost</b>."), boost(-1)])], once=True)],
      start=True, poi={"icon": "flag", "label": "Route"})

place('pins', "Une forêt de pins qui sent la résine chaude.",
      "Des pins tordus, de la résine qui coule comme du miel, et un bourdonnement d'insectes. Ici, l'ombre est la seule chose qui ne coûte rien.",
      [act('resine', 'herb', "Récolter de la résine", "Agilité : un baume contre les brûlures ; les souches abritent des vipères.", [
           test('agilite', 'normal', "Fouiller les souches", [give('baume'), toast("La résine colle aux doigts, mais le pot se remplit.")],
                [toast("Un sifflement sous la souche : <b>des vipères !</b>"), wave('viperes'), give('baume')])], once=True, blocked=True),
       act('ombre', 'camp', "Souffler à l'ombre", "Héros présents : +1 PV.", [heal(1, 'here'), toast("Dix minutes à l'ombre d'un pin. Le monde redevient à peu près supportable.")], once=True)])

place('pierrefeu', "Des cabanes de pierre sèche accrochées au versant, et le bruit des masses.",
      "Le village des carriers, collé à la carrière comme un nid d'hirondelles. Une poussière grise se colle aux dents. Partout, des treuils et des rampes.",
      [act('chant', 'camp', "Rester pour le chant du soir", "+1 glas. Repos complet des héros présents. Le soir, Douce et ses carriers chantent.", [], once=True),
       act('repas', 'heart', "Manger avec les carriers", "Héros présents : +2 PV.", [heal(2, 'here'), toast("Du pain dur, du fromage de chèvre, et une soupe où la cuillère tient debout. Personne ne parle en mangeant.")], once=True)],
      poi={"icon": "camp", "label": "Pierrefeu"})

place('carriere', "Des gradins taillés dans la montagne, et des rognons de silex noir.",
      "La carrière : des bancs de calcaire en escalier, des treuils qui grincent, des hommes gris de poussière. Entre deux bancs, des rognons de silex noirs comme de la nuit.",
      [act('treuil', 'force', "Aider au treuil", "Force : réussite +1 boost ; échec −1 PV.", [
           test('force', 'normal', "Tenir la corde du treuil", [boost(1), rep('douce', 1), toast("Le bloc monte, se pose. Un carrier vous tape sur l'épaule sans un mot : <b>+1 boost</b>.")],
                [dmg(1), toast("La corde file et vous brûle les paumes : <b>−1 PV</b>. Quelqu'un rattrape le bloc à votre place.")])], once=True),
       act('banc', 'force', "Tenir le banc du bas", "Brann, jusqu'au soir. Force (difficile) ; +1 glas.", [
           glas(1),
           IF(flag('eboulParle'),
              [test('force', 'normal', "Tenir le banc du bas jusqu'au soir", [setf('bancTenu'), qd('banc'), toast("Brann frappe tout l'après-midi, à la mesure des autres. Personne ne lui adresse la parole. Le banc s'ouvre proprement.<br><i>Le soir, à Pierrefeu, on chante.</i>")],
                    [dmg(2), toast("Le banc se fend de travers, un éclat ouvre l'avant-bras de Brann : <b>−2 PV</b>. Il faudra recommencer.")])],
              [test('force', 'difficile', "Tenir le banc du bas jusqu'au soir", [setf('bancTenu'), qd('banc'), toast("Brann frappe tout l'après-midi, à la mesure des autres. Personne ne lui adresse la parole. Le banc s'ouvre proprement.<br><i>Le soir, à Pierrefeu, on chante.</i>")],
                    [dmg(2), toast("Le banc se fend de travers, un éclat ouvre l'avant-bras de Brann : <b>−2 PV</b>. Il faudra recommencer.")])])],
           cond=ALL(hero('brann'), flag('brannBanc'), nflag('bancTenu')), need="que Brann ait pris la masse de son père"),
       act('deblais', 'eye', "Fouiller les déblais", "Intelligence : ce que les carriers jettent.", [
           test('intelligence', 'normal', "Trier les déblais", [give('herbes'), toast("Sous les éclats, une gourde oubliée et un sachet d'herbes de montagne, sèches et encore bonnes.")],
                [rnd(50, [dmg(1), toast("Un pan de déblais glisse et vous écorche le tibia : <b>−1 PV</b>.")], [toast("Rien que des éclats et de la poussière.")])])], once=True)],
      poi={"icon": "force", "label": "Carrière"})

place('cabaneRousse', "Une ruine au-dessus de la carrière, et un sorbier qui pousse au milieu.",
      "La cabane de la Rousse : le toit est tombé depuis deux siècles, un sorbier a poussé au milieu. Autour, des centaines de pierres taillées, parfaites, empilées en murets qui ne ferment rien.",
      [act('atre', 'lock', "Fouiller sous l'âtre", "Agilité : desceller les pierres du foyer sans tout faire tomber.", [
           test('agilite', 'normal', "Desceller les pierres de l'âtre", [give('carnet'), toast("Sous l'âtre, une cavité ; dans la cavité, une boîte de fer rongée ; dans la boîte, un <b>carnet de peau</b>, roussi, collé par l'humidité.")],
                [dmg(1), give('carnet'), toast("Le manteau de la cheminée s'effondre sur votre bras (<b>−1 PV</b>). Dans les gravats, une boîte de fer rongée, et dedans un <b>carnet de peau</b>.")])], once=True),
       act('lireCarnet', 'scroll', "Décoller les pages du carnet", "Intelligence (difficile) : combien de pages sauver ? Ysolde sait faire.", [], once=True, cond=has('carnet'), need="le carnet d'Aldegonde"),
       act('pierresTaillees', 'rune', "Examiner les pierres taillées", "Intelligence facile.", [
           test('intelligence', 'facile', "Examiner les pierres", [narr("La marque de la Rousse", "Sur chaque pierre, au même endroit, la même marque : <b>un cercle, et une flamme à l'intérieur</b>. Des voussoirs, des clés de voûte, des pierres d'angle : de quoi bâtir un deuxième pont. Personne ne les a jamais descendues." + BR + "Vingt ans de travail pour rien, ou pour quelqu'un.", 'assets/bg/painting3.jpg'), setf('marqueVue'), boost(1)],
                [toast("Des pierres. Beaucoup de pierres. Vous ne voyez pas ce qu'elles ont de particulier, et le soleil tape.")])], once=True)],
      poi={"icon": "rune", "label": "Cabane"})

place('litSec', "Le lit du fleuve, à sec : des pierres vertes et des barques mortes.",
      "Le lit de la Lente, à nu. Ses pierres vertes, ses squelettes de barques, des choses qu'il vaut mieux ne pas regarder de près. Au milieu, un filet d'eau qu'un enfant enjambe.",
      [act('remplir', 'drop', "Remplir une outre au filet d'eau", "Une outre contre la chaleur.", [give('outre'), toast("L'eau est tiède et sent la vase, mais c'est de l'eau.")], once=True, hideIf=has('outre')),
       act('fondLit', 'eye', "Fouiller le fond du lit", "Volonté : ne pas regarder de trop près.", [
           test('volonte', 'normal', "Ne pas regarder de trop près", [give('herbes'), toast("Dans la coque d'une barque retournée, un sac de colporteur qui a séché au soleil. Dedans, des herbes encore bonnes. Vous ne regardez pas ce qu'il y a sous la coque.")],
                [boost(-1), toast("Sous une barque retournée, des petits os, très propres, rangés comme on range des cuillères. Vous avez regardé. <b>−1 boost</b>.")])], once=True)],
      poi={"icon": "drop", "label": "Lit asséché"})

place('croix', "Une croix de bois, et des noms gravés au couteau.",
      "Au bord du chemin, la croix des carriers. Sur la traverse et sur le pied, des noms gravés au couteau, des dates. Le dernier nom est le plus net.",
      [act('noms', 'cross', "Lire les noms", "Ceux que la montagne a gardés.", [
           IF(party('brann'), [narr("La croix des carriers", "Les noms des carriers morts sous la montagne, gravés au couteau, un par un, depuis deux cents ans. Le dernier est le plus profond : <b>GARIN</b>, et une date, il y a dix-sept ans." + BR + "Brann passe le pouce dessus, une fois, comme on essuie une vitre. Il ne dit rien. Personne ne lui demande rien.", 'assets/bg/painting2.jpg'), boost(1, 'brann')],
              [narr("La croix des carriers", "Les noms des carriers morts sous la montagne, gravés au couteau, un par un, depuis deux cents ans. Certains sont suivis d'un chiffre : les jours qu'on a mis à les sortir. Le dernier est le plus profond : <b>GARIN</b>, et un 3." + BR + "Au pied de la croix, des silex noirs déposés comme des fleurs.", 'assets/bg/painting2.jpg')])], once=True),
       act('recueil', 'boost', "Se recueillir", "Volonté facile : +1 boost.", [
           test('volonte', 'facile', "Se recueillir", [boost(1), toast("Le vent passe dans les noms. Vous repartez plus droit : <b>+1 boost</b>.")], [toast("Vous restez là un moment sans rien trouver à dire.")])], once=True)],
      name="Croix des carriers", terrain='plains', cell_=[3, 8], poi={"icon": "cross", "label": "Croix"})

place('refuge', "Une cabane de pierre au toit de lauzes, et une odeur de fumée.",
      "Le refuge des bergers : quatre murs épais, un toit de lauzes, une cheminée qui tire mal. Dedans, il fait presque chaud. Dehors, il ne fait plus du tout l'été.",
      [act('dormirRefuge', 'camp', "Dormir au refuge", "+1 glas. Repos complet des héros présents.", [glas(1), {"type": "restHere"}, toast("Une nuit au chaud, sur la paille qui pique. Le froid reste dehors : <b>+1 glas</b>.")]),
       act('volCouv', 'lock', "Emprunter des couvertures sans demander", "Agilité (difficile) : pendant qu'Anseau a le dos tourné.", [
           test('agilite', 'difficile', "Prendre les couvertures sans être vu", [give('couvertures'), qd('couvertures'), toast("Trois couvertures roulées sous le bras, et Anseau qui grogne contre son feu. Il ne s'est aperçu de rien.")],
                [dmg(1), setf('anseauFache'), toast("Le bâton d'Anseau vous attrape le poignet : <b>−1 PV</b>. « Voleurs ! Les loups, au moins, ils ne font pas semblant de dire bonjour. »")])],
           once=True, cond=ALL(nhas('couvertures'), nflag('couvDonnees')))],
      poi={"icon": "camp", "label": "Refuge"})

place('combe', "Une combe de pins noirs. Des os rongés sur le sentier.",
      "Une combe étroite, des pins noirs, une odeur de fauve. Des os de mouton rongés, et de la laine accrochée aux branches basses.",
      [act('taniere', 'herb', "Fouiller la tanière", "Ce que les loups ont laissé.", [give('clocheMeneuse'), give('herbes'), toast("Dans la tanière, sous la laine et les os : une <b>cloche de bronze</b> au collier rongé, et des herbes écrasées par les bêtes.<br><i>Anseau, au refuge, voudra la revoir.</i>")], once=True, blocked=True)],
      name="Combe aux loups", terrain='forest', cell_=[1, 5], poi={"icon": "skull", "label": "Combe"})

place('col', "Un passage entre deux dents de pierre. Il y neige même en août.",
      "Le col des Dents Grises : un couloir de neige sale entre deux falaises. Le vent y siffle sans arrêt. Plus haut, on devine le glacier.",
      [act('cairn', 'rune', "Lire le cairn des bergers", "Intelligence : les bergers marquent les passages.", [
           test('intelligence', 'normal', "Lire les marques du cairn", [reveal('grottes'), reveal('glacier'), toast("Trois pierres plates en équilibre : « abri à gauche, glace au milieu, ne pas s'arrêter ». Les <b>grottes de glace</b> et le <b>glacier</b> apparaissent.")],
                [boost(-1), toast("Des pierres empilées. Vous tournez autour un moment dans le vent : <b>−1 boost</b>.")])], once=True)],
      poi={"icon": "rune", "label": "Col"})

CHUTE_PASSERELLE = IF(has('corde'), [toast("Une planche cède. Encordés, vous restez pendus au filin, sans mal, et vous remontez en bas. Il faudra recommencer.")],
                      [dmg(2), toast("Une planche cède. Vous vous rattrapez au filin, l'épaule contre la roche : <b>−2 PV</b>. Vous êtes toujours en bas.")])
place('gorges', "Un couloir de roche chaude. Des passerelles de corde au-dessus du vide.",
      "Les gorges : la Lente passe ici au printemps, en grondant. En été, la roche chauffe comme un four, et les parois tombent par plaques. Des passerelles de corde enjambent les ressauts.",
      [act('passerelle', 'move', "Prendre les passerelles", "Agilité : rejoint le haut des gorges ; échec : −2 PV.", [
           IF(has('cordeMorel'),
              [test('agilite', 'facile', "Traverser les passerelles (corde des Morel)", [move('hautGorges'), toast("Avec la corde des Morel en main courante, on traverse presque sans regarder en bas.")], [CHUTE_PASSERELLE])],
              [test('agilite', 'normal', "Traverser les passerelles", [move('hautGorges'), toast("La passerelle tangue, grince, tient.")], [CHUTE_PASSERELLE])])],
           cond=nflag('pierreLue'), need="(on ne remonte pas après la Source)"),
       act('retendre', 'force', "Aider Jacquet à retendre un filin", "Force : il prête une corde en échange.", [
           test('force', 'normal', "Retendre le filin", [give('cordeMorel'), qd('corde'), toast("Le filin chante sous la tension. Jacquet vous jette une <b>corde</b> roulée : « Vous me la rendrez. Ou vous serez morts, et je la reprendrai sur vous. »")],
                [dmg(1), toast("Le filin vous échappe et vous fouette l'avant-bras : <b>−1 PV</b>. « Encore une fois, et doucement. »")])],
           cond=nhas('cordeMorel'))],
      poi={"icon": "move", "label": "Passerelles"})

place('hautGorges', "La sortie des gorges, sous un ciel trop grand.",
      "Le haut des gorges : un balcon de roche au-dessus du vide. D'ici, on voit le glacier, gris et sale, et au-dessus le cirque noir.",
      [act('cheminee', 'force', "Escalader la cheminée", "Force : un raccourci vers le cirque noir ; échec : −1 PV.", [
           test('force', 'normal', "Escalader la cheminée", [move('cirque'), toast("Une fente dans la roche, assez large pour un homme. Vous en sortez au bord du <b>cirque noir</b>.")],
                [dmg(1), toast("La roche s'effrite sous vos doigts : vous redescendez plus vite que vous n'étiez monté. <b>−1 PV</b>.")])],
           cond=nflag('pierreLue'), need="(à la descente, on ne remonte pas)"),
       act('devaler', 'move', "Dévaler la cheminée", "Agilité : redescendre aux gorges d'un coup ; échec : −2 PV.", [
           test('agilite', 'normal', "Dévaler la cheminée", [move('gorges'), toast("Vous descendez sur le dos, les talons en avant, dans un ruisseau de cailloux.")],
                [dmg(2), move('gorges'), toast("Vous arrivez en bas, mais pas dans l'ordre prévu : <b>−2 PV</b>.")])],
           cond=flag('pierreLue'), need="(d'abord la Source)")],
      poi={"icon": "move", "label": "Haut des gorges"})

place('glacier', "Une langue de glace grise, pleine de crevasses bleues.",
      "Le glacier : sale, gris, troué de crevasses bleues qui descendent plus loin que la lumière. Dans la glace, parfois, on voit des choses : un sac, une main, une figure aux yeux ouverts qui regarde vers le haut.",
      [act('morts', 'eye', "Regarder les morts dans la glace", "Volonté : soutenir leur regard.", [
           test('volonte', 'normal', "Soutenir le regard des morts", [narr("Les morts du glacier", "Des hommes, des femmes, un mulet encore bâté. Une femme tient contre elle un paquet de linge. Un homme a les mains jointes. Ils ont des habits de toutes les époques. Tous regardent vers le haut, vers la Source." + BR + "D'autres sont montés parler à la Dame. Ils ne sont pas redescendus.", 'assets/bg/painting2.jpg'), boost(1)],
                [toast("Une des figures cligne des yeux. Puis une autre. <b>La glace craque : les morts se lèvent !</b>"), wave('mortsGlacier')])], once=True),
       act('seleneMorts', 'eye', "Descendre vers les morts", "Sélène. Une fille de passeur sait ce qu'on fait des noyés.", [
           narr("Les morts de la glace", "Sélène s'accroupit au bord d'une crevasse. Sous la glace, à portée de bras, un homme en manteau de drap, une bourse à la ceinture, les yeux ouverts." + BR +
                "À Grève-Basse, son père sortait les noyés de l'eau pour deux sous pièce. Elle l'aidait. Il lui avait appris une seule chose : <b>on ne regarde pas les visages</b>. On regarde les poches.", 'assets/bg/painting2.jpg'),
           choose("Les morts de la glace", "Le couteau de Sélène est déjà dans sa main. La glace est mince, ici.", [
               opt("Fouiller les poches, sans regarder", [give('eaudevie'), give('herbes'), rem('selene.glacier', 'poches'),
                   toast("Ses mains vont toutes seules : une gourde, un sachet d'herbes, une bourse vide. Elle ne lève pas les yeux une seule fois. <b>Cartes R-04 et O-01</b>.")]),
               opt("Regarder les visages, un par un", [boost(2), xp(5, 'selene'), rem('selene.glacier', 'visages'),
                   toast("Une vieille femme. Un garçon de quinze ans. Un homme qui sourit. Sélène les regarde tous, longtemps. Elle n'avait jamais regardé un noyé en face. Elle ne sait pas pourquoi ça la soulage. <b>+2 boosts</b>.")])])],
           once=True, cond=hero('selene'), need="que ce soit Sélène qui descende", hideIf=NOT(party('selene'))),
       act('glissade', 'move', "Descendre en glissade", "Agilité (difficile) : jusqu'au refuge d'un seul trait ; échec : −2 PV.", [
           test('agilite', 'difficile', "Glisser sur le glacier", [move('refuge'), toast("Vous dévalez la langue de glace sur les fesses, en hurlant. C'est la chose la plus rapide que vous ayez jamais faite.")],
                [dmg(2), {"type": "stopMove"}, rnd(40, [wound(), toast("Vous partez de travers, droit sur une crevasse. Le bord vous arrête, pas en douceur : <b>−2 PV et une Blessure</b>.")], [toast("Vous partez de travers et finissez dans un banc de neige dure : <b>−2 PV</b>.")])])],
           cond=flag('pierreLue'), need="(à la descente seulement)")],
      poi={"icon": "eye", "label": "Glacier"})

place('grottes', "Des grottes bleues sous le glacier, à l'abri du vent.",
      "Des grottes de glace, bleues comme le fond d'un œil. Le vent n'entre pas. Il fait froid, mais d'un froid immobile, presque doux. Au fond, une forme assise.",
      [act('abri', 'camp', "S'abriter dans la grotte", "+1 glas. Repos complet des héros présents.", [glas(1), {"type": "restHere"}, toast("Vous dormez serrés les uns contre les autres. Personne ne rêve : <b>+1 glas</b>.")]),
       act('fondGrotte', 'eye', "Approcher la forme assise", "Intelligence : qui était-ce ?", [
           qs('ancelin'),
           test('intelligence', 'normal', "Comprendre qui était cet homme", [narr("L'homme de la grotte", "Un homme assis, le dos à la glace, gelé depuis si longtemps qu'il n'a pas une ride. Un berger, ou un paysan d'en bas : des sabots, une veste de drap. Sur ses genoux, une <b>poupée de bois à deux têtes</b>, deux petites filles taillées dos à dos dans le même morceau de hêtre." + BR + "Sous son bonnet, un papier plié, presque lisible : <i>« Ancelin, de Vieille-Ronce. Je suis monté demander qu'on me la rende. Je ne redescendrai pas sans elle. »</i>" + BR + "Il y a soixante ans, la Lente a pris une petite fille à Vieille-Ronce. Elle avait une jumelle.", 'assets/bg/painting2.jpg'), give('herbes', 2), qd('ancelin'), xp(5)],
                [dmg(1), narr("L'homme de la grotte", "Un homme assis contre la glace, en sabots, une poupée de bois sur les genoux. Pendant que vous vous penchez, un pan de glace se détache du plafond et vous entaille l'épaule (<b>−1 PV</b>). Quand vous regardez à nouveau, vous ne voyez plus que la poupée : deux petites filles taillées dos à dos dans le même bois.", 'assets/bg/painting2.jpg'), give('herbes'), qd('ancelin')])], once=True)],
      poi={"icon": "eye", "label": "Grottes"})

place('cirque', "Un cirque de pierre noire, et une hutte de branches.",
      "Le cirque noir : une falaise en demi-lune, si sombre qu'elle boit la lumière. Au pied, une hutte de branches et de peaux, trois chèvres, et une odeur de lait.",
      [act('lait', 'heart', "Partager le lait de chèvre", "Héros présents : +2 PV.", [heal(2, 'here'), setf('mabilePolie'), toast("Le lait est tiède. C'est le seul défaut qu'il ait.")], once=True)],
      poi={"icon": "camp", "label": "Hutte de Mabile"})

PIERRE_TXT = ("<i>« Gèle jusqu'au fond, Lente, et porte mes pierres jusqu'au dégel. Tiens-toi dans ton lit tant que le pont tiendra. "
              "Quand ton fanal aura vu trente hivers, prends le plus jeune de mon sang, <b>moi qui te parle</b>, et que le pont tienne. »</i>")
place('source', "Un bassin noir au fond d'un cirque, et une pierre levée.",
      "La Source : un bassin rond, parfaitement immobile, si sombre qu'on n'y voit pas son reflet. L'eau en sort par en dessous, sans bruit. Une pierre levée se dresse à moitié dans l'eau. Un fleuve qui fait trembler un pays naît là, d'un trou d'eau qu'on traverserait en dix brasses.",
      [act('examiner', 'eye', "Examiner la pierre levée", "En plein jour.", [
           IF(mem('prologue.autelVu'),
              [narr("La pierre levée", "Une pierre levée, plus haute qu'un homme, à moitié dans l'eau. Au sommet, gravées puis usées par le temps, <b>une dame et de l'eau</b> : la même dame que sur la vieille pierre de l'autel, à la chapelle de la Brume. Dessous, des lignes de lettres que les doigts sentent et que les yeux ne lisent pas." + BR + "Il faudra une lumière rasante.", 'assets/bg/painting3.jpg')],
              [narr("La pierre levée", "Une pierre levée, plus haute qu'un homme, à moitié dans l'eau. Au sommet, gravées puis usées par le temps, <b>une dame et de l'eau</b>. Dessous, des lignes de lettres que les doigts sentent et que les yeux ne lisent pas." + BR + "Il faudra une lumière rasante.", 'assets/bg/painting3.jpg')])], once=True),
       act('boire', 'drop', "Boire l'eau noire", "Volonté (difficile) : on dit que l'eau de la Source guérit tout. On dit aussi le contraire.", [
           test('volonte', 'difficile', "Boire à la Source", [heal(3), {"type": "healWounds", "who": "active"}, toast("L'eau a un goût de fer et de neige. Quelque chose se remet en place dans votre corps : <b>+3 PV, Blessures guéries</b>.")],
                [boost(-1), glas(1), toast("L'eau a un goût de nom. Très loin, sous la surface, une <b>cloche</b> sonne une fois. <b>−1 boost, +1 glas</b>.")])], once=True),
       act('crepuscule', 'moon', "Attendre le crépuscule", "+1 glas. Les lettres n'apparaissent que dans la lumière rasante.", [], once=True, cond=nflag('crepuscule')),
       act('lirePierre', 'rune', "Lire la pierre du marché", "Dans la dernière lumière. Recopiez-la mot pour mot.", [], once=True,
           cond=ALL(flag('crepuscule'), flag('lavPassees')), need="la lumière rasante du crépuscule, et que les lavandières vous laissent passer")],
      poi={"icon": "rune", "label": "Pierre du marché"})

# effets des activités longues (remplis après coup, pour la lisibilité)
def A(pid, aid): return next(a for p in places if p['id'] == pid for a in p['activities'] if a['id'] == aid)

PAGES_TOUTES = ("<i>« Je lui ai dit moi. Je l'ai gravé de ma main. Je lui ai dit moi, et elle a pris mon petit quand même. »</i>" + BR +
  "<i>« Ils m'ont chassée. Ils ont raison. Ils gardent le pont et ils ne veulent pas savoir sur quoi il tient. Je ne leur en veux pas. Moi non plus, je ne veux pas savoir. »</i>" + BR +
  "<i>« Quand je mourrai, qu'on me porte en bas et qu'on m'enterre là où Josse jouait, <b>sous le pommier de la Combe</b>. Pas en terre bénie. La terre bénie n'a pas voulu de lui. »</i>")
PAGES_DEUX = ("<i>« Je lui ai dit moi. Je l'ai gravé de ma main. Je lui ai dit moi, et elle a pris mon petit quand même. »</i>" + BR +
  "(La page du milieu se déchire en deux sous l'aiguille. Il n'en reste que des mots : <i>chassée… pont… savoir…</i>)" + BR +
  "<i>« Quand je mourrai, qu'on me porte en bas et qu'on m'enterre là où Josse jouait, <b>sous le pommier de la Combe</b>. Pas en terre bénie. La terre bénie n'a pas voulu de lui. »</i>")
CARNET_FIN = [setf('carnetLu'), rem('acte1.carnetLu'), qd('carnet'), xp(5),
              toast("<i>Notez-le : Aldegonde veut être enterrée sous le pommier de la Combe, là où Josse jouait. À Vieille-Ronce, c'est là que pleurait Lise.</i>")]
A('cabaneRousse', 'lireCarnet')['effects'] = [
    IF(hero('ysolde'),
       [narr("Le carnet d'Aldegonde", "Ysolde chauffe la pointe d'une aiguille et décolle les pages une à une, sans respirer. Elle en sauve trois." + BR + PAGES_TOUTES + BR + "Elle relit la dernière trois fois, puis la recopie au charbon sur l'envers de sa manche.", 'assets/bg/painting3.jpg')] + CARNET_FIN,
       [test('intelligence', 'difficile', "Décoller les pages sans les déchirer",
             [narr("Le carnet d'Aldegonde", "Avec une aiguille chauffée et beaucoup de patience, vous décollez trois pages." + BR + PAGES_TOUTES, 'assets/bg/painting3.jpg')] + CARNET_FIN,
             [boost(-1), narr("Le carnet d'Aldegonde", "Le cuir se déchire sous vos doigts (<b>−1 boost</b>). Vous ne sauvez que deux pages, la première et la dernière." + BR + PAGES_DEUX, 'assets/bg/painting3.jpg')] + CARNET_FIN)])]

# Pierrefeu : le chant du soir (et le pardon de Douce)
CHANT_TXT = ("Le soir, autour du feu, Douce chante avec ses carriers. Une chanson de travail, lente, sur la mesure des masses qui frappent." + BR +
  "<i>La Rousse taillait la nuit,<br>la Rousse taillait le jour,<br>elle taillait pour son petit<br>des pierres qui n'avaient pas d'amour…</i>" + BR +
  "« Une femme d'en bas, dit Douce quand le chant s'arrête. On l'avait chassée parce qu'elle avait parlé au fleuve. Elle a vécu vingt ans là-haut, à tailler des pierres de pont que personne ne lui commandait. » Elle trace dans la cendre <b>un cercle avec une flamme dedans</b>. « Sa marque. »")
A('pierrefeu', 'chant')['effects'] = [
    glas(1), {"type": "restHere"}, setf('chantEntendu'), reveal('cabaneRousse'), qs('carnet'),
    narr("Le chant du soir", CHANT_TXT, 'assets/bg/painting1.jpg'),
    IF(ALL(hero('brann'), flag('bancTenu')),
       [narr("Douce", "Brann n'est pas parti avant le chant. Il a tenu le banc de son père jusqu'au soir, et il est resté assis, les mains ouvertes sur les genoux, gris de poussière comme les autres." + BR +
             "Quand le feu baisse, Douce se lève et lui tend un sac de toile, lourd, qui sonne comme un sac de clous. « Des silex. Les meilleurs du banc du bas. Tu leur trouveras un usage. »" + BR +
             "Elle lui resserre la courroie sur l'épaule, comme quand il était petit et qu'il partait à la carrière avec son père. « Tu repasseras me dire. »" + BR + "— Oui.", 'assets/bg/painting4.jpg'),
        setf('dousePardon'), rem('acte1.dousePardon'), rep('douce', 2), give('silexPierrefeu'), xp(5, 'brann')],
       [IF(party('brann'), [toast("Douce chante sans regarder Brann."),
                            IF(nhas('silexPierrefeu'), [narr("Douce", "Quand le feu baisse, Douce décroche un sac de toile, lourd, qui sonne comme un sac de clous, et le tend à {héros}. Pas à Brann. « Des silex. Les meilleurs du banc du bas. Vous leur trouverez un usage. »", 'assets/bg/painting1.jpg'), give('silexPierrefeu')])],
           [IF(nhas('silexPierrefeu'), [toast("Au coucher, Douce vous jette un sac de toile qui sonne comme un sac de clous : « Des silex. Vous leur trouverez un usage. »"), give('silexPierrefeu')])])]),
]

# Source : le crépuscule, les lavandières, la pierre
A('source', 'crepuscule')['effects'] = [
    glas(1), {"type": "night"}, setf('crepuscule'), qs('lavandieres'),
    narr("Le crépuscule", "Le soleil touche le bord du cirque. Le froid tombe d'un coup, comme une couverture mouillée. Sur la pierre, les creux se remplissent d'ombre, et des lettres commencent à sortir." + BR + "C'est à ce moment-là qu'arrivent les lavandières.", 'assets/bg/painting2.jpg'),
    wave('lavandieres'), dlg('lavandieres', 'lav1')]
LECTURE = narr("La pierre du marché", "Dans la dernière lumière, les lettres sortent de la pierre, creusées profondément, par une main qui ne tremblait pas." + BR + PIERRE_TXT + BR + "<b>Recopiez-la mot pour mot.</b>", 'assets/bg/painting3.jpg')
SENS = IF(mem('acte1.nomJosse'),
          [narr("Moi qui te parle", "C'est elle qu'elle a promise. Pas son fils : elle. Aldegonde était la plus jeune de sa famille, et elle s'est promise elle-même, pour dans trente ans. La Lente a pris <b>Josse</b>, douze ans, parce qu'il était plus jeune qu'elle." + BR + "Elle a triché la première. Personne ne l'a jamais lu : la pierre est sous la glace dix mois sur douze.", 'assets/bg/painting3.jpg')],
          [narr("Moi qui te parle", "C'est elle qu'elle a promise. Pas son enfant : elle. La bourgmestre était la plus jeune de sa famille, et elle s'est promise elle-même, pour dans trente ans. La Lente a pris son fils parce qu'il était plus jeune qu'elle." + BR + "Elle a triché la première. Personne ne l'a jamais lu : la pierre est sous la glace dix mois sur douze.", 'assets/bg/painting3.jpg')])
APRES_LECTURE = [SENS, setf('pierreLue'), rem('acte1.pierreLue'), qd('source'), qs('descente'), setf('descente'), glasMax(2), xp(5),
                 toast("Au-dessus du cirque, la neige gronde. <i>Il faut redescendre, jusqu'à la route du Haut-Pays.</i>", )]
A('source', 'lirePierre')['effects'] = [
    IF(hero('ysolde'),
       [toast("Ysolde lit à voix haute, lentement, et tous l'écrivent."), LECTURE] + APRES_LECTURE,
       [test('intelligence', 'normal', "Déchiffrer les lettres anciennes",
             [LECTURE] + APRES_LECTURE,
             [glas(1), toast("Les lettres sont anciennes, les mots tournés autrement. Vous déchiffrez lettre à lettre, et la lumière baisse : <b>+1 glas</b>."), LECTURE] + APRES_LECTURE)])]

# ------------------------------------------------------------------ figurines
def npc(id, name, kind, place, role, fig, color="#c9a45c", **kw):
    c = {"id": id, "name": name, "kind": kind, "color": color, "base": "#d4a84a", "team": "npc", "place": place, "role": role, "figurine": fig}
    c.update(kw); return c
def foe(id, name, kind, place, hp, atk, df, fig, desc, team='enemy', color="#8a1c1c", **kw):
    c = {"id": id, "name": name, "kind": kind, "color": color, "base": "#6a1616", "team": team, "place": place, "hp": hp, "atk": atk, "def": df, "desc": desc, "figurine": fig}
    c.update(kw); return c

LOUP = "Des loups gris, maigres, descendus des hauteurs avec la sécheresse. Ils ont pris six bêtes à Anseau."
VIP = "Des vipères de pierre, grises comme la souche où elles dorment. Elles n'attaquent que si on les dérange, et on les dérange."
MORT = "Un mort du glacier, monté parler à la Dame il y a longtemps. La glace l'a gardé intact. Elle ne l'a pas gardé tranquille."
SOLD = "Un arbalétrier aux couleurs de Merlange. Il tire d'abord, et il n'a pas de questions."
LAV = "Une lavandière de nuit, pieds nus, les manches retroussées sur des bras blancs comme de la racine. Elle tord ce qu'elle lave. Elle tord aussi le reste."
cast = [
 npc('douce', 'Douce', 'npc', 'pierrefeu', "Cheffe de carrière à Pierrefeu", 'Matrone', color="#b8743a"),
 npc('gaucher', 'Gaucher', 'smith', 'carriere', "Carrier, maître du treuil", 'Artisan', color="#8a7a6a"),
 npc('ponce', 'Ponce', 'child', 'carriere', "Gamin de la carrière", 'Enfant'),
 npc('tiphaine', 'Tiphaine', 'hunter', 'pins', "Résinière de la forêt de pins", 'Chasseur', color="#7a8a4a"),
 npc('anseau', 'Anseau', 'npc', 'refuge', "Vieux berger du refuge", 'Vieil homme', color="#8a8f99"),
 npc('jacquet', 'Jacquet Morel', 'npc', 'gorges', "Passeur de corde des gorges", 'Villageois', color="#9a7a4a"),
 # le baron n'apparaît pas dans cette étape (jamais posé) : il sert de cible à la réputation (rep.baron)
 npc('baron', 'Guérin de Merlange', 'noble', 'routeHaut', "Baron de Merlange (absent)", 'Noble', spawnOn='absent'),
 npc('mabile', 'Mabile', 'oldwoman', 'cirque', "Gardienne de la Source", 'Vieille femme', color="#cfd6dc"),
 foe('loup1', 'Louve meneuse', 'fox', 'combe', 4, 50, 10, 'Loup', LOUP, guard=3),
 foe('loup2', 'Loup', 'fox', 'combe', 3, 50, 10, 'Loup', LOUP, guard=3, minParty=2),
 foe('vipere1', 'Vipère', 'wolf', 'pins', 3, 50, 10, 'Petite bête', VIP, spawnOn='viperes', guard=1),
 foe('vipere2', 'Vipère', 'wolf', 'pins', 3, 50, 10, 'Petite bête', VIP, spawnOn='viperes', guard=1, minParty=3),
 foe('mort1', 'Mort du glacier', 'skeleton', 'glacier', 4, 50, 10, 'Mort-vivant', MORT, spawnOn='mortsGlacier', undead=True, guard=2),
 foe('mort2', 'Mort du glacier', 'skeleton', 'glacier', 3, 50, 10, 'Mort-vivant', MORT, spawnOn='mortsGlacier', undead=True, guard=2, minParty=2),
 foe('lav1', "Lavandière (l'aînée)", 'washer', 'source', 3, 55, 10, 'Spectre', LAV, team='boss', spawnOn='lavandieres', undead=True, guard=2, color="#d8e4ea"),
 foe('lav2', "Lavandière (la puînée)", 'washer', 'source', 3, 55, 10, 'Spectre', LAV, team='boss', spawnOn='lavandieres', undead=True, guard=2, color="#d8e4ea"),
 foe('lav3', "Lavandière (la cadette)", 'washer', 'source', 3, 55, 10, 'Spectre', LAV, team='boss', spawnOn='lavandieres', undead=True, guard=2, color="#d8e4ea"),
 foe('hamelin', 'Sergent Hamelin', 'soldier', 'glacier', 5, 55, 20, 'Sergent', "Le sergent du baron. Il a lu votre contrat au Brochet. Il fait le travail sale sans état d'âme, et il tient parole.", spawnOn='hamelinN', color="#6a5a8a"),
 foe('hamelinF', 'Sergent Hamelin (furieux)', 'soldier', 'glacier', 7, 60, 20, 'Sergent', "Le sergent du baron, qui a porté trois lieues un gamin de passeur emmailloté en croyant porter Lise. Il ne l'a pas digéré.", spawnOn='hamelinF', color="#6a5a8a"),
 foe('soldat1', 'Arbalétrier', 'soldier', 'glacier', 3, 55, 15, 'Soldat', SOLD, spawnOn='embuscade'),
 foe('soldat2', 'Arbalétrier', 'soldier', 'cirque', 3, 55, 15, 'Soldat', SOLD, spawnOn='embuscade'),
 foe('soldat3', 'Arbalétrier', 'soldier', 'grottes', 3, 55, 15, 'Soldat', SOLD, spawnOn='embuscade', minParty=3),
]
SOLDATS = ['soldat1', 'soldat2', 'soldat3']
CHEFS = ['hamelin', 'hamelinF']

# ------------------------------------------------------------------ dialogues
dialogues = {}

# ---- Douce (long)
dialogues['douce'] = {"scene": "Au bord de la carrière, une femme plus grande que la plupart des hommes, une masse sur l'épaule et de la poussière jusque dans les sourcils. Elle a une voix à faire tomber les pierres de la falaise.", "start": "a", "nodes": {
 "a": N('douce', "Des gens d'en bas ! Ça fait deux mois qu'on n'a vu personne monter, depuis que votre Lente a mangé les routes. Asseyez-vous. Buvez. Et ne touchez pas aux treuils, ils mordent.", 'menu',
        variants=[V(flag('douceVue'), "Encore vous. Vous avez soif, ou vous avez des questions ? Les deux, je parie."),
                  V(hero('brann'), "(Elle te regarde de la tête aux pieds, comme on regarde un bloc avant de le tailler.) Tu as grandi de travers. Les épaules, ça va. Le reste, on verra."),
                  V(party('brann'), "Des gens d'en bas. (Elle ne regarde que vous. Pas une fois le grand, derrière.) Asseyez-vous. Buvez. Vous êtes venus avec lui, ou c'est lui qui est venu avec vous ?")],
        effects=[setf('douceVue')]),
 "menu": N('douce', "Dites ce que vous avez à dire. J'ai un banc qui se fend mal, un treuil qui grince et vingt bouches à nourrir.", None, choices=[
    C("Nous montons à la Source.", 'chemin', once=True),
    C("Vos carriers chantent une Rousse. Qui était-ce ?", 'rousse', once=True),
    C("On dit que des lavandières lavent à la Source, la nuit.", 'lav', once=True),
    C("Il fait une chaleur à crever. Vous auriez de l'eau ?", 'eau', once=True),
    C("D'autres gens d'en bas sont passés avant nous ?", 'soldats', once=True),
    C("Mère.", 'mere', cond=ALL(hero('brann'), nflag('bancTenu'))),
    C("Ces silex… je peux les voir ?", 'ysolde', once=True, cond=hero('ysolde')),
    C("C'est votre fils, le grand ?", 'selene', once=True, cond=ALL(hero('selene'), party('brann'))),
    C("Vous auriez besoin de bras, à la carrière ?", 'aldric', once=True, cond=hero('aldric')),
    C("Nous avons trouvé le carnet de la Rousse, sous son âtre.", 'carnet', once=True, cond=has('carnet')),
    C("Nous partons.", 'depart')]),
 "chemin": N('douce', "La Source ? Deux chemins. <b>Les gorges</b>, à l'est : court, sec, et les parois tombent par plaques avec cette chaleur. Les <b>Morel</b> y tiennent des passerelles de corde ; ils font payer, et ils ont raison. <b>Le col</b>, à l'ouest : long, froid, et les loups y sont descendus avec la sécheresse. Le vieil <b>Anseau</b> garde le <b>refuge des bergers</b> ; il a des couvertures, demandez-les gentiment, il est sourd d'une oreille et de mauvaise humeur des deux. Les deux chemins se rejoignent au <b>glacier</b>. Après, c'est la Source, et la vieille <b>Mabile</b>.", None,
        effects=[qs('chemin'), qd('chemin'), reveal('gorges'), reveal('refuge'), reveal('litSec')],
        choices=[C("Lequel prendriez-vous ?", 'chemin2'), C("Et cette Mabile ?", 'mabile'), C("Merci. Autre chose…", 'menu')]),
 "chemin2": N('douce', "Moi ? Aucun. J'ai une carrière. Mais si j'avais des jambes de vingt ans et pas de cervelle, les gorges. Si j'avais de la cervelle, le col. Comme vous n'avez ni l'un ni l'autre, je ne sais pas.", 'menu',
        variants=[V(party('brann'), "Demandez à celui-là. Il les connaissait par cœur à douze ans, les deux. Il descendait au torrent alors que je le lui défendais. (Elle crache dans la poussière.) Les gorges, il les prenait en courant.")]),
 "mabile": N('douce', "Une vieille qui vit là-haut avec trois chèvres, et qui balaie une pierre. Il y a toujours eu une Mabile à la Source. Ma grand-mère disait la même chose, et la sienne aussi. Soyez polis avec elle. Pas parce qu'elle est vieille. Parce qu'elle est là-haut.", 'menu'),
 "rousse": N('douce', "<i>La Rousse taillait la nuit, la Rousse taillait le jour…</i> Une femme d'en bas. Il y a longtemps : deux cents ans, à ce qu'on dit. On l'avait chassée de son bourg parce qu'elle avait <b>parlé au fleuve</b>. Elle a vécu vingt ans là-haut, à tailler des pierres de pont que personne ne lui commandait. Sa cabane est encore debout, enfin, ses murs : <b>au-dessus de la carrière</b>.", None,
        effects=[reveal('cabaneRousse'), qs('carnet')],
        choices=[C("Elle s'appelait Aldegonde.", 'rousse_nom', cond=ANY(mem('prologue.nomFondatrice'), mem('acte1.nomJosse'))),
                 C("Des pierres de pont ? Quel pont ?", 'rousse_pont'),
                 C("Merci. Autre chose…", 'menu')]),
 "rousse_nom": N('douce', "Ici on dit la Rousse. Les noms, c'est pour les gens d'en bas : ils en ont besoin pour les graver quelque part et ne plus y penser. Nous, on chante. Ça oblige à y repenser tous les soirs.", 'rousse_pont'),
 "rousse_pont": N('douce', "Le vôtre, pardi. Le pont de Vieille-Ronce. Les pierres sont parties d'ici, sur des traîneaux, l'hiver où la Lente a gelé jusqu'au fond. Ensuite elle est revenue, la Rousse, et elle a continué à tailler. Comme si le premier pont ne suffisait pas. Ou comme si elle voulait en payer un autre.", 'menu'),
 "lav": N('douce', "Des lavandières ! Ça, c'est une histoire pour les gamins qui veulent descendre au torrent. Ma mère me la chantait, et je l'ai chantée à… (Elle s'arrête.) Bref. <b>« Si la lavandière te tend le drap, tords avec elle, tords comme elle va. »</b> Celui qui tord contre elle, elle lui tord les bras. Voilà. Maintenant vous savez une chanson de nourrice. Ça vous fait une belle jambe.", 'menu',
        variants=[V(hero('brann'), "Tu la connais. Ne fais pas l'idiot. Je te la chantais tous les soirs, pour que tu ne descendes pas au torrent : <b>« Si la lavandière te tend le drap, tords avec elle, tords comme elle va. »</b> Tu y descendais quand même. Tu as toujours fait ce que tu voulais.")],
        effects=[setf('indiceLav'), toast("<i>Une chanson de nourrice. À noter, peut-être.</i>")]),
 "eau": N('douce', "De l'eau, il y en a : la citerne est à moitié pleine, c'est plus que la Lente. Prenez une <b>outre</b>, et remplissez-la au premier filet d'eau que vous verrez. Là-haut, le soleil vous cuit la cervelle comme un œuf, et en haut du haut il vous la gèle. La montagne n'est pas méchante. Elle est juste pas pour nous.", 'menu',
        effects=[IF(nhas('outre'), [give('outre')], [toast("« Vous en avez déjà une. Je ne suis pas une fontaine. »")])]),
 "soldats": N('douce', "Avant-hier. Six ou sept hommes aux couleurs de Merlange, et un sergent qui parle comme on aboie. Ils ont pris de l'eau sans payer et demandé le chemin de la Source. Avec des <b>arbalètes</b>. On ne monte pas à la Source avec des arbalètes, sauf si on a l'intention de tirer sur quelqu'un.", 'menu',
        variants=[V(mem('acte1.hamelinDupe'), "Avant-hier. Six ou sept hommes aux couleurs de Merlange, et un sergent qui parle comme on aboie. Il riait tout seul en buvant mon eau. Il disait qu'on lui avait refilé <b>un gamin de passeur à la place d'une autre</b>, et qu'il montait rendre la monnaie. Avec des <b>arbalètes</b>. Vous ne seriez pas la monnaie, par hasard ?")],
        effects=[setf('hamelinAnnonce'), toast("<i>Hamelin vous précède. Ou il vous attend.</i>")]),
 "mere": N('douce', "(Elle ne te prend pas dans ses bras. Elle te regarde longtemps, la mâchoire serrée.) Dix-sept ans. Tu aurais pu écrire. Tu sais écrire : j'ai payé le frère qui t'a appris.", None,
        variants=[V(flag('mereParle'), "Quoi encore ? Le banc ne va pas se tailler en te regardant.")],
        effects=[setf('mereParle')],
        choices=[C("Donne-moi la masse. Je descends au banc du bas.", 'mere_masse', cond=nflag('brannBanc')),
                 C("Il faut qu'on parle de l'éboulement.", None, once=True, test=T('volonte', 'difficile', "Parler de l'éboulement", 'mere_eboul_ok', 'mere_eboul_ko')),
                 C("Je ne suis pas revenu pour la carrière.", 'mere_non', cond=nflag('brannBanc')),
                 C("Plus tard.", 'menu')]),
 "mere_masse": N('douce', "(Elle ôte la masse de son épaule et te la met dans les mains.) Le banc du bas. Celui de ton père. Personne ne l'a repris.", 'menu',
        effects=[setf('brannBanc'), setf('douceFroide', False), qs('banc'), IF(nhas('masse'), [give('masse'), {"type": "dmgBonus", "n": 1, "who": "brann", "duration": "level"}]), rem('brann.masse')]),
 "mere_eboul_ok": N('douce', "(Elle pose la masse. Elle parle à la montagne, pas à toi.) Trois jours sous les pierres. Tu as creusé avec les autres, avec tes mains, tu avais quatorze ans. Le quatrième jour, on l'a sorti, et le cinquième tu étais parti. Je ne t'en veux pas d'être parti. Je t'en veux de ne pas être revenu. C'est pas pareil.", 'mere_suite',
        effects=[setf('eboulParle'), rep('douce', 1), toast("<i>Douce a parlé. Le banc du bas sera moins dur.</i>")]),
 "mere_eboul_ko": N('douce', "On ne parle pas de ça devant des gens d'en bas. On ne parle pas de ça du tout, d'ailleurs. Ça ne remonte personne.", 'mere_suite', effects=[rep('douce', -1)]),
 "mere_suite": N('douce', "Bon. Tu restes ou tu repars ?", None, choices=[
    C("Je reste jusqu'au soir. Donne-moi la masse.", 'mere_masse', cond=nflag('brannBanc')),
    C("J'ai déjà la masse. Je vais au banc.", 'menu', cond=flag('brannBanc')),
    C("Je repars. On a une Source à voir.", 'mere_non', cond=nflag('brannBanc'))]),
 "mere_non": N('douce', "Personne ne revient pour la carrière. On revient, et la carrière est là. (Elle reprend sa masse et retourne à ses treuils.)", 'menu',
        effects=[setf('douceFroide'), rep('douce', -1)]),
 "ysolde": N('douce', "Regardez-moi ça. Du silex noir, entre deux bancs de calcaire. Ça chante sous l'acier. En bas, ils valent leur poids de sel.", None,
        variants=[V(mem('prologue.liseAidee'), "Regardez-moi ça. Du silex noir, entre deux bancs de calcaire. Ça chante sous l'acier. (Vous pensez au caillou de Lise, celui qui « chasse la brume ». C'est le même noir.)")],
        choices=[C("Et cette marque, gravée sur les pierres de la rampe ?", 'ysolde2'), C("Merci.", 'menu')]),
 "ysolde2": N('douce', "Ça ? (Elle trace du doigt, dans la poussière, un cercle avec une flamme dedans.) La marque de la Rousse. On en trouve partout là-haut. Les vieux la gravent encore sur les linteaux, pour que la montagne tienne.", 'ysolde3'),
 "ysolde3": N('ysolde', "Je l'ai déjà vue. Sur la clé de voûte du Pont de Brume, au-dessus de la tête du Gardien.", 'menu',
        effects=[setf('marqueVue'), boost(1), toast("<i>La marque de la Rousse : un cercle, une flamme. La même que sur le pont.</i>")]),
 "selene": N('douce', "Le grand ? C'était mon fils. Ça l'est peut-être encore. On verra s'il reste jusqu'au chant.", None, choices=[
    C("Mon père aussi m'a reconnue, l'hiver dernier. Ça ne règle rien. Mais ça aide un peu.", 'selene2', cond=mem('acte1.seleneRagnier')),
    C("Je ne demandais pas pour être polie.", 'selene3'),
    C("Pardon. Ça ne me regarde pas.", 'menu')]),
 "selene2": N('douce', "Alors vous savez. Ça ne règle rien. (Elle vous regarde mieux.) Vous avez les mains d'une fille de passeur. Ça se voit aux cals. Gardez-les dans vos poches chez moi.", 'menu'),
 "carnet": N('douce', "(Elle tourne le carnet dans ses grosses mains sans l'ouvrir, comme un oiseau tombé du nid.) Alors elle avait quelque chose à dire, la Rousse. Gardez-le. Lisez-le à qui vous voulez. Pas à mes carriers : ils chantent mieux quand ils ne savent pas pourquoi.", 'menu',
        effects=[rep('douce', 1)]),
 "selene3": N('douce', "Je sais. Vous demandiez pour savoir combien il pèse. Il pèse lourd, ma belle. Il a toujours pesé lourd.", 'menu'),
 "aldric": N('douce', "Un chevalier qui propose ses bras. On aura tout vu. Le treuil, là-bas, avec <b>Gaucher</b>. Si vous lâchez la corde, on vous enterre avec votre épée, ça fera un beau caillou de plus sur la croix.", 'menu',
        effects=[rep('douce', 1)]),
 "depart": N('douce', "Allez. Et redescendez entiers, que je n'aie pas à graver vos noms.", None,
        branches=[{"cond": ALL(nhas('silexPierrefeu'), party('brann'), ANY(flag('chantEntendu'), flag('douceFroide'))), "next": 'depart_froid'},
                  {"cond": ALL(nhas('silexPierrefeu'), party('brann')), "next": 'depart_attente'},
                  {"cond": nhas('silexPierrefeu'), "next": 'depart_silex'}]),
 "depart_attente": N('douce', "Le chant, c'est ce soir. Ceux qui partent avant, ils partent.", None,
        variants=[V(hero('brann'), "Le chant, c'est ce soir. Tu sais ce que ça veut dire, quand on part avant.")],
        choices=[C("Nous resterons pour le chant.", None), C("Nous ne pouvons pas attendre le soir.", 'depart_froid')]),
 "depart_silex": N('douce', "Attendez. (Elle vous tend un sac de toile, lourd, qui sonne comme un sac de clous.) Des silex. Les meilleurs du banc du bas. En bas, quelqu'un saura quoi en faire. Moi, j'en ai plein les poches et plein le dos.", None,
        effects=[give('silexPierrefeu'), rep('douce', 1)]),
 "depart_froid": N('narrator', "Douce décroche un sac de toile, lourd, qui sonne comme un sac de clous, et le tend à {héros}. Pas à Brann. « Des silex. Les meilleurs du banc du bas. Vous leur trouverez un usage. » Elle retourne à ses treuils sans le regarder.", None,
        variants=[V(hero('brann'), "Douce décroche un sac de toile, lourd, qui sonne comme un sac de clous. Elle le pose par terre, entre vous, et le pousse du pied vers les autres. « Des silex. Les meilleurs du banc du bas. Vos amis leur trouveront un usage. » Elle ne te regarde pas.")],
        effects=[give('silexPierrefeu')]),
}}

# ---- Mabile (long)
dialogues['mabile'] = {"scene": "Une hutte de branches et de peaux au pied de la falaise noire. Une vieille femme aux yeux presque blancs brosse une pierre plate avec un balai de bruyère. Elle penche la tête pour vous écouter arriver, comme un oiseau.", "start": "a", "nodes": {
 "a": N('mabile', "Vous venez lire la pierre. Ils viennent tous lire la pierre. Peu savent lire.", 'menu',
        variants=[V(flag('pierreLue'), "Alors ? Vous l'avez lue. Ça vous a avancés ?"),
                  V(flag('mabileVue'), "Vous êtes encore là. La lumière ne baissera pas plus vite parce que vous la regardez.")],
        effects=[setf('mabileVue')]),
 "menu": N('mabile', "Asseyez-vous. Il y a du lait de chèvre. Il est tiède ; c'est le seul défaut qu'il ait.", None,
        variants=[V(flag('mabilePolie'), "Asseyez-vous, asseyez-vous. Vous avez de bonnes manières, pour des gens d'en bas.")],
        choices=[
    C("Volontiers. Merci, mère.", 'lait_oui', once=True, cond=ALL(nflag('mabilePolie'), nflag('mabileFroissee'))),
    C("On n'a pas le temps pour le lait.", 'lait_non', once=True, cond=ALL(nflag('mabilePolie'), nflag('mabileFroissee'))),
    C("Vous servez la Dame ?", 'dame', once=True),
    C("Comment lit-on la pierre ?", 'pierre', once=True, cond=nflag('pierreLue')),
    C("Et les lavandières ?", 'lav', cond=ALL(nflag('lavPassees'), nflag('lavDit'))),
    C("Une femme rousse est montée ici, il y a longtemps.", 'rousse', once=True),
    C("(Ysolde fait monter une petite flamme bleue au creux de sa main pour se réchauffer les doigts.)", 'flamme', once=True, cond=hero('ysolde')),
    C("Chaque fois que la Dame appelle, on entend une cloche sous l'eau.", 'cloche', once=True),
    C("Elle a écrit « moi qui te parle ». La Lente a triché.", 'moi', once=True, cond=flag('pierreLue')),
    C("(Aldric regarde la pierre longtemps, sans rien dire.)", 'aldric', once=True, cond=hero('aldric')),
    C("Au revoir, Mabile.", 'fin')]),
 "lait_oui": N('narrator', "Mabile vous tend un bol de bois. Le lait est tiède, gras, et il a un goût d'herbe. Elle sourit : elle a toutes ses dents, et elles sont petites.", 'menu',
        effects=[setf('mabilePolie'), heal(2), toast("<b>+2 PV</b>. Mabile vous regarde avec beaucoup plus d'intérêt.")]),
 "lait_non": N('mabile', "Personne n'a le temps. C'est pour ça que tout le monde en manque.", 'menu', effects=[setf('mabileFroissee')]),
 "dame": N('mabile', "Je la sers comme on sert le temps qu'il fait. Elle donne, elle prend. C'est honnête.", None, choices=[
    C("Elle prend des enfants.", 'dame2'),
    C("Qu'est-ce qu'elle donne ?", 'dame3'),
    C("Je vois.", 'menu')]),
 "dame2": N('mabile', "Elle prend ce qu'on lui promet. Les gens d'en bas promettent n'importe quoi, et ensuite ils pleurent. Elle, elle ne pleure pas. Elle compte.", 'menu'),
 "dame3": N('mabile', "Un lit. Un fleuve qui reste dans son lit, c'est un pays. Un fleuve qui en sort, vous avez vu ce printemps ce que c'est. Elle a donné deux cents printemps sans crue. C'est beaucoup de pain.", 'menu'),
 "pierre": N('mabile', "Pas maintenant. Les lettres sont creusées pour la <b>lumière rasante</b>. Au <b>crépuscule</b>, elles sortent de la pierre comme les vers après la pluie. Le reste du temps, c'est une pierre. (Elle reprend son balai.) Et au crépuscule, il y a les lavandières.", 'menu'),
 "lav": N('mabile', "Elles lavent. Vous verrez bien.", 'menu',
        variants=[V(flag('mabilePolie'), "Trois sœurs. Elles lavent ce qui doit être lavé. Elles demandent toujours de l'aide pour tordre, parce que c'est lourd, un linge mouillé. <b>Ne tordez jamais contre elles.</b> Les gens d'en bas tordent toujours contre : c'est comme ça qu'on essore, chez vous. Ici, non.")],
        effects=[IF(flag('mabilePolie'), [setf('indiceLav'), setf('lavDit'), toast("<i>Ne jamais tordre contre elles. À noter.</i>")])]),
 "rousse": N('mabile', "La Rousse. Elle est montée en hiver, la glace jusqu'aux genoux. Elle a parlé longtemps. Elle a gravé la pierre de ses mains, avec un ciseau de carrier, en soufflant sur ses doigts. Puis elle est redescendue.", None, choices=[
    C("Et ensuite ?", 'rousse2'),
    C("Comment le savez-vous ? C'était il y a deux cents ans.", 'rousse3'),
    C("Merci.", 'menu')]),
 "rousse2": N('mabile', "Elle est remontée une fois, au printemps d'après. Elle a crié. Longtemps aussi. La Dame ne répond pas aux cris. Elle ne répond qu'à ce qui est écrit.", 'menu'),
 "rousse3": N('mabile', "Il y a toujours eu une Mabile à la Source. (Elle sourit, et ne dit rien d'autre.)", 'menu'),
 "flamme": N('mabile', "(Elle s'approche et regarde la flamme, la tête penchée, si près que la lumière bleue lui entre dans les yeux.) Ta flamme a la couleur de l'eau. <b>Qui te l'a apprise ?</b>", None, choices=[
    C("Personne. Des livres.", 'flamme2'),
    C("(Ne rien répondre.)", 'flamme3')]),
 "flamme2": N('mabile', "Les livres n'apprennent rien à personne. Ils rappellent.", 'flamme_fin'),
 "flamme3": N('mabile', "Garde-la quand même. Un jour, quelqu'un te demandera de la lui rendre. Ce jour-là, tu sauras qui te l'a apprise.", 'flamme_fin'),
 "flamme_fin": N('narrator', "Ysolde ferme la main. La flamme s'éteint. Elle n'a pas de réponse, et ça ne lui était jamais arrivé.", 'menu'),
 "cloche": N('narrator', "Mabile s'arrête de balayer. Pour la première fois.", 'cloche2'),
 "cloche2": N('mabile', "La Dame n'a pas de cloche. Elle n'en a jamais eu besoin. Pourquoi ?", 'cloche3'),
 "cloche3": N('hero', "Parce qu'elle sonne. Chaque fois. Une cloche, très bas, comme si elle sonnait sous la glace.", 'cloche4',
        variants=[V(hero('aldric'), "Parce qu'elle sonne. Chaque fois qu'un enfant est appelé, il y a une cloche sous l'eau. Je l'ai entendue. Je ne suis pas du genre à entendre des choses.")]),
 "cloche4": N('mabile', "(Elle regarde le bassin noir longtemps. Puis elle dit, plus pour elle que pour vous :) <b>Qui sonne, alors ?</b>", 'menu',
        effects=[setf('clocheDite'), toast("<i>La Dame n'a pas de cloche. À noter.</i>")]),
 "aldric": N('mabile', "Vous regardez cette pierre comme on regarde un créancier. Vous avez donné votre parole à quelqu'un, vous. Et vous l'avez reprise.", None, choices=[
    C("J'ai refusé de mettre le feu à un village. Chez nous, ça s'appelle rompre un serment.", 'aldric2'),
    C("Ça ne vous regarde pas.", 'aldric_non')]),
 "aldric2": N('mabile', "Alors vous savez une chose que la Lente ne saura jamais : qu'une parole peut être mauvaise. Elle, elle ne sait que les tenir. C'est pour ça qu'il ne faut rien lui promettre.", 'aldric3'),
 "aldric3": N('hero', "Et quand on lui a promis quand même ?", 'aldric4'),
 "aldric4": N('mabile', "Alors on paie. Ou quelqu'un paie à votre place. (Elle montre la pierre du menton.) C'est ce qui s'est passé ici. Vous n'êtes pas le premier à vous en vouloir d'être encore debout.", 'menu',
        effects=[rem('aldric.mabile'), boost(1), toast("<i>Une parole peut être mauvaise. La Lente, elle, ne sait que les tenir.</i>")]),
 "aldric_non": N('mabile', "Rien ne me regarde. Je balaie. (Elle balaie. Mais elle sourit, et ce n'est pas un sourire très gentil.)", 'menu'),
 "moi": N('mabile', "Elle a dit moi, c'est vrai. Mais le sang ne parle pas. Il coule.", None, choices=[
    C("Alors la dette n'a jamais été payée.", 'moi2'),
    C("Vous trouvez ça juste ?", 'moi3'),
    C("Et si on lui rendait ce qui a été promis ?", 'moi2')]),
 "moi2": N('mabile', "Une dette, ça se paie avec ce qu'on a promis. <b>Si vous avez ce qu'elle a promis, apportez-le.</b> La Dame est honnête, je vous l'ai dit. C'est vous, en bas, qui ne l'êtes pas. (Elle n'est pas en colère. Elle explique, comme on explique à un enfant pourquoi l'eau descend la pente.)", 'menu'),
 "moi3": N('mabile', "Je ne trouve rien. Je balaie. Il y a eu deux parties qui ne se sont pas comprises, et l'une des deux était un fleuve. Ce n'est la faute de personne. C'est juste comme ça que ça s'est passé.", 'menu'),
 "fin": N('mabile', "Redescendez avant que la montagne s'en mêle. Elle n'aime pas qu'on crie chez elle.", None,
        variants=[V(flag('pierreLue'), "Redescendez vite, maintenant. La neige a entendu ce que vous avez lu. Et elle n'aime pas qu'on crie chez elle : ne vous battez pas là-haut.")]),
}}

# ---- Lavandières (boss)
TORDRE_OK = [despawn('lav1'), despawn('lav2'), despawn('lav3'), setf('lavPassees'), qd('lavandieres'), rem('acte1.lavandieres', 'aidees'), xp(5),
             toast("<i>Le bassin est immobile. Dans la dernière lumière, les lettres sortent de la pierre.</i>")]
dialogues['lavandieres'] = {"scene": "Elles sont trois, agenouillées au bord du bassin : des femmes en blanc, pieds nus, les manches retroussées sur des bras maigres et blancs comme de la racine. Personne ne les a vues arriver. Elles battent un linge sur la pierre, le trempent, le battent encore, en chantant à bouche fermée. C'est un linceul. Un petit linceul, de la taille d'un enfant de sept ou huit ans. Brodé, au coin, d'un <b>L</b>.", "start": "a", "nodes": {
 "a": N('lav1', "Tu as des bras, toi. Aide-nous à tordre.", None,
        variants=[V(hero('brann'), "Tu as des bras, toi. Les bras de ton père. Aide-nous à tordre."),
                  V(hero('ysolde'), "Tu as des mains qui brûlent, toi. Tant mieux, il fait froid. Aide-nous à tordre.")],
        choices=[C("Prendre l'autre bout du linceul.", 'tordre'),
                 C("Brann s'avance : « Laissez. Je connais cet air. »", 'brann', cond=ALL(party('brann'), NOT(hero('brann')))),
                 C("Je connais cet air. Celui de ma mère.", 'brann', cond=hero('brann')),
                 C("Ce linceul porte un L. Celui de Lise. Personne ne le tordra.", 'refus'),
                 C("Rien de ce qui sort de cette eau ne nous touchera. (Tirer l'épée.)", 'refus')]),
 "tordre": N('narrator', "Le linge est froid comme de la neige et lourd comme du plomb. L'eau qui en sort est noire. En face de vous, la lavandière commence à tordre son bout, lentement, sans vous quitter des yeux.", None,
        choices=[C("Tordre dans le même sens qu'elle.", 'tordre_bon', test=T('force', 'normal', "Tenir le linceul", 'passe_ok', 'passe_dur')),
                 C("Tordre dans l'autre sens : c'est comme ça qu'on essore un drap.", 'mauvais'),
                 C("Lâcher le linge.", 'refus')]),
 "tordre_bon": N('narrator', "", None),
 "brann": N('narrator', "Brann prend l'autre bout du linceul. Il fredonne avec elles, bouche fermée, l'air que sa mère lui chantait le soir pour qu'il ne descende pas au torrent. <i>Tords avec elle, tords comme elle va.</i> La lavandière tord ; Brann tord dans le même sens, lentement, en la regardant dans les yeux.", None,
        test=T('force', 'facile', "Tenir le linceul avec Brann", 'passe_brann', 'passe_dur')),
 "passe_ok": N('lav1', "(Elle sourit. Elle a des dents de poisson.) C'est bien.", 'fin_lav', effects=TORDRE_OK),
 "passe_brann": N('lav1', "(Elle sourit. Elle a des dents de poisson.) Bon garçon.", 'fin_brann', effects=TORDRE_OK),
 "fin_brann": N('narrator', "Elles disparaissent toutes les trois, et le linceul avec elles. Brann reste longtemps les bras tendus, à regarder ses mains. Elles ont pris la couleur de la glace jusqu'aux poignets.", 'fin_lav', effects=[dmg(1, 'brann')]),
 "passe_dur": N('narrator', "Le linge vous glisse des doigts une seconde, une seule. Vous le rattrapez. L'eau noire vous gèle jusqu'aux coudes, et quelque chose dans vos mains ne se réchauffera pas avant longtemps. Quand vous relevez la tête, le bassin est vide.", 'fin_lav',
        effects=[dmg(2)] + TORDRE_OK),
 "fin_lav": N('narrator', "Il n'y a plus personne au bord du bassin. De la hutte, de l'autre côté du cirque, monte la voix tranquille de Mabile : « C'est bien. D'habitude, ils tordent dans l'autre sens, et elles leur cassent les bras. »", None),
 "mauvais": N('narrator', "Vous tordez contre elle. Le linge se tend, se tend encore, puis il se met à tordre tout seul, et vos bras avec lui. Quelque chose craque dans votre épaule, avec un bruit de branche mouillée.", 'mauvais2',
        effects=[dmg(2), wound(), setf('lavCombat'), rem('acte1.lavandieres', 'combattues')]),
 "mauvais2": N('lav1', "Contre. Ils tordent toujours contre.", None),
 "refus": N('lav1', "(Elles se lèvent toutes les trois. L'eau coule de leurs manches, et ne s'arrête pas de couler.) Alors on lavera autre chose.", None,
        effects=[setf('lavCombat'), rem('acte1.lavandieres', 'combattues')]),
}}
# le nœud vide « tordre_bon » ne sert qu'à porter le test du choix : on le supprime (le choix mène directement aux issues)
del dialogues['lavandieres']['nodes']['tordre_bon']
dialogues['lavandieres']['nodes']['tordre']['choices'][0]['next'] = None

# ---- Hamelin : l'embuscade
DUEL = [despawn('soldat1'), despawn('soldat2'), despawn('soldat3'), setf('duel')]
dialogues['embuscade'] = {"scene": "Au-dessus du glacier, un homme est assis sur un rocher, les coudes sur les genoux. Autour de lui, dans la neige, des soldats aux couleurs de Merlange, l'arbalète tendue. Un carreau est déjà planté à vos pieds. Le sergent Hamelin lève un papier scellé.", "start": "a", "nodes": {
 "a": N('hamelin', "Mes gardiens de fanal. Vous êtes montés loin, pour des gens qu'on paie à garder une lampe.", 'b',
        variants=[V(mem('acte1.hamelinDupe'), "Un gamin de passeur. Emmailloté comme un jambon. Trois lieues dans mes bras avant qu'il me demande à boire, avec l'accent de Grève-Basse. Vous m'avez bien eu. (Il ne sourit pas.) Le baron a beaucoup ri. Moi moins. Le contrat est rompu, au cas où vous vous posiez la question."),
                  V(ALL(mem('acte1.contratRompu'), mem('acte1.hamelinDesarme')), "Tiens. Les anciens employés. La dernière fois, au prieuré, vous m'avez mis à genoux dans la boue. (Il se lève.) Cette fois-ci, j'ai choisi le terrain."),
                  V(mem('acte1.contratRompu'), "Tiens. Les anciens employés. Vous êtes montés loin, pour des gens qui ne sont plus payés.")],
        effects=[IF(mem('acte1.hamelinDupe'), [rem('acte1.contratRompu'), setf('contratRompuIci'), rep('hamelin', -1)])]),
 "b": N('hamelin', "L'ordre du baron. Je dois <b>détruire votre pierre</b>. Il ne veut pas qu'on puisse un jour lui demander d'en discuter les termes. Il dit que les marchés qu'on discute sont des marchés qu'on perd.", 'c'),
 "c": N('hero', "Et si nous refusons ?", 'd'),
 "d": N('hamelin', "Alors j'ai aussi l'ordre de vous en empêcher. Le baron est un homme prévoyant.", None, choices=[
    C("La pierre est lue. Nous l'avons recopiée mot pour mot. La casser ne sert plus à rien.", None, once=True, test=T('volonte', 'difficile', "Ébranler Hamelin", 'persuade_ok', 'persuade_ko')),
    C("Vous et moi, sergent. Sans les arbalètes.", 'aldric', cond=hero('aldric')),
    C("(S'approcher, la main tendue.) Je peux voir ce fameux ordre ?", None, once=True, cond=hero('selene'), test=T('agilite', 'difficile', "Subtiliser l'ordre", 'vol_ok', 'vol_ko')),
    C("Montez. Cassez-la. Nous n'avons rien vu.", 'laisser', cond=ALL(NOT(mem('acte1.contratRompu')), NOT(mem('acte1.hamelinDupe')))),
    C("Personne ne touche à cette pierre.", 'combat')]),
 "persuade_ok": N('hamelin', "(Il regarde le papier, puis vous.) Le baron ne paie pas pour des copies. Il paie pour des pierres cassées. (Il fait un signe : les arbalètes se baissent.) Mes hommes n'ont pas à crever pour un caillou. Moi, si. C'est mon métier.", 'duel', effects=DUEL),
 "persuade_ko": N('hamelin', "Vous écrirez ce que vous voudrez. Le baron, lui, signe. (Il replie le papier.) Tirez.", 'combat'),
 "aldric": N('hamelin', "Le chevalier du Val. Oui, on m'a parlé de vous, au château. (Il se lève, fait craquer sa nuque.) D'accord. Les arbalètes, en arrière. Si je gagne, vous m'aidez à porter la masse.", 'duel', effects=DUEL),
 "vol_ok": N('hamelin', "Rendez-moi… (Il regarde sa main vide, puis la vôtre.) Toujours les doigts fins, demoiselle. Je devrais le savoir, depuis la chapelle. Tirez !", 'combat',
        effects=[give('ordreBaron'), rem('acte1.ordreBaron'), rem('selene.ordreVole'), setf('ordrePris'), qd('ordre')]),
 "vol_ko": N('hamelin', "(Il vous attrape le poignet au vol, sans même regarder.) Toujours les doigts fins, demoiselle. Pas assez fins. (Il vous repousse d'un coup de genou.) Tirez !", 'combat', effects=[dmg(1)]),
 "duel": N('narrator', "Les arbalétriers reculent dans la neige. Hamelin tire son épée et attend, les pieds bien plantés. Au-dessus du cirque, la neige craque, très doucement, comme un plancher sous un pas.", None),
 "laisser": N('hamelin', "Voilà des employés. Vingt livres au printemps, comme convenu. (Il passe sans vous regarder. Ses hommes le suivent vers la Source, la masse sur l'épaule.) Ne traînez pas, la montagne n'aime pas le bruit qu'on va faire.", None,
        effects=[despawn('hamelin'), despawn('hamelinF')] + [despawn(s) for s in SOLDATS] + [setf('pierreLaissee'), setf('embuscadeFinie'), rem('acte1.pierreBrisee'), rep('baron', 1), rep('hamelin', 1),
                 toast("<i>Derrière vous, des coups de masse résonnent dans le cirque. La pierre ne sera plus lue par personne. Vous l'avez recopiée, au moins ?</i>")]),
 "combat": N('narrator', "Les arbalètes claquent. Les carreaux sifflent dans la neige.", None, effects=[setf('combatHamelin')]),
}}
# ---- PNJ secondaires (courts)
dialogues['gaucher'] = {"scene": "Un carrier aux avant-bras comme des cuisses, qui graisse un treuil avec de la graisse de mouton.", "start": "a", "nodes": {
 "a": N('gaucher', "Vous voulez des silex ? Voyez la patronne. Vous voulez un conseil ? Ne restez pas sous le treuil.", None, choices=[
    C("Les gorges sont dangereuses ?", 'g1', once=True),
    C("Ces pierres taillées, là-haut, avec une marque ?", 'g2', once=True),
    C("Merci.", None)]),
 "g1": N('gaucher', "Avec cette chaleur, la roche se dilate le jour et se resserre la nuit. Elle tombe par <b>plaques</b>. Si vous entendez un bruit de sac qu'on vide, ne levez pas la tête : courez.", 'a'),
 "g2": N('gaucher', "Les pierres de la Rousse. Personne n'y touche. Mon grand-père en a pris une pour son seuil : sa maison a brûlé l'année d'après. Il disait que ça n'avait rien à voir. Il l'a quand même rapportée.", 'a'),
}}
dialogues['ponce'] = {"scene": "Un gamin de dix ans, gris de poussière de la tête aux pieds, qui joue aux osselets avec des éclats de silex.", "start": "a", "nodes": {
 "a": N('ponce', "C'est vrai que le grand, c'est le fils de la patronne ? On dit qu'il a eu peur des pierres et qu'il est parti.", None,
        variants=[V(NOT(party('brann')), "Vous venez d'en bas ? C'est vrai qu'en bas, l'eau monte jusqu'aux toits ?")],
        choices=[C("Les soldats de Merlange sont passés par ici ?", 'p1', once=True),
                 C("Tu connais un raccourci ?", 'p2', once=True),
                 C("File jouer.", None)]),
 "p1": N('ponce', "Ils m'ont donné un sou pour le chemin. Je leur ai dit <b>les gorges</b>, c'est plus court. (Il réfléchit.) Je leur ai pas dit pour les plaques. Ils m'avaient donné qu'un sou.", 'a',
        effects=[setf('hamelinAnnonce')]),
 "p2": N('ponce', "Le sentier des chèvres, derrière la carrière : ça monte droit à la <b>cabane de la Rousse</b>. Les grands disent qu'il ne faut pas y aller. Moi j'y vais. Il y a un sorbier, les grives viennent.", 'a',
        effects=[reveal('cabaneRousse'), qs('carnet')]),
}}
dialogues['tiphaine'] = {"scene": "Une femme sèche comme un sarment, les mains noires de résine, qui entaille les pins en arête de poisson et pose des godets dessous.", "start": "a", "nodes": {
 "a": N('tiphaine', "Si vous montez, montez à l'ombre. Si vous ne pouvez pas monter à l'ombre, montez avec de l'eau. Si vous n'avez pas d'eau, redescendez.", None, choices=[
    C("Où trouver de l'eau ?", 't1', once=True),
    C("Et les loups ?", 't2', once=True),
    C("Votre résine, elle soigne ?", 't3', once=True),
    C("Merci du conseil.", None)]),
 "t1": N('tiphaine', "À <b>Pierrefeu</b>, la citerne. Ou au <b>lit de la Lente</b> : il reste un filet. Une <b>outre</b>, et vous ne tomberez pas comme des mouches. Ce matin, j'ai vu un mulet tomber. Il n'avait pas d'outre.", 'a'),
 "t2": N('tiphaine', "Descendus du col avec la sécheresse. Ils ont pris les bêtes du vieil Anseau, au refuge. La tanière est dans la <b>combe</b>, à l'ouest du refuge : on la sent avant de la voir.", 'a',
        effects=[reveal('combe'), qs('couvertures')]),
 "t3": N('tiphaine', "Cuite avec de la graisse, elle ferme les plaies et elle tire le venin. Prenez-en, si vous osez fouiller les souches. Les vipères, elles, ne demandent pas la permission.", 'a'),
}}
dialogues['anseau'] = {"scene": "Un vieux berger assis devant le feu du refuge, un bâton de cornouiller en travers des genoux. Il tourne vers vous sa bonne oreille.", "start": "a", "nodes": {
 "a": N('anseau', "Hein ? Parlez plus fort, ou parlez à l'autre oreille, elle ne vous entendra pas mieux mais elle sera moins fâchée.", 'menu',
        variants=[V(flag('anseauVu'), "Encore vous. Vous avez trouvé ma cloche ?"), V(flag('anseauFache'), "Les voleurs de couvertures. Je vous entends mieux que vous ne croyez.")],
        effects=[setf('anseauVu')]),
 "menu": N('anseau', "Alors ?", None, choices=[
    C("Nous montons à la Source. Il paraît que vous avez des couvertures.", 'couv', once=True, cond=nhas('couvertures')),
    C("Nous avons retrouvé la cloche de votre meneuse.", 'cloche', cond=has('clocheMeneuse')),
    C("Les loups vous ont fait du tort ?", 'loups', once=True),
    C("Le chemin du glacier ?", 'glacier', once=True),
    C("Rien. Bonne soirée.", None)]),
 "couv": N('anseau', "Des couvertures ? Pour aller voir la vieille ? (Il crache dans le feu.) Les loups m'ont pris six bêtes, dont ma meneuse. Rapportez-moi au moins sa <b>cloche</b>, que j'aie quelque chose à pendre au clou. Et on parlera couvertures.", None,
        effects=[qs('couvertures'), reveal('combe')],
        choices=[C("Vous ne nous laisseriez pas monter là-haut sans rien sur le dos ?", None, once=True, test=T('volonte', 'normal', "Attendrir Anseau", 'couv_ok', 'couv_ko')),
                 C("D'accord. La cloche.", 'menu')]),
 "couv_ok": N('anseau', "…Si. Mais je ne vous retrouverais pas, après, dans la glace, à me regarder avec des yeux de poisson. (Il se lève en grognant.) Tenez. Elles puent le bouc. C'est ce qui les rend chaudes.", 'menu',
        effects=[give('couvertures'), setf('couvDonnees'), qd('couvertures')]),
 "couv_ko": N('anseau', "Si. Très bien, même. La cloche d'abord.", 'menu'),
 "cloche": N('anseau', "(Il prend la cloche, la secoue près de sa bonne oreille. Elle sonne faux. Il sourit pour la première fois.) C'est elle. Elle a toujours sonné faux. Tenez, vos couvertures. Et dormez ici, si vous voulez : le feu tire mal mais il tire.", 'menu',
        effects=[take('clocheMeneuse'), IF(nhas('couvertures'), [give('couvertures')]), setf('couvDonnees'), qd('couvertures'), boost(1, 'all'), xp(5)]),
 "loups": N('anseau', "Six bêtes. Ils sont descendus du col avec la sécheresse, ils n'ont plus rien à manger là-haut. Leur tanière est dans la <b>combe aux loups</b>, à l'ouest. Je les entends la nuit. Enfin, je les entends d'une oreille.", 'menu',
        effects=[reveal('combe')]),
 "glacier": N('anseau', "Par le col, tout droit, puis la glace. Il y a des <b>grottes</b> à gauche, c'est un abri. Sur la glace, ne vous arrêtez pas, et marchez dans les pas de celui de devant. S'il tombe, ne marchez pas dans ses pas.", 'menu'),
}}
dialogues['jacquet'] = {"scene": "Un homme maigre, assis au bord d'une passerelle de corde, les jambes dans le vide. Il épisse un filin avec ses dents.", "start": "a", "nodes": {
 "a": N('jacquet', "La passerelle, c'est un sou. Ou un service. Les gens de Merlange ont payé en sous, et ils ont regardé mes passerelles comme si elles allaient mordre. Elles mordent.", None, choices=[
    C("Les soldats du baron sont passés ?", 'j1', once=True),
    C("Quel genre de service ?", 'j2', once=True),
    C("Elles tiennent, vos passerelles ?", 'j3', once=True),
    C("Merci.", None)]),
 "j1": N('jacquet', "Sept hommes, un sergent. Avec des <b>arbalètes</b> et une <b>masse de carrier</b>, ce qui m'a paru bizarre pour des soldats. Ils sont montés vers le glacier. Ils ne sont pas redescendus. Ou alors par l'autre chemin.", 'a', effects=[setf('hamelinAnnonce')]),
 "j2": N('jacquet', "Un filin à <b>retendre</b>, là, celui qui chante. Il faut des bras. Si vous le faites, je vous prête une <b>corde</b> pour le glacier. Les crevasses, elles, ne prennent pas les sous.", 'a', effects=[qs('corde')]),
 "j3": N('jacquet', "Mon père en est tombé. Mon frère en est tombé. Moi pas encore. Statistiquement, c'est bientôt mon tour, alors je fais attention.", 'a'),
}}

talk = {k: [{"dialogue": k}] for k in ['douce', 'mabile', 'gaucher', 'ponce', 'tiphaine', 'anseau', 'jacquet']}

# ------------------------------------------------------------------ règles de terrain (saison)
CHUTE_CREVASSE = [{"type": "stopMove"},
    IF(has('corde'), [toast("Un pont de neige cède sous {héros}. La corde se tend d'un coup et le retient au bord, sans mal. Il s'arrête là.")],
       [dmg(1), rnd(40, [wound(), toast("Un pont de neige cède : {héros} tombe dans une crevasse et s'en extrait en sang. <b>−1 PV et une Blessure</b>. Il s'arrête là. <small>(Encordé, une chute ne coûte rien.)</small>")],
                    [toast("Un pont de neige cède sous {héros}, qui se rattrape au bord : <b>−1 PV</b>. Il s'arrête là. <small>(Encordé, une chute ne coûte rien.)</small>")])])]
BAS = ['rock', 'plains', 'forest', 'village', 'ruins']   # « en bas » : la chaleur (tests de Force ratés), voir chaleur() plus bas
terrainRules = [
 {"id": "froid", "label": "Froid des hauteurs", "when": "turnStart", "cells": ';'.join(FROID), "cond": nhas('couvertures'),
  "effects": [dmg(1), toast("Le froid des hauteurs mord {héros} jusqu'aux os : <b>−1 PV</b>. <small>(Les couvertures des bergers protègent du froid.)</small>")]},
 {"id": "crevasses", "label": "Crevasses", "when": "enter", "terrain": "ice", "effects": [
    IF(has('cordeMorel'), [test('agilite', 'facile', "Éviter les crevasses (corde des Morel)", [], CHUTE_CREVASSE)],
       [test('agilite', 'normal', "Éviter les crevasses", [], CHUTE_CREVASSE)])]},
 {"id": "eboulements", "label": "Éboulements des gorges", "when": "enter", "cells": ';'.join(GORGES), "effects": [
    rnd(30, [toast("Un bruit de sac qu'on vide, au-dessus : <b>éboulement !</b>"), test('agilite', 'normal', "Esquiver l'éboulement", [toast("{héros} se plaque contre la paroi. Les pierres passent.")], [dmg(1), {"type": "stopMove"}, toast("Une plaque de roche frappe {héros} à l'épaule : <b>−1 PV</b>. Il s'arrête, sonné.")])])]},
 {"id": "embuscade", "label": "Embuscade d'Hamelin", "when": "enter", "cells": ';'.join(HAUT), "cond": ALL(flag('pierreLue'), nflag('embuscade')), "effects": [
    setf('embuscade'), {"type": "stopMove"}, qs('ordre'),
    toast("Un carreau d'arbalète se plante dans la neige, aux pieds de {héros}."),
    IF(mem('acte1.hamelinDupe'),
       [wave('hamelinF'), wave('embuscade'), dlg('embuscade', 'hamelinF')],
       [wave('hamelinN'), wave('embuscade'), dlg('embuscade', 'hamelin')])]},
]
# avalanche : héros qui commencent leur tour en haut après la chute de la neige
ens = []
for h in HEROS:
    ens.append(IF(ALL(hero(h), nflag(f'enseveli_{h}')),
                  [setf(f'enseveli_{h}'), dmg(2), wound(), toast("L'avalanche rattrape {héros}, qui traînait : enseveli jusqu'aux épaules, il s'en sort à coups de coude. <b>−2 PV et une Blessure</b>.")],
                  [IF(hero(h), [dmg(1), toast("La neige glisse encore sous {héros} : <b>−1 PV</b>. Descendez !")])]))
terrainRules.append({"id": "avalanche", "label": "Avalanche", "when": "turnStart", "cells": ';'.join(ENSEVELIS), "cond": flag('avalanche'), "effects": ens})

# ------------------------------------------------------------------ glas : événements de saison + compte à rebours de l'avalanche
AVALANCHE = [setf('avalanche'), {"type": "bell"},
    narr("L'avalanche", "Le combat, les cris, ou simplement la chaleur de la fin d'été : un pan entier de neige se détache au-dessus du cirque, avec un bruit de drap qu'on déchire." + BR +
         "<b>Courez.</b> Tout héros qui commence son tour <b>en haut de la montagne</b> (les cinq premières rangées de tuiles, de la Source au col) est pris par la neige : −2 PV et une carte Blessure, puis −1 PV à chaque tour tant qu'il y reste.", 'assets/bg/painting2.jpg'),
    IF(ANY(*[alive(c) for c in CHEFS + SOLDATS]),
       [toast("Les hommes du baron courent aussi, dans la même direction que vous, sans plus se soucier de personne : <b>retirez leurs figurines</b>."),
        IF(ANY(alive('hamelin'), alive('hamelinF')), [setf('hamelinFui'), toast("<i>Hamelin s'enfuit dans la neige, l'ordre du baron dans sa ceinture.</i>")])] +
       [despawn(c) for c in CHEFS + SOLDATS])]
def glas_event(n):
    ev = []
    if n <= 3:
        ev.append(IF(ALL(mem('acte1.hamelinDupe'), nflag('dupeNote')), [setf('dupeNote'), rem('acte1.contratRompu')]))
    if n == 6:
        ev.append(IF(nflag('hamelinAnnonce'), [setf('hamelinAnnonce'), toast("En contrebas, sur la route, un éclat de métal au soleil : <b>des hommes aux couleurs de Merlange</b> montent derrière vous.")]))
    if n == 14:
        ev.append(IF(nflag('pierreLue'), [setf('canicule'), toast("Le soleil tape comme un marteau sur une enclume. <b>Canicule</b> : sans outre, en bas, un test de Force raté coûte maintenant <b>2 boosts</b>.")]))
    if n == 22:
        ev.append(IF(nflag('crepuscule'), [toast("Les ombres s'allongent sur les Dents Grises. <i>L'été ne durera pas : là-haut, la glace reviendra.</i>")]))
    ev.append(IF(flag('descente'), [counter('aval'),
        IF(ALL(ccond('aval', 4), nflag('avalancheTombe')), [setf('avalancheTombe'), {"type": "bell"}, toast("<b>La montagne bouge.</b>")],
           [IF(ALL(ccond('aval', 2), nflag('aval1')), [setf('aval1'), {"type": "bell"}, toast("Au-dessus du cirque, la neige <b>craque</b>, longuement, comme un plancher sous un pas. <i>Descendez. Vite.</i>")])])]))
    return ev
glasEvents = {str(n): glas_event(n) for n in range(1, 50)}
terrainRules.insert(0, {"id": "chuteNeige", "label": "L'avalanche tombe", "when": "turnStart", "cells": ';'.join(tiles), "cond": ALL(flag('avalancheTombe'), nflag('avalanche')), "effects": AVALANCHE})

# ------------------------------------------------------------------ fin : Hamelin vaincu, lavandières vaincues, victoire
HAM_KO = [IF(NOT(has('ordreBaron')),
             [narr("Hamelin", "Hamelin est à genoux dans la neige, désarmé. Sur lui, l'ordre du baron, signé et scellé." + BR + "« Gardez-le, dit-il. Ça ne changera rien. Le baron ne nie jamais ce qu'il signe. »", 'assets/bg/painting2.jpg'),
              give('ordreBaron'), rem('acte1.ordreBaron'), qd('ordre')],
             [narr("Hamelin", "Hamelin est à genoux dans la neige, désarmé. Il regarde sa ceinture vide, puis vous. « Vous l'avez déjà. Gardez-le. Ça ne changera rien : le baron ne nie jamais ce qu'il signe. »", 'assets/bg/painting2.jpg')]),
          setf('embuscadeFinie'),
          IF(ANY(*[alive(s) for s in SOLDATS]), [toast("Les arbalétriers baissent leurs armes et reculent : <b>retirez leurs figurines</b>.")] + [despawn(s) for s in SOLDATS]),
          choose("Hamelin, à genoux", "Le sergent attend, les mains ouvertes sur les cuisses. Il ne demande rien.", [
              opt("Le laisser redescendre. « Dites au baron que la pierre a parlé. »", [rem('acte1.hamelinEpargne'), rep('hamelin', 1), toast("Hamelin se relève, ramasse son bonnet, et redescend sans se retourner. <i>Il s'en souviendra. Dans quel sens, c'est une autre affaire.</i>")]),
              opt("L'achever dans la neige.", [rem('acte1.hamelinMort'), rep('baron', -1), toast("La neige boit le sang très vite. Personne ne dit rien. <i>Au château, quelqu'un comptera un homme de moins.</i>")])])]
onDefeat = {'hamelin': HAM_KO, 'hamelinF': HAM_KO}
LAV_FIN = IF(ALL(NOT(alive('lav1')), NOT(alive('lav2')), NOT(alive('lav3'))),
             [setf('lavPassees'), qd('lavandieres'), toast("La dernière lavandière se défait comme de la brume sur l'eau. Le linceul flotte un instant, puis coule. <i>La pierre attend la dernière lumière.</i>")])
for l in ['lav1', 'lav2', 'lav3']: onDefeat[l] = [LAV_FIN]
LOUPS_FIN = IF(ALL(NOT(alive('loup1')), NOT(alive('loup2'))), [setf('loupsMorts'), toast("La combe se tait. <i>Dans la tanière, quelque chose brille sous la laine.</i>")])
for l in ['loup1', 'loup2']: onDefeat[l] = [LOUPS_FIN]

onReveal = {
 'pierrefeu': [IF(party('brann'),
     [narr("Pierrefeu", "Une femme se tient en haut des rampes, au bord de la carrière, une masse sur l'épaule. Elle est plus grande que Brann, ce qui fait peu de monde dans le pays. Elle le regarde d'en haut, longtemps. En dessous, les carriers s'arrêtent de frapper les uns après les autres." + BR +
           "Elle s'appelle Douce. C'est la cheffe de carrière, et c'est sa mère." + BR +
           "Elle descend la rampe sans se presser. Elle ne le serre pas dans ses bras. Elle ôte la masse de son épaule et la lui met dans les mains. « Le banc du bas. Celui de ton père. Personne ne l'a repris. »", 'assets/bg/painting1.jpg'),
      choose("Brann et la masse", "Brann regarde la masse. Tout Pierrefeu regarde Brann.", [
          opt("Brann descend au banc du bas.", [setf('brannBanc'), qs('banc'), give('masse'), {"type": "dmgBonus", "n": 1, "who": "brann", "duration": "level"}, rem('brann.masse'),
                                               toast("<i>Le banc du bas est à la carrière. Il faudra le tenir jusqu'au soir, et rester pour le chant.</i>")]),
          opt("Brann rend la masse : « Je ne reste pas. »", [setf('douceFroide'), rep('douce', -1), toast("Douce reprend sa masse sans un mot et remonte la rampe.")])])],
     [toast("Du haut des rampes, une voix à faire tomber les pierres : « Des gens d'en bas ! Montez, on ne mord pas ! »")])],
 'combe': [toast("Des grognements montent de la combe. Les loups ne fuient pas : ils ont faim.")],
 'source': [narr("La Source", "Au fond du cirque, au pied de la falaise noire : un bassin rond, parfaitement immobile, si sombre qu'on n'y voit pas son reflet. L'eau en sort par en dessous, sans bruit. Une pierre levée, à moitié dans l'eau." + BR + "C'est tout. Un fleuve qui fait trembler un pays naît là, d'un trou d'eau qu'on traverserait en dix brasses.", 'assets/bg/painting3.jpg')],
 'glacier': [toast("Le glacier. Sur la glace, <b>chaque pas est un test d'Agilité</b> (les crevasses). La corde des Morel rend le test facile ; encordés (carte R-03), une chute ne coûte rien.")],
}
onEnter = {'routeHaut': [IF(flag('pierreLue'), [qd('descente'), {"type": "victory"}])]}

minors = []   # rencontres placées : voir vie.py

# ------------------------------------------------------------------ quêtes (jamais affichées)
quests = {
 "source": {"title": "Lire la pierre de la Source", "hint": "Remonter la Lente jusqu'à la Source et lire, au crépuscule, ce qu'Aldegonde a gravé.", "target": "source"},
 "chemin": {"title": "Trouver le chemin de la Source", "hint": "Les carriers de Pierrefeu connaissent les deux chemins : les gorges et le col.", "target": "pierrefeu"},
 "lavandieres": {"title": "Passer les lavandières", "hint": "Elles demandent de l'aide pour tordre. Tordre comme elles, ou se battre.", "target": "source"},
 "descente": {"title": "Redescendre avant l'avalanche", "hint": "Rejoindre la route du Haut-Pays.", "target": "routeHaut"},
 "carnet": {"title": "Ce qu'est devenue la Rousse", "hint": "Sa cabane, au-dessus de la carrière. Sous l'âtre.", "target": "cabaneRousse"},
 "banc": {"title": "Le banc du bas", "hint": "Brann tient le banc de son père jusqu'au soir, et reste pour le chant.", "target": "carriere"},
 "couvertures": {"title": "Les couvertures d'Anseau", "hint": "La cloche de sa meneuse, dans la combe aux loups.", "target": "refuge"},
 "corde": {"title": "La corde des Morel", "hint": "Retendre un filin aux gorges.", "target": "gorges"},
 "ancelin": {"title": "L'homme de la grotte", "hint": "Une forme assise au fond des grottes de glace.", "target": "grottes"},
 "ordre": {"title": "L'ordre du baron", "hint": "Sur Hamelin.", "target": "glacier"},
}

# ------------------------------------------------------------------ textes
intro = [
 {"title": "Étape III — La Source", "image": "assets/bg/painting1.jpg", "text":
  "L'été a été sec comme une pierre. Après avoir pris la plaine, la Lente a reculé dans son lit, puis plus loin que son lit, jusqu'à n'être plus, en août, qu'un ruisseau boueux qu'un enfant enjambe. On voit le fond du fleuve pour la première fois : ses pierres vertes, ses squelettes de barques, des choses qu'il vaut mieux ne pas regarder de près. Les vieux disent qu'elle prend son élan." + BR +
  "À la Saint-Laurent, un frère convers a marché quatre jours pour vous porter une lettre de Mère Ide : la page de la chronique, recopiée au propre, et trois lignes de sa main. <i>La Source est sous la glace dix mois sur douze. Cette année, il n'y a pas de glace. Si vous voulez savoir ce que votre bourgmestre a promis, c'est maintenant ou dans trente ans.</i>" + BR +
  "Vous êtes partis le lendemain, vers l'amont."},
 {"title": "Le Haut-Pays", "image": "assets/bg/painting3.jpg", "text":
  "<b>But</b> : remonter la Lente jusqu'à <b>la Source</b>, dans les Dents Grises, et lire ce qu'Aldegonde a vraiment gravé sur la pierre. Puis redescendre jusqu'à la <b>route du Haut-Pays</b>, d'où vous partez." + BR +
  "Après <b>Pierrefeu</b>, la carrière, deux chemins : <b>les gorges</b>, courtes et sèches, dont les parois tombent par plaques ; <b>le col</b>, long et froid. Les deux se rejoignent au glacier." + BR +
  "<b>En bas</b> (rochers, lande, forêt, village, ruines), la <b>chaleur</b> : sans outre, un test de Force raté coûte aussi 1 boost. <b>En haut</b> (neige, glace), le <b>froid</b> : sans couvertures, −1 PV au début de chaque tour (sauf aux grottes et au refuge), et l'on avance d'<b>une case de moins</b>. Sur la glace, chaque pas peut ouvrir une <b>crevasse</b>." + BR +
  "<b>Blessures</b> : à partir de cette étape, un héros qui tombe prend une <b>carte Blessure</b> (−10 à une stat tirée au sort) pour cette étape et toute la suivante. Préparez les cartes Blessure (B-01 à B-05) à côté de la pioche d'objets." + BR +
  "Personne ne tiendra le compte de ce que vous apprendrez là-haut : <b>prenez des notes</b>. Ce qui est gravé sur une pierre ne se relit pas deux fois."},
 {"title": "Pour Brann", "image": "assets/bg/painting2.jpg", "cond": party('brann'), "text":
  "Pierrefeu est à mi-chemin, à flanc de montagne. Brann n'y est pas retourné depuis ses quatorze ans." + BR +
  "Il marche devant depuis le matin. Il trouve les sentiers sans qu'on les lui montre, et il ne dit rien. Il sait qui il va trouver là-haut. Les autres l'apprendront."},
]
victoryText = {"title": "Au pied des Dents Grises", "image": "assets/bg/painting4.jpg", "text":
  "Vous arrivez sur la route du Haut-Pays avec de la neige jusque dans les oreilles. Derrière vous, la montagne finit de se taire." + BR +
  "Au pied des Dents Grises, la Lente n'est qu'un filet d'eau entre deux pierres. Vous la regardez longtemps. Elle a l'air de rien. C'est peut-être ça, le plus inquiétant." + BR +
  "Vous savez maintenant ce qu'Aldegonde a promis : <i>moi qui te parle</i>. Pas son fils. Elle. La Lente a pris l'enfant quand même, et depuis deux cents ans tout un pays vit sur une dette mal lue." + BR +
  "<small>L'étape III est terminée. Gardez vos notes : le texte de la pierre, ce qu'a dit Mabile, et, si vous l'avez trouvé, ce que dit le carnet. Les cartes Blessure reçues ici restent devant vous pendant toute l'étape suivante.</small>"}
defeatText = {"title": "La montagne", "image": "assets/bg/painting2.jpg", "text":
  "Le dernier glas sonne quelque part sous la glace. La neige se détache d'un coup, avec un bruit de drap qu'on déchire." + BR +
  "Plus tard, des bergers trouveront des traces de pas qui montent, et aucune qui descende. Dans trente ans, quand la glace se retirera, quelqu'un vous verra peut-être, les yeux ouverts, à regarder vers le haut." + BR +
  "Recommencez : la montagne n'a pas bougé, et vous connaissez le chemin."}

# ------------------------------------------------------------------ vie des tuiles (textes, rencontres, rôdeurs, butin, paquet d'été)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vie.py'), encoding='utf-8').read())

# ------------------------------------------------------------------ chaleur : en bas, sans outre, un test de Force raté coûte 1 boost (2 en canicule)
CHALEUR = IF(ALL(nhas('outre'), ANY(*[{"type": "onTerrain", "terrain": t} for t in BAS])),
             [IF(flag('canicule'), [boost(-2), toast("La chaleur : {héros} a sué pour rien sous la canicule. <b>−2 boosts</b>. <small>(Une outre protège de la chaleur.)</small>")],
                 [boost(-1), toast("La chaleur : {héros} a sué pour rien. <b>−1 boost</b>. <small>(Une outre protège de la chaleur.)</small>")])])
def chaleur(x):
    if isinstance(x, list):
        for y in x: chaleur(y)
    elif isinstance(x, dict):
        if x.get('type') == 'test' and x.get('stat') == 'force': x['fail'] = x['fail'] + [CHALEUR]
        if 'stat' in x and 'failEffects' in x and x.get('stat') == 'force': x['failEffects'] = x['failEffects'] + [CHALEUR]
        for v in list(x.values()):
            if v is not CHALEUR: chaleur(v)
chaleur([places, minors, dialogues, terrainRules, onDefeat, onReveal, glasEvents, ENCOUNTERS])

# ------------------------------------------------------------------ dernier glas : pierre lue, la neige tombe, mais l'objectif est rempli
onLastGlas = [IF(flag('pierreLue'), [
    narr("La montagne tombe", "Le dernier glas sonne quelque part sous la glace, et tout le haut de la montagne se détache d'un coup." + BR +
         "Ceux qui sont encore dans les hauteurs (les cinq premières rangées de tuiles) sont pris par la neige : <b>une carte Blessure chacun</b>. Les autres courent, et la neige s'arrête à leurs talons." + BR +
         "Vous vous retrouvez tous, plus tard, sur la route du Haut-Pays. Personne ne sait comment.", 'assets/bg/painting2.jpg')] +
    [IF({"type": "heroAt", "hero": h, "cells": ';'.join(ENSEVELIS)}, [wound(h)]) for h in HEROS] +
    [qd('descente'), {"type": "victory"}])]

level = {
 "format": 1, "id": "etape3", "title": "Étape III — La Source", "tutorial": False, "season": "ete",
 "rules": {"wounds": True, "slow": ["snow", "ice"]},
 "glasBase": {"facile": 36, "normal": 32, "difficile": 28}, "boost": {"start": 2, "max": 5, "perRound": 1},
 "hexMap": MAP['hexMap'], "tiles": tiles, "zones": [],
 "places": places, "cast": cast, "items": items, "minors": minors, "minorChance": 0, "encounters": ENCOUNTERS,
 "quests": quests, "intro": intro, "victoryText": victoryText, "defeatText": defeatText,
 "dialogues": dialogues, "talk": talk, "idleLine": {"baron": "Le baron est loin, à Merlange."}, "afterTalk": {}, "onReveal": onReveal, "onEnter": onEnter,
 "glasEvents": glasEvents, "onLastGlas": onLastGlas, "onDefeat": onDefeat, "terrainRules": terrainRules,
 "remember": [{"key": "acte1.etape3", "value": "true"}],
}
out = f'{ROOT}/levels/etape3.json'
with open(out, 'w', encoding='utf-8') as f: json.dump(level, f, ensure_ascii=False, indent=1)
print('écrit', out, os.path.getsize(out), 'octets')
