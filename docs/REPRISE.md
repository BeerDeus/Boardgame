# Note de reprise

État au 29/11/2026 (soir). À lire en premier dans une nouvelle conversation.

## Règles de travail
- **Tout en français** : textes du jeu, messages, commits.
- **Une seule branche** : `claude/board-game-display-engine-mg98tg` (déployée par Hostinger). Pas de nouvelle branche, pas de pull request. Commit + push directement dessus, uniquement du code testé (le jeu en ligne en dépend). Après un changement de fichiers servis : `python3 tools/build-sw.py`.
- **Économiser le quota** : pas d'agents en parallèle ; ne lire que les fichiers utiles (les niveaux font 200 Ko : les interroger avec de petits scripts Python plutôt que de les lire en entier).
- **Jeu physique** : tout doit être jouable sur une vraie table (tuiles codées, figurines génériques, cartes). Voir `docs/FIGURINES.md`, `docs/CARTES-ACTE-I.md`, `docs/ACTE-I-NIVEAUX.md`.
- Poser des questions via le formulaire (AskUserQuestion) dès qu'un choix de jeu se présente.

## Où en est le projet
- **Histoire** : `docs/ACTE-I-HISTOIRE.md` (conception, mémoire §10), `docs/ACTE-I-ROMAN.md` (roman + explication), `docs/HEROS.md` (origines et fils personnels).
- **Prologue** : `levels/prologue.json`, Live.
- **Étape I « Le premier hiver »** : FINIE, Live. Source = `tools/acte1/etape1/gen.py` (+ `vie.py` : textes de tuiles, zones de menace, rencontres, paquet « Rencontres d'hiver », ressources). Régénérer : `python3 tools/acte1/etape1/gen.py`. Tests : `node tools/acte1/etape1/play.cjs <vie|main|brindille|defaite|ruse>` (serveur `python3 -m http.server 8765 --bind 127.0.0.1` depuis la racine).
- **Étape II « La crue »** : FINIE, Live. Source = `tools/acte1/etape2/gen_level.py` (+ `gen_map.py`, `gen_dlg.py`, `vie.py` : textes des 47 tuiles, zones de menace — loups au nord, noyés des marais, guetteur de la tourbière, rats des carrières —, rencontres placées, butin, paquet « Rencontres de crue » C-01…C-16). Régénérer : `cd tools/acte1/etape2 && python3 gen_level.py` (après l'Étape I : les cartes partagées herbes, médaillon, bonnet, barque sont recopiées de `levels/etape1.json`). Tests : `node tools/acte1/etape2/play.cjs <vie|cartes|main|abandon|defaite>`.
- **Ressources R-01…R-04** : définies une seule fois dans `tools/acte1/ressources.py` (importé par les deux `vie.py`). La corde R-03 protège des chutes « glace ou courant ».
- **Étapes III à V** : brouillons valides mais non peaufinés (`levels/etape3..5.json`, générateurs dans `tools/acte1/etape3..5/`), hors campagne.
- **Moteur** (doc : `docs/SCENARIO.md`) : escorte (`walk`), `flipTile`, `blocked`/`crossBlocked`, `terrainRules`/`season`, Blessures (`rules.wounds`, cartes B-01…B-05), terrains `water`/`ice`, codes de tuiles, `figurine`, `intro[].cond`/`inParty`, textes de tuile (`tiles[k].name/teaser/desc`), rencontres placées (`tiles[k].minor`), tuiles Rencontre (`tiles[k].encounter`) + paquets par saison (`encounters`), monstres posés sur une case (`cast.cell`), rôdeurs (`cast.prowl`), condition `difficulty`.
- **Cartes** : illustrations SVG dans `js/core/cards.js` (`ART`), planche `cards.html`. Aucune limite de nombre ; chaque carte a sa propre illustration ; texte imprimé ≤ 110 caractères.

- **Éditeur** : Carte › « Propriétés d'une tuile » (nom, accroche, description, rencontre placée, jeton Rencontre), Personnages (case précise, rôdeur), onglet « Paquets de rencontres ». L'export est identique au fichier chargé. Test : `node tools/editor-check.cjs [levels/etapeN.json]` (`EDIT=1` : saisie).

## Prochaines tâches
1. **Étape III « La Source »** : la peaufiner au niveau des Étapes I et II (exigence « Densité et vie » de `docs/ACTE-I-NIVEAUX.md`, paquet « Rencontres d'été » E-01…, Blessures actives), relire, tester jusqu'à la victoire, puis Live.
