# Créer un niveau (étape de campagne)

Un niveau = **un fichier JSON** `levels/<id>.json`, créé avec l'**éditeur** (`editor.html`, accessible depuis le hub). Le jeu le lit via `js/core/level.js`. Aucune programmation n'est nécessaire.

## Démarche
0. **🧭 Guide** (barre du haut de l'éditeur) : un pas-à-pas qui fait créer une petite étape complète, « La bague de Margot » (carte, 2 lieux, 2 PNJ, dialogue, échange d'objets entre les PNJ, victoire, jet de dés, test). Chaque étape se coche toute seule ; « Montre-moi ▸ » ouvre le bon onglet et fait clignoter l'endroit où cliquer.
1. Hub → **Éditeur de niveaux** (sur PC de préférence). Le panneau **☰ Étapes** (flèche à gauche) liste toutes les étapes, rangées par acte dans des dossiers **Idée / En cours / À tester / Live** :
   - cliquer une étape ouvre son niveau (le Prologue sert de modèle) ; sous l'étape ouverte, sa **structure** (cases, lieux, PNJ, monstres, dialogues, quêtes, objets ; chaque lieu avec ses personnages), cliquable ;
   - chaque niveau a sa **copie de travail** dans le navigateur : on peut avancer plusieurs étapes à la fois sans rien perdre. « modifié » / « non publié » = pas encore envoyé par « ⇪ Publier » ; ↺ reprend la version du jeu. Si la version du jeu a changé entre-temps, l'éditeur demande laquelle garder ;
   - **glisser-déposer** une étape vers un autre dossier, un autre acte ou une autre position, ou menu **⋯** (statut, monter/descendre, autre acte, renommer, retirer de la campagne) ;
   - étape sans niveau : un clic crée son niveau (`levels/<id de l'étape>.json`, statut En cours) ; un brouillon « Hors campagne » se glisse dans un dossier (ou sur une étape Idée) pour devenir une étape ;
   - **seules les étapes Live sont jouables** depuis l'accueil ; les autres y apparaissent « À venir », même publiées.
2. Construire : **Carte** → **Lieux** → **Personnages** → **Dialogues** → **Quêtes & objets** → **Événements**.
3. **Tester ▸** ouvre le niveau dans le jeu, dans un onglet séparé. Ni la campagne ni la partie en cours ne sont touchées.
4. **Campagne** (onglet) : placer le niveau dans un Acte (« + Étape : niveau en cours »), régler l'ordre, le déblocage (« Débloquée après »), le titre et l'illustration.
5. **⇪ Publier** envoie `levels/<id>.json` et `levels/campaign.json` sur GitHub, branche `claude/board-game-display-engine-mg98tg` (déployée par Hostinger). Publication refusée tant que le niveau ou la campagne ont des erreurs.
   - **Jeton** : github.com → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** → Generate new token ; *Repository access* : **Only select repositories → BeerDeus/Boardgame** ; *Permissions* : **Contents : Read and write** (rien d'autre). Copier le jeton `github_pat_…` dans la fenêtre « Publier ». Il est stocké **uniquement** dans le navigateur de cet appareil (localStorage) et n'est jamais commité ; « Oublier le jeton » l'efface.
   - Après publication, le jeu en ligne lit les nouveaux fichiers (les JSON sont toujours revalidés). Pour le mode hors-ligne d'un **nouveau** niveau, relancer un jour `python3 tools/build-sw.py`.
6. **Exporter** télécharge `<id>.json` (sauvegarde). Ajout manuel au jeu :
   - le placer dans `levels/` ;
   - ajouter l'étape dans `levels/campaign.json` (Acte → étapes : `{ "id": "etape1", "num": "Étape I", "title": "…", "level": "levels/etape1.json" }`) ;
   - vérifier : `node tools/validate-level.mjs levels/etape1.json` ;
   - mettre à jour le cache : `python3 tools/build-sw.py`.

Le travail est enregistré automatiquement dans le navigateur. Exporter régulièrement pour garder une copie.

## Statistiques et tests de dés
- Chaque héros a **Combat** (attaques) et 4 stats, en % (`levels/heroes.json`, onglet **Héros** de l'éditeur) :
  - **Force** : soulever, enfoncer, intimider ;
  - **Agilité** : esquiver, crocheter, discrétion ;
  - **Intelligence** : savoir, énigmes, pister ;
  - **Volonté** : peur, prière, persuasion.
- Un test est **réussi si D100 ≤ stat + difficulté + modificateur**. Le jet est fait par le héros actif.
  - Difficultés : Facile **+20**, Normal **0**, Difficile **−20**, Héroïque **−40**.
  - Chaque boost ✦ dépensé avant le jet ajoute **+10**.
  - Critique si D100 ≤ chance/5 ; maladresse à partir de 96.
- Où placer un test :
  - **effet « Test de stat »**, dans une activité de lieu ou un événement, avec des effets « si réussite » et « si échec » ;
  - **choix de dialogue avec « Lancer les dés »**, qui mène à un nœud de réussite ou d'échec ;
  - **nœud de dialogue en mode « Test de stat automatique »** : le jet a lieu après le texte.
- Les progressions de niveau ajoutent +5 à une stat ; les avantages (`js/core/campaign.js`) ajoutent +10 à certaines.

## Héros (onglet « Héros » de l'éditeur)
- Fichier `levels/heroes.json`, commun à toute la campagne : nom, rôle, couleur, modèle 3D KayKit (chevalier, mage, barbare, voleur, voleur encapuchonné), PV, armure, déplacement, portée, dégâts, stats, talents, avantages de niveau.
- **Talents prêts à l'emploi**, réglables : monture (figurine + bonus de déplacement), soin de zone (action), esquive d'embuscade (stat + difficulté), dégâts accrus, portée, inspiration (boosts), récupération (PV au début du tour). Le texte du talent est généré, ou écrit à la main.
- **Avantages de niveau** : nom, description, effets (PV, armure, déplacement, portée, dégâts, boosts, +N à une stat).
- Les modifications servent à « Tester ▸ » et sont envoyées par « ⇪ Publier » (case `levels/heroes.json`). La progression de campagne est liée à l'identifiant du héros. 4 héros maximum par partie.

## Combat
Toucher si D100 ≤ Combat du héros − défense de l'ennemi. **Dégâts = dégâts de base + 1 par tranche de 20 sous la chance, ×2 sur critique.** Exemple : chance 55, jet 12 → 43 de marge → +2 dégâts.
- **Fiche monstre** (toucher un monstre) : modèle 3D qui tourne, PV en barre, description (champ « Description » du personnage), stats, traits (tirés de son paquet de cartes) et prévision d'attaque. Hors de portée mais atteignable : « S'approcher et attaquer » (déplacement + attaque). Sinon la fiche s'ouvre avec « Attaquer » grisé.
- **Maladresse du héros** (≥ 96) : le monstre riposte aussitôt, −1 PV sans jet. **Maladresse d'un monstre** : le héros visé riposte gratuitement s'il est à portée (jet normal, n'utilise pas son attaque).
Les monstres jouent des cartes (`js/core/monsters.js`). Ils visent le héros atteignable le plus blessé, sinon le plus proche. **Garde N** : le monstre ne s'éloigne pas à plus de N cases de son lieu.

## Briques du format
Toutes les briques se choisissent dans des menus de l'éditeur (`js/core/level.js`).

**Effets** (par catégorie) :
- **Récit** : message (`{héros}` = nom du héros actif), narration plein écran, lancer un dialogue, nuit, cloche.
- **Dés et logique** :
  - test de stat (avec effets de réussite et d'échec) ;
  - si / alors / sinon ;
  - **au hasard (x %)** ;
  - **fenêtre de choix** : options avec condition et effets ;
  - **compteur** ; drapeau.
- **Héros** :
  - boosts ±, soins, **blessure** (mortelle ou non), repos ;
  - **bonus/malus de stat**, pour ce niveau ou **permanent dans la campagne** ;
  - **état** : poison, étourdi, guérison ;
  - **bonus de dégâts** (arme forgée…), **XP bonus**, **déplacer des héros vers un lieu**.
- **Objets et quêtes** : donner ou retirer un objet, démarrer ou terminer une quête.
- **Carte et figurines** : révéler un lieu ou le plus proche, **déverrouiller une zone**, apparition (figurine ou vague), **retirer une figurine** (départ, fuite).
- **Partie** : glas ±, **limite de glas ±**, réputation, mémoire de campagne, victoire, **défaite**.

**Conditions** :
- **sur l'état du niveau** : drapeau posé ou non, objet possédé ou non, état de quête ;
- **sur le héros actif** : qui c'est, une de ses stats ≥ N, ses PV ≤ N, il est blessé ;
- **sur la partie** : nombre de héros, manche, glas, nuit, compteur ;
- **sur les lieux et figurines** : ennemis présents ou non à un lieu, figurine en vie, case infranchissable, PNJ marcheur sur une case / cases restantes ;
- **mémoire** : réputation, mémoire de campagne ;
- **combinaisons** : **NON**, toutes, au moins une.

**Dialogues** (onglet Dialogues, présenté en **arbre** comme un script) :
- Sous chaque choix, « ＋ Répondre » crée la réplique suivante en retrait. Le menu « → » peut aussi renvoyer vers une réplique existante, par exemple pour revenir au menu de questions ; elle s'affiche alors en lien « ↪ ».
- Chaque choix peut être **toujours proposé**, proposé **une seule fois**, ou proposé **jusqu'à réussite** (un échec se retente plus tard).
- Un **texte d'ambiance** (le narrateur décrit la scène) s'affiche avant la première réplique.
- Chaque nœud a un orateur (PNJ, héros ou narrateur) et un texte, puis :
  - une suite simple ;
  - des **choix** (condition, une seule fois, indice, effets) ;
  - un **test de stat**, avec des effets de réussite ou d'échec (récompense, malus…) et une suite propre à chaque issue ou une suite commune.
- Le joueur voit seulement **quelle stat** est testée (« 🎲 Force ») et devine la difficulté à la formulation.
- Les **variantes** changent le texte selon une condition, les **embranchements** changent la suite.

**Lieux et points d'intérêt** : toute case dont le lieu (ou la rencontre mineure) a des activités porte un **point d'intérêt**. Il n'apparaît qu'une fois la case visitée et s'ouvre en boîte façon dialogue (activités en choix, résultat affiché dans la boîte). Il disparaît (consigne « retirez le jeton ») quand plus rien n'est proposé : activités « une fois » faites, ou **« Disparaît si »** vrai (ex. passage du gué quand le pont est ouvert). Une activité dont la condition n'est pas remplie est masquée, sauf si elle a un **indice** (« Requiert : … »). Toucher le point d'intérêt d'une case atteignable : le héros s'y rend puis interagit. Prévoir des **malus en cas d'échec** (PV, poison, boost, glas, monstres…).
**Dialogues** : un choix dont la condition n'est pas remplie est masqué, sauf s'il a un texte « si verrouillé » (alors visible avec 🔒 et l'indice).

**Objets** : on peut les rendre **utilisables depuis l'inventaire** (bouton « bourse commune » en bas à droite : cartes possédées, visuel, « Utiliser »), avec une condition, des effets, et le choix d'être consommés ou non. **Carte unique** (par défaut objets de quête et reliques) : un 2ᵉ exemplaire obtenu alors que le groupe l'a déjà ou l'a utilisé affiche « Ne prenez pas la carte ».
Chaque objet a une **carte physique** (format poker 63 × 88 mm) : code (O-01…), type (consommable, objet de quête, équipement, relique), illustration, texte imprimé. La planche d'impression est `cards.html` (recto de tous les objets de la campagne + verso commun, export SVG). En jeu : « **Prenez la carte** » à l'obtention, « **Défaussez la carte** » à l'usage ou à la perte. Les messages restent 5-6 s et sont repris dans le journal (« Derniers événements »).

**Quêtes** : jamais affichées aux joueurs (ni panneau, ni fenêtre, ni marqueur) : ils prennent des notes. Elles restent suivies en interne (conditions « état d'une quête », XP de fin d'étape). Pour guider, utiliser des messages d'avancement (ex. un compteur + « Plus qu'un objet… » en italique).
**Personnages** : « Quand on lui parle », c'est la première règle dont la condition est vraie qui choisit le dialogue. Si aucun dialogue, le PNJ dit sa réplique.
**Carte** : `hexMap` (lignes « odd-r »), `tiles["col,ligne"] = { terrain, zone, code, label, blocked }`, lieux avec `cell: [col, ligne]`. Les codes des tuiles physiques (F-01…) sont attribués ligne par ligne, sauf si la case a un **code explicite** (`code: "A-F07"`, onglet Carte › « Code / infranchissable ») : la même tuile physique peut alors servir dans plusieurs niveaux. Terrains : village, forêt, lande, rochers, marais, ruines, terres brûlées, crypte, neiges, **eau** (E) et **glace** (G).

## Mécaniques de l'Acte I (champs du niveau)
Toutes se règlent dans l'éditeur et sont vérifiées par `tools/validate-level.mjs`. Les cases s'écrivent `"c,r"` (colonne, ligne), plusieurs cases `"c,r;c,r;…"`.

| Champ | Où dans l'éditeur | Effet |
|---|---|---|
| `season` : `hiver` \| `printemps` \| `ete` \| `automne` \| `grandgel` | Général › Saison et règles | Libellé dans la bannière de manche et le HUD (« Hiver »). |
| `rules.wounds: true` | Général | Un héros qui tombe prend une **carte Blessure** (B-01…B-05) : −10 à une stat tirée au sort (Force, Agilité, Intelligence, Volonté, Combat ; jamais deux fois la même), pour cette étape **et toute l'étape suivante**. |
| `rules.slow: [terrains]` | Général › Terrains lents | Un héros qui commence son déplacement sur l'un de ces terrains avance d'**une case de moins** (minimum 1). Ex. `["snow", "ice"]` (neige de l'Étape III). |
| `onLastGlas` (effets) | Événements › Au dernier glas | Joués quand le dernier glas sonne, juste avant la défaite. L'effet « Victoire » l'évite (ex. objectif rempli, il ne restait qu'à fuir). |
| `rules.crossBlocked` (condition) | Général | Si elle est vraie, les héros traversent et occupent les cases infranchissables (ex. `{ "type": "has", "item": "barque" }`). |
| `tiles[k].blocked`, `tiles[k].label` | Carte › Propriétés d'une tuile | Case **infranchissable** (héros et monstres), toujours révélée ; la portée d'attaque passe au-dessus. Toucher la case : « Infranchissable — *libellé* ». |
| `terrainRules: [{ id, label, terrain?, cells?, when, cond?, effects }]` | Événements › Règles de terrain | `when` : `enter` (à chaque pas, après l'exploration de la case), `turnStart` (début du tour du héros sur la case), `leave` (en la quittant). Vise un terrain et/ou des cases (les deux doivent correspondre). Le héros concerné est le héros actif. |
| `cast[i].walk: { path, steps?, hidden?, cond?, onStep?, onArrive? }` | Personnages › Marche (escorte) | **PNJ qui marche** : la 1re case du chemin est sa case de départ, cases voisines deux à deux. Au début de chaque phase des Ténèbres (avant les monstres), s'il est vivant et que `cond` est vraie, il avance de `steps` cases (défaut 1) ; `onStep` à chaque pas, `onArrive` sur la dernière case. `hidden` : figurine posée seulement quand sa case a été explorée ou qu'un héros est sur sa case ou à côté ; retirée s'il entre dans une case non révélée. On lui parle depuis sa case ou une case voisine. Les monstres l'ignorent ; pas d'embuscade. Pendant ces effets, il n'y a pas de héros actif (préférer « Tous les héros »). |
| `cast[i].figurine` (texte) | Personnages › Figurine de la boîte | Consignes : « Figurine **Prêtre** — père Aubrin » (voir `docs/FIGURINES.md`). |
| `intro[i].cond` (condition) | Général › pages d'introduction | Page sautée si la condition est fausse (ex. `inParty`). |

**Nouvelles briques**
- Effets : **Retourner des tuiles** `flipTile { cells, terrain?, blocked, label? }` (terrain vide = inchangé ; consigne groupée « Retournez la tuile A-F07 (côté inondé) » ; un héros sur une case devenue infranchissable est poussé vers la case libre la plus proche) ; **Arrêter le déplacement** `stopMove` ; **Arrêter / faire repartir un PNJ qui marche** `walkerStop` / `walkerGo { cast }` (passent outre sa condition) ; **Carte Blessure** `wound { who }` ; **Guérir les Blessures** `healWounds { who }` (aussi dans la campagne).
- Conditions : `heroAt { hero?, cells }` (ce héros — vide = héros actif — est sur l'une de ces cases ; utile quand il n'y a pas de héros actif, ex. au dernier glas), `onTerrain { terrain }` (héros actif sur ce terrain), `tileBlocked { cell }`, `walkerAt { cast, cell }`, `walkerLeft { cast, n }` (il reste au plus n cases), `hasWound { stat? }` (héros actif blessé, de cette stat si précisée), `inParty { hero }` (le héros fait partie du groupe).
- Modèles : soldat, noble, prêtre, vieille femme, noyé, silure géant (boss), lavandière spectrale, fantôme — et leurs paquets de monstres (noyés, soldats, silure, lavandières) dans `js/core/monsters.js`.
- Campagne : `wounds[héros] = [{ stat, n: -10, left: 1 }]` (`js/core/campaign.js`). Au début d'une étape, les Blessures en cours s'appliquent et sont rappelées ; à la fin (victoire ou défaite), elles s'usent et celles reçues partent pour l'étape suivante. En test depuis l'éditeur, rien n'est lu ni enregistré.

## Vie des tuiles, rôdeurs et rencontres (Acte I)
Dans l'éditeur : **Carte › Propriétés d'une tuile** (nom, accroche, description, rencontre placée, jeton « Rencontre »), **Personnages** (ennemi : case précise, rôdeur et distance), onglet **Paquets de rencontres** (code, titre, texte imprimé avec compteur, illustration, icône, carte gardée, condition, effets ; « Copier le paquet d'une étape » pour recopier le paquet d'une saison). Test automatique de l'éditeur : `node tools/editor-check.cjs [levels/etape1.json]` (charge, ouvre chaque fiche, exporte à l'identique, lance « Tester » ; `EDIT=1` vérifie aussi la saisie).
- **Texte propre à une tuile sans lieu** : `tiles["c,r"].name`, `.teaser` (vu de loin, dans la consigne de pose), `.desc` (en y entrant).
- **Rencontre mineure placée** : `tiles["c,r"].minor = "<id d'une rencontre de minors>"`. Dès qu'une tuile a une rencontre placée, plus aucune n'est tirée au sort. Une même rencontre peut servir sur plusieurs tuiles.
- **Tuile « Rencontre »** : `tiles["c,r"].encounter: true`. Un jeton Rencontre y est posé dès que la tuile est révélée ; en y entrant la première fois, l'appli tire une carte du paquet `encounters` et dit laquelle piocher (code), puis applique ses effets.
- **Paquet de rencontres** : `encounters = { id: "hiver", name: "Rencontres d'hiver", cards: [{ id, code: "H-01", title, text, art, cond?, effects, keep? }] }`. Un paquet par saison, recopié à l'identique dans chaque niveau de cette saison (mêmes codes) ; la planche `cards.html` l'imprime une seule fois.
- **Monstre posé sur une case** : `cast.cell = "c,r"` (le champ `place` reste obligatoire, il sert de rattachement). Il apparaît quand un héros entre sur cette case.
- **Rôdeur** : `cast.prowl = N` (1 par défaut). Au tour des Ténèbres, un monstre encore caché sur une tuile révélée sort de la brume si un héros est à N cases ou moins (« Placez Loup 2 sur A-F02 »), puis agit aussitôt.
- **Butin** : effets `onDefeat` du monstre (ex. donner une carte).
- **Ressources** (cartes R-xx, partagées par toute la campagne) : fagot de bois sec R-01, poisson séché R-02, corde de passeur R-03, flasque d'eau-de-vie R-04.
