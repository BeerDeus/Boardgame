# Dialogues de l'Étape II
from gen_base import *

LISE_FREE = [setf("liseRamenee"), rem("acte1.liseRamenee"), qd("lise"), despawn("lise"), rep("hersende", 1),
             toast("<i>Lise est libre. Un valet la conduit au Brochet, chez Margot : elle vous attendra là-bas pour rentrer à Vieille-Ronce.</i>", 5000)]
PISTE = [setf("pisteAubrin"), qd("piste"), reveal("prieure")]

D = {}

# ================================================================ RAGNIER
D["ragnier"] = {"scene": "La maison de Ragnier penche vers le fleuve comme un ivrogne vers son comptoir. Le passeur est assis sur son toit, une gaffe à la main, au milieu de six enfants qui ne sont pas tous à lui.",
 "start": "a", "nodes": {
  "a": N("ragnier", "Vous tombez bien. Il me manque des bras.", "a2",
         variants=[(F("ragnierVu"), "Encore vous. L'eau, elle, ne prend pas de pause.")],
         branches=[(F("ragnierVu"), "menu"), (ALL(INP("selene"), MEM("acte1.seleneRagnier")), "gaffe"), (INP("selene"), "capu")]),
  "gaffe": N("narrator", "Il tend une gaffe à Sélène sans la regarder, comme on la tend à quelqu'un de la maison.", "gaffe2"),
  "gaffe2": N("ragnier", "Tiens. Les Morel sont sur leur toit depuis hier, et le vieux Thibaut refuse de descendre du sien. Ta mère aurait déjà fini.", "a2",
              effects=[setf("gaffeSelene"), toast("<i>Avec la gaffe de Ragnier, les tests pour évacuer les familles sont plus faciles (+10).</i>", 4500)]),
  "capu": N("ragnier", "Toi, avec ta capuche. On s'est déjà vus ?", None, choices=[
      C("Rabattre le capuchon.", "reco", cond=HERO("selene")),
      C("« Jamais. »", "capu_non", cond=HERO("selene")),
      C("Elle est avec nous. Parlons des familles.", "a2", cond=NOT(HERO("selene")))]),
  "capu_non": N("ragnier", "Tant pis. Tu tiens ta corde comme quelqu'un que j'ai connu. Bah. Sur l'eau, tout le monde ressemble à quelqu'un.", "a2"),
  "reco": N("narrator", "Sélène rabat son capuchon. Ragnier la regarde longtemps. Puis il rit, de son gros rire, et ses yeux ne rient pas du tout.", "reco2"),
  "reco2": N("ragnier", "Tu as les mains de ta mère. Elle volait aussi. Tiens, prends une gaffe, et rends-toi utile, pour une fois.", "a2",
             effects=[rem("acte1.seleneRagnier"), rem("selene.reconnue"), setf("gaffeSelene"), rep("ragnier", 1),
                      toast("<i>Avec la gaffe de Ragnier, les tests pour évacuer les familles sont plus faciles (+10).</i>", 4500)]),
  "a2": N("ragnier", "Trois familles coincées sur les toits, côté grève et côté pontons. Mes barques sont toutes dehors et mes gars dorment debout.", "menu"),
  "menu": N("ragnier", "Alors ? On cause ou on rame ?", None, effects=[setf("ragnierVu")], choices=[
      C("Qu'est-ce qu'on peut faire ?", "m_fam", once=True),
      C("Un prêtre en soutane, à l'automne : vous l'avez fait passer ?", "m_pretre", once=True),
      C("Le baron paie toujours deux sous par noyé ?", "m_sous", once=True),
      C("Il nous faudrait une barque.", "m_barque"),
      C("On repart.", None)]),
  "m_fam": N("ragnier", "À <b>Grève-Basse</b>, il faut tenir la passerelle pendant que les Morel traversent avec leurs poules, et convaincre le vieux Thibaut de quitter son toit : il dit qu'il est né dedans et qu'il mourra dedans. Aux <b>pontons</b>, il faut mener une barque jusqu'aux maisons du bord. Faites ça, et je vous prête une barque. Une vraie, pas une bassine.", "menu",
             effects=[qs("passeurs")]),
  "m_pretre": N("ragnier", "Un petit jeune, oui, qui pleurait dans ma barque : ça faisait des ronds. Il m'a payé en psaumes. Il m'a demandé la route de <b>Sainte-Aude</b>, le prieuré sur la butte, à côté de Merlange. Il disait qu'il y avait été <b>novice</b>.", "menu",
                effects=PISTE),
  "m_sous": N("ragnier", "Plus cette année. Trop de noyés, qu'il a dit, ça ferait monter les prix. Alors je les repêche pour rien et je les aligne sur la grève. Trente-et-un, il paraît. Moi, j'en ai compté plus.", "m_sous2"),
  "m_sous2": N("ragnier", "Il y a trente ans, j'ai repêché un gamin du côté de la Fosse, avec une <b>écharpe verte</b>. <b>Colin</b>, qu'il s'appelait. Deux sous. Sa mère est venue les chercher, les deux sous. Elle n'a pas pleuré.", "menu",
               effects=[setf("colinSu")]),
  "m_barque": N("ragnier", "Une barque ?", "b_non", branches=[(HAS("barque"), "b_deja"), (ANY(F("passeursSauves"), MEM("acte1.seleneRagnier"), F("gaffeSelene")), "b_ok")]),
  "b_deja": N("ragnier", "Tu l'as déjà. Ne la perds pas, c'est la seule qui ne prend pas l'eau.", "menu"),
  "b_ok": N("ragnier", "Prends la grise. Elle tire à gauche, comme ma défunte. Dans le courant, tenez-la ferme : la Lente aime bien les barques qui tirent à gauche.", "menu",
            effects=[give("barque"), toast("<i>Avec la barque, le groupe traverse les cases d'eau. Dans le courant du fleuve, chaque case demande un test d'Agilité.</i>", 5000)]),
  "b_non": N("ragnier", "Pas tant qu'il y a des gens sur les toits. Tirez-les de là d'abord.", None, choices=[
      C("Le prêtre est peut-être en train de mourir. Il nous la faut maintenant.", "menu", onceSuccess=True,
        test=T("volonte", "difficile", "Convaincre Ragnier", "b_ok", "b_non2", fe=[boost(-1)])),
      C("Bien. On s'y met.", "menu")]),
  "b_non2": N("ragnier", "Les miens aussi sont en train de mourir. Et eux, ils n'ont tué personne.", "menu"),
 }}

# ================================================================ LE REBOUTEUX
D["rebouteux"] = {"scene": "Une cabane de branches sur la seule butte sèche de la forêt. Des herbes pendues partout, des pots, une odeur de menthe et de fumier. Le rebouteux recoud la patte d'une chèvre qui ne se laisse pas faire.",
 "start": "a", "nodes": {
  "a": N("rebouteux", "Si c'est pour une jambe, posez-la là. Si c'est pour une question, posez-la aussi, mais vite.", None, choices=[
      C("Vous soignez ?", "r_soin", once=True),
      C("On entend des loups, par ici.", "r_loups", once=True),
      C("Vos chèvres ne craignent plus rien.", "r_paye", cond=ALL(F("loupsMorts"), NF("loupsPayes"))),
      C("Que dit-on de la crue, dans les bois ?", "r_crue", once=True),
      C("Merci.", None)]),
  "r_soin": N("rebouteux", "Je soigne ce qui veut guérir. Les chèvres, les passeurs, les filles qui ont mal au ventre. Les noyés, non : ça ne veut pas. Tenez, pour vos bobos. Ça sent mauvais, c'est que ça marche.", "a",
              effects=[give("cataplasme")]),
  "r_loups": N("rebouteux", "Dans la <b>clairière</b>, au nord. La crue les a coincés sur la butte avec mes chèvres. Il me reste trois chèvres. Demain, il m'en restera deux. Chassez-les, et je vous paie en herbes.", "a",
               effects=[qs("loups"), reveal("clairiere")]),
  "r_paye": N("rebouteux", "Je les ai entendus mourir. C'est un bruit qu'on n'oublie pas, ça ferait presque de la peine. Tenez.", "a",
              effects=[give("herbes", 2), setf("loupsPayes"), xp(5)]),
  "r_crue": N("rebouteux", "Qu'elle n'est pas naturelle. Une crue, ça monte par le bas, doucement, ça prévient. Celle-là est descendue des <b>Dents Grises</b> d'un coup, comme un seau qu'on renverse. Quelqu'un, là-haut, a ouvert la bonde.", "a"),
 }}

# ================================================================ ALIX (réfugiée)
D["refugiee"] = {"scene": "Des toiles tendues entre des charrettes, des feux de tourbe qui fument plus qu'ils ne chauffent. Une femme est assise sur un ballot, les mains sur les genoux. Elle ne regarde rien.",
 "start": "a", "nodes": {
  "a": N("refugiee", "Mon mari et mes deux fils. La Lente les a pris dans le lit, tous les trois, pendant que j'étais à la traite. Si on le trouve, ce prêtre, je tirerai la corde moi-même.", None, choices=[
      C("Ce n'est pas un prêtre qui a fait monter l'eau.", None, onceSuccess=True,
        test=T("volonte", "difficile", "Apaiser Alix", "al_ok", "al_ko", fe=[boost(-1)])),
      C("Lui donner du pain.", "al_pain", once=True, cond=HAS("pain")),
      C("Courage.", "al_fin")]),
  "al_ok": N("refugiee", "…Vous croyez ? Alors pourquoi les sœurs le cachent ? Quand elles sont venues prendre les malades avec leur barque, il y avait un homme avec elles, <b>en soutane, qui ne savait pas ramer</b>. Elles l'ont ramené à <b>Sainte-Aude</b>.", None, effects=PISTE),
  "al_ko": N("refugiee", "Allez dire ça à mes fils.", None),
  "al_pain": N("narrator", "Elle prend le pain, le rompt en deux et en tend la moitié à un gamin qui passait. Elle ne mange pas l'autre.", "al_pain2", effects=[take("pain"), xp(3)]),
  "al_pain2": N("refugiee", "Les sœurs de <b>Sainte-Aude</b> sont venues avec une barque prendre les malades. Il y avait un homme avec elles, en soutane. Il ne savait pas ramer.", None, effects=PISTE),
  "al_fin": N("refugiee", "Le courage, ça ne fait pas remonter les morts. Enfin. Ça ne fait pas remonter les miens.", None),
 }}

# ================================================================ THIERRY (carrier de Pierrefeu)
D["carrier"] = {"scene": "Un colosse en tablier de cuir, assis sur une charrette de pierres taillées qui n'ira nulle part tant que la route est sous l'eau.",
 "start": "a", "nodes": {
  "a": N("carrier", "La crue m'a pris en descendant. Trois tonnes de taille pour l'église de Merlange, et plus un chemin pour passer. Je vais finir par les vendre aux noyés.", "menu",
         variants=[(HERO("brann"), "La crue m'a pris en descendant… Attends. Toi, là. Approche.")],
         branches=[(ALL(HERO("brann"), NF("brannVu")), "br1")]),
  "menu": N("carrier", "Bon. Qu'est-ce que vous voulez savoir ? J'ai le temps, la route aussi.", None, choices=[
      C("D'où venez-vous ?", "c_pf", once=True),
      C("La Lente descend de chez vous, non ?", "c_src", once=True),
      C("Bonne route.", None)]),
  "c_pf": N("carrier", "De <b>Pierrefeu</b>, la carrière des Dents Grises. On taille la nuit, là-haut, quand la pierre est froide. Les vieux chantent une chanson sur <b>la Rousse qui taillait la nuit</b>, une femme qui portait les pierres elle-même. Personne ne sait qui c'était.", "menu"),
  "c_src": N("carrier", "Elle sort de sous le glacier, au-dessus de la carrière. <b>La Source</b>. Personne n'y monte, sauf une vieille qui vit là-haut avec ses chèvres. Si la Lente déborde en bas, c'est qu'elle a eu une colère en haut.", "menu"),
  "br1": N("carrier", "T'es le fils de <b>Douce</b>. T'as son menton, et sa façon de regarder les gens comme des blocs à fendre.", "br2", effects=[setf("brannVu")]),
  "br2": N("carrier", "Elle a fait graver ton nom sur la pierre des morts, à la carrière. À côté de celui de ton père. Elle dit qu'elle n'a plus de fils. Elle le dit fort, chaque soir, pour être sûre que tout le monde l'entende.", None, choices=[
      C("« Dis-lui que je suis vivant. »", "br_oui"),
      C("« Ne lui dis rien. »", "br_non")]),
  "br_oui": N("carrier", "Je lui dirai. Elle me jettera quelque chose à la tête. Chez elle, c'est une façon de dire merci.", "menu", effects=[rem("brann.messageDouce", "true")]),
  "br_non": N("carrier", "Comme tu veux. Mais la pierre, elle, elle dit quelque chose.", "menu", effects=[rem("brann.messageDouce", "false")]),
 }}

# ================================================================ MARGOT (Brochet)
D["margot"] = {"scene": "Le Brochet sent la bière tournée et la laine mouillée. L'eau est entrée jusqu'à la troisième marche de l'escalier ; Margot a mis les tonneaux sur les tables.",
 "start": "a", "nodes": {
  "a": N("margot", "Tiens, mes gardiens de fanal. C'est ici qu'Hamelin vous a eus, à cette table-là. Vous aviez l'air moins mouillés.", "menu",
         variants=[(F("margotVue"), "Encore vous. Asseyez-vous où c'est sec, s'il en reste.")]),
  "menu": N("margot", "Je sers, j'écoute, je ne répète qu'à ceux qui paient. Vous, vous avez une tête à payer plus tard.", None, effects=[setf("margotVue")], choices=[
      C("Quelles nouvelles ?", "mg_nouv", once=True),
      C("Hamelin est passé, ces jours-ci ?", "mg_ham", once=True),
      C("Un prêtre en soutane, vous l'avez vu ?", "mg_pretre", once=True),
      C("Margot, tu ne m'as jamais vue.", "mg_sel", once=True, cond=HERO("selene")),
      C("Merci, Margot.", None)]),
  "mg_nouv": N("margot", "Le baron fait distribuer du pain au <b>marché</b>. Le crieur annonce une prime pour le prêtre, une <b>potence neuve</b> attend sur la place du pilori, et tout le monde a un cousin noyé. Ah, et il y a un valet du château qui vous cherche.", "mg_valet"),
  "mg_valet": N("narrator", "Comme s'il attendait son nom, un valet en livrée bleue se détache du comptoir et s'incline : « Monseigneur le baron prie ses gardiens de fanal de venir souper au <b>château</b>, ce soir ou quand il leur plaira. Il dit qu'il a des choses à compter avec eux. »", "menu",
                effects=[setf("invitation"), qs("souper"), reveal("chateau")]),
  "mg_ham": N("margot", "Avant-hier. Il a bu debout, ce qui chez lui veut dire qu'il est pressé. Il a demandé si les gens du fanal étaient descendus. Il a dit : <i>quand ils viendront, laisse-les faire, <b>ils me mèneront où il faut</b></i>.", "menu", effects=[setf("hamelinSuit")]),
  "mg_pretre": N("margot", "Moi, non. Mais une sœur de <b>Sainte-Aude</b> est venue m'acheter du vin la semaine dernière. Trois pichets. Les sœurs boivent de l'eau, mon trésor. Et en ce moment, elles en ont jusqu'aux genoux.", "menu", effects=PISTE),
  "mg_sel": N("margot", "Jamais, ma belle. Et si on me demande, tu étais plus grande et plus laide.", "menu"),
 }}

# ================================================================ LE CRIEUR
D["crieur"] = {"scene": "Sur le marché, un homme en tabard aux armes de Merlange se tient debout sur un tonneau et lit un papier, très fort, à des gens qui ne l'écoutent plus.",
 "start": "a", "nodes": {
  "a": N("crieur", "Oyez ! Par ordre de monseigneur Guérin, baron de Merlange : <b>vingt livres</b> à qui livrera le <b>père Aubrin</b>, prêtre de Vieille-Ronce, mort ou vif, pour avoir éteint le fanal et réveillé la Lente !", "menu",
         effects=[setf("primeLue")], branches=[(ALL(INP("selene"), NF("primeSelene")), "a_sel")]),
  "a_sel": N("crieur", "Et <b>dix livres</b> pour une voleuse aux doigts fins, recherchée pour une bourse prise dans la chapelle du château ! Signalement : petite, brune, les mains dans les poches des autres !", "a_sel2", effects=[setf("primeSelene")]),
  "a_sel2": N("selene", "Dix. Il me vexe.", "menu",
              branches=[(MEM("acte1.contratRompu"), "a_sel3")]),
  "a_sel3": N("narrator", "Le crieur ajoute, plus bas, comme on récite une note en marge : « Le sergent Hamelin a le signalement. » <i>À Merlange, des gardes chercheront Sélène.</i>", "menu"),
  "menu": N("crieur", "Quoi ? J'ai un papier, je le lis. Si vous voulez du pain, c'est la charrette d'à côté.", None, choices=[
      C("Mort ou vif ? Pourquoi vif ?", "cr_vif", once=True),
      C("Qui l'a vu, ce prêtre ?", "cr_vu", once=True),
      C("Le pain, c'est gratuit ?", "cr_pain", once=True),
      C("Continuez à crier.", None)]),
  "cr_vif": N("crieur", "Parce qu'un mort, ça ne se pend pas aussi bien. Ce sont les mots de monseigneur, pas les miens. Moi, je n'ai pas de mots, j'ai un papier.", "menu"),
  "cr_vu": N("crieur", "Tout le monde et personne. On l'a vu à Grève-Basse, à la Fosse, à cheval sur un cercueil. Hier, on m'a dit qu'il marchait sur l'eau. Je note tout ; monseigneur trie.", "menu"),
  "cr_pain": N("crieur", "Pour les sinistrés, oui. Vous êtes mouillés : ça compte.", "menu", effects=[give("pain", 2)]),
 }}

# ================================================================ LE BARON (souper)
def lise_choice(t, cond, mod):
    return C(t, None, onceSuccess=True, cond=ALL(MEM("acte1.liseAuChateau"), NF("liseRamenee"), cond),
             test=T("volonte", "heroique", "Convaincre le baron de rendre Lise", "lise_ok", "lise_ko", mod=mod, fe=[rep("baron", -1)]))
D["baron"] = {"scene": "Le château sent la cire et le chien mouillé. La grande salle est chauffée à blanc. Guérin de Merlange, maigre, rasé de près, des mains de clerc, vous fait asseoir à sa table. À sa droite, une petite fille de huit ou neuf ans mange sa soupe avec une application de chanoine.",
 "start": "a", "nodes": {
  "a": N("baron", "Vous avez fait ce pour quoi je vous ai payés : le fanal brûle. Je voudrais savoir si je peux encore compter sur vous.", "a2",
         variants=[
           (F("souperFait"), "Encore vous. Asseyez-vous. Vous avez compté ?"),
           (MEM("acte1.contratRompu"), "Vous avez fait ce pour quoi je vous ai payés : le fanal brûle. Ensuite, vous avez rompu votre contrat pour une enfant de Vieille-Ronce, et mon sergent en est encore fâché. Je voudrais savoir si je peux encore compter sur vous. Je pose la question à des gens qui ne me doivent plus rien : c'est la seule façon d'avoir une réponse honnête."),
           (MEM("acte1.liseAuChateau"), "Vous avez fait ce pour quoi je vous ai payés : le fanal brûle, et la petite de Vieille-Ronce dort sous mon toit. Elle mange bien. Elle dort mal. Je voudrais savoir si je peux encore compter sur vous."),
           (NF("invitation"), "Vous êtes venus sans qu'on vous invite. C'est bien, je n'aime pas attendre. Vous avez fait ce pour quoi je vous ai payés : le fanal brûle. Je voudrais savoir si je peux encore compter sur vous.")],
         branches=[(F("souperFait"), "menu"), (INP("aldric"), "ald1")]),
  "ald1": N("narrator", "Il vous laisse manger sans attendre de réponse. Puis il pose sa cuillère et se tourne vers Aldric.", "ald2"),
  "ald2": N("baron", "Un chevalier qui a refusé un ordre, au Val. Je me suis renseigné. C'est pour ça que je vous ai pris : je voulais savoir jusqu'où vous obéissez. Maintenant, je le sais.", None, choices=[
      C("« On m'avait ordonné de brûler un village. »", "ald_rep", cond=HERO("aldric")),
      C("Ne rien répondre. Reposer son couteau.", "ald_sil", cond=HERO("aldric")),
      C("Laisser le silence retomber.", "ald_sil2", cond=NOT(HERO("aldric")))]),
  "ald_rep": N("baron", "Je sais. Je ne vous demanderai jamais de brûler un village. Je n'en ai pas besoin : l'eau s'en charge.", "a2", effects=[rem("aldric.reponduBaron", "true")]),
  "ald_sil": N("narrator", "Aldric repose son couteau et ne répond pas. Le baron hoche la tête, comme si c'était une réponse.", "a2", effects=[rem("aldric.reponduBaron", "false")]),
  "ald_sil2": N("narrator", "Aldric ne répond pas. Personne ne répond pour lui. Ysolde, si elle est là, décide que ce n'est pas le moment.", "a2"),
  "a2": N("baron", "Vous cherchez le prêtre. Moi aussi. Je vais vous dire pourquoi, et vous me direz si j'ai tort.", "compte"),
  "compte": N("baron", "Deux cents ans sans crue, depuis le pont. Des champs qui ne se noient plus, des moulins, un péage qui a fait la fortune du pays, et des enfants qui grandissent au bord d'un fleuve sans avoir peur de lui. Ce printemps, j'ai fait compter les morts. <b>Trente-et-un</b>, de Grève-Basse jusqu'ici. En une nuit. Parce qu'un prêtre a cru bien faire.", "menu",
              effects=[setf("souperFait"), qd("souper")]),
  "menu": N("baron", "Posez vos questions. Ermeline, ta soupe.", None, choices=[
      C("Qu'est-ce que le fanal a à voir avec la crue ?", "q_fanal0", once=True),
      C("Trente-et-un, contre qui ? Vous parlez d'un enfant.", "q_enfant", once=True),
      C("Que ferez-vous du prêtre ?", "q_pretre", once=True),
      C("Où pourrait-il se cacher ?", "q_ou", once=True, cond=NF("pisteAubrin")),
      lise_choice("Nous savons où la bourgmestre est allée, il y a deux cents ans. Nous avons un plan. Rendez-nous Lise.", HAS("chronique"), 20),
      lise_choice("Lise rentre avec nous. Rendez-la à sa grand-mère.", NHAS("chronique"), 0),
      C("Votre chapelle est mal gardée, vous savez.", "q_sel", once=True, cond=HERO("selene")),
      C("Le bourg compte ses morts, et vous, vous mangez.", "q_br", once=True, cond=HERO("brann")),
      C("Le prieuré d'en face a une bibliothèque, il paraît.", "q_ys", once=True, cond=HERO("ysolde")),
      C("Vous pouvez compter sur nous.", "oui", cond=NF("baronChoix")),
      C("Nous ne travaillons plus pour vous.", "non", cond=NF("baronChoix")),
      C("Merci pour le souper.", "fin")]),
  "q_fanal0": N("narrator", "Le baron vous regarde un moment, comme on évalue une pièce de monnaie.", "q_fanal"),
  "q_fanal": N("baron", "Demandez au prêtre. Il vous le dira, s'il a encore une langue quand vous le trouverez.", "menu"),
  "q_enfant": N("baron", "Je parle d'un enfant tous les trente ans, qui de toute façon est de la famille qui a vendu son propre fils. Je ne vous demande pas d'aimer ça. <b>Je vous demande de compter.</b>", None, choices=[
      C("Compter, c'est facile quand ce ne sont pas vos enfants.", "q_erm"),
      C("La famille qui a vendu son fils ? Expliquez-vous.", None,
        test=T("intelligence", "difficile", "Faire parler le baron", "q_arch_ok", "q_arch_ko", fe=[boost(-1)])),
      C("Passons.", "menu")]),
  "q_erm": N("narrator", "Le baron pose la main sur la tête de sa fille, qui ne lève pas les yeux de sa soupe.", "q_erm2"),
  "q_erm2": N("baron", "J'ai une fille de l'âge de la vôtre. Je la compte aussi. Tous les soirs. Ça ne change pas le total.", "menu"),
  "q_arch_ok": N("baron", "Vous écoutez, vous. Bien. Mes pères ont payé les pierres du pont. Ils en ont gardé les papiers, comme on garde les papiers. Les <b>archives de ce château</b> sont plus vieilles que le prieuré d'en face. Un jour, peut-être, je vous les montrerai. Pas ce soir.", "menu",
                 effects=[setf("archivesSues"), rem("acte1.archivesSues")]),
  "q_arch_ko": N("baron", "Une vieille histoire. Les vieilles histoires n'intéressent que les prêtres et les demoiselles qui lisent trop.", "menu"),
  "q_pretre": N("baron", "La potence. Le bourg a besoin d'un coupable, et pour une fois il ne se trompe pas de personne. Si vous le trouvez avant Hamelin, amenez-le-moi. Vivant, de préférence : les gens veulent voir.", "menu"),
  "q_ou": N("baron", "Si je le savais, il serait déjà pendu. Mais <b>Mère Ide</b>, à <b>Sainte-Aude</b>, ne me dit pas tout. Je paie son toit ; elle prie pour moi, à ce qu'elle dit. Le prêtre a été <b>novice</b> chez elle, autrefois.", "menu", effects=PISTE),
  "lise_ok": N("baron", "Un plan. C'est plus que ce qu'avait le prêtre. Prenez-la. Si vous vous trompez, c'est tout le pays qui paiera, et je vous enverrai la facture.", "menu", effects=LISE_FREE),
  "lise_ko": N("baron", "Non. Revenez quand vous aurez mieux qu'une promesse. En attendant, elle est au chaud, et ma fille l'aime bien.", "menu"),
  "q_sel": N("baron", "Je sais. On m'y a volé une bourse l'automne dernier. Hamelin m'a dit que c'était réglé. Il règle beaucoup de choses, Hamelin.", "menu",
             variants=[(MEM("acte1.contratRompu"), "Je sais. On m'y a volé une bourse l'automne dernier. Mon sergent dit que la mémoire lui revient. Dix livres de prime : Hamelin a un sens de l'humour très particulier.")]),
  "q_br": N("baron", "Je mange pour pouvoir compter demain. Asseyez-vous, vous me cachez le feu.", "menu"),
  "q_ys": N("baron", "Une bibliothèque basse, oui. Basse, cette année, c'est le mot. Mère Ide y fait la chaîne avec ses sœurs depuis trois jours. Elle refuserait mes soldats. Pas vos bras.", "menu"),
  "oui": N("narrator", "Il fait glisser une chevalière sur la nappe, jusqu'à vous.", "oui2", effects=[give("chevaliere"), setf("baronConfiance"), setf("baronChoix"), rep("baron", 1)]),
  "oui2": N("baron", "Mes soldats vous laisseront passer. Le prêtre, vous me le ramènerez. Nous verrons ensuite ce que vaut votre parole ; la mienne, au moins, je la connais.", "menu"),
  "non": N("baron", "Comme vous voudrez. Le prêtre, lui, travaille encore pour la Lente, qu'il le veuille ou non.", "menu", effects=[setf("baronChoix"), rep("baron", -1)]),
  "fin": N("baron", "Je ne vous demande pas d'aimer ce que je fais. Je vous demande de compter.", "fin2"),
  "fin2": N("narrator", "Ermeline vous fait un petit signe de la main depuis la table. Il lui manque deux dents.", None),
 }}

# ================================================================ ERMELINE, LISE
D["ermeline"] = {"scene": "Une petite fille de huit ou neuf ans, sérieuse comme un chanoine. Il lui manque deux dents.",
 "start": "a", "nodes": {
  "a": N("ermeline", "Vous êtes les gens du fanal ? Père dit que vous êtes chers.", None, choices=[
      C("Tu es l'amie de Lise ?", "e1", cond=ALL(MEM("acte1.liseAuChateau"), NF("liseRamenee")), once=True),
      C("Ton père compte beaucoup ?", "e3", once=True),
      C("Au revoir, Ermeline.", None)]),
  "e1": N("ermeline", "Elle dort dans ma chambre. Elle parle en dormant. Elle dit des noms. Je les ai écrits pour ne pas les oublier : <b>Josse</b>, <b>Aélis</b>, <b>Colin</b>. Je ne connais personne qui s'appelle comme ça.", "e2"),
  "e2": N("ermeline", "Si vous voulez la ramener chez elle, venez <b>la nuit, par les cuisines</b>. Je laisserai la porte du bas ouverte. Ne le dites pas à Père : il compterait.", "a", effects=[setf("ermelineAide")]),
  "e3": N("ermeline", "Tout le temps. Les sacs, les morts, les cuillères. Moi, je compte mes dents. Il m'en manque deux.", "a"),
 }}
D["lise"] = {"scene": "Dans la cour du château, Lise et une autre petite fille font courir un chien après un bâton. Lise a grandi. Elle a des souliers neufs.",
 "start": "a", "nodes": {
  "a": N("lise", "Vous êtes venus me chercher ? Ermeline dit que je peux rester. Elle a un chien qui s'appelle Bailli, parce qu'il mord les gens qui doivent de l'argent.", None, choices=[
      C("Tu veux rentrer chez ta grand-mère ?", "l1"),
      C("On reviendra te chercher.", "l_fin")]),
  "l1": N("lise", "Oui. Mais pas tout de suite. Ici, la nuit, je n'entends pas la cloche. Mémé dit que la Dame chante faux. Moi, je trouve qu'elle chante bien.", "l2"),
  "l2": N("lise", "Si vous voulez m'emmener, Ermeline connaît <b>l'escalier des servantes</b>, celui qui descend aux <b>cuisines</b>. La nuit, elle y vole du miel. Personne ne la voit jamais.", None),
  "l_fin": N("lise", "Promis ? Les grands promettent tout le temps.", None),
 }}

# ================================================================ MÈRE IDE
TRUST = [setf("confianceIde"), setf("cryptOuverte"), qd("confiance"), rep("ide", 1),
         toast("<i>Mère Ide ouvre la grille de la crypte. Le prieuré a une nouvelle activité : descendez quand vous serez prêts.</i>", 5000)]
D["ide"] = {"scene": "Le prieuré est hors de l'eau, sur sa butte, mais sa bibliothèque basse ne l'est pas. Les sœurs font la chaîne pour sortir les livres, des brassées de parchemins dégoulinants qu'elles étendent sur les bancs du cloître comme du linge. Une petite femme sèche, à lunettes, ne s'arrête pas de travailler en vous voyant.",
 "start": "a", "nodes": {
  "a": N("ide", "Si c'est pour le prêtre, nous n'avons pas de prêtre. Nous avons des livres qui se noient. Si vous voulez parler, portez.", "menu",
         variants=[(F("confianceIde"), "Vous savez le chemin. Il est en bas."),
                   (F("ideVue"), "Vous revoilà. Les livres, eux, ne remontent pas tout seuls.")],
         branches=[(F("confianceIde"), "conf"), (F("livresSauves"), "apres"), (ALL(INP("ysolde"), NF("ideVue")), "a_ys")]),
  "a_ys": N("narrator", "Elle regarde Ysolde par-dessus ses lunettes, un peu plus longtemps que les autres, et ne dit rien.", "menu"),
  "menu": N("ide", "Je vous écoute, mais je ne m'arrête pas.", None, effects=[setf("ideVue")], choices=[
      C("Que s'est-il passé ici ?", "m_crue", once=True),
      C("Nous allons porter.", "m_porter", once=True),
      C("Le père Aubrin a été novice ici.", None, onceSuccess=True, cond=F("pisteAubrin"),
        test=T("volonte", "difficile", "Faire céder Mère Ide", "m_aub_ok", "m_aub_ko", fe=[boost(-1)])),
      C("Hamelin voulait la petite Lise. Nous la lui avons refusée.", "trust_refus", once=True,
        cond=ANY(MEM("acte1.hamelinRefuse"), MEM("acte1.contratRompu"))),
      C("Lui emprunter la clé qui pend à sa ceinture…", None, once=True, cond=ALL(HERO("selene"), NHAS("cleCrypte")),
        test=T("agilite", "difficile", "Subtiliser la clé", "sel_ok", "sel_ko", fe=[rep("ide", -1)])),
      C("Mère Ide.", "ys1", cond=ALL(HERO("ysolde"), NF("ysoldeReconnue"))),
      C("Le baron vous finance, à ce qu'on dit.", "m_baron", once=True),
      C("Nous reviendrons.", None)]),
  "m_crue": N("ide", "La Lente est entrée par la bibliothèque basse, à côté, la nuit du dégel. Elle a pris les étagères du bas : les comptes, les chartes, <b>les chroniques</b>. Deux cents ans d'écriture. Elle sait où on garde la mémoire, cette eau-là.", "menu"),
  "m_porter": N("ide", "Bien. La <b>bibliothèque basse</b>, au sud du cloître. Mes sœurs vous diront quoi sortir d'abord. Ne vous noyez pas : je n'ai pas le temps de vous enterrer.", "menu",
                effects=[qs("livres"), reveal("bibliotheque")]),
  "m_aub_ko": N("ide", "Beaucoup de garçons ont été novices ici. La plupart sont devenus des hommes ennuyeux. Portez, ou partez.", "menu"),
  "m_aub_ok": N("ide", "…Vous savez ça. Le baron le sait aussi, je suppose. Il sait tout et ne comprend rien, c'est son talent.", "m_qui"),
  "m_qui": N("ide", "Dites-moi d'abord une chose : vous êtes à lui ? Hamelin vous a recrutés au Brochet, ça se sait jusqu'ici.", None, choices=[
      C("Hamelin voulait la petite Lise. Nous la lui avons refusée.", "trust_refus", cond=ANY(MEM("acte1.hamelinRefuse"), MEM("acte1.contratRompu"))),
      C("Il nous a payés. Il ne nous possède pas.", None, onceSuccess=True,
        test=T("volonte", "normal", "Convaincre Mère Ide", "trust_ok", "m_qui_ko", fe=[boost(-1)])),
      C("Nous ne sommes à personne.", "m_qui_ko2")]),
  "m_qui_ko": N("ide", "Ça, c'est une phrase de mercenaire. J'en ai entendu de meilleures dans la bouche des voleurs de poules. Portez.", "menu"),
  "m_qui_ko2": N("ide", "Tout le monde est à quelqu'un. Portez mes livres, et je verrai à qui vous êtes.", "menu"),
  "trust_refus": N("ide", "Ça s'est su. Jusqu'ici. Une bande d'épées à louer qui laisse filer vingt livres pour une gamine de Vieille-Ronce : on en a plus parlé au réfectoire que de l'Évangile.", "trust"),
  "trust_ok": N("ide", "Payés, pas possédés. Mon évêque disait ça de moi. Il n'y croyait pas non plus. Mais vous avez des bras qui portent.", "trust"),
  "sel_ok": N("narrator", "Pendant qu'elle vous tourne le dos pour empiler des psautiers, la clé de fer quitte sa ceinture sans un bruit.", "menu", effects=[give("cleCrypte")]),
  "sel_ko": N("ide", "Ma ceinture n'est pas un tronc des pauvres, ma fille. Remets ça où tu l'as trouvé. Et porte.", "menu"),
  "ys1": N("ide", "Ne dis rien. Je t'ai reconnue au portail. Les livres d'abord. Après, on verra si tu as appris à te taire.", "menu",
           effects=[setf("ysoldeReconnue"), qs("livres"), reveal("bibliotheque")]),
  "m_baron": N("ide", "Il paie le toit. Le toit ne parle pas. Moi, je parle à qui je veux, et je ne veux pas souvent.", "menu"),
  "apres": N("narrator", "Quand il n'y a plus rien à sauver, Mère Ide ôte ses lunettes et les essuie sur sa manche.", "apres2", branches=[(INP("ysolde"), "apres_ys")]),
  "apres2": N("ide", "Vous avez porté. Mes sœurs vous ont vus. Les livres, c'était pour elles : qu'elles sachent qu'on ne vous envoie pas du château.", "trust"),
  "apres_ys": N("narrator", "Puis elle prend la main d'Ysolde et la retourne pour en regarder les doigts.", "apres_ys2"),
  "apres_ys2": N("ide", "Tu as grandi. Tu as toujours <b>les doigts pleins d'encre</b>.", "apres_ys3", effects=[rem("ysolde.ideRetrouvee")]),
  "apres_ys3": N("narrator", "Ysolde retire sa main, sans brusquerie. Quelqu'un demande si vous vous connaissez.", "apres_ys4"),
  "apres_ys4": N("ide", "Elle a usé mes chandelles pendant quatre ans. Et pas pour ses psaumes. Les livres, c'était pour mes sœurs : qu'elles vous voient porter. Moi, je l'avais reconnue au portail.", "trust"),
  "trust": N("ide", "Venez. Il est en bas, dans la <b>crypte</b>, entre deux abbesses qui ne se plaignent pas du voisinage. Il a de la fièvre et un livre qu'il ne lâche pas. <b>Ne le brusquez pas.</b>", None, effects=TRUST),
  "conf": N("ide", "Tenez les portes, je tiens le reste.", None,
            variants=[(NF("siege"), "Il est en bas. Ne le fatiguez pas : il parle trop quand il a de la fièvre, et il a toujours de la fièvre.")],
            choices=[C("Le prieuré est vieux, ma mère ?", "hist", once=True),
                     C("Merci, ma mère.", None)]),
  "hist": N("ide", "Plus vieux que le château, et le château est plus vieux que le pont. Les moines ont bâti les deux premiers : <b>je garde les plans du château</b> dans une armoire où le baron ne met pas le nez. Le troisième, c'est une femme qui l'a bâti, et on n'en parle pas au réfectoire.", "conf",
            effects=[rem("acte1.planChateau")]),
 }}
D["ide_fache"] = {"scene": "Mère Ide se tient devant la grille tordue de la crypte, les bras croisés.", "start": "a", "nodes": {
  "a": N("ide", "Vous avez forcé ma grille. Je prierai pour vous, c'est mon métier. Vous parler, ce n'est pas mon métier.", None)}}

# ================================================================ PÈRE AUBRIN (crypte)
D["aubrin"] = {"scene": "La crypte sent la cire froide et la fièvre. Entre deux tombeaux d'abbesses, sur un lit de sacs, un homme jeune, barbe de trois mois et yeux trop grands, serre contre sa poitrine un gros livre de cuir noir gonflé d'eau, comme on protège un enfant du froid.",
 "start": "a", "nodes": {
  "a": N("aubrin", "Vous êtes ceux qui ont rallumé le fanal.", "a2", effects=[setf("aubrinTrouve"), qd("crypte")],
         branches=[(F("aubrinParle"), "menu")]),
  "a2": N("narrator", "Ce n'est pas une question, et ce n'est pas un reproche. C'est une constatation, très lasse.", "menu", effects=[setf("aubrinParle")]),
  "menu": N("aubrin", "Asseyez-vous, si vous trouvez où. Les abbesses ne se plaignent pas. Moi, je parle trop. Mère Ide dit que c'est la fièvre ; c'est surtout moi.", None,
            variants=[(F("siege"), "Ils sont là-haut, n'est-ce pas ? J'entends les portes. Le psaume dit : <i>ils m'ont entouré comme des abeilles</i>. Le psaume ne dit pas quoi faire des abeilles.")],
            choices=[
      C("Pourquoi avez-vous soufflé le fanal ?", "marche1", once=True),
      C("Montrez-nous ce registre.", "reg0", cond=NF("registreLu")),
      C("Montrer le médaillon d'Odon.", "med", once=True, cond=HAS("medaillon")),
      C("Et Odon ? Le capitaine de la Garde ?", "odon1", once=True),
      C("Le baron a mis votre tête à prix. Vingt livres.", "prix", once=True),
      C("Restez ici. Nous revenons.", "fin")]),
  # --- le marché
  "marche1": N("aubrin", "Parce que j'ai lu. C'est mon péché, j'ai toujours lu. La Lente a un <b>marché</b> avec Vieille-Ronce, depuis le pont. Le pont tient, elle reste dans son lit. Et tous les <b>trente hivers</b>, elle prend un enfant. Toujours de la même famille. Toujours <b>le plus jeune</b>.", "marche2"),
  "marche2": N("aubrin", "Elle l'appelle <b>trois fois</b>, un hiver après l'autre. Au troisième, elle vient le chercher. Et le fanal allumé chaque nuit, c'est la promesse renouvelée : <i>nous n'avons pas oublié</i>. Vous l'avez rallumé. Je ne vous le reproche pas. Le psaume dit : <i>celui qui ne savait pas, qu'il soit pardonné</i>. Le psaume ne dit pas par qui.", "marche3",
               branches=[(INP("selene"), "selene20")]),
  "selene20": N("selene", "Vingt livres. Il nous a payés vingt livres pour ça.", "marche3"),
  "marche3": N("aubrin", "Le capitaine de la Garde savait. Le prêtre savait. Le baron sait, ses pères savaient. Les autres croient que le fleuve prend quelqu'un de temps en temps, comme tous les fleuves. Ils ont raison, d'une certaine façon. Moi, j'ai cru qu'<b>une dette qu'on refuse, ça s'éteint</b>. On nous apprend ça : les dettes, ça se remet.", None, choices=[
      C("Et la crue ?", "crue"),
      C("Où a-t-il été passé, ce marché ?", "ou_marche"),
      C("Revenons-en à vous.", "menu")]),
  "crue": N("aubrin", "Deux cents ans dans son lit. Trois nuits sans fanal, et elle a pris la plaine. Ce n'est pas de la colère. C'est un rappel. Comme un huissier qui passe avant le terme.", "menu"),
  "ou_marche": N("aubrin", "Je ne sais pas. La bourgmestre l'a dit à quelqu'un, quelque part, il y a deux siècles. Les livres d'en haut en savent peut-être davantage ; Mère Ide ne me laisse pas y toucher. Elle a raison : je les mouille.", "menu",
                 variants=[(HAS("chronique"), "La chronique des sœurs dit <i>la Source</i> ? Alors c'est là-haut. Dans les Dents Grises. Je n'y suis jamais allé. Personne n'y va. C'est peut-être pour ça que personne n'a jamais rien lu.")]),
  # --- le registre
  "reg0": N("narrator", "Il serre le livre plus fort. Ses doigts sont blancs aux jointures.", "reg_ask"),
  "reg_ask": N("aubrin", "C'est la seule chose que j'aie emportée. Si je vous le donne, il n'y a plus de raison que je sois là.", None, choices=[
      C("Vous n'êtes plus seul à le porter, mon père.", None, test=T("volonte", "normal", "Rassurer Aubrin", "reg_ok", "reg_ko", fe=[boost(-1)])),
      C("Les pages collent. Laissez-moi les décoller, je sais faire.", None, cond=HERO("ysolde"),
        test=T("intelligence", "facile", "Décoller les pages", "reg_ok", "reg_ko", fe=[boost(-1)])),
      C("Le lui prendre des mains.", None, test=T("force", "normal", "Arracher le registre", "reg_force", "reg_ko", fe=[dmg(1)])),
      C("Plus tard.", "menu")]),
  "reg_ko": N("aubrin", "Pas encore. Pardon. Pas encore.", "menu"),
  "reg_force": N("narrator", "Il ne résiste pas longtemps : la fièvre l'a vidé. Il pleure sans bruit pendant que vous ouvrez le livre.", "reg1", effects=[rep("ide", -1)]),
  "reg_ok": N("narrator", "Il desserre les bras. Les pages collent ; il faut les décoller une à une, avec la lame d'un couteau.", "reg1"),
  "reg1": N("narrator", "Une page par enfant. Deux siècles. Chaque fois le nom, l'âge, la date, et la même mention, de la même encre brune : <i>rappelé à la Dame Grise</i>. Le premier nom, tout en haut de la première page, d'une écriture ancienne et pointue :<br><b>Josse, fils d'Aldegonde, douze ans, le jour d'avant le dégel.</b>", "reg2",
            effects=[setf("registreLu"), rem("acte1.nomJosse", "Josse")]),
  "reg2": N("narrator", "Puis d'autres, une page tous les trente hivers, que personne ne lit à voix haute. Puis, il y a soixante ans :<br><b>Aélis, sept ans.</b>", "reg3",
            variants=[(HAS("bonnet"), "Puis d'autres, une page tous les trente hivers, que personne ne lit à voix haute. Puis, il y a soixante ans :<br><b>Aélis, sept ans.</b><br>Vous posez le bonnet brodé d'un H à côté du registre, sans savoir pourquoi vous le faites. Personne ne dit rien.")]),
  "reg3": N("narrator", "Puis, trente ans plus tard :<br><b>Colin, neuf ans.</b><br>Et en bas de la dernière page, d'une encre encore noire, encore fraîche, de la main d'Aubrin lui-même :<br><b>Lise.</b>", "reg4",
            branches=[(F("colinSu"), "reg3c")]),
  "reg3c": N("hero", "L'écharpe verte. Le gamin que Ragnier a repêché à la Fosse.", "reg4"),
  "reg4": N("aubrin", "J'ai baptisé cette enfant. J'ai écrit son nom ici parce que c'est mon devoir de l'écrire. Et après, je suis monté à la Tour.", "reg5",
            effects=[toast("<i>Notez les noms du registre. Ils compteront.</i>", 5000)]),
  "reg5": N("narrator", "Glissée entre deux pages, une feuille plus ancienne : une copie du marché, de la main d'un prêtre d'autrefois. Le bas a été mangé par l'humidité et les rats.", None,
            effects=[give("pageMarche")],
            test=T("intelligence", "normal", "Déchiffrer la page rongée", "reg6ok", "reg6ko", fe=[boost(-1)])),
  "reg6ok": N("narrator", "Vous lisez en suivant les lettres du doigt :<br><b>« …quand ton fanal aura vu trente hivers, prends le plus jeune de mon sang… »</b><br>La suite manque. Juste avant la déchirure, on devine encore une virgule : la phrase continuait.", "menu"),
  "reg6ko": N("narrator", "Les lettres se brouillent ; il faut s'y reprendre à trois fois, et vous y laissez vos yeux. Vous finissez par lire :<br><b>« …quand ton fanal aura vu trente hivers, prends le plus jeune de mon sang… »</b><br>La suite manque.", "menu"),
  "med": N("narrator", "Vous posez le médaillon d'Odon sur le cuir du registre. Aubrin le regarde longtemps.", "reg_ok", branches=[(F("registreLu"), "med_deja")]),
  "med_deja": N("aubrin", "Il le portait, le soir de la Tour. Il me l'a montré, je crois, pour que j'aie honte. Gardez-le. Rendez-le à Berthe, un jour.", "menu"),
  # --- Odon
  "odon1": N("aubrin", "Odon est monté. Il voulait rallumer. Je l'ai supplié, à genoux, sur les marches. Il m'a dit que c'était <b>une enfant contre cent</b>. Il avait raison, c'est ça le pire.", "odon2"),
  "odon2": N("aubrin", "<b>Je l'ai poussé.</b> Je ne voulais pas. Je voulais qu'il s'arrête. Il est tombé à la renverse dans l'escalier, et la brume l'a pris avant qu'il touche les marches. Je l'ai vu se relever. Ce n'était plus lui.", None,
             effects=[setf("odonDit")], choices=[
      C("Vous l'avez tué.", "odon_tue"),
      C("Vous vouliez sauver Lise.", "odon_lise"),
      C("Il avait juré de garder le fanal. Et vous, vous aviez juré quoi ?", "odon_ald", cond=HERO("aldric")),
      C("Chez moi, celui qui pousse un homme, on le pousse à son tour.", "odon_br", cond=HERO("brann")),
      C("Nous l'avons croisé, là-haut. Ce qu'il en restait.", "odon_lib", cond=ANY(MEM("prologue.odonLibere"), MEM("prologue.odonReveille")))]),
  "odon_tue": N("aubrin", "Oui. Écrivez-le où vous voudrez. Mais écrivez aussi le nom qui est en bas de la page.", "menu"),
  "odon_lise": N("aubrin", "Je voulais. Le vouloir, ça ne pèse rien. Demandez à Berthe ce que ça pèse.", "menu"),
  "odon_ald": N("aubrin", "De ne laisser personne se perdre. J'en ai perdu un pour en garder une. Vous savez ce que vaut un serment qui oblige à mal faire, chevalier ?", "odon_ald2"),
  "odon_ald2": N("narrator", "Aldric ne répond pas.", "menu"),
  "odon_br": N("aubrin", "Alors poussez. Il y a un escalier, derrière les abbesses. …Vous ne bougez pas. On dit tous ça, dans les montagnes et ailleurs.", "menu"),
  "odon_lib": N("aubrin", "On me l'a dit. Vous lui avez rendu son nom, ou son repos. Merci. Je n'ai pas le droit de dire merci, mais je le dis quand même : on ne m'en empêchera pas plus que du reste.", "menu"),
  "prix": N("aubrin", "Vingt livres. Autant que vous, à la signature. Le baron a le sens des proportions. J'ai entendu monter la potence, d'ici : le bois neuf, ça chante sous le marteau. Je ne leur en veux pas. Ils ont perdu trente-et-un des leurs. Moi, une nuit, je n'ai perdu qu'Odon.", "menu"),
  "fin": N("aubrin", "Ils viendront, vous savez. Hamelin vous a suivis : c'est son métier, de suivre. Allez. Je ne bouge pas. Je ne bouge plus beaucoup.", None),
 }}

# ================================================================ LE SORT D'AUBRIN (après le siège)
def sort_fx(key, extra):
    return [setf(key), setf("sortChoisi"), rem("acte1." + key), IF(NHAS("registre"), [give("registre"), rem("acte1.nomJosse", "Josse")])] + extra
D["aubrin_sort"] = {"scene": "Au matin, la crue se met à baisser. Vous êtes assis sur les marches du cloître, au milieu des livres qui sèchent. Aubrin s'est traîné jusqu'au soleil, le registre sur les genoux.",
 "start": "a", "nodes": {
  "a": N("aubrin", "Hamelin est parti. Il reviendra, ou un autre. Le registre, gardez-le : je n'ai plus besoin de savoir qui est le prochain. Alors ? Qu'est-ce qu'on fait du prêtre ?", None, choices=[
      C("Vous livrer au baron.", "livrer"),
      C("Vous ramener à Berthe. C'est son frère que vous avez poussé.", "juge"),
      C("Mère Ide vous gardera ici.", "cache", cond=F("confianceIde"), hint="Mère Ide ne vous fait pas confiance."),
      C("Partir sans lui. Les morts sont encore sur la butte.", "aband"),
      C("Pas encore. Il faut y réfléchir.", None)]),
  "livrer": N("aubrin", "C'est juste. Le bourg veut un pendu, et pour une fois il a raison de vouloir quelqu'un.", "livrer2"),
  "livrer2": N("narrator", "Vous le menez au château sur une civière. Le baron vous reçoit debout, vous remercie d'un signe de tête et donne un ordre à voix basse. Le lendemain, à Merlange, la potence neuve sert pour la première fois.", None,
               variants=[(F("potenceSabotee"), "Vous le menez au château sur une civière. Le baron vous reçoit debout, vous remercie d'un signe de tête et donne un ordre à voix basse. Le lendemain, la potence neuve casse au premier essai : la corde avait été entaillée. On en trouve une autre.")],
               effects=sort_fx("aubrinPendu", [rep("baron", 1), rep("ide", -1), despawn("aubrin")])),
  "juge": N("aubrin", "Berthe. Oui. Elle a le droit. Elle a une louche, aussi, je me souviens de la louche.", None,
            effects=sort_fx("aubrinJuge", [rep("baron", -1), despawn("aubrin")])),
  "cache": N("ide", "Il restera. Il récurera les marmites et il lira ce que je lui dirai de lire. Le baron me coupera les vivres ; nous mangerons nos livres.", "cache2",
             effects=sort_fx("aubrinProtege", [rep("baron", -1), rep("ide", 1)])),
  "cache2": N("aubrin", "Je connais des mots qu'on dit au fleuve. De vieux mots, qui ne sont pas dans les psautiers. Si un jour vous en avez besoin, je serai là, sous les abbesses.", None),
  "aband": N("narrator", "Vous prenez le registre sur ses genoux. Il ne le retient pas. Quand vous passez la porte du cloître, les morts sont déjà dans l'escalier de la crypte, et il ne crie pas.", None,
             effects=sort_fx("aubrinAbandonne", [rep("ide", -2), despawn("aubrin")])),
 }}

# ================================================================ FIN : BERTHE, HERSENDE
D["berthe_juge"] = {"scene": "Vieille-Ronce. L'auberge sent la soupe aux choux, comme avant. Aubrin, assis sur le banc près de la porte, dit tout. Berthe l'écoute jusqu'au bout, derrière son comptoir, sans l'interrompre.",
 "start": "a", "nodes": {
  "a": N("narrator", "Quand il a fini, elle décroche la grande louche de fer. Aubrin ne bouge pas. Il ferme les yeux.", "b"),
  "b": N("narrator", "Elle le frappe une fois, à l'épaule, de toutes ses forces.", "c_dur", branches=[(MEM("prologue.berthePardon"), "c_pardon")]),
  "c_pardon": N("berthe", "J'ai pardonné à un lâche, il y a deux saisons. Pas deux. Sortez de chez moi. Sortez de mon hameau. Je ne veux plus jamais voir votre figure.", "d"),
  "c_dur": N("narrator", "Puis elle lâche la louche et se met à pleurer, debout, les mains à plat sur le bois. Elle ne dit rien. Elle montre la porte.", "c_dur2"),
  "c_dur2": N("berthe", "Les bois. Allez dans les bois. Si je vous vois sur mon chemin, je finis ce que j'ai commencé.", "d"),
  "d": N("narrator", "Aubrin s'en va dans les bois. Il ne va pas plus loin.", "e", effects=[setf("bertheSait"), rem("acte1.bertheSait", "true")]),
  "e": N("berthe", "Et vous, asseyez-vous. Vous avez fait le travail que mon frère aurait dû faire. Mangez. Ne me parlez pas.", None),
 }}
D["berthe_verite"] = {"scene": "Vieille-Ronce. L'auberge sent la soupe aux choux, comme avant. Berthe essuie le même gobelet depuis que vous êtes entrés.",
 "start": "a", "nodes": {
  "a": N("berthe", "Alors ? Ce prêtre ?", "b", variants=[
      (F("aubrinPendu"), "On dit qu'ils l'ont pendu à Merlange. J'aurais voulu voir ça. …Non. Je n'aurais pas voulu."),
      (F("aubrinProtege"), "Il est chez les sœurs, à ce qu'on dit. Au chaud. Bon. Bon."),
      (F("aubrinAbandonne"), "Les morts l'ont pris, à ce qu'on raconte. Alors c'est la Lente qui juge. Elle juge mal, mais elle juge.")]),
  "b": N("berthe", "Il vous a parlé d'Odon ? Dites-moi. Je veux savoir comment mon frère est mort.", None, choices=[
      C("La vérité : Odon est monté rallumer le fanal pour que la Lente prenne Lise. Aubrin l'a poussé.", "v1"),
      C("Odon est mort en gardant le fanal. Comme un capitaine.", "m1"),
      C("Votre frère a tenu son serment jusqu'au bout.", "m_ald", cond=HERO("aldric"))]),
  "v1": N("narrator", "Berthe pose le gobelet. Elle ne le reprend pas.", "v2", effects=[setf("bertheSait"), rem("acte1.bertheSait", "true")]),
  "v2": N("berthe", "Pour une petite de sept ans. Il est monté pour qu'on la prenne. …Il disait toujours qu'un capitaine, ça compte ses hommes avant de dormir. Il comptait les enfants aussi, alors.", "v3"),
  "v3": N("berthe", "Servez-vous la soupe vous-mêmes. Ce soir, je ne sers personne.", None),
  "m1": N("berthe", "Comme un capitaine. Oui. Il aurait aimé ça.", "m2", effects=[rem("acte1.bertheSait", "false")]),
  "m_ald": N("berthe", "Son serment. Ça, c'était bien lui. Têtu jusque dans la tombe.", "m2", effects=[rem("acte1.bertheSait", "false")]),
  "m2": N("narrator", "Elle vous sert la soupe. Elle sourit, un peu. Vous la regardez sourire, et vous mangez.", None),
 }}
D["hersende_fin"] = {"scene": "Avant de rentrer à l'auberge, vous passez chez Hersende. Elle est dans son jardin, à genoux dans la boue, à replanter des poireaux que la crue a couchés.",
 "start": "a", "nodes": {
  "a": N("hersende", "Vous l'avez trouvé, votre prêtre. Il avait un livre. Tout le monde sait qu'il avait un livre. Lisez.", None, choices=[
      C("Lire les noms du registre.", "n1")]),
  "n1": N("narrator", "Au premier nom, Josse, elle ne dit rien. Au deuxième, Aélis, elle s'arrête de planter.", "n_sans", branches=[(ANY(HAS("bonnet"), MEM("acte1.bonnetAelis")), "n_b")]),
  "n_b": N("narrator", "Elle ne vous regarde pas. Elle regarde vos mains.", None, choices=[
      C("Lui tendre le bonnet brodé d'un H.", "bon1"),
      C("Continuer à lire.", "n_sans")]),
  "bon1": N("narrator", "Hersende le prend. Elle passe le pouce sur la lettre brodée, longtemps, en le tournant entre ses doigts pleins de terre. Puis elle s'assoit dans la boue, simplement, comme on s'assoit sur une chaise.", "bon2"),
  "bon2": N("hersende", "C'est le mien.", "bon3", effects=[setf("hersendeBonnet"), rem("acte1.bonnetAelis"), rem("acte1.hersendeBonnet"), rep("hersende", 1)]),
  "bon3": N("hersende", "Aélis était ma jumelle. Ce soir-là, j'avais son bonnet et elle avait le mien. Pour rire. On ne nous distinguait qu'à la broderie. C'est moi qu'on appelait : j'étais née une heure après elle. <b>La plus jeune, c'était moi.</b>", "bon4"),
  "bon4": N("hersende", "<b>La Dame reconnaît les bonnets. Pas les visages.</b>", "col"),
  "n_sans": N("hersende", "Aélis. Ma sœur. Ma jumelle. Elle avait sept ans. Ne me demandez pas le reste.", "col"),
  "col": N("narrator", "Vous lisez le suivant : <b>Colin, neuf ans</b>.", "col3"),
  "col3": N("hersende", "Colin, c'était mon fils. Je ne l'ai pas retenu. On m'avait dit que ça ne servait à rien, alors je ne l'ai pas retenu. Votre baron m'a donné deux sous pour le corps.", "col4"),
  "col4": N("narrator", "Elle se relève, frotte ses genoux, et retourne à ses poireaux.", "col5",
            variants=[(F("hersendeBonnet"), "Elle se relève, frotte ses genoux et vous rend le bonnet sans vous regarder : « Gardez-le. Moi, je ne le porterai plus. » Puis elle retourne à ses poireaux.")]),
  "col5": N("hersende", "Le dernier nom, je le connais. Pas besoin de le lire. Allez dormir. Il reste deux hivers.", None,
            variants=[(F("liseRamenee"), "Le dernier nom, je le connais. Elle dort dans la maison, avec ses souliers neufs. Allez dormir. Il reste deux hivers.")]),
 }}
