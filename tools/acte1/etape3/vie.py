# Étape III — « de la vie sur chaque tuile » : exécuté par gen.py juste avant l'écriture du niveau.
# Textes propres aux tuiles, zones de menace (rôdeurs), ressources R-xx, rencontres placées,
# butin, et le paquet saisonnier « Rencontres d'été » (E-01…E-18).
# Utilise les briques de gen.py (act, test, toast, give, heal, boost, dmg, IF, has…) et modifie ses tables.
import sys
sys.path.insert(0, '/home/user/Boardgame/tools/acte1')
from ressources import ressources

# ------------------------------------------------------------------ ressources (cartes R-01…R-04, partagées par la campagne)
items.update(ressources())

# ------------------------------------------------------------------ rencontres placées (une par tuile, voir TILES)
def M(mid, name, icon, desc, acts): return {"id": mid, "name": name, "icon": icon, "terrains": [], "desc": desc, "activities": acts}
MINORS = [
 M("genepi", "Touffe de génépi", "herb", "Une touffe d'herbe argentée, accrochée à la roche, là où la neige vient de fondre.",
   [act('cueillirG', 'herb', "Cueillir le génépi", "Héros présents : +1 boost.", [boost(1, 'here'), toast("Amer à pleurer. Ça réveille : <b>+1 boost</b>.")], once=True)]),
 M("cairnC", "Cairn de carriers", "rune", "Des pierres empilées, la plus haute marquée d'un cercle et d'une flamme.",
   [act('cairnLire', 'rune', "Lire la marque", "Héros présents : +1 boost.", [boost(1, 'here'), toast("Un cercle, une flamme, et une flèche grossière vers le haut. Les carriers balisent le chemin de la Source depuis toujours : <b>+1 boost</b>.")], once=True)]),
 M("grimpeur", "Le mort encordé", "eye", "Un homme sort à moitié de la moraine, une corde nouée autour de la taille. Il a lâché prise il y a très longtemps.",
   [act('grimpeurC', 'eye', "Prendre sa corde", "Volonté : une corde de passeur (carte R-03).", [test('volonte', 'normal', "Dénouer la corde du mort",
     [give('corde'), toast("Le chanvre a tenu mieux que l'homme. Vous la dénouez sans le regarder. <b>Carte R-03</b>.")],
     [boost(-1), give('corde'), toast("Ses doigts ne lâchent pas la corde. Il faut les ouvrir un à un. <b>−1 boost</b>, et la <b>carte R-03</b>.")])], once=True)]),
 M("abriPierre", "L'abri de pierres sèches", "camp", "Un abri de bergers à peine plus grand qu'un four. Le toit tient. Dedans, des cendres froides et une paillasse.",
   [act('abriPierreR', 'camp', "S'abriter un moment", "Héros présents : +1 PV.", [heal(1, 'here'), toast("Le vent passe au-dessus du toit sans entrer. Vous reprenez des couleurs : <b>+1 PV</b>.")], once=True)]),
 M("mulet", "Le mulet tombé", "bag", "Au fond de la vire, un mulet bâté, tombé il y a longtemps, sec comme un vieux cuir. Les sacoches sont fermées.",
   [act('muletF', 'force', "Forcer les sacoches", "Force : ce que portait le muletier ; raté, −1 PV.", [test('force', 'normal', "Forcer les sacoches",
     [give('poisson'), toast("Du sel, des clous, et un poisson fumé roulé dans une toile cirée, encore bon. <b>Carte R-02</b>.")],
     [dmg(1), toast("La boucle cède d'un coup et votre coude va contre la roche : <b>−1 PV</b>.")])], once=True)]),
 M("vasque", "La marmite d'eau froide", "drop", "Au fond d'une marmite creusée par le torrent, de l'eau froide et claire, à l'ombre.",
   [act('vasqueB', 'drop', "Se rafraîchir", "Héros présents : +2 PV, guéris du poison.", [heal(2, 'here'), status('cure', 'here'), toast("L'eau est si froide qu'elle fait mal aux dents. Vous en sortez neufs : <b>+2 PV</b>.")], once=True)]),
 M("bivouac", "Le bivouac des soldats", "eye", "Des cendres encore tièdes sous le surplomb, des os de poulet, des bouts de carreaux d'arbalète.",
   [act('bivouacL', 'eye', "Lire les traces", "Intelligence : qui est passé, et quand.", [test('intelligence', 'normal', "Lire les traces du bivouac",
     [setf('hamelinAnnonce'), boost(1), toast("Sept hommes, un feu, et contre la roche la trace d'une <b>masse de carrier</b>. Ils sont partis vers le glacier ce matin. <b>+1 boost</b>.")],
     [toast("Des cendres et des os. Vous n'en tirez rien, sinon qu'ils mangent mieux que vous.")])], once=True)]),
 M("nidViperes", "Pierrier chaud", "eye", "Un tas de pierres plates qui chauffent au soleil. Il y a quelque chose dessous.",
   [act('soulever', 'agilite', "Soulever les pierres", "Agilité : un sac de colporteur… et ce qui dort dessous.", [test('agilite', 'normal', "Soulever sans se faire mordre",
     [give('herbes'), toast("Un sac de colporteur oublié, et des herbes encore bonnes. <b>Carte O-01</b>.")],
     [dmg(1), status('poison'), toast("Une vipère vous mord le poignet : <b>−1 PV</b>, et vous êtes <b>empoisonné</b>.")])], once=True)]),
 M("bouquetin", "Bouquetin mort", "herb", "Un bouquetin tombé d'une corniche, gelé la nuit, intact. Les chocards n'ont pas encore commencé.",
   [act('depecer', 'force', "Prélever de la viande", "Force : héros présents +2 PV ; raté, −1 PV.", [test('force', 'normal', "Dépecer la bête",
     [heal(2, 'here'), toast("De la viande crue et froide, mais c'est de la viande : <b>+2 PV</b> pour ceux qui sont là.")],
     [dmg(1), toast("Le couteau ripe sur la peau dure et vous entaille la main : <b>−1 PV</b>.")])], once=True)]),
 M("charbon", "La charbonnière", "glow", "Une ancienne charbonnière. Sous la terre noire, des morceaux de charbon de bois, légers comme du liège.",
   [act('charbonF', 'glow', "Ramasser du charbon de bois", "Un fagot de bois sec (carte R-01).", [give('fagot'), toast("Ça brûle mieux que du bois, et ça ne fume pas. <b>Carte R-01</b>.")], once=True)]),
 M("ruche", "Le pin aux abeilles", "herb", "Un pin creux, fendu par la foudre, plein d'abeilles. Le miel coule de la fente.",
   [act('rucheM', 'agilite', "Prendre du miel", "Agilité : héros présents +2 PV ; raté, −1 PV.", [test('agilite', 'normal', "Prendre le miel sans se faire piquer",
     [heal(2, 'here'), toast("Un rayon entier, tiède, qui coule entre les doigts. Vous le partagez : <b>+2 PV</b>.")],
     [dmg(1), toast("Elles vous trouvent avant le miel. Vous courez jusqu'au sentier, la figure en feu : <b>−1 PV</b>.")])], once=True)]),
 M("pierreRousse", "La pierre à part", "rune", "Une pierre de la Rousse posée à l'écart des murets, plus petite que les autres, taillée avec moins de soin.",
   [act('pierreRousseL', 'rune', "Retourner la pierre", "Intelligence facile.", [test('intelligence', 'facile', "Retourner la pierre",
     [reveal('cabaneRousse'), qs('carnet'), boost(1), toast("Dessous, gravés plus petit, plus maladroits : un cercle, une flamme, et une lettre, <b>J</b>. <i>Une ruine se dresse juste au-dessus.</i> <b>+1 boost</b>.")],
     [toast("Elle pèse plus lourd qu'elle ne devrait. Vous la reposez où elle était.")])], once=True)]),
 M("framboises", "Les framboisiers", "heart", "Des framboisiers ont pris toute la pente brûlée. Les fruits sont mûrs, chauds de soleil.",
   [act('framboisesC', 'heart', "Cueillir des framboises", "Héros présents : +1 PV.", [heal(1, 'here'), toast("Vous en mangez autant que vous en cueillez. <b>+1 PV</b>.")], once=True)]),
 M("truites", "Les truites de la flaque", "eye", "Dans une flaque du lit à sec, des truites tournent en rond. L'eau est chaude comme une soupe.",
   [act('truitesP', 'agilite', "Attraper les truites", "Agilité facile : du poisson (R-02).", [test('agilite', 'facile', "Attraper les truites à la main",
     [give('poisson', 2), toast("Deux belles truites, que vous faites sécher au soleil sur une pierre. <b>2 cartes R-02</b>.")],
     [boost(-1), toast("Vous finissez à quatre pattes dans la vase, et les truites tournent toujours. <b>−1 boost</b>.")])], once=True)]),
 M("abriCarrier", "La loge du carrier", "flask", "Une loge de pierre sèche où un carrier range ses coins de fer. Une étagère, une cruche, de l'ombre.",
   [act('abriCarrierF', 'flask', "Fouiller l'étagère", "Une flasque d'eau-de-vie (carte R-04).", [give('eaudevie'), toast("Derrière une pile de coins de fer, une flasque. Le carrier la cache à sa femme. Il la cachera mieux. <b>Carte R-04</b>.")], once=True),
    act('abriCarrierR', 'camp', "Souffler à l'ombre", "Héros présents : +1 PV.", [heal(1, 'here'), toast("Dix minutes à l'ombre, et la cruche est encore fraîche. <b>+1 PV</b>.")], once=True)]),
 M("pinFoudroye", "Le pin foudroyé", "glow", "La foudre l'a ouvert de haut en bas l'été dernier. Le bois est sec, léger, parfait pour le feu.",
   [act('pinFoudroyeF', 'glow', "Ramasser du bois", "Un fagot de bois sec (carte R-01).", [give('fagot'), toast("Là-haut, il gèle la nuit. Un fagot sous le bras, ça peut sauver un doigt ou deux. <b>Carte R-01</b>.")], once=True)]),
 M("sourceTarie", "Source tarie", "drop", "Une source de résiniers, presque à sec. La mousse est encore humide dessous.",
   [act('creuser', 'drop', "Creuser sous la mousse", "Intelligence : héros présents +2 PV ; raté, −1 boost.", [test('intelligence', 'normal', "Trouver l'eau",
     [heal(2, 'here'), toast("Une main de profondeur, et l'eau remonte, froide. <b>+2 PV</b> pour ceux qui sont là.")],
     [boost(-1), toast("De la terre, encore de la terre. Vous avez soif et mal aux ongles : <b>−1 boost</b>.")])], once=True)]),
 M("fourChaux", "Le four à chaux", "glow", "Un four à chaux abandonné. Sur le seuil, quelqu'un a laissé un fagot, pour le prochain qui passera.",
   [act('fourChauxF', 'glow', "Prendre le fagot", "Un fagot de bois sec (carte R-01).", [give('fagot'), toast("Vous prenez le fagot. Vous en laisserez un autre en redescendant, si vous redescendez. <b>Carte R-01</b>.")], once=True)]),
 M("muletier", "La halte des muletiers", "bag", "Sous l'auvent, un muletier se bat avec un bât qui a glissé. Le mulet le regarde faire.",
   [act('muletierA', 'force', "Aider à recharger le bât", "Force facile : une flasque (R-04) et des nouvelles.", [test('force', 'facile', "Recharger le bât",
     [give('eaudevie'), setf('hamelinAnnonce'), toast("« Merci. Tenez, pour la montée : là-haut, ça gèle la nuit. Et méfiez-vous, des soldats de Merlange sont montés avant-hier. » <b>Carte R-04</b>.")],
     [toast("La charge glisse de l'autre côté, le mulet rue. Le muletier rit si fort qu'il en oublie de vous remercier.")])], once=True)]),
]
minors[:] = MINORS
for m in minors: assert m['activities'], m['id']

# ------------------------------------------------------------------ textes et contenu de chaque tuile sans lieu
# case : (nom, accroche vue de loin, description en entrant, contenu)  contenu = minor id | 'R' (jeton Rencontre) | None
TILES = {
 # les hauteurs : le cirque, le glacier, le col
 '2,0': ("Le bord du cirque", "Une arête de neige au-dessus du vide.", "Le vent arrive par rafales et vous colle la neige aux cils. D'un côté, la Source. De l'autre, tout le pays, plat comme une main.", 'genepi'),
 '4,0': ("Les éboulis noirs", "Des blocs de pierre noire tombés de la falaise.", "La falaise du cirque perd ses pierres une à une. Elles tombent dans la neige sans bruit, et la neige les garde.", 'R'),
 '2,1': ("Le névé", "Une pente de neige dure, ridée par le vent.", "La neige d'août : dure le matin, molle à midi, traîtresse le soir. Des traces de pas descendent vers les grottes. Aucune ne remonte. <i>Morts du glacier.</i>", None),
 '3,1': ("Le front du glacier", "La glace finit ici en falaise bleue.", "Le glacier se casse en tranches bleues hautes comme des maisons. Dans l'une d'elles, une silhouette debout, les bras le long du corps. <i>Morts du glacier.</i>", None),
 '5,1': ("La brèche", "Un passage étroit entre deux dents de roche.", "Le vent s'engouffre dans la brèche en hurlant. Sur la roche, des marques de ciseau : quelqu'un a élargi le passage, il y a longtemps.", 'cairnC'),
 '1,2': ("Les pentes des Dents", "De la neige jusqu'aux genoux, et le vent qui la soulève.", "On enfonce à chaque pas. Le vent efface les traces derrière vous, comme si personne n'était jamais passé.", 'R'),
 '2,2': ("La glace vive", "Une glace grise, polie, pleine de bulles.", "La glace est si claire qu'on voit dedans, à deux brasses, une main ouverte. Elle bouge à peine quand vous passez. <i>Morts du glacier.</i>", None),
 '4,2': ("La moraine", "Un chaos de pierres et de neige sale.", "Le glacier a poussé devant lui des pierres de toutes les tailles. Entre deux blocs, un bâton ferré planté droit, comme une croix.", 'grimpeur'),
 '5,2': ("La haute passerelle", "La dernière passerelle, et le vide dessous.", "La passerelle la plus haute des Morel : douze planches, deux filins, et rien d'autre entre vous et le lit du torrent, très loin en bas.", 'R'),
 '2,3': ("La montée du col", "Un sentier de bergers qui monte dans la neige.", "Des crottes de mouton gelées, de la laine aux pierres, et des traces de pattes plus larges que la main. <i>Zone des loups.</i>", None),
 '3,3': ("La cabane de pierres", "Un abri de pierres sèches, à moitié enfoui.", "Un abri de bergers sous la neige. Une fumée y est montée il n'y a pas longtemps : la suie est encore grasse.", 'abriPierre'),
 '4,3': ("Le couloir des plaques", "Un couloir de roche fendue, brûlante au toucher.", "La roche est feuilletée comme un vieux livre. Des plaques entières ont glissé cette nuit, et la poussière n'est pas retombée.", 'R'),
 '5,3': ("Le pas du Mulet", "Une vire étroite au-dessus du vide.", "On passe ici de profil, le ventre contre la roche. Tout au fond, un mulet bâté. Il n'avait pas le pied assez sûr.", 'mulet'),
 # le milieu : la combe, le refuge, les gorges
 '1,4': ("La lisière des mélèzes", "Les derniers arbres avant la neige.", "Des mélèzes tordus, tous penchés du même côté. Sur l'écorce, des touffes de poil gris, à hauteur d'épaule. <i>Zone des loups.</i>", None),
 '3,4': ("L'entrée des gorges", "Une fente dans la montagne, où la Lente passe au printemps.", "Le lit du torrent, à sec, monte entre deux murs de roche. Des troncs blanchis sont coincés très haut : la hauteur de l'eau en avril.", 'R'),
 '4,4': ("Les marmites", "Des trous ronds creusés par l'eau dans la roche.", "Le torrent a creusé dans la pierre des marmites parfaites. Au fond de l'une d'elles, il reste de l'eau, à l'ombre.", 'vasque'),
 '6,4': ("Le surplomb", "Un toit de roche au-dessus du sentier, et des cendres.", "Un surplomb où l'on tient à l'ombre, à huit, en se serrant. Quelqu'un y a fait du feu cette nuit, et n'a pas pris la peine de cacher les cendres.", 'bivouac'),
 '0,5': ("Le bois noir", "Des pins serrés, et pas un oiseau.", "Les pins poussent si serrés que le soleil n'entre pas. Une brebis pend à une branche basse, ou ce qu'il en reste. <i>Zone des loups.</i>", None),
 '3,5': ("Le pierrier", "Une coulée de pierres plates, chaudes au soleil.", "Les pierres plates cuisent au soleil. Ça sent le serpent et la pierre à fusil. Quelque chose a bougé sous la plus grosse.", 'nidViperes'),
 '4,5': ("Le bas des gorges", "Le couloir se resserre. La chaleur aussi.", "Les parois se renvoient la chaleur comme deux fours face à face. La roche est trop chaude pour qu'on y pose la main.", 'R'),
 '5,5': ("Le ressaut", "Une marche de roche haute comme deux hommes.", "Les Morel ont scellé dans la roche des barreaux de fer, en échelle. Ils sont brûlants. Il en manque un.", 'R'),
 '6,5': ("Le balcon des chocards", "Une corniche blanche de fientes.", "Des chocards à bec jaune tournent au-dessus de vous en criant. Ils attendent que quelqu'un tombe. Ils sont patients.", 'bouquetin'),
 '0,6': ("La charbonnière", "Une clairière ronde, noire de charbon.", "Une ancienne charbonnière. Le sol est noir et doux sous le pied, et il garde la chaleur : les loups viennent y dormir.", 'charbon'),
 '1,6': ("Le sentier des bergers", "Un sentier qui monte sous les pins vers le refuge.", "Un sentier marqué de pierres blanches. Une sonnaille fêlée pend à une branche et sonne quand le vent passe. <i>Zone des loups.</i>", None),
 '2,6': ("Le pin aux abeilles", "Un vieux pin creux qui bourdonne.", "Un pin creux, fendu par la foudre. Le bourdonnement s'entend de loin. Le miel coule de la fente et sèche au soleil, comme de la résine.", 'ruche'),
 '4,6': ("Le sentier des chèvres", "Une sente raide qui grimpe derrière la carrière.", "Le raccourci de Ponce : des marches taillées dans le rocher, usées au milieu. Ça monte droit vers une ruine, au-dessus de la carrière.", 'R'),
 '6,6': ("Les murets de la Rousse", "Des murets de pierres taillées qui ne ferment rien.", "Des pierres parfaites, toutes marquées du même signe, empilées en lignes droites dans la pente. Rien n'est enclos. On dirait un pont couché.", 'pierreRousse'),
 # le bas : la carrière, le lit à sec, les pins
 '1,7': ("La pinède brûlée", "Des troncs noircis, et l'odeur d'un vieil incendie.", "Un feu a pris ici il y a deux étés. Les pins noirs tiennent encore debout. Entre eux, les framboisiers ont tout envahi.", 'framboises'),
 '2,7': ("Les souches", "Des souches de pins, couvertes de résine.", "Les résiniers ont abattu ici des pins entiers. Les souches suintent au soleil, et des choses dorment dessous, enroulées. <i>Zone des vipères.</i>", None),
 '3,7': ("Le lit à sec", "Des galets blancs, et un filet d'eau au milieu.", "Le lit de la Lente est si large qu'il faut cent pas pour le traverser. Toute l'eau tiendrait dans un seau. Des truites tournent dans une flaque.", 'truites'),
 '4,7': ("Les déblais", "Des montagnes d'éclats de pierre.", "Les carriers jettent ici ce qui ne se taille pas. Des enfants y cherchent des silex et se coupent les doigts en riant.", 'R'),
 '6,7': ("Le haut de la carrière", "Le rebord de la carrière, au-dessus des treuils.", "D'ici, on voit toute la carrière en escalier, les hommes gris comme des fourmis, et les blocs qui montent au bout des cordes.", 'abriCarrier'),
 '1,8': ("La forêt des résiniers", "Des pins entaillés en arête de poisson.", "Chaque pin porte une entaille et un godet de terre. Les godets débordent : personne ne les a relevés depuis des jours. <i>Zone des vipères.</i>", None),
 '2,8': ("Le pin foudroyé", "Un grand pin fendu en deux.", "Un pin fendu de la cime aux racines. Autour, les aiguilles ont brûlé en rond, et le reste de la forêt n'a pas pris. On ne sait pas pourquoi.", 'pinFoudroye'),
 '5,8': ("La rampe des traîneaux", "Une rampe de pierre polie qui descend vers la vallée.", "Les blocs descendent par ici sur des traîneaux, l'hiver. La pierre est polie comme un plancher. Les pierres du pont de Vieille-Ronce sont passées là.", 'R'),
 '6,8': ("Le front de taille", "Une paroi blanche, coupée net.", "Le front de taille du banc du haut, blanc comme de la craie. La poussière vous blanchit les cils en trois pas.", 'R'),
 '1,9': ("La source des résiniers", "Une source sous les pins, presque à sec.", "La source où les résiniers remplissent leurs seaux. Il en sort une goutte toutes les trois respirations.", 'sourceTarie'),
 '2,9': ("Le sous-bois", "Des aiguilles de pin, épaisses comme un tapis.", "On n'entend pas ses propres pas. On entend, par contre, un frottement sec dans les aiguilles, tout près, et puis plus rien.", 'R'),
 '3,9': ("La lande", "Une lande d'herbe rase, grillée par l'été.", "L'herbe craque sous les pieds comme du papier. Les sauterelles partent devant vous par centaines, avec un bruit de pluie. Il ne pleut pas.", 'R'),
 '4,9': ("Le chemin des carriers", "Un chemin de terre blanche qui monte vers Pierrefeu.", "Des ornières profondes, creusées par des siècles de traîneaux. Plus haut, très loin, le bruit des masses.", 'R'),
 '5,9': ("Le four à chaux", "Une tour basse, ronde, noircie.", "Un four à chaux abandonné. Il fait plus chaud dedans que dehors, ce qui paraissait impossible.", 'fourChaux'),
 '3,10': ("La lisière des pins", "Les premiers pins, et leur ombre.", "Après la route, l'ombre des pins tombe d'un coup, comme un drap frais. Les cigales se taisent quand vous entrez.", 'R'),
 '4,10': ("La halte des muletiers", "Un abreuvoir de pierre et un auvent de branches.", "Un abreuvoir taillé dans un seul bloc, à sec, et un auvent où les muletiers déchargent. Un mulet vous regarde passer sans intérêt.", 'muletier'),
 '5,10': ("Le champ de pierres", "Un champ que personne ne laboure plus.", "Quelqu'un a essayé de cultiver ici. Il a retourné la terre et n'a trouvé que des pierres. Il en a fait des tas, puis il est parti.", 'R'),
 '3,11': ("Le banc de pierre", "Trois pins et un banc, au bord de la route.", "Un banc de pierre à l'ombre de trois pins. Quelqu'un y a gravé une flèche vers le haut, et un mot qu'on a gratté depuis.", 'R'),
}
_places = {tuple(p['cell']) for p in places}
for k, (name, teaser, desc, what) in TILES.items():
    assert tuple(map(int, k.split(','))) not in _places, k
    t = tiles[k]; t.update({'name': name, 'teaser': teaser, 'desc': desc})
    if what == 'R': t['encounter'] = True
    elif what: t['minor'] = what
_empty = [k for k in tiles if tuple(map(int, k.split(','))) not in _places and k not in TILES]
assert not _empty, f'tuiles sans texte : {_empty}'
assert {t['minor'] for t in tiles.values() if t.get('minor')} <= {m['id'] for m in minors}

# ------------------------------------------------------------------ zones de menace : rôdeurs répartis sur plusieurs tuiles
def prowler(cid, name, kind, fig, place, cell, hp, atk, df, desc, minParty=None, undead=False):
    c = foe(cid, name, kind, place, hp, atk, df, fig, desc, cell=cell, prowl=1)
    if minParty: c['minParty'] = minParty
    if undead: c['undead'] = True
    return c
cast += [
 # les loups du col (avec les deux de la combe, qui gardent leur tanière) : 6 figurines Loup au plus
 prowler('loupA', 'Loup', 'fox', 'Loup', 'combe', '1,6', 3, 50, 10, LOUP),
 prowler('loupB', 'Loup', 'fox', 'Loup', 'combe', '0,5', 3, 50, 10, LOUP, minParty=2),
 prowler('loupC', 'Loup', 'fox', 'Loup', 'col', '1,4', 3, 50, 10, LOUP),
 prowler('loupD', 'Loup', 'fox', 'Loup', 'col', '2,3', 3, 50, 10, LOUP, minParty=3),
 # les vipères des pins (avec les deux des souches de la forêt de pins) : 4 figurines Petite bête
 prowler('vipereA', 'Vipère', 'wolf', 'Petite bête', 'pins', '1,8', 3, 50, 10, VIP),
 prowler('vipereB', 'Vipère', 'wolf', 'Petite bête', 'pins', '2,7', 3, 50, 10, VIP, minParty=2),
 # les morts du glacier (avec les deux qui se lèvent au glacier) : 5 figurines Mort-vivant sur 8
 prowler('mortA', 'Mort du glacier', 'skeleton', 'Mort-vivant', 'glacier', '2,2', 4, 55, 15, MORT, undead=True),
 prowler('mortB', 'Mort du glacier', 'skeleton', 'Mort-vivant', 'glacier', '3,1', 4, 55, 15, MORT, minParty=2, undead=True),
 prowler('mortC', 'Mort du glacier', 'skeleton', 'Mort-vivant', 'grottes', '2,1', 4, 55, 15, MORT, minParty=3, undead=True),
]

# ------------------------------------------------------------------ butin (certains monstres seulement)
def loot(cid, fx): onDefeat[cid] = onDefeat.get(cid, []) + fx
loot('loup1', [toast("La louve meneuse portait encore au cou un bout de collier de cuir. <i>La cloche n'est pas loin.</i>")])
loot('mortA', [give('eaudevie'), toast("À la ceinture du mort, une gourde de cuir gelée. Dedans, de l'eau-de-vie qui n'a pas gelé. <b>Carte R-04</b>.")])
loot('mort1', [give('herbes'), toast("Dans la besace du mort, un bouquet d'herbes séchées il y a cent ans, encore bonnes. <b>Carte O-01</b>.")])
loot('soldat1', [give('poisson'), toast("Dans la besace de l'arbalétrier, sa ration de route : un poisson séché. <b>Carte R-02</b>.")])

# ------------------------------------------------------------------ paquet saisonnier « Rencontres d'été » (E-01…E-18)
def E(n, cid, title, text, art, fx, cond=None):
    c = {'id': cid, 'code': f'E-{n:02d}', 'title': title, 'text': text, 'art': art, 'effects': fx}
    if cond: c['cond'] = cond
    return c
ETE = [
 E(1, 'orage', "L'orage sec", "Un orage sans pluie claque sur la crête. Agilité : gagner un abri ; échec −1 PV.", 'orageSec',
   [test('agilite', 'normal', "Gagner un abri", [toast("Vous vous jetez sous un rocher. La foudre frappe un pin, à cent pas. Ça sent le fer.")],
         [dmg(1), toast("La foudre tombe si près que vous êtes jeté à terre : <b>−1 PV</b>, et les oreilles qui sifflent.")])]),
 E(2, 'eboulis', "Le pierrier qui glisse", "Les pierres partent sous vos pieds. Agilité ; échec −1 PV et vous vous arrêtez.", 'pierrier',
   [test('agilite', 'normal', "Garder l'équilibre", [toast("Vous dévalez trois pas avec les pierres, et vous vous rattrapez.")],
         [dmg(1), {"type": "stopMove"}, toast("Vous partez avec le pierrier : <b>−1 PV</b>, et vous restez là, à compter vos os.")])]),
 E(3, 'chevrier', "Le petit chevrier", "Un gamin et ses chèvres. Il partage son lait contre des nouvelles d'en bas.", 'chevrier',
   [heal(1, 'here'), toast("Il écoute tout, la bouche ouverte, et vous ressert du lait à chaque histoire. <b>+1 PV</b> aux héros présents.")]),
 E(4, 'taons', "Les taons", "Un nuage de taons vous suit depuis la lande. Volonté : ne pas s'énerver ; échec −1 boost.", 'taons',
   [test('volonte', 'normal', "Ne pas s'énerver", [toast("Vous marchez sans les chasser. Ils finissent par trouver un mulet plus intéressant.")],
         [boost(-1), toast("Vous vous battez contre l'air pendant une demi-heure. Ils ont gagné : <b>−1 boost</b>.")])]),
 E(5, 'fraises', "Les fraises des bois", "Des fraises des bois au bord du sentier, chaudes de soleil. Héros présents : +1 PV.", 'fraises',
   [heal(1, 'here'), toast("Elles ont le goût d'un été qu'on n'a pas eu en bas. <b>+1 PV</b>.")]),
 E(6, 'vipere', "La vipère au soleil", "Une vipère dort sur la pierre où vous alliez poser la main. Agilité ; échec −1 PV, poison.", 'vipereSoleil',
   [test('agilite', 'normal', "Retirer la main à temps", [toast("Vous retirez la main. Elle n'a même pas ouvert un œil.")],
         [dmg(1), status('poison'), toast("Elle vous mord au pouce : <b>−1 PV</b>, et vous êtes <b>empoisonné</b>.")])]),
 E(7, 'ruisseau', "Le ruisseau caché", "Un filet d'eau glacée coule sous les cailloux. Le héros actif boit : +2 PV.", 'ruisseau',
   [heal(2), toast("Vous buvez à plat ventre, jusqu'à avoir mal au front. <b>+2 PV</b>.")]),
 E(8, 'muletier', "Le muletier qui descend", "Un muletier redescend de Pierrefeu. Il échange une flasque contre un poisson séché.", 'muletier',
   [choose("Le muletier", "« Une flasque de prune contre un poisson. Ou contre une bonne nouvelle, mais vous n'avez pas l'air d'en avoir. »", [
      opt("Échanger (défaussez un poisson, prenez la carte R-04)", [take('poisson'), give('eaudevie'), toast("Marché conclu. <b>Carte R-04</b>.")], has('poisson'), "un poisson séché"),
      opt("Lui demander des nouvelles", [setf('hamelinAnnonce'), toast("« Des soldats de Merlange, sept, avec une masse. Ils montent, ils ne redescendent pas. Je n'aime pas ça. »")])])]),
 E(9, 'cloche', "La cloche sous la roche", "Sous la montagne, une cloche sonne une fois. Volonté : réussite +1 boost ; échec −1 boost.", 'clocheRoche',
   [test('volonte', 'normal', "Ne pas écouter", [boost(1), toast("Vous continuez. La montagne se tait.")],
         [boost(-1), toast("Vous restez là, à attendre le deuxième coup. Il ne vient pas. <b>−1 boost</b>.")])]),
 E(10, 'mirage', "La petite fille de la lande", "Au loin, une petite fille en blanc vous fait signe. Volonté difficile ; échec +1 glas.", 'mirage',
   [test('volonte', 'difficile', "Ne pas la suivre", [boost(1), toast("Vous détournez les yeux. Quand vous regardez à nouveau, la chaleur tremble sur une pierre vide. <b>+1 boost</b>.")],
         [glas(1), toast("Vous la suivez une heure. Elle est toujours aussi loin, puis plus là du tout. <b>+1 glas</b>.")])]),
 E(11, 'bouquetin', "Le bouquetin", "Un bouquetin vous regarde passer du haut d'une corniche. Il connaît le chemin : +1 boost.", 'bouquetinCorniche',
   [boost(1), toast("Il descend devant vous, de pierre en pierre, et vous montre le passage sans en avoir l'air. <b>+1 boost</b>.")]),
 E(12, 'brouillard', "Le nuage sur la crête", "Un nuage s'assoit sur la montagne. Intelligence : garder le cap ; échec −1 boost, arrêt.", 'nuageCrete',
   [test('intelligence', 'normal', "Garder le cap", [toast("Vous marchez à la boussole de vos pieds : toujours monter, toujours à gauche du vent.")],
         [boost(-1), {"type": "stopMove"}, toast("Vous tournez en rond dans le blanc, puis vous attendez qu'il se lève. <b>−1 boost</b>.")])]),
 E(13, 'trainard', "Le traînard du baron", "Un arbalétrier de Merlange, assis, la cheville tordue. Il demande à boire.", 'trainard',
   [choose("Le traînard", "Il a posé son arbalète loin de lui, pour montrer qu'il ne s'en servira pas.", [
      opt("Lui donner à boire et lui bander la cheville", [setf('hamelinAnnonce'), xp(3), toast("« Le sergent vous attend au-dessus du glacier. Il a une masse pour la pierre, et des carreaux pour vous. Moi, je redescends. »")]),
      opt("Le laisser là", [toast("Il ne dit rien. Il vous regarde partir jusqu'à ce que vous disparaissiez.")])])]),
 E(14, 'grele', "La grêle", "Une grêle grosse comme des noisettes. S'abriter coûte du temps, continuer coûte des bleus.", 'grele',
   [choose("La grêle", "Elle rebondit sur les pierres et vous martèle les épaules.", [
      opt("S'abriter sous la roche (+1 glas)", [glas(1), toast("Vous attendez, serrés sous un rocher, que le ciel ait fini. <b>+1 glas</b>.")]),
      opt("Continuer sous la grêle", [dmg(1, 'here'), toast("Vous avancez en vous protégeant la tête : <b>−1 PV</b> pour les héros présents.")])])]),
 E(15, 'linge', "Le linge qui sèche", "Un petit drap blanc sèche sur un buisson, tordu serré. Il goutte d'eau noire. Volonté.", 'lingeBuisson',
   [test('volonte', 'normal', "Ne pas y toucher", [boost(1), toast("Vous passez au large. Il est tordu dans un seul sens, très serré, comme une corde. <b>+1 boost</b>.")],
         [status('stun'), toast("Vous le touchez. Il est glacé, et votre main reste engourdie jusqu'au soir : vous êtes <b>étourdi</b>.")])]),
 E(16, 'truites', "Les truites piégées", "Dans une flaque du lit à sec, des truites tournent en rond. Agilité : en attraper (R-02).", 'truitesFlaque',
   [test('agilite', 'normal', "Attraper une truite", [give('poisson'), toast("Une truite, à la main. Elle sèchera au soleil. <b>Carte R-02</b>.")],
         [toast("Elle vous file entre les doigts. Les autres aussi.")])]),
 E(17, 'boisMort', "Le bois mort", "Des branches de mélèze sèches, cassées par la neige. De quoi faire un feu (R-01).", 'boisMort',
   [give('fagot'), toast("Du bois sec, léger, qui sent la résine. <b>Carte R-01</b>.")]),
 E(18, 'nuitFroide', "La nuit froide", "Le soleil tombe derrière les Dents. Sans feu, le froid prend tout le monde.", 'nuitFroide',
   [choose("La nuit froide", "Il faisait chaud à crever il y a une heure. Maintenant, vous voyez votre souffle.", [
      opt("Allumer un feu (défaussez un fagot)", [take('fagot'), heal(1, 'here'), toast("Un feu petit et têtu. Vous tendez les mains : <b>+1 PV</b>.")], has('fagot'), "un fagot"),
      opt("Serrer les dents", [boost(-1, 'here'), toast("Vous claquez des dents jusqu'au matin : <b>−1 boost</b> pour les héros présents.")])])]),
]
for c in ETE: assert len(c['text']) <= 110, (c['code'], len(c['text']))
ENCOUNTERS = {'id': 'ete', 'name': "Rencontres d'été", 'cards': ETE}
