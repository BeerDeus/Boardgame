# Note de reprise

État au 29/11/2026 (nuit). À lire en premier dans une nouvelle conversation.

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
- **Étape III « La Source »** : FINIE, Live. Source = `tools/acte1/etape3/gen.py` (+ `vie.py` : textes des 45 tuiles, zones de menace — loups du col, vipères des pins, morts du glacier —, 19 rencontres placées, butin, paquet « Rencontres d'été » E-01…E-18). Régénérer : `python3 tools/acte1/etape3/gen.py` (après l'Étape I : herbes, médaillon, bonnet recopiés de `levels/etape1.json`). Tests : `node tools/acte1/etape3/play.cjs <vie|cartes|main|combat|dernierglas|defaite>`. Règles de saison : chaleur en bas (sans outre O-33, un test de Force raté coûte 1 boost, 2 en canicule), froid en haut (sans couvertures O-34, −1 PV par tour), neige et glace lentes (`rules.slow`), crevasses (corde des Morel O-35 : test facile ; corde R-03 : la chute ne coûte rien). Pierre lue, le dernier glas donne la victoire (`onLastGlas`), avec une Blessure pour qui est encore dans les hauteurs.
- **Étapes IV et V** : brouillons valides mais non peaufinés (`levels/etape4..5.json`, générateurs dans `tools/acte1/etape4..5/`), hors campagne. Leurs cartes partagées (herbes, médaillon, bonnet, carnet O-30, silex O-31, ordre O-32) sont recopiées des Étapes I et III. À reprendre : la page des comptes O-40 n'a pas le même texte en IV et en V, et plusieurs objets réutilisent encore les illustrations `lettre`, `silex`, `cle`… (en faire des propres).
- **Moteur** (doc : `docs/SCENARIO.md`) : terrains lents (`rules.slow`), effets « au dernier glas » (`onLastGlas`), condition `heroAt`, escorte (`walk`), `flipTile`, `blocked`/`crossBlocked`, `terrainRules`/`season`, Blessures (`rules.wounds`, cartes B-01…B-05), terrains `water`/`ice`, codes de tuiles, `figurine`, `intro[].cond`/`inParty`, textes de tuile (`tiles[k].name/teaser/desc`), rencontres placées (`tiles[k].minor`), tuiles Rencontre (`tiles[k].encounter`) + paquets par saison (`encounters`), monstres posés sur une case (`cast.cell`), rôdeurs (`cast.prowl`), condition `difficulty`.
- **Cartes** : illustrations SVG dans `js/core/cards.js` (`ART`), planche `cards.html`. Aucune limite de nombre ; chaque carte a sa propre illustration ; texte imprimé ≤ 110 caractères.

- **Éditeur** : Carte › « Propriétés d'une tuile » (nom, accroche, description, rencontre placée, jeton Rencontre), Personnages (case précise, rôdeur), onglet « Paquets de rencontres », Général › « Terrains lents », Événements › « Au dernier glas ». L'export est identique au fichier chargé. Test : `node tools/editor-check.cjs [levels/etapeN.json]` (`EDIT=1` : saisie).

## Prochaines tâches
1. **Étape IV « Le deuxième hiver »** : la peaufiner au niveau des Étapes I à III (densité et vie, paquet « Rencontres d'hiver » H-01… recopié de l'Étape I, Blessures, illustrations propres à chaque objet), relire, tester jusqu'à la victoire, puis Live.
