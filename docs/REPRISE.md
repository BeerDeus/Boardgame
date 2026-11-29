# Note de reprise (Acte I)

État au 29/11/2026, pour reprendre le travail dans une nouvelle session si celle-ci s'interrompt.

## Fait et poussé sur la branche principale
- Histoire : `docs/ACTE-I-HISTOIRE.md` (conception), `docs/ACTE-I-ROMAN.md` (roman + « L'histoire expliquée »), `docs/HEROS.md` (origine commune et fils personnels).
- Cartes : `tools/maps/acte1.py` → `levels/maps/etape1..5.map.json` et `docs/cartes/*.svg` ; `docs/CARTES-ACTE-I.md`.
- Figurines : `docs/FIGURINES.md` (42, génériques).
- Cahier des charges des niveaux : `docs/ACTE-I-NIVEAUX.md`.
- Moteur : escorte (`walk`), `flipTile`, `blocked`/`crossBlocked`, `terrainRules`/`season`, Blessures (`rules.wounds`, cartes B-01…B-05), terrains `water`/`ice`, codes de tuiles explicites, `figurine`, `intro[].cond` + `inParty`, nouveaux modèles et paquets de monstres. Doc : `docs/SCENARIO.md`.
- Prologue retouché (contrat du baron, Hersende, sacristie, autel, figurines).

## En cours au moment de l'interruption
- Création des niveaux `levels/etape1.json` … `levels/etape5.json` (un agent par étape, cahier commun : `docs/ACTE-I-NIVEAUX.md` + consignes par étape reprises dans la conception).
- Si un fichier d'étape existe, il peut être incomplet : le valider (`node tools/validate-level.mjs levels/etapeN.json`), le compléter, puis le tester jusqu'à la victoire (mode test de l'éditeur : localStorage `grimoire.editor.draft` + `play.html?e=hex&level=draft`).

## Reste à faire ensuite
1. Relire les cinq étapes : cohérence des clés de mémoire (`acte1.*`), objets partagés (codes O-xx), voix des personnages, difficulté croissante.
2. Ajouter les étapes à `levels/campaign.json` (Acte I : e1…e5 → `levels/etape1.json`…, titres « Le premier hiver », « La crue », « La Source », « Le deuxième hiver », « Le troisième hiver », statut `test`), puis `python3 tools/build-sw.py`.
3. Tester l'enchaînement Prologue → V avec la mémoire de campagne.
