Tu crées UNE étape de l'Acte I du jeu « Les Chroniques de Brumeval » dans le dépôt /home/user/Boardgame (jeu de plateau coopératif expert, 16+, joué sur une vraie table avec tuiles hexagonales, figurines, cartes et dés D100 ; l'appli est le maître du jeu). Tout le texte visible est en FRANÇAIS. Tes messages et ton rapport aussi.

À LIRE EN ENTIER AVANT D'ÉCRIRE :
- docs/ACTE-I-NIVEAUX.md (cahier des charges commun : difficulté, objets partagés et leurs codes, mémoire, héros, écriture, vérification) — à respecter strictement ;
- docs/ACTE-I-HISTOIRE.md (conception ; ta section d'étape + §0, §1, §2, §10) ;
- docs/ACTE-I-ROMAN.md (ton chapitre : ambiance, répliques à reprendre ou adapter) ;
- docs/HEROS.md (fils personnels : chaque héros doit avoir sa scène dans ton étape) ;
- docs/FIGURINES.md (champ `figurine` de chaque personnage = nom d'une figurine générique de la boîte ; respecte les nombres disponibles en même temps) ;
- docs/CARTES-ACTE-I.md et levels/maps/<ton étape>.map.json (carte imposée : copie hexMap et tiles tels quels, place chaque lieu sur sa case) ;
- docs/SCENARIO.md (format complet, avec les nouvelles briques : season, rules.wounds, rules.crossBlocked, terrainRules, walk, flipTile, stopMove, walkerStop/Go, wound/healWounds, onTerrain, tileBlocked, walkerAt, walkerLeft, hasWound, inParty, intro[].cond, figurine) ;
- levels/prologue.json (exemple complet de niveau : dialogues ramifiés avec variantes par héros, tests, activités, quêtes, mémoire) ;
- js/core/level.js et js/core/monsters.js (effets/conditions disponibles, paquets de monstres par `kind`).

LIVRABLE : un seul fichier, levels/<ton étape>.json (format 1, id = nom du fichier sans .json). Ne modifie AUCUN autre fichier du dépôt (pas campaign.json, pas le moteur, pas les docs). Si le moteur te manque vraiment, contourne avec les briques existantes et signale-le dans ton rapport. Ne commite pas.

EXIGENCES :
- Durée visée 45 min à 1 h dans l'appli (2 à 3 h sur table) : objectif principal en 3-4 sous-objectifs, 3 à 5 quêtes secondaires optionnelles (on ne peut pas tout faire dans le temps), 12 à 20 lieux avec activités, 2 ou 3 dialogues longs et ramifiés (au niveau de Berthe au Prologue), tests de toutes les stats, chemins alternatifs, malus d'échec qui coûtent sans bloquer.
- Jouable sur table : chaque objet est une carte (code O-xx de ta plage, `type`, `art` (réutilise un art existant proche si besoin), `effect` imprimable) ; chaque figurine a un `figurine` du catalogue ; les jetons/tuiles sont donnés par l'appli. Rien d'important qui n'existerait qu'à l'écran.
- Difficulté de ta colonne dans ACTE-I-NIVEAUX.md, `minParty` sur une partie des monstres, boss conforme.
- Mémoire : lis les clés du Prologue et des étapes précédentes (condition `memory`), écris les clés `acte1.*` et des fils de héros prévues dans la conception (`remember`). Chaque choix majeur de l'étape est mémorisé.
- Quêtes : jamais affichées ; messages d'avancement en italique ; indices en gras dans les répliques ; « prenez des notes ».
- Intro (2-3 pages, dont une conditionnelle par héros si utile avec `inParty`), victoryText, defeatText.
- Écriture de qualité : voix des personnages comme dans le roman, concret, pas de clichés ni de tournures d'IA, humour sec quand il faut, sombre et adulte.

VÉRIFICATION OBLIGATOIRE :
1. `node tools/validate-level.mjs levels/<ton étape>.json` : 0 erreur, avertissements justifiés seulement.
2. Partie réelle dans Chromium headless (Playwright pré-installé : `require('playwright')`, `chromium.launch()` sans options, n'installe rien). Un serveur statique tourne déjà sur http://127.0.0.1:8765/ (sinon lance `python3 -m http.server <port libre>` depuis la racine du dépôt). Le mode test de l'éditeur : mets le JSON du niveau dans localStorage['grimoire.editor.draft'] puis ouvre play.html?e=hex&level=draft. Pilote via window.__game (S, g, act, moveHero, endTurn, teleport, talk, interactPlace, attack, map, def…) et les fenêtres (dés virtuels possibles via les réglages). Exemple de pilote complet à adapter : /tmp/claude-0/-home-user-Boardgame/40f86fd0-e9d9-5656-8605-2609e23d7870/scratchpad/play-test.cjs (lis-le). Mets tes scripts dans /tmp/claude-0/-home-user-Boardgame/40f86fd0-e9d9-5656-8605-2609e23d7870/scratchpad/<ton étape>/.
   Va jusqu'à la VICTOIRE par le chemin principal (téléportations de debug autorisées pour gagner du temps), déclenche les dialogues principaux, au moins un combat, le boss, les mécaniques spéciales de l'étape ; vérifie 0 erreur console et que la fin mémorise les bonnes clés.

RAPPORT FINAL (court, en français) : résumé du déroulé de l'étape, liste des lieux/PNJ/objets/clés de mémoire, chemins alternatifs, ce que tu as testé et le résultat, limites ou manques du moteur rencontrés.
