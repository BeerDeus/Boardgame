# Acte I — cahier des charges des niveaux

Règles communes aux fichiers `levels/etape1.json` … `levels/etape5.json`. Sources : `docs/ACTE-I-HISTOIRE.md` (conception), `docs/ACTE-I-ROMAN.md` (ton, répliques), `docs/HEROS.md` (fils personnels), `docs/CARTES-ACTE-I.md` + `levels/maps/<étape>.map.json` (cartes), `docs/SCENARIO.md` (format), `levels/prologue.json` (exemple complet).

## Jouable sur table, toujours
- L'appli dit tout ce qu'il faut poser, déplacer, retourner, prendre ou défausser : tuiles (codes), jetons d'intérêt, figurines, cartes d'objets, cartes Blessure.
- Chaque objet obtenu est une **carte physique** (code O-xx unique dans toute la campagne, champ `art`, `type`, `effect`).
- Aucune information cachée qui ne soit pas dans un dialogue, une narration ou une consigne : les joueurs **notent**.
- Pas de mécanique qui n'existe qu'à l'écran sans équivalent sur table.

## Cartes d'objets
- **Aucune limite de nombre de cartes** (objets, reliques, quêtes, Blessures) : on en crée autant que l'histoire en demande.
- Chaque nouvelle carte a son illustration SVG « bateau », dans le même style que les autres, ajoutée au dictionnaire `ART` de `js/core/cards.js`, et référencée par le champ `art` de l'objet. Ne pas réutiliser l'illustration d'un autre objet.
- Illustrations disponibles : herbes, huile, eau, poupee, cle, pierre, lettre, lanterne, pain, silex, briquet, medaillon, anneau ; Acte I : bonnet, barque, crampons, harpon, graisse, cataplasme, ordre, registre, pageRongee, carnet, sacSilex, recu, ossements.
- Texte imprimé (`effect`) court : 110 caractères au plus, sinon il déborde de la carte. Vérifier sur `cards.html`.

## Densité et vie (exigence)
- **Aucune tuile vide** : chaque tuile sans lieu a son nom, son accroche et sa description (`tiles[k].name/teaser/desc`), et la plupart portent une rencontre placée (ressource, abri, piège, petit bonus ou malus) ou un jeton **Rencontre** (paquet de la saison).
- **Zones de menace** : les ennemis sont répartis sur plusieurs tuiles d'une même zone (bois des loups, marais des noyés…), pas sur une seule case ; des zones calmes (villages) pour souffler. Les chasseurs sont des **rôdeurs** (`prowl`) qui sortent de la brume quand on s'approche ; les gardiens attendent qu'on entre chez eux.
- **Butin** : seulement certains monstres (chefs, bêtes), une carte précise.
- Respecter les nombres de figurines de `docs/FIGURINES.md` en même temps sur la table.
- Paquets de rencontres par saison : Hiver (H-01…, Étapes I, IV, V), Crue (C-…, Étape II), Été (E-…, Étape III).

## Carte
- Copier `hexMap` et `tiles` (terrain, code, label) de `levels/maps/<étape>.map.json`, et la case de chaque lieu (`places[id].cell`). Ne pas modifier les codes.
- Chaque lieu nommé de la carte devient un `place` (avec `teaser`, `desc`, activités). Les tuiles sans lieu restent des tuiles de terrain (rencontres mineures possibles via `minors`, `minorChance` 0,15 à 0,25).
- Fleuve : `blocked: true` sur les tuiles d'eau libre (`water`), sauf mention contraire ; la glace (`ice`) se traverse avec une règle de terrain.

## Difficulté (Normal, 2 héros ; le moteur ajoute +3 glas en solo, +2 en duo, +1 en trio)
| | I | II | III | IV | V |
|---|---|---|---|---|---|
| `glasBase` facile / normal / difficile | 32/28/24 | 34/30/26 | 36/32/28 | 34/30/26 | 32/28/24 |
| PV monstre courant | 2–3 | 2–4 | 3–4 | 3–5 | 3–5 |
| Attaque monstre courant | 45–50 | 50 | 50–55 | 55 | 55–60 |
| Défense monstre courant | 5–10 | 10 | 10–15 | 15 | 15 |
| Boss | Vieux Silure 8 PV, atk 55, déf 15 | Hamelin 6 PV, atk 55, déf 20 | Lavandières 3×3 PV, atk 55 | Baron 7 PV + gardes | — |
| `rules.wounds` | non | non | **oui** | oui | oui |

`minParty` sur une partie des monstres (comme au Prologue) pour adapter au nombre de héros. Les tests importants sont **difficiles** ; au moins un test **héroïque** par étape à partir de IV. Un échec coûte quelque chose (PV, boost, glas, poison, blessure) mais ne bloque jamais définitivement : il y a toujours un autre chemin.

## Durée
45 min à 1 h dans l'appli (2 à 3 h sur table). Viser : 1 objectif principal en 3 ou 4 sous-objectifs, 3 à 5 quêtes secondaires optionnelles (impossible de tout faire dans le temps), 12 à 20 lieux avec activités, 8 à 12 PNJ ou figurines, 2 ou 3 dialogues longs ramifiés (comme Berthe au Prologue), des tests de chaque stat.

## Objets partagés (même id, même code dans tous les niveaux qui les utilisent)
| id | Nom | Code | Type | Conservé | Étapes |
|---|---|---|---|---|---|
| herbes | Herbes de soin | O-01 | conso | oui | toutes |
| medaillon | Médaillon d'Odon | O-09 | relique | oui | Prologue → V |
| bonnet | Bonnet brodé d'un H | O-10 | relique | oui | I → II, V |
| barque | Barque de Grève-Basse | O-11 | equip | non | I, II |
| registre | Registre de la paroisse | O-20 | quete | non | II |
| pageMarche | Copie rongée du marché | O-21 | quete | non | II |
| carnet | Carnet d'Aldegonde | O-30 | relique | oui | III → V |
| silexPierrefeu | Sac de silex de Pierrefeu | O-31 | relique | oui | III → V |
| ordreBaron | Ordre signé du baron | O-32 | relique | oui | III → IV |
| recuOdon | Page des comptes du baron | O-40 | relique | oui | IV → V |
| lanterne | Lanterne de Josse | O-50 | quete | non | V |
| ossements | Restes d'Aldegonde | O-51 | quete | non | V |
Plages libres par étape : I O-12…O-19, II O-22…O-29, III O-33…O-39, IV O-41…O-49, V O-52…O-59.

## Mémoire de campagne (clés lues / écrites)
- Prologue (lues) : `prologue.gaspardAmi`, `prologue.cleVolee`, `prologue.berthePardon`, `prologue.gardienAmi`, `prologue.odonReveille`, `prologue.odonLibere`, `prologue.liseAidee`, `prologue.autelVu`, `prologue.nomFondatrice`.
- Acte I (écrites) : voir le tableau de `docs/ACTE-I-HISTOIRE.md` (§10) et les clés des fils personnels de `docs/HEROS.md`. Toujours préfixer `acte1.`.
- Réputation : `rep` sur berthe, gaspard, baron, hamelin, ragnier, ide, douce, hersende.

## Héros
- Répliques et choix propres à chaque héros avec la condition « Le héros actif est… » (`heroIs`), comme au Prologue. Une scène personnelle par héros et par étape quand c'est possible, sans jamais bloquer la progression.
- Ids : `aldric`, `ysolde`, `brann`, `selene`.

## Écriture
- Français, registre de `docs/ACTE-I-ROMAN.md` : concret, dialogues vivants, humour sec chez Berthe, Mathilde, Ragnier, Douce ; Hersende par phrases courtes ; le baron poli et précis.
- Pas de clichés ni d'effets appuyés. Les PNJ disent des choses utiles **et** ont une voix.
- Les indices importants sont en **gras** dans les répliques (comme au Prologue). Les quêtes ne s'affichent jamais : messages d'avancement en italique quand il le faut.
- Chaque niveau : `intro` (2 ou 3 pages : interlude du roman, but, rappel « prenez des notes »), `victoryText`, `defeatText`.

## Vérification
`node tools/validate-level.mjs levels/etapeN.json` sans erreur, puis partie test dans le navigateur (mode test de l'éditeur) jusqu'à la victoire.
