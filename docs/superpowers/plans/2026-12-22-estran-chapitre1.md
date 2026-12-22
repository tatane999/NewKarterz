# Estran — plan de la première livraison

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (exécution directe dans la session).

**Goal :** le début du chapitre 1 d'Estran, jouable au doigt sur iPhone 14 Plus par un lien, cinématiques épiques comprises.

**Architecture :** jeu web Three.js (WebGL2) construit par esbuild. Les ressources (corps, animations, décor, musique) sont
fabriquées par des scripts Python/Blender versionnés. La simulation de match est du JavaScript pur, sans rendu, testée dans Node.

**Tech Stack :** three (npm), esbuild, Playwright ; Blender 5.3 (`bpy`), numpy, scikit-image ; FluidSynth + FluidR3 ; CMU mocap.

**Spec :** `docs/superpowers/specs/2026-12-22-estran-design.md`

## Global Constraints
- iPhone 14 Plus : 926×428 pt, encoche, Safari, paysage ; en portrait l'image est tournée de 90° par le jeu.
- 60 i/s visés ; résolution adaptative (DPR 1 → 2).
- Textes en français. Aucun nom, personnage ou technique d'Inazuma Eleven.
- Éléments : Vent > Terre > Feu > Bois > Vent. Techniques : 5 paliers gagnés à l'usage.
- Pas de chargement externe : tout est dans les fichiers de l'artefact. Audio en MP3, images en PNG/WebP.
- Sauvegarde : stockage local, doublé par la base de l'artefact quand elle existe ; le jeu marche sans.

## Review Focus
1. Appel, verrouillage ou changement d'appli en plein match → pause, le son se coupe puis reprend.
2. Stockage local indisponible ou sauvegarde abîmée → le jeu démarre quand même, sans écran noir.
3. Double appui pendant un duel ou une cinématique → un seul choix pris en compte.
4. Équipe à moins de 11 joueurs valides ou gardien absent → composition complétée automatiquement.
5. Rotation du téléphone en plein geste → le tracé en cours est annulé, pas de course vers un point absurde.

## Fichiers (`Estran/`)
| Fichier | Rôle |
|---|---|
| `tools/mocap.py` | BVH CMU → clips compressés sur notre squelette |
| `tools/body.py` | corps, tête, mains, chaussures (Blender), poids de peau |
| `tools/port.py` | décor du port et du stade (Blender), occlusion cuite |
| `tools/music.py`, `tools/sfx.py` | musique (MIDI → MP3), bruitages |
| `src/gfx/*` | rendu, matériaux animés, contours, ciel, mer, post-traitement, effets |
| `src/chars/*` | assemblage d'un joueur : corps, visage, cheveux, tenue, animation |
| `src/cine/*` | réalisateur (caméra, plans, incrustations) + une fonction par technique |
| `src/match/sim.js` | règles, IA, duels, tirs : **aucune dépendance au rendu** |
| `src/match/view.js`, `hud.js` | affichage et commandes tactiles du match |
| `src/world/*` | port explorable, habitants, collisions, marée |
| `src/ui/*` | album, équipe, dialogues, menus |
| `src/data/*` | joueurs, techniques, équipes, histoire |
| `src/save.js`, `src/audio.js`, `src/main.js` | sauvegarde, son, enchaînement des écrans |
| `test/*.test.js`, `test/shot.mjs` | tests Node, captures automatiques |

## Tâches
### 1. Socle et animations
- [ ] `tools/mocap.py` : `clips.json` + `clips.bin` ; clips `idle, run, sprint, kick, volley, flip, spin, dive, slide, fall, getup, joy…`
      sur 21 os ; boucles raccordées ; vérif : planche d'images d'un bonhomme bâton par clip.
### 2. Personnage
- [ ] `tools/body.py` → `body.json/bin` (parties : peau, maillot, short, bas, chaussures, tête) ; poids lisses.
- [ ] `makeCharacter(def) → {root, play(name,opts), update(dt), face(expr)}` ; 16 coupes, 8 expressions, tenues avec numéro.
- [ ] Vérif : planche de 12 joueurs reconnaissables à leur silhouette ; aucune déformation cassée en course et en frappe.
### 3. Rendu
- [ ] Matériau animé (2 tons, liseré, reflets des cheveux), contours, ombres, bloom, images d'impact, lignes de vitesse.
### 4. Cinématiques
- [ ] `Director.play(fn, ctx) → Promise` ; plans, focales, ralentis, carton du nom de la technique.
- [ ] 16 techniques, chacune avec sa propre mise en scène ; prologue ; recul de la mer.
- [ ] Vérif : planche-contact de chaque technique, relue image par image.
### 5. Règles du match (TDD)
- [ ] Tests d'abord : `elementMult('vent','terre') === 1.25`, inverse `0.8` ; duel 2×2 (dribble bat tacle, force bat contact) ;
      puissance de tir qui baisse avec la distance ; palier de technique après N usages ; montée de niveau ; composition invalide
      complétée ; 200 matchs simulés sans blocage, score moyen entre 1 et 6 buts.
### 6. Match jouable
- [ ] Tracé des courses, passe, tir, tir de loin, enchaînement, contre, tactiques, temps mort, mi-temps, fin de match, XP.
### 7. Le port
- [ ] Décor, habitants, mer qui baisse selon l'avancement, caméra, manette tactile, collisions, interactions.
### 8. Histoire et recrutement
- [ ] Prologue → première victoire officielle → la mer recule ; ~30 recrues, défis 5 contre 5, quêtes.
### 9. Album, équipe, menus
- [ ] Titre, album de vignettes, composition, fiche joueur, techniques, réglages.
### 10. Musique et bruitages
- [ ] Titre, port, match, match décisif, technique, victoire, émotion ; bruitages.
### 11. Sauvegarde, performances, publication
- [ ] Tests de sauvegarde (absente, abîmée, ancienne) ; résolution adaptative ; parcours complet automatisé ; lien publié.
