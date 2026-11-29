# Assemble levels/etape2.json
import json
from gen_base import *
from gen_map import MAP, FLOOD0, FLOODS, RIVER, tiles, ITEMS, CAST
from gen_dlg import D, LISE_FREE, PISTE

def cell(p): return MAP['places'][p]['cell']
def terr(p): return MAP['places'][p]['terrain']
def nm(p): return MAP['places'][p]['name']

def evac(stat, diff, label, ok, ko):
    return IF(F("gaffeSelene"), [test(stat, diff, label, ok, ko, mod=10)], [test(stat, diff, label, ok, ko)])
PASSEUR = [cnt("passeurs"), IF(CNT("passeurs", 3),
    [setf("passeursSauves"), qd("passeurs"), rem("acte1.passeursSauves"), rep("ragnier", 2), xp(10), IF(NHAS("barque"), [give("barque")]),
     toast("<i>Les trois familles sont à l'abri. Ragnier vous lance une amarre depuis son toit : la barque grise est à vous.</i>", 5000)],
    [IF(CNT("passeurs", 2), [toast("<i>Plus qu'une famille sur les toits.</i>")], [toast("<i>Encore deux familles sur les toits.</i>")])])]
LIVRES = IF(ALL(NF("livresSauves"), ANY(CNT("livres", 3), ALL(INP("ysolde"), CNT("livres", 2)))),
    [setf("livresSauves"), qd("livres"), IF(NHAS("chronique"), [give("chronique")]),
     narrate("La chronique", "Dans le dernier coffre, un cahier relié de bois, sec par miracle. La sœur qui le reçoit le feuillette, s'arrête, et vous le tend du bout des doigts :<br><br><b>« L'hiver du pont, la bourgmestre est montée à la Source, dans les Dents Grises, pour parler à la Dame. »</b><br><br>— La Dame ? Ce n'est pas écrit laquelle."),
     toast("<i>Il n'y a plus rien à sauver. Mère Ide vous regarde depuis l'escalier du cloître.</i>", 5000)])

ENDING = [IF(NF("fini"), [
    setf("fini"), qd("aubrin"), qd("siege"), IF(NHAS("registre"), [give("registre"), rem("acte1.nomJosse", "Josse")]),
    narrate("Le chemin du retour", "Vous remontez vers Vieille-Ronce à travers un pays qui sort de l'eau. Les champs sont couverts d'une boue grise où brillent des poissons morts. Les gens de Merlange ramassent leurs cercueils dans les haies et se disputent pour savoir lequel est à qui.", "assets/bg/painting1.jpg"),
    IF(F("passeursSauves"), [toast("À Grève-Basse, les passeurs vous saluent de la gaffe. Ragnier crie quelque chose que le vent emporte.", 4000)]),
    IF(F("liseRamenee"), [toast("Lise marche devant, avec un bâton, et tape sur toutes les flaques.", 4000)]),
    IF(F("aubrinJuge"), [dlg("berthe_juge", "berthe")], [dlg("berthe_verite", "berthe")]),
    dlg("hersende_fin", "hersende"),
    victory()])]

LIVRER_HAMELIN = [setf("aubrinPendu"), setf("sortChoisi"), rem("acte1.aubrinPendu"), rep("baron", 1), rep("hamelin", 1), rep("ide", -2),
    IF(NHAS("registre"), [give("registre"), rem("acte1.nomJosse", "Josse")]),
    narrate("Le prêtre", "Hamelin descend dans la crypte avec deux hommes. Aubrin se laisse lever sans un mot. En passant, il vous tend le registre : « Gardez-le. Je n'ai plus besoin de savoir qui est le prochain. » Les arbalètes du baron nettoient la butte jusqu'à l'aube. Le lendemain, à Merlange, la potence neuve sert pour la première fois."),
    IF(F("potenceSabotee"), [toast("La corde entaillée casse au premier essai. On en trouve une autre.", 4000)]),
    despawn("aubrin"), despawn("hamelin"), despawn("soldat3"), despawn("soldat4"), despawn("mort1"), despawn("mort2"), despawn("mort3")] + ENDING
ABANDON = [setf("aubrinAbandonne"), rem("acte1.aubrinAbandonne"), rep("ide", -2), IF(NHAS("registre"), [give("registre"), rem("acte1.nomJosse", "Josse")]),
    despawn("aubrin"),
    narrate("Le registre", "Vous arrachez le registre aux bras d'Aubrin. Il ne le retient pas. Il dit seulement : « Allez. » Quand vous passez la porte du cloître, les premiers morts descendent l'escalier de la crypte, et il ne crie pas."),
    reveal("bac"), toast("<i>Filez par la bibliothèque basse jusqu'au bac de Merlange.</i>", 5000)]
SIEGE = [setf("siege"), qs("siege"), night(), bell(),
    narrate("Le siège", "Vous entendez les cors du baron avant d'avoir refermé le registre. Hamelin vous a suivis jusqu'au prieuré, avec ses hommes. Et la crue, qui a vidé le cimetière de Merlange, rend au fleuve ce qu'il considère comme son dû : des morts dans leurs suaires boueux, lents, aveugles, qui montent la butte en se cognant les uns aux autres, attirés par le bruit.<br><br><b>Deux fronts : les soldats à la porte du bourg, les morts par le cimetière.</b>", "assets/bg/painting2.jpg"),
    wave("siege"), wave("morts"),
    IF(INP("selene"), [toast("Hamelin, du bas de la butte : « Et la demoiselle de la chapelle. Je me disais aussi. »", 4500)]),
    IF(F("confianceIde"), [give("eau"), give("chandelier"),
        toast("Mère Ide distribue des chandeliers en guise de massues, et une fiole d'eau bénite : « Pour les morts. Pour les vivants, frappez fort. »", 5000)]),
    choose("Hamelin", "« Donnez-moi le prêtre, et on rentre tous dîner. Le baron vous paiera le dérangement. »", [
        opt("Tenir le prieuré.", [toast("<i>Abattez Hamelin pour que ses hommes se retirent. Ou livrez le prêtre. Ou prenez le registre et fuyez.</i>", 5000)]),
        opt("Livrer le père Aubrin à Hamelin.", LIVRER_HAMELIN)])]

P = []
def place(id, teaser, desc, icon, acts, **kw):
    p = {"id": id, "name": nm(id), "terrain": terr(id), "cell": cell(id), "teaser": teaser, "desc": desc, "poi": {"icon": icon, "label": nm(id)}, "activities": acts}
    p.update(kw); P.append(p)

place("calvaire", "Une croix chargée de vêtements, au-dessus de l'eau.", "La croix où l'on accroche les vêtements des repêchés. La crue y a ajouté les siens : des chemises, un tablier, un petit sabot.", "cross", [
    act("bonnetPrendre", "person", "Prendre le bonnet brodé d'un H", "Un bonnet d'enfant, accroché plus haut que les autres.", [give("bonnet"), rem("acte1.bonnetAelis"), qd("bonnet"),
        toast("Un bonnet d'enfant délavé, brodé d'un H au fil rouge. La crue ne l'a pas emporté : il est accroché trop haut.")], once=True,
        cond=ALL(NHAS("bonnet"), NOT(MEM("acte1.bonnetAelis")))),
    act("recueilCalvaire", "boost", "Se recueillir à la croix", "+1 boost aux héros présents.", [boost(1, "here"), toast("Quelqu'un a gravé dans le bois, très bas, à hauteur d'enfant : <i>trente hivers</i>.")], once=True)], start=True)
place("clairiere", "Des hurlements, sur la seule butte sèche du bois.", "Une clairière devenue île. Des os de chèvre, de la laine accrochée aux ronces.", "skull", [
    act("fouilleClairiere", "herb", "Fouiller la clairière", "Ce que les loups ont laissé.", [give("herbes"), boost(1), toast("Sous les ronces, le sac d'un berger : des herbes de soin, et un quignon que vous laissez aux corbeaux. <b>+1 boost</b>.")], once=True, blocked=True)])
place("rebouteux", "Une fumée verte, une odeur de menthe et de fumier.", "La cabane du rebouteux, sur sa butte de racines. Des herbes pendent partout.", "herb", [
    act("soinRebouteux", "heart", "Se faire remettre d'aplomb", "Héros présents : +3 PV, guérit le poison.", [heal(3, "here"), status("cure", "here"), toast("Il vous tâte, vous tord, vous fait boire une infusion amère. « Suivant. »")], once=True)])
place("greve", "Des toits qui penchent vers le fleuve.", "Grève-Basse a perdu la moitié de ses pilotis. Les maisons qui restent penchent vers le fleuve comme des ivrognes au comptoir. Des gens attendent sur les toits.", "person", [
    act("famPasserelle", "shield", "Tenir la passerelle pendant que les Morel traversent", "Force (difficile). Échec : −1 PV.", [evac("force", "difficile", "Tenir la passerelle",
        [setf("fam1"), toast("Les Morel passent, avec leurs poules, leurs enfants et une armoire.")] + PASSEUR,
        [dmg(1), toast("La passerelle se tord. Vous la retenez à bout de bras, l'eau jusqu'à la taille : <b>−1 PV</b>. Les Morel attendent encore.")])], hideIf=F("fam1")),
    act("famThibaut", "person", "Convaincre le vieux Thibaut de quitter son toit", "Volonté. Échec : −1 boost.", [evac("volonte", "normal", "Convaincre Thibaut",
        [setf("fam2"), toast("« Bon. Mais je prends la pendule. »")] + PASSEUR,
        [boost(-1), toast("« Je suis né dans cette maison, j'y mourrai. » Il vous jette une tuile : <b>−1 boost</b>.")])], hideIf=F("fam2"))])
place("pontons", "Des barques attachées à des poteaux qui ne tiennent plus rien.", "Les pontons de Grève-Basse flottent à moitié. On y amarre ce qui reste des barques.", "map", [
    act("famBarque", "move", "Mener une barque jusqu'aux maisons du bord", "Agilité. Échec : −1 PV.", [evac("agilite", "normal", "Mener la barque",
        [setf("fam3"), toast("Trois enfants, une grand-mère et un chien passent des fenêtres à la barque.")] + PASSEUR,
        [dmg(1), toast("La barque tourne sur elle-même et vous passez par-dessus bord : <b>−1 PV</b>.")])], hideIf=F("fam3")),
    act("volBarque", "key", "Détacher une barque en douce", "Agilité (difficile, normal pour Sélène). Ragnier comptera ses barques.", [
        IF(HERO("selene"), [test("agilite", "normal", "Détacher une barque", [give("barque"), rep("ragnier", -1), toast("La grise, celle qui tire à gauche. Ragnier comptera ses barques ce soir.")], [boost(-1), toast("Un gamin crie « Au voleur ! » depuis un toit : <b>−1 boost</b>.")])],
           [test("agilite", "difficile", "Détacher une barque", [give("barque"), rep("ragnier", -1), toast("La grise, celle qui tire à gauche. Ragnier comptera ses barques ce soir.")], [boost(-1), toast("Un gamin crie « Au voleur ! » depuis un toit : <b>−1 boost</b>.")])])],
        hideIf=ANY(HAS("barque"), F("passeursSauves")))])
place("joncs", "Des silhouettes debout dans l'eau, immobiles.", "Le marais des Joncs a rejoint le fleuve. Quelque chose se tient debout dans l'eau jusqu'à la taille, comme on attend un bac.", "eye", [
    act("sonderJoncs", "eye", "Sonder le marais à la perche", "Intelligence. Échec : −1 boost.", [test("intelligence", "normal", "Sonder le marais",
        [give("herbes"), toast("Un sac de réfugié accroché aux joncs : des herbes de soin, encore sèches.")],
        [boost(-1), toast("Vous vous enlisez jusqu'aux cuisses : <b>−1 boost</b> pour vous en sortir.")])], once=True, blocked=True),
    act("gueSud", "move", "Passer les prés inondés à gué, vers la route", "Agilité (difficile). Échec : −1 PV, −1 boost.", [test("agilite", "difficile", "Passer à gué",
        [move_to("route"), toast("De l'eau jusqu'à la poitrine, mais vous passez.")],
        [dmg(1), boost(-1), toast("Le courant vous couche dans l'eau froide : <b>−1 PV, −1 boost</b>. Vous regagnez la rive.")])], cond=ALL(BLK("2,4"), NHAS("barque")))])
place("ragnier", "Une maison sur pilotis, un homme sur le toit.", "La maison de Ragnier tient encore sur trois pilotis sur quatre. Le passeur est sur son toit, au milieu des enfants.", "person", [
    act("soupeRagnier", "heart", "Partager la soupe de poisson", "Héros présents : +2 PV.", [heal(2, "here"), toast("Une soupe brûlante, servie dans une écope. « Le poisson, cette année, il n'est pas cher. Il est partout. »")], once=True)])
place("fosse", "Un tourbillon que la crue n'a pas effacé.", "La Fosse aux Dames tourne toujours au milieu de la crue, comme un œil.", "drop", [
    act("ecouterFosse", "bell", "Écouter la Fosse", "Volonté. Échec : −1 PV.", [test("volonte", "normal", "Écouter sans se laisser prendre",
        [boost(1, "here"), IF(INP("selene"), [rem("selene.cloche"), toast("Sélène l'entend la première : une cloche, très loin dessous. Une seule fois. Elle ne le dit à personne. <b>+1 boost</b>.", 5000)],
                                [toast("Sous le grondement, très loin dessous, une cloche. Une seule fois. <b>+1 boost</b>.", 4500)])],
        [dmg(1), toast("Le tourbillon vous tire la tête en avant ; vous vous retenez au bordage : <b>−1 PV</b>.")])], once=True),
    act("repecherFosse", "bag", "Repêcher ce qui tourne dans le tourbillon", "Force. Échec : −1 PV.", [test("force", "normal", "Repêcher à la gaffe",
        [give("herbes"), xp(3), toast("Un cercueil de Merlange, pris dans le remous. Dedans, un chapelet et un pot d'onguent. Vous prenez l'onguent.")],
        [dmg(1), toast("La gaffe vous échappe et vous manquez de la suivre : <b>−1 PV</b>.")])], once=True)])
place("tourbiere", "Un feu sans fumée au milieu de la tourbe.", "Un camp de soldats dans la tourbière : des toiles, un feu de tourbe, des chevaux qui ont de l'eau aux genoux.", "flag", [
    act("montrerBague", "coin", "Montrer la chevalière du baron", "Les soldats vous laissent le camp.", [despawn("soldat1"), despawn("soldat2"), setf("patrouilleAmie"),
        toast("Le soldat regarde la bague, puis vous, puis la bague. « Fallait le dire, que vous êtes du château. » Ils remballent et partent rejoindre Hamelin.", 5000)],
        once=True, cond=HAS("chevaliere"), need="un signe du baron", hideIf=NOENEM("tourbiere")),
    act("fouilleCamp", "eye", "Fouiller le camp de la patrouille", "Vivres, et peut-être des ordres.", [give("pain"), give("herbes"), setf("ordreLu"),
        narrate("L'ordre", "Dans la sacoche du chef de patrouille, un papier plié en quatre, de l'écriture carrée d'Hamelin :<br><br><b>« Ne touchez pas aux gens du fanal. Suivez-les. Ils vous mèneront au prêtre. — H. »</b>")], once=True, blocked=True)])
place("route", "Des charrettes à la file, des gens assis sur leurs ballots.", "La route des réfugiés : des charrettes, des gens assis sur leurs ballots, des enfants qui ne pleurent plus.", "camp", [
    act("desembourber", "shield", "Désembourber une charrette", "Force. Réussite : +1 boost aux héros présents.", [test("force", "normal", "Pousser la charrette",
        [boost(1, "here"), xp(3), toast("La charrette repart en grinçant. Le charretier vous serre la main sans un mot : <b>+1 boost</b>.")],
        [dmg(1), toast("La roue vous retombe sur le pied : <b>−1 PV</b>. Un passant donne un coup d'épaule, elle repart quand même.")])], once=True),
    act("ecouterRefugies", "eye", "Écouter les réfugiés", "Ce qu'on dit sur la route.", [narrate("La route", "On parle du baron, qui fait distribuer du pain à Merlange, et d'un prêtre « qui a réveillé la Lente ». Un vieux dit que le fleuve a tout son temps. Une femme dit que le prêtre, elle tirera la corde elle-même. Personne ne parle des enfants."), reveal("campRefugies")], once=True),
    act("gueNord", "move", "Passer les prés inondés à gué, vers les Joncs", "Agilité (difficile). Échec : −1 PV, −1 boost.", [test("agilite", "difficile", "Passer à gué",
        [move_to("joncs"), toast("De l'eau jusqu'à la poitrine, mais vous passez.")],
        [dmg(1), boost(-1), toast("Le courant vous couche dans l'eau froide : <b>−1 PV, −1 boost</b>.")])], cond=ALL(BLK("2,4"), NHAS("barque")))])
place("campRefugies", "Des toiles entre des charrettes, des feux de tourbe.", "Le camp des réfugiés : des toiles tendues, des feux qui fument plus qu'ils ne chauffent.", "camp", [
    act("soignerMalades", "herb", "Soigner les malades", "Intelligence. Échec : −1 boost.", [test("intelligence", "normal", "Soigner la fièvre",
        [xp(5), give("herbes"), toast("Vous changez des pansements jusqu'au soir. Une vieille vous donne ses herbes : elle n'en a plus besoin, dit-elle.")],
        [boost(-1), toast("La fièvre est plus forte que vous : <b>−1 boost</b>.")])], once=True),
    act("partagerPain", "bag", "Partager votre pain", "Défaussez un pain : +1 boost, XP.", [take("pain"), xp(5), boost(1), toast("Le pain fait le tour du feu. Personne ne dit merci, tout le monde mange : <b>+1 boost</b>.")], once=True, cond=HAS("pain"), need="du pain")])
place("brochet", "Une enseigne en forme de poisson, à moitié dans l'eau.", "La taverne du Brochet, où Hamelin vous a recrutés à l'automne. L'eau est entrée jusqu'à la troisième marche.", "camp", [
    act("chambreBrochet", "camp", "Prendre une chambre (une nuit : +1 glas)", "Héros présents : PV max et +1 boost. Coûte un glas.", [glas(1), {"type": "restHere"}, toast("Une nuit dans un vrai lit. Dehors, la Lente monte.")])])
place("marche", "Un crieur sur un tonneau, une file devant une charrette de pain.", "Le marché de Merlange patauge dans la boue. Une charrette distribue le pain du baron ; un crieur lit un papier sur un tonneau.", "coin", [
    act("distribution", "bag", "Faire la queue à la distribution", "Un pain.", [give("pain"), toast("Un sergent vous tamponne la main à l'encre, pour que vous ne reveniez pas.")], once=True),
    act("affiches", "scroll", "Lire les affiches du baron", "À noter.", [narrate("Les affiches", "<b>« Vingt livres pour le père Aubrin, prêtre de Vieille-Ronce, mort ou vif. »</b><br><br>En dessous, plus petit : « Les familles des noyés sont priées de se présenter au château pour le pain. »")], once=True)])
place("chateau", "Des tours grises au-dessus de l'eau, et une fenêtre allumée.", "Le château de Merlange, au sommet du bourg. Le pont-levis est baissé ; des valets passent avec des seaux.", "place", [
    act("cuisines", "key", "Entrer par les cuisines, de nuit, chercher Lise", "Agilité (difficile ; normal pour Sélène ou avec l'aide d'Ermeline). Échec : +1 glas.", [
        IF(ANY(HERO("selene"), F("ermelineAide")),
           [test("agilite", "normal", "Traverser les cuisines", LISE_FREE + [toast("L'escalier des servantes, la porte du bas, une enfant en chemise de nuit qui vous prend la main sans rien dire.")],
                 [glas(1), rep("baron", -1), toast("Un marmiton crie. Vous ressortez avec un chaudron dans les bras et la garde réveillée : <b>+1 glas</b>.")])],
           [test("agilite", "difficile", "Traverser les cuisines", LISE_FREE + [toast("L'escalier des servantes, la porte du bas, une enfant en chemise de nuit qui vous prend la main sans rien dire.")],
                 [glas(1), rep("baron", -1), toast("Un marmiton crie. Vous ressortez avec un chaudron dans les bras et la garde réveillée : <b>+1 glas</b>.")])])],
        cond=NIGHT(), need="revenir à la nuit tombée", hideIf=ANY(NOT(MEM("acte1.liseAuChateau")), F("liseRamenee"))),
    act("chapelleCastrale", "eye", "Regarder les vitraux de la chapelle castrale", "Intelligence. Échec : −1 boost.", [test("intelligence", "normal", "Lire le vitrail",
        [boost(1), toast("Au vitrail du chœur, un pont, et dessous une femme rousse qui porte une pierre. Les donateurs, à genoux : les barons de Merlange. <b>+1 boost</b>.", 5000)],
        [boost(-1), toast("Les vitraux sont trop hauts et la chapelle trop sombre : <b>−1 boost</b>.")])], once=True),
    act("troncSelene", "coin", "Glisser une piécette dans le tronc de la chapelle", "Sélène : +1 boost.", [boost(1), toast("Sélène glisse une piécette dans le tronc. « Pour les intérêts. » <b>+1 boost</b>.")], once=True, cond=HERO("selene"))])
place("pilori", "Une potence en bois blond, neuve, qui attend.", "La place du pilori. Une potence neuve, en bois encore blond, qui attend. La corde est déjà là.", "skull", [
    act("saboter", "attack", "Entailler la corde de la potence", "Agilité. Échec : −1 PV.", [test("agilite", "normal", "Entailler la corde sans être vu",
        [setf("potenceSabotee"), boost(1), toast("Trois coups de lame, discrets. La corde tiendra le vent. Pas un homme. <b>+1 boost</b>.")],
        [dmg(1), rep("baron", -1), toast("Un garde vous voit et vous chasse à coups de hampe : <b>−1 PV</b>.")])], once=True),
    act("charpentier", "person", "Parler au charpentier qui graisse la trappe", "", [narrate("Le charpentier", "« Le baron m'a payé une potence, pas une pendaison. Il m'a dit : <i>on n'en aura peut-être pas besoin</i>. Une potence dont on n'a pas besoin, moi, je n'en ai jamais vu. »")], once=True)])
place("porteBourg", "Une porte fortifiée, des gardes qui fouillent les charrettes.", "La porte du bourg, entre Merlange et la butte du prieuré. Des gardes fouillent les charrettes et les ballots.", "lock", [
    act("rempart", "eye", "Monter sur le rempart", "Intelligence. Échec : −1 boost.", [test("intelligence", "normal", "Observer la butte",
        [reveal("prieure"), reveal("cimetiere"), reveal("bac"), toast("Du rempart : la butte de Sainte-Aude, le cimetière vidé, le bac. Et des soldats du baron qui surveillent le prieuré depuis le chemin.", 5000)],
        [boost(-1), toast("« Descendez de là. » <b>−1 boost</b>.")])], once=True),
    act("portier", "person", "Interroger le portier", "Volonté. Il voit passer tout le monde.", [test("volonte", "normal", "Faire parler le portier",
        PISTE + [toast("« Une sœur de Sainte-Aude passe tous les matins avec de l'écorce de saule. Pour la fièvre, qu'elle dit. Les sœurs n'ont jamais de fièvre. »", 5000)],
        [toast("« Circulez. »")])], once=True)])
place("prieure", "Un clocher trapu sur une butte, au-dessus de l'eau.", "Le prieuré de Sainte-Aude, sur sa butte, hors de l'eau. Dans le cloître, des livres trempés sèchent sur les bancs comme du linge.", "cross", [
    act("crypte", "key", "Descendre à la crypte", "Ce que Mère Ide cache.", [setf("aubrinVu"), qs("crypte"), wave("crypte"), dlg("aubrin", "aubrin")],
        cond=ANY(F("cryptOuverte"), HAS("cleCrypte"), F("grilleForcee")), need="la grille de la crypte est fermée à clé", hideIf=F("aubrinVu")),
    act("grille", "lock", "Forcer la grille de la crypte", "Force (difficile). Mère Ide ne vous le pardonnera pas. Échec : −1 PV, +1 glas.", [test("force", "difficile", "Forcer la grille",
        [setf("grilleForcee"), rep("ide", -2), toast("La grille cède dans un cri de fer. Toutes les sœurs se retournent.")],
        [dmg(1), glas(1), toast("La grille tient. Vous, un peu moins : <b>−1 PV, +1 glas</b>.")])],
        hideIf=ANY(F("cryptOuverte"), HAS("cleCrypte"), F("grilleForcee"), F("aubrinVu"))),
    act("dortoir", "camp", "Dormir au dortoir des sœurs (une nuit : +1 glas)", "Héros présents : PV max et +1 boost.", [glas(1), {"type": "restHere"}], cond=F("confianceIde"), hideIf=F("siege")),
    act("livrerHamelin", "flag", "Livrer le père Aubrin à Hamelin", "Fin du siège. Le prêtre sera pendu.", LIVRER_HAMELIN,
        cond=ALL(F("siege"), NF("sortChoisi"), NF("aubrinAbandonne"), ALIVE("hamelin"))),
    act("abandon", "skull", "Prendre le registre et laisser Aubrin aux morts", "Puis fuir par le bac de Merlange.", ABANDON,
        cond=ALL(F("siege"), NF("sortChoisi"), NF("aubrinAbandonne"), NF("hamelinVaincu")))])
place("bibliotheque", "Des marches qui descendent dans l'eau.", "La bibliothèque basse est sous un pied d'eau glacée. Les sœurs font la chaîne ; les étagères du bas ont disparu sous l'eau.", "scroll", [
    act("livrePsautiers", "shield", "Sortir les psautiers de l'eau", "Force. Échec : −1 PV.", [test("force", "normal", "Porter les brassées",
        [setf("livreA"), cnt("livres"), toast("Des brassées de psautiers dégoulinants, passées de main en main jusqu'au cloître."), LIVRES],
        [dmg(1), toast("L'eau glacée vous coupe les jambes : <b>−1 PV</b>.")])], hideIf=F("livreA")),
    act("livreChartes", "rune", "Trier les chartes à sauver d'abord", "Intelligence (difficile ; normal et deux fois plus vite avec Ysolde). Échec : −1 boost.", [
        IF(INP("ysolde"), [test("intelligence", "normal", "Trier les chartes", [setf("livreB"), cnt("livres", 2), toast("Ysolde sait sur quelles étagères chercher. Personne ne lui demande comment."), LIVRES],
                                [boost(-1), toast("Vous sauvez un registre de dîmes et laissez couler une charte de l'an mil : <b>−1 boost</b>.")])],
           [test("intelligence", "difficile", "Trier les chartes", [setf("livreB"), cnt("livres"), toast("Les plus vieilles d'abord. Les sœurs approuvent d'un hochement de tête."), LIVRES],
                 [boost(-1), toast("Vous sauvez un registre de dîmes et laissez couler une charte de l'an mil : <b>−1 boost</b>.")])])], hideIf=F("livreB")),
    act("livreCoffre", "drop", "Plonger jusqu'au coffre des chroniques", "Agilité (difficile). Échec : −1 PV.", [test("agilite", "difficile", "Plonger dans l'eau glacée",
        [setf("livreC"), cnt("livres"), toast("Vous remontez le coffre, et vos dents claquent jusqu'au soir."), LIVRES],
        [dmg(1), toast("Le froid vous coupe le souffle ; vous remontez les mains vides : <b>−1 PV</b>.")])], hideIf=F("livreC"))])
place("cimetiere", "Des tombes ouvertes, des croix couchées.", "Le cimetière de Merlange, vidé par la crue. Les tombes sont ouvertes ; les cercueils sont partis au fil de l'eau comme des barques.", "skull", [
    act("croix", "eye", "Lire les croix du carré des repêchés", "Intelligence. Échec : −1 boost.", [test("intelligence", "normal", "Déchiffrer les noms",
        [setf("croixLues"), narrate("Le carré des repêchés", "Au fond du cimetière, une rangée de petites croix payées par le château. Les noms sont presque effacés. Vous lisez : <b>Colin, neuf ans</b>. Plus loin, plus vieux : <b>Aélis, sept ans</b>. Et sous la plus ancienne, une croix sans nom, avec seulement : <i>le jour d'avant le dégel</i>.")],
        [boost(-1), toast("La boue a mangé les noms : <b>−1 boost</b>.")])], once=True),
    act("prier", "cross", "Prier pour les morts du cimetière", "Volonté. Réussite : +1 boost aux héros présents.", [test("volonte", "normal", "Prier",
        [boost(1, "here"), toast("Une prière pour ceux qui sont partis au fil de l'eau : <b>+1 boost</b>.")],
        [boost(-1), toast("Vous avez l'impression que quelque chose, sous la boue, a écouté : <b>−1 boost</b>.")])], once=True, cond=NF("siege"))])
place("bac", "Un bac à chaîne, une cabane de péage vide.", "Le bac de Merlange : un radeau de planches sur une chaîne tendue au-dessus du fleuve. Le passeur est parti ; la cabane du péage est vide.", "map", [
    act("halerBarque", "shield", "Hâler la barque du passeur hors de la vase", "Force (difficile). Échec : −1 PV.", [test("force", "difficile", "Hâler la barque",
        [give("barque"), toast("La barque du passeur du bac sort de la vase avec un bruit de baiser.")],
        [dmg(1), toast("La vase garde la barque, et votre botte avec : <b>−1 PV</b>.")])], cond=NHAS("barque"), hideIf=HAS("barque")),
    act("fuirBac", "move", "Fuir par le bac avec le registre", "Fin de l'étape.", [narrate("Le bac", "Vous tirez sur la chaîne à vous arracher les bras. Derrière vous, sur la butte, la cloche de Sainte-Aude sonne pour rien. Vous accostez un peu plus bas, à la nuit, et vous remontez vers Vieille-Ronce par les bois.")] + ENDING,
        cond=ALL(F("aubrinAbandonne"), NF("fini")))])

MINORS = [
    {"id": "cercueil", "name": "Cercueil échoué", "icon": "skull", "terrains": ["swamp", "plains"], "desc": "Un cercueil de Merlange, échoué en travers du chemin. Le couvercle a glissé.",
     "activities": [act("ouvrirCercueil", "eye", "Regarder dedans", "Volonté. Échec : −1 boost.", [test("volonte", "normal", "Regarder le mort",
        [give("herbes"), toast("On avait mis des herbes de soin dans les mains du mort. Il ne s'en servira plus.")],
        [boost(-1), toast("Vous reculez trop vite et glissez dans la boue : <b>−1 boost</b>.")])], once=True)]},
    {"id": "toit", "name": "Famille sur un toit", "icon": "person", "terrains": ["village", "plains"], "desc": "Un toit de chaume émerge de l'eau. Une famille est assise dessus.",
     "activities": [act("tirerFamille", "shield", "Tirer la famille hors de l'eau", "Force. Échec : −1 PV.", [test("force", "normal", "Tirer la famille",
        [xp(5), rep("ragnier", 1), toast("Le père vous embrasse, la mère compte ses enfants deux fois.")],
        [dmg(1), toast("Le chaume cède sous vous : <b>−1 PV</b>. Ils finissent par descendre seuls, en vous regardant de travers.")])], once=True)]},
    {"id": "vache", "name": "Vache à la dérive", "icon": "eye", "terrains": ["plains", "swamp", "forest"], "desc": "Une vache meugle, de l'eau jusqu'au ventre, au milieu d'un pré disparu.",
     "activities": [act("ramenerVache", "move", "Ramener la vache sur la terre ferme", "Agilité. Échec : −1 PV.", [test("agilite", "normal", "Ramener la vache",
        [boost(1), toast("Son propriétaire vous embrasse sur les deux joues. Il sent la vache : <b>+1 boost</b>.")],
        [dmg(1), toast("C'est la vache qui vous ramène : <b>−1 PV</b>.")])], once=True)]},
    {"id": "sourceClaire", "name": "Source claire", "icon": "drop", "terrains": ["forest", "rock"], "desc": "Une source d'eau claire, la seule à des lieues.",
     "activities": [act("boireSource", "drop", "Boire à la source", "Héros présents : +1 PV.", [heal(1, "here")], once=True)]},
    {"id": "charrette", "name": "Charrette de réfugiés", "icon": "bag", "terrains": ["plains", "rock", "village"], "desc": "Une charrette à l'essieu brisé, une famille assise autour.",
     "activities": [act("reparerEssieu", "rune", "Réparer l'essieu", "Intelligence. Échec : −1 boost.", [test("intelligence", "normal", "Réparer l'essieu",
        [give("pain"), toast("On vous paie en pain : c'est tout ce qu'ils ont.")],
        [boost(-1), toast("L'essieu casse une deuxième fois : <b>−1 boost</b>.")])], once=True)]},
    {"id": "croixChemin", "name": "Croix de chemin", "icon": "cross", "terrains": ["ruins", "rock", "forest"], "desc": "Une croix de pierre au bord d'un chemin qui n'existe plus.",
     "activities": [act("recueilCroix", "boost", "Se recueillir", "+1 boost au héros actif.", [boost(1)], once=True)]},
]

QUESTS = {
    "aubrin": {"title": "Retrouver le père Aubrin et le registre", "hint": "Avant les hommes du baron.", "target": "prieure"},
    "piste": {"title": "Apprendre où se cache Aubrin", "hint": "Ragnier, les réfugiés, Margot, le portier ou le baron.", "target": "prieure"},
    "confiance": {"title": "Gagner la confiance de Mère Ide", "hint": "Porter les livres, ou prouver qu'on n'est pas au baron.", "target": "prieure"},
    "crypte": {"title": "Descendre à la crypte", "hint": "Le registre, la confession.", "target": "prieure"},
    "siege": {"title": "Tenir le siège et décider du sort d'Aubrin", "hint": "Hamelin et les morts.", "target": "prieure"},
    "passeurs": {"title": "Évacuer les familles de Grève-Basse", "hint": "Passerelle, Thibaut, barque.", "target": "greve"},
    "livres": {"title": "Sauver les livres de la bibliothèque basse", "hint": "Trois tâches (deux avec Ysolde).", "target": "bibliotheque"},
    "lise": {"title": "Ramener Lise du château", "hint": "Convaincre le baron, ou les cuisines la nuit.", "target": "chateau"},
    "loups": {"title": "Chasser les loups de la clairière", "hint": "Pour le rebouteux.", "target": "clairiere"},
    "souper": {"title": "Souper chez le baron", "hint": "Le baron veut compter avec vous.", "target": "chateau"},
    "bonnet": {"title": "Le bonnet du calvaire", "hint": "Brodé d'un H.", "target": "calvaire"},
}

def loups_done(): return [IF(NOENEM("clairiere"), [setf("loupsMorts"), qd("loups"), toast("La clairière se tait. Le rebouteux sera content.")])]
def tour_done(): return [IF(NOENEM("tourbiere"), [toast("Le camp de la patrouille est à vous : fouillez-le.")])]
def morts_done(): return [IF(ALL(NOT(ALIVE("mort1")), NOT(ALIVE("mort2")), NOT(ALIVE("mort3"))), [toast("Le dernier mort retombe dans la boue. La butte se tait.")])]
HAMELIN_DOWN = [setf("hamelinVaincu"), rem("acte1.hamelinDesarme"), rep("hamelin", -1),
    narrate("Hamelin", "Quand vous lui faites sauter l'épée des mains, Hamelin lève les deux paumes, comme un homme qui a fini sa journée.<br><br>« Bon. Le baron a tout son temps. Moi, j'ai mal au bras. »<br><br>Il siffle. Ses hommes reculent avec lui jusqu'au bourg, en bon ordre.", "assets/bg/painting2.jpg"),
    despawn("soldat3"), despawn("soldat4"),
    IF(NF("aubrinAbandonne"), [toast("<i>Les morts montent toujours la butte. Le père Aubrin attend dans la crypte : parlez-lui, il faut décider de son sort.</i>", 6000)])]

def flood_ev(cells, n):
    return [flip(cells), toast("<i>La Lente monte encore.</i> Des tuiles de rive passent côté inondé.", 4000)]
GLAS = {str(g): flood_ev(c, g) for g, c in FLOODS.items()}
GLAS["12"] = [toast("Des cercueils dérivent sur la plaine, couvercle ouvert."), IF(NF("pisteAubrin"), [toast("<i>Au bourg, on murmure que les sœurs de Sainte-Aude cachent quelqu'un.</i>", 4500)])]
GLAS["16"] = [night(), toast("La nuit tombe sur la crue.")]
GLAS["22"] = [IF(NF("siege"), [toast("Des cors, du côté du bourg. Hamelin s'impatiente.")])]

L = {
    "format": 1, "id": "etape2", "title": "Étape II — La crue", "tutorial": False, "season": "printemps",
    "glasBase": {"facile": 34, "normal": 30, "difficile": 26}, "boost": {"start": 2, "max": 5, "perRound": 1},
    "rules": {"crossBlocked": HAS("barque")},
    "hexMap": MAP['hexMap'], "tiles": tiles(), "zones": [],
    "places": P, "cast": CAST, "items": ITEMS, "minors": MINORS, "minorChance": 0.2, "quests": QUESTS,
    "terrainRules": [
        {"id": "courant", "label": "Le courant de la Lente", "cells": ";".join(RIVER), "when": "enter",
         "effects": [test("agilite", "normal", "Tenir la barque dans le courant", [], [dmg(1), stop(), toast("Le courant vous jette contre une souche : <b>−1 PV</b>, la barque s'arrête.")])]},
        {"id": "primeSelene", "label": "Sélène recherchée à Merlange", "cells": "2,6;3,6;2,7;3,7", "when": "enter",
         "cond": ALL(INP("selene"), MEM("acte1.contratRompu"), F("primeLue")),
         "effects": [rnd(25, [IF(NF("gardeLance"), [setf("gardeLance"), toast("Un garde du bourg dévisage Sélène, puis part en courant vers la porte. <b>Un soldat du baron arrive.</b>", 4500), spawn("soldat3")],
                                 [boost(-1), toast("Des gardes fouillent la foule à la recherche d'une voleuse aux doigts fins. Vous vous cachez sous un étal : <b>−1 boost</b>.", 4500)])])]},
    ],
    "intro": [
        {"title": "Étape II — La crue", "image": "assets/bg/painting1.jpg", "cond": NOT(MEM("acte1.contratRompu")),
         "text": "Le dégel est venu d'un coup, en une nuit. Au matin, la Lente avait quitté son lit. Pour la première fois depuis deux cents ans, elle a pris la plaine : les moulins, la moitié de Grève-Basse, les routes, le cimetière de Merlange, d'où les cercueils sont partis au fil de l'eau comme des barques.<br><br>Le printemps est là, et avec lui la fin du contrat : vingt livres vous attendent au château. À Vieille-Ronce, on dit que la crue est la faute du fanal, éteint trois nuits l'automne dernier. À Merlange, disent les réfugiés, c'est la faute d'un prêtre. Le baron a mis sa tête à prix."},
        {"title": "Étape II — La crue", "image": "assets/bg/painting1.jpg", "cond": MEM("acte1.contratRompu"),
         "text": "Le dégel est venu d'un coup, en une nuit. Depuis la Fosse, vous n'aviez plus ni contrat ni gages, mais vous montiez quand même nourrir le fanal, chacun son soir, parce que personne d'autre ne le faisait. Au matin, la Lente avait quitté son lit. Pour la première fois depuis deux cents ans, elle a pris la plaine : les moulins, la moitié de Grève-Basse, les routes, le cimetière de Merlange, d'où les cercueils sont partis au fil de l'eau comme des barques.<br><br>À Vieille-Ronce, on dit que la crue est la faute du fanal. À Merlange, disent les réfugiés, c'est la faute d'un prêtre. Le baron a mis sa tête à prix."},
        {"title": "Lise", "image": "assets/bg/painting3.jpg", "cond": MEM("acte1.liseAuChateau"),
         "text": "Lise est au château de Merlange depuis l'hiver, « en sûreté », comme a dit Hamelin. Hersende ne l'a pas réclamée. Elle n'a rien dit du tout. Mais elle a mis le couvert de la petite tous les soirs."},
        {"title": "Le père Aubrin", "image": "assets/bg/painting2.jpg",
         "text": "À l'automne, Ragnier le passeur a mené le père Aubrin vers Merlange. <b>Retrouvez-le, avec son registre, avant les hommes du baron.</b> Vous partez du calvaire des Noyés, au-dessus de Grève-Basse.<br><br><b>La crue.</b> L'eau est infranchissable : posez <b>côté inondé</b> les tuiles de rive que l'appli marque « Eau ». La Lente monte : tous les cinq ou six glas, l'appli vous fera retourner d'autres tuiles, et ce qui était accessible ne le sera plus. Une barque permet de passer.<br><br>Passeurs, réfugiés, baron, religieuses : chacun sait une chose. <b>Prenez des notes</b> : des noms vont passer, et il faudra s'en souvenir longtemps."},
    ],
    "victoryText": {"title": "La crue baisse", "image": "assets/bg/painting4.jpg",
        "text": "La Lente rentre dans son lit comme on rentre chez soi après une dispute : lentement, en claquant les portes. À Grève-Basse, on replante des pilotis. À Merlange, on enterre une deuxième fois les mêmes morts.<br><br>Vous avez lu le registre. Josse, Aélis, Colin, et en bas de la page, Lise. Le premier hiver est passé. Il en reste deux.<br><br><small>L'Étape II est terminée. Gardez vos notes : les noms du registre, la phrase de la chronique, la page rongée. La suite s'en souviendra.</small>"},
    "defeatText": {"title": "Les cors", "image": "assets/bg/painting2.jpg",
        "text": "Le dernier glas se perd dans le bruit de l'eau. Hamelin a trouvé le prêtre avant vous, ou la Lente vous a coupé la route. Le registre part au château, et les noms avec lui. Recommencez : la crue montera de la même façon, et vous saurez où ne pas aller."},
    "dialogues": D,
    "talk": {
        "ragnier": [{"dialogue": "ragnier"}], "rebouteux": [{"dialogue": "rebouteux"}], "refugiee": [{"dialogue": "refugiee"}],
        "carrier": [{"dialogue": "carrier"}], "margot": [{"dialogue": "margot"}], "crieur": [{"dialogue": "crieur"}],
        "baron": [{"dialogue": "baron"}], "ermeline": [{"dialogue": "ermeline"}], "lise": [{"dialogue": "lise"}],
        "ide": [{"cond": ALL(F("grilleForcee"), NF("confianceIde")), "dialogue": "ide_fache"}, {"dialogue": "ide"}],
        "aubrin": [{"cond": F("sortChoisi"), "dialogue": ""}, {"cond": F("hamelinVaincu"), "dialogue": "aubrin_sort"}, {"dialogue": "aubrin"}],
        "berthe": [{"dialogue": "berthe_verite"}], "hersende": [{"dialogue": "hersende_fin"}],
    },
    "idleLine": {"aubrin": "Le père Aubrin prie à voix basse. Il ne vous entend pas."},
    "afterTalk": {
        "aubrin": [IF(ALL(F("aubrinTrouve"), NF("siege")), SIEGE)],
        "aubrin_sort": [IF(F("sortChoisi"), ENDING)],
    },
    "onReveal": {
        "chateau": [IF(MEM("acte1.liseAuChateau"), [wave("liseChateau"), toast("Dans la cour du château, deux petites filles jouent avec un chien. L'une d'elles est Lise.", 4500)])],
        "greve": [toast("Sur les toits, des gens appellent à l'aide.")],
        "joncs": [toast("Quelque chose se tient debout dans les joncs.")],
        "tourbiere": [toast("Une patrouille du baron campe dans la tourbière.")],
        "clairiere": [toast("Des loups, coincés sur la butte par l'eau.")],
        "marche": [IF(INP("selene"), [toast("Sur le marché, un crieur lit une affiche. Sélène remonte son capuchon.")])],
    },
    "onEnter": {},
    "glasEvents": GLAS,
    "onDefeat": {"loup1": loups_done(), "loup2": loups_done(), "loup3": loups_done(),
                 "soldat1": tour_done(), "soldat2": tour_done(),
                 "mort1": morts_done(), "mort2": morts_done(), "mort3": morts_done(),
                 "hamelin": HAMELIN_DOWN},
    "remember": [{"key": "acte1.crue", "value": "true"}, {"key": "acte1.passeursSauves", "flag": "passeursSauves"}, {"key": "acte1.bertheSait", "flag": "bertheSait"}],
}
exec(open('/home/user/Boardgame/tools/acte1/etape2/vie.py').read())  # de la vie sur chaque tuile
out = '/home/user/Boardgame/levels/etape2.json'
json.dump(L, open(out, 'w'), ensure_ascii=False, indent=1)
print('écrit', out)
