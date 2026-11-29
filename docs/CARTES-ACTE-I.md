# Cartes de l'Acte I

Généré par `python3 tools/maps/acte1.py` (à relancer après toute modification). Plans : `docs/cartes/*.svg`. Données pour les niveaux : `levels/maps/<étape>.map.json` (hexMap, terrain et code de chaque tuile, case de chaque lieu).

## Principe physique
- **4 planches de tuiles** (une grande illustration chacune, découpée en hexagones) : A Bas-Pays (78), B Haut-Pays (61), C Château de Merlange (12), P Vieille-Ronce (les 14 tuiles du Prologue + 30 nouvelles). Total à produire pour l'Acte I : **181 tuiles neuves**.
- **Code imprimé** sur chaque tuile : `<planche>-<terrain><numéro>` (ex. `A-F07`). Le numéro est unique dans la planche ; la lettre aide à trier la boîte par terrain. Les tuiles du Prologue gardent leur code (`V-01`…).
- **Recto / verso** :
  - planche A : les tuiles de rive (M, P proches de la Lente) ont un verso **inondé** (Étape II) ; les tuiles de fleuve (E) ont un verso **gelé** (Étapes I et IV) ;
  - planche P : les 14 tuiles du Prologue ont un verso **hiver** (Étape V).
- **Une étape = un morceau de planche**, ou plusieurs assemblés. L'appli dit quelles tuiles poser au fil de l'exploration, comme au Prologue.
- Les passages secrets (souterrain du prieuré, poterne du château) sont des tuiles posées normalement : on y arrive par une activité de lieu (l'appli dit « placez votre figurine sur C-X12 »).

## Planche A — Le Bas-Pays
![Planche A](cartes/planche-A.svg)

La Lente coule du nord (Vieille-Ronce) au sud (Merlange), à l'est de la carte. On joue sur la rive ouest. La rive est (le Val) n'est pas jouable dans l'Acte I : brume.
- Nord : berge sous Vieille-Ronce, moulins à eau, forêt de la Berge, clairière aux loups, calvaire des Noyés, cabane du rebouteux.
- Centre : Grève-Basse (village, pontons, maison de Ragnier), marais des Joncs, tourbière, **la Fosse aux Dames** (dans le fleuve).
- Sud : route et camp des réfugiés, Merlange (taverne du Brochet, marché, place du pilori, porte du bourg), château, prieuré de Sainte-Aude, bibliothèque basse, cimetière, bac.

## Planche B — Le Haut-Pays
![Planche B](cartes/planche-B.svg)

On remonte la Lente (lit asséché en été) jusqu'à sa Source, au nord. Deux chemins après Pierrefeu : **les gorges** (à l'est, rochers, rapides et dangereuses) ou **le col** (à l'ouest, neige, long et froid), qui se rejoignent au glacier.

## Planche C — Château de Merlange
Douze tuiles de crypte (X) : archives, grande salle, poterne, tour des dames, chapelle castrale, cuisines, cour, chambre d'Ermeline, escalier des servantes, crypte, citerne, souterrain. La cour touche la tuile « Château de Merlange » de la planche A.

## Planche P — Vieille-Ronce en hiver
La carte du Prologue (14 tuiles, verso hiver) au centre, entourée de 30 tuiles neuves : la Lente gelée au nord et au sud, le grand bras, le cimetière, la maison d'Hersende, la rive est (enfin accessible, par la glace).

## Les étapes
| Étape | Saison | Tuiles | Assemblage | Plan |
|---|---|---|---|---|
| I — Le premier hiver | hiver | 54 | A, lignes 0-7 (fleuve gelé sauf la Fosse) | ![](cartes/etape1.svg) |
| II — La crue | printemps | 67 | A, lignes 2-11 (rives inondées au fil du glas) | ![](cartes/etape2.svg) |
| III — La Source | été | 61 | B entière (lit asséché) | ![](cartes/etape3.svg) |
| IV — Le deuxième hiver | hiver | 51 | A, lignes 6-11 + C | ![](cartes/etape4.svg) |
| V — Le troisième hiver | grand gel | 44 | P entière (verso hiver) | ![](cartes/etape5.svg) |

Les tuiles de Grève-Basse et de la Fosse servent aux Étapes I et II, celles de Merlange aux Étapes II et IV : le joueur reconnaît les lieux, changés par la saison.
