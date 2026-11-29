# Tour du moteur — Grimoire

État au 24/11/2026 (mis à jour après l'éditeur de niveaux). Site 100 % statique (HTML/JS modules, sans build), PWA hors-ligne, déployé par Git sur Hostinger.

## 1. Architecture

```
index.html ─ accueil (Actes → étapes)        play.html?step=<id> ─ jeu
                                               └─ js/main.js : charge le moteur + le scénario
js/core/      règles et interface (indépendants du rendu)
  scenario.js   moteur de règles « MJ » : manches, tours, déplacement, exploration, combat, Ténèbres, fin, menu
  level.js      format de niveau JSON : effets, conditions, dialogues → STORY (lu par scenario.js)
  level-check.js vérification d'un niveau (éditeur + tools/validate-level.mjs)
  stats.js / heroes.js   stats Force/Agilité/Intelligence/Volonté, difficultés ; héros (levels/heroes.json) et talents paramétrables
  ui.js         HUD, modales (compagnie, consignes, dés D100, lieux, conseils), bandeaux, menu
  dialogue.js   dialogues PNJ à choix + narrations plein écran (enchaînées en fondu)
  mapgen.js     projection du scénario (lieux, zones, régions) sur la grille
  grid.js       grilles carrée/hex, voisins, BFS
  campaign.js   campagne (levels/campaign.json : Actes, étapes, déblocage) : XP, niveaux, avantages, mémoire, réputation, objets conservés
  cards.js      cartes d'objets physiques (SVG 63×88 mm) ; planche d'impression cards.html
  monsters.js   paquets de cartes d'action par type de monstre (façon Gloomhaven)
  settings.js   préréglages graphiques (auto-détection), options persistées
  sfx.js        sons synthétisés (WebAudio), vent d'ambiance
  poi-art.js    médaillon de point d'intérêt (SVG) + profil du marqueur 3D
  pwa.js        service worker, mise à jour forcée
js/three/     rendu 3D commun
  stage.js      renderer, HDRI, jour/nuit, torches, particules, rendu à la demande, résolution dynamique
  rig.js        caméra (pan/zoom/rotation, vols, secousse, cinématiques)
  board3d.js    plateau : tuiles (chute + numéro), figurines, plaques de nom par camp, surbrillances, POI, picking
  figures.js    figurines KayKit animées (GLB), palette « civile » des PNJ, socles
  poi.js        marqueur 3D de point d'intérêt
  props.js / textures.js / impostor.js   décors procéduraux, textures, portraits pré-rendus
js/engines/   hex.js (seul moteur conservé)
js/editor/    éditeur (editor.html) : campagne, héros, niveaux (formulaires, carte hex, dialogues), publication GitHub
levels/       niveaux JSON (prologue.json) + campaign.json (Actes et étapes)
tools/        build-sw.py (cache hors-ligne + version), validate-level.mjs, aperçus POI / figurines
```

**Principe** : l'app arbitre, la table physique joue. Chaque découverte déclenche des consignes de mise en place : tuiles, jetons, figurines. Les jets se font avec de vrais dés D100.

**Acte I (11/2026)** : codes de tuiles explicites (`tiles[k].code`), terrains eau et glace (texture teintée `tintTex`), cases infranchissables (`blocked`, `rules.crossBlocked`), tuiles retournées à chaud (`flipTile`, état dans la sauvegarde), règles de terrain par saison (`season`, `terrainRules` enter/turnStart/leave, `stopMove`), PNJ qui marchent (`cast[].walk`, phase de marche au début des Ténèbres), Blessures de campagne (`rules.wounds`, cartes B-01…B-05, `campaign.wounds`), figurine générique (`cast[].figurine`), pages d'intro conditionnelles, 8 nouveaux modèles et 4 paquets de monstres. Détails : `docs/SCENARIO.md`.

## 2. Ce qui marche bien
- Boucle complète du Prologue : intro, mise en place, manches, exploration, PNJ et dialogues, quêtes, combat, Ténèbres, glas, victoire/défaite, XP.
- Tuiles qui tombent une par une avec leur numéro, illustration peinte plaquée sur les tuiles.
- Héros, PNJ et ennemis distincts : plaques, bulle, halo, tenue civile. Héros à 75 % de la taille des PNJ/monstres, qui occupent les emplacements les plus au sud de la case (plus faciles à toucher). Barre de PV sous la plaque des héros et monstres.
- Cases visibles mais jamais visitées en noir et blanc ; bords de carte sans voisine possible en rideau de brume.
- Lieux : points d'intérêt (apparaissent à la visite, disparaissent quand ils deviennent inutiles), boîte façon dialogue ; inventaire en un bouton ; fiche monstre.
- PWA hors-ligne, mise à jour fiable malgré le CDN (version dans les URL).
- Réglages graphiques complets, rendu à la demande économe sur mobile.

## 3. Améliorations possibles

**Faits** : combat à la marge de réussite (1), points d'intérêt dégagés des figurines (3), IA des monstres (6), éditeur de niveaux complet avec dialogues en arbre et aperçu jouable (11), prototypes retirés (14), torches (15), stats et tests de dés, emblèmes de stats, Prologue réécrit (dialogues ramifiés, chemins alternatifs).


### Priorité haute (jouabilité)
1. **Système de combat définitif** : c'est encore « 1 jet D100 » provisoire. Pistes : dégâts selon la marge de réussite, cartes de compétence par héros, positionnement (flanc, portée).
2. ~~**Annuler un déplacement**~~ : fait (cases explorées, sans révélation, embuscade ni dé).
3. **Points d'intérêt qui gênent les figurines** : le marqueur est dans un coin de la case et des figurines peuvent s'y poser. Réserver ce coin dans le placement des figurines.
4. ~~**Lisibilité en vue d'ensemble**~~ : fait (plaques agrandies au dézoom, plaque « ×N » pour les figurines serrées).
5. **Rôle du destrier** : aujourd'hui, seulement +2 déplacement pour Aldric. Pistes : porter un objet, transporter un 2ᵉ héros, mourir à la place d'Aldric.
6. **IA des monstres** : elle vise toujours le héros le plus proche. Pistes : priorités par carte (le plus blessé, le mage), garder un lieu, fuir à 1 PV.

### Contenu
7. **Étapes I à V de la campagne** (aujourd'hui « À venir ») : nouvelles cartes `hexMap`, PNJ, quêtes, boss, mémoire et réputation déjà prêtes à être exploitées.
8. **Tuiles en haute définition** : 1 image par tuile (prompt prêt : `docs/prompt-tuiles-hd.md`), puis remplacer `assets/maps/prologue-v1.jpg`.
9. **Planche d'impression** : PDF A4 des tuiles (fond perdu, traits de coupe, verso avec le code), plus jetons et cartes de monstres.
10. **Plus de modèles de PNJ et monstres** : aujourd'hui il n'y a que 5 corps KayKit + renard/cheval. Des loups, rats et le Gardien mériteraient leur propre modèle.

### Outils de création
11. **Éditeur de carte visuel** : dessiner le `hexMap`, placer lieux, PNJ et zones à la souris, puis exporter le bloc JS du scénario.
12. **Tests automatiques** : partie de bout en bout dans un navigateur sans interface (le script de test de cette session sert de base), lancée à chaque push.
13. **Déploiement automatique** : action GitHub qui lance `build-sw.py` et `validate-story.mjs` avant de publier (aujourd'hui c'est manuel).

### Technique et qualité
14. **Retirer les anciens prototypes** (tabletop, cards, paper) : moins de code et de fichiers mis en cache hors-ligne. Ils restent dans l'historique Git.
15. **Torches des tuiles de village non découvertes** : la flamme est visible avant que la tuile tombe. Ne l'allumer qu'à la découverte.
16. **Sauvegardes** : changer `SAVE_V` efface les parties en cours. Prévoir une migration de sauvegarde.
17. **Accessibilité** : vert et rouge sont utilisés pour gain/perte (daltonisme), tailles de texte réglables, bouton « Lire à voix haute » pour les narrations.
18. **Audio** : seulement des sons synthétisés. Ajouter musiques d'ambiance (village, combat, nuit) et cloche enregistrée.
19. **Application native** (Capacitor) pour les stores : l'écran reste allumé, vibrations plus fiables, pas de barre du navigateur.
20. **Langues** : tous les textes sont en français dans le code. Les extraire si une version anglaise est envisagée.
