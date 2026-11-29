# Carte, crue, objets, personnages
import json
from gen_base import *

MAP = json.load(open('/home/user/Boardgame/levels/maps/etape2.map.json'))

# ---------------------------------------------------------------- la crue
FLOOD0 = ["5,1", "5,2", "5,3", "5,4", "5,5"]            # déjà côté inondé au départ (Grève-Basse à moitié noyée)
FLOODS = {                                               # glas → tuiles de rive qui passent côté inondé
    5:  ["5,0", "4,4", "4,5"],
    10: ["3,4", "5,6", "4,1"],
    15: ["3,3", "4,6", "5,7"],
    20: ["2,4", "4,0"],
    26: ["4,9", "2,5"],
}
RIVER = sorted(k for k, t in MAP['tiles'].items() if t['terrain'] == 'water')

def tiles():
    out = {}
    for k, t in MAP['tiles'].items():
        d = {"terrain": t['terrain'], "code": t['code']}
        if t['terrain'] == 'water':
            d["blocked"] = True
            d["label"] = "La Lente en crue"
        if k in FLOOD0:
            d["terrain"] = "water"; d["blocked"] = True; d["label"] = "côté inondé"
        out[k] = d
    return out

# ---------------------------------------------------------------- objets (cartes)
ITEMS = {
    "herbes": {"name": "Herbes de soin", "icon": "herb", "desc": "Toucher : soigne 3 PV au héros actif. Conservées entre les étapes.", "keep": True,
               "useEffects": [heal(3)], "useCond": {"type": "wounded"}, "useNeed": "le héros actif n'a pas besoin de soins.",
               "code": "O-01", "type": "conso", "art": "herbes", "effect": "Utiliser : soigne 3 PV au héros actif et guérit le poison. Conservées entre les étapes."},
    "eau": {"name": "Eau bénite", "icon": "drop", "desc": "+1 dégât contre les morts-vivants.", "code": "O-03", "type": "equip", "art": "eau",
            "effect": "Tant que le groupe la possède : +1 dégât contre les morts-vivants."},
    "medaillon": {"name": "Médaillon d'Odon", "icon": "coin", "desc": "Le médaillon du capitaine Odon, confié par sa sœur Berthe.", "code": "O-09", "type": "relique", "art": "medaillon", "keep": True,
                  "effect": "Montré à celui qui fut Odon, il réveille sa mémoire. Conservé dans la campagne."},
    "bonnet": {"name": "Bonnet brodé d'un H", "icon": "person", "desc": "Un bonnet d'enfant délavé, pris à la croix du calvaire des Noyés. Une lettre brodée : H.", "code": "O-10", "type": "relique", "art": "poupee", "keep": True,
               "effect": "Un bonnet d'enfant, laine bouillie, brodé d'un H au fil rouge. Retrouvé à la croix des Noyés. Conservé dans la campagne."},
    "barque": {"name": "Barque de Grève-Basse", "icon": "map", "desc": "Une barque à fond plat et sa gaffe : le groupe passe les cases d'eau.", "code": "O-11", "type": "equip", "art": "briquet",
               "effect": "Tant que le groupe la possède : les héros traversent et occupent les cases d'eau (fleuve, tuiles côté inondé). Dans le courant de la Lente : test d'Agilité à chaque case."},
    "registre": {"name": "Registre de la paroisse", "icon": "scroll", "desc": "Le registre des « rappelés à la Dame Grise », de la main des prêtres de Vieille-Ronce.", "code": "O-20", "type": "quete", "art": "lettre",
                 "effect": "« Josse, fils d'Aldegonde, douze ans, le jour d'avant le dégel. » … « Aélis, sept ans. » … « Colin, neuf ans. » … « Lise. » Chaque fois : rappelé à la Dame Grise."},
    "pageMarche": {"name": "Copie rongée du marché", "icon": "scroll", "desc": "Une copie du marché d'Aldegonde, faite par un prêtre d'autrefois. Le bas est mangé.", "code": "O-21", "type": "quete", "art": "lettre",
                   "effect": "« …quand ton fanal aura vu trente hivers, prends le plus jeune de mon sang… » La suite a été mangée par l'eau et les rats."},
    "pain": {"name": "Pain du baron", "icon": "bag", "desc": "Une miche grise de la distribution du baron. Toucher : +2 PV au héros actif.", "code": "O-22", "type": "conso", "art": "pain",
             "useEffects": [heal(2)], "useCond": {"type": "wounded"}, "useNeed": "le héros actif n'a pas faim.",
             "effect": "Utiliser : soigne 2 PV au héros actif. Ou partagez-le avec ceux qui ont tout perdu."},
    "chronique": {"name": "Chronique de Sainte-Aude", "icon": "scroll", "desc": "Un cahier de la bibliothèque basse, sauvé de l'eau.", "code": "O-23", "type": "quete", "art": "lettre",
                  "effect": "« L'hiver du pont, la bourgmestre est montée à la Source, dans les Dents Grises, pour parler à la Dame. »"},
    "cleCrypte": {"name": "Clé de la crypte", "icon": "key", "desc": "Une clé de fer, prise à la ceinture de Mère Ide.", "code": "O-24", "type": "quete", "art": "cle",
                  "effect": "Ouvre la grille de la crypte de Sainte-Aude."},
    "chevaliere": {"name": "Chevalière de Merlange", "icon": "coin", "desc": "La bague du baron, prêtée pour la durée de la crue.", "code": "O-25", "type": "quete", "art": "anneau",
                   "effect": "Montrée aux soldats du baron, elle vous ouvre leur camp et les portes du bourg. Le baron la reprendra."},
    "chandelier": {"name": "Chandelier de Sainte-Aude", "icon": "attack", "desc": "Un chandelier d'étain, lourd comme un péché. Toucher : +1 dégât au héros actif jusqu'à la fin de l'étape.", "code": "O-26", "type": "equip", "art": "lanterne",
                   "useEffects": [dmgbonus(1), toast("Le chandelier pèse bien dans la main : <b>+1 dégât</b> jusqu'à la fin de l'étape.")],
                   "effect": "Utiliser : le héros actif gagne +1 dégât jusqu'à la fin de l'étape. Défaussez la carte."},
    "cataplasme": {"name": "Cataplasme du rebouteux", "icon": "herb", "desc": "Une bouillie verte qui sent la menthe et le fumier. Toucher : soigne les héros de la case.", "code": "O-27", "type": "conso", "art": "herbes",
                   "useEffects": [heal(2, "here"), status("cure", "here")],
                   "effect": "Utiliser : les héros de la case regagnent 2 PV et guérissent du poison et de l'étourdissement."},
}

# ---------------------------------------------------------------- personnages
NPC = {"color": "#c9a45c", "base": "#d4a84a", "team": "npc"}
EN = {"color": "#8a1c1c", "base": "#6a1616", "team": "enemy"}
def npc(id, name, kind, place, role, fig, **kw): return {"id": id, "name": name, "kind": kind, **NPC, "place": place, "role": role, "figurine": fig, **kw}
def foe(id, name, kind, place, hp, atk, df, desc, fig, **kw): return {"id": id, "name": name, "kind": kind, **EN, "place": place, "hp": hp, "atk": atk, "def": df, "desc": desc, "figurine": fig, **kw}

D_LOUP = "Des loups d'hiver coincés sur la butte par la crue. Ils ont mangé tout ce qui flottait, et ils ont encore faim."
D_SOLDAT = "Un soldat du baron, casque rond et arbalète. Il obéit à Hamelin, qui obéit au baron, qui compte."
D_MORT = "Un mort du cimetière de Merlange, sorti de son cercueil par la crue. Il monte la butte dans son suaire boueux, lent, aveugle, attiré par le bruit."
CAST = [
    npc("ragnier", "Ragnier", "ferryman", "ragnier", "Chef des passeurs de Grève-Basse", "Passeur"),
    npc("rebouteux", "Le rebouteux", "hunter", "rebouteux", "Rebouteux de la Berge", "Chasseur"),
    npc("refugiee", "Alix", "npc", "campRefugies", "Réfugiée de Grève-Basse", "Villageois"),
    npc("carrier", "Thierry", "smith", "campRefugies", "Carrier de Pierrefeu, bloqué par la crue", "Artisan"),
    npc("margot", "Margot", "npc", "brochet", "Tavernière du Brochet", "Matrone"),
    npc("crieur", "Le crieur", "noble", "marche", "Crieur du baron", "Bourgeois"),
    npc("baron", "Guérin de Merlange", "noble", "chateau", "Baron de Merlange", "Noble"),
    npc("ermeline", "Ermeline", "child", "chateau", "Fille du baron", "Enfant"),
    npc("lise", "Lise", "child", "chateau", "La petite-fille d'Hersende", "Enfant", spawnOn="liseChateau"),
    npc("ide", "Mère Ide", "priest", "prieure", "Prieure de Sainte-Aude", "Religieuse", color="#d8d2c0"),
    npc("aubrin", "Père Aubrin", "priest", "prieure", "Le prêtre de Vieille-Ronce", "Prêtre", spawnOn="crypte"),
    # jamais posés : voix des scènes de fin (à Vieille-Ronce)
    npc("berthe", "Berthe", "npc", "calvaire", "Aubergiste de Vieille-Ronce", "Matrone", spawnOn="retour"),
    npc("hersende", "Hersende", "oldwoman", "calvaire", "Grand-mère de Lise", "Vieille femme", spawnOn="retour", color="#8a8f99"),
    # monstres
    foe("loup1", "Loup d'hiver", "fox", "clairiere", 3, 50, 10, D_LOUP, "Loup", guard=2),
    foe("loup2", "Loup d'hiver", "fox", "clairiere", 3, 50, 10, D_LOUP, "Loup", guard=2),
    foe("loup3", "Loup d'hiver", "fox", "clairiere", 3, 50, 10, D_LOUP, "Loup", guard=2, minParty=3),
    foe("noye1", "Noyé des Joncs", "drowned", "joncs", 3, 50, 10, "Il se tient debout dans l'eau jusqu'à la taille, comme s'il attendait un bac. Il attrape les chevilles.", "Mort-vivant", undead=True, guard=1),
    foe("anguille", "Anguille géante", "wolf", "joncs", 2, 50, 10, "Une anguille grosse comme une cuisse, que la crue a fait remonter dans les joncs.", "Petite bête", guard=1, minParty=3),
    foe("soldat1", "Soldat du baron", "soldier", "tourbiere", 3, 50, 10, D_SOLDAT, "Soldat", guard=1),
    foe("soldat2", "Soldat du baron", "soldier", "tourbiere", 3, 50, 10, D_SOLDAT, "Soldat", guard=1, minParty=3),
    foe("soldat3", "Soldat du baron", "soldier", "porteBourg", 3, 50, 10, D_SOLDAT, "Soldat", spawnOn="siege", guard=3),
    foe("soldat4", "Soldat du baron", "soldier", "porteBourg", 3, 50, 10, D_SOLDAT, "Soldat", spawnOn="siege", guard=3, minParty=3),
    {"id": "hamelin", "name": "Sergent Hamelin", "kind": "soldier", "color": "#b01e1e", "base": "#3a0808", "team": "boss", "place": "porteBourg", "spawnOn": "siege",
     "hp": 6, "atk": 55, "def": 20, "guard": 2, "figurine": "Sergent",
     "desc": "Le sergent du baron, celui qui vous a lu le contrat au Brochet. Cuir bouilli, bouclier qui a déjà servi. Il se bat bien, sans haine, comme on fait son métier."},
    foe("mort1", "Mort du cimetière", "drowned", "cimetiere", 3, 50, 10, D_MORT, "Mort-vivant", spawnOn="morts", undead=True),
    foe("mort2", "Mort du cimetière", "drowned", "cimetiere", 3, 50, 10, D_MORT, "Mort-vivant", spawnOn="morts", undead=True),
    foe("mort3", "Mort du cimetière", "drowned", "cimetiere", 3, 50, 10, D_MORT, "Mort-vivant", spawnOn="morts", undead=True, minParty=3),
]
