# Le nouveau rendu dans tout le jeu — fabriquer et modifier

Le rendu de la tranche « La Lame de Fond » sert maintenant à tout le chapitre 1. Le moteur (Three.js), les règles, l'histoire et la sauvegarde n'ont pas changé.

## Personnages (40)

- Modèles : `tools/perso/` (Blender en module Python), sorties `assets/pieces.json` et `pieces.b64.json` ou `.bin`. Chaque personnage est assemblé en jeu : corps, tenue, tête, coiffure, accessoires.
- `src/chars/character.js` : animation, course, regard, cheveux à ressorts. `matieres.js` : ombrage. `kit.js` : maillots et tenues de ville.
- `src/slice/visage.js` : expressions communes ; le visage lui-même est dessiné par `src/chars/figure.js`. La tranche utilise les mêmes personnages (`src/slice/acteur.js`).
- `src/chars/emotions.js` : ce que chacun ressent. Une situation s'écrit `!but`, `!duel`, `!perdu`… et `ressent(def, …)` choisit l'expression selon le caractère. Ordre : ordre de scène, réaction, humeur, course, fatigue.
- `src/chars/coupes.js` : les 19 coiffures (`S`) et les 9 franges (`FR`), écrites en masses fondues : une calotte lisse (`calotte(volume(…), lisiere(…))`), de grandes griffes (`g`) et des nappes (`m`). `lisiere` fixe la hauteur du front (13 à 21°, front court voulu par Antoine), `racines` la dentelle, `sousFrange` les pointes sombres dessous. `coiffures.js` garde les outils. Toujours regarder l'arrière : c'est la vue la plus fréquente en jeu.
- `src/data/figures.js` : le visage de chacun (tête, yeux, sourcils, nez, bouche, marques), dessiné par `src/chars/figure.js`. Après un changement de `t` : `tools/perso/visages.sh`, `emballe.py`, `assemble.mjs`. `tools/perso/ferme.py` vérifie qu'aucune tête n'a de trou (tout doit être à `2/0`). Quand quelqu'un se fâche (`uFronce`), la paupière coupe l'œil en biais et le sourcil descend.
- `matieres.js` : `forme()` retouche la silhouette. Le bas du maillot flotte et se soulève avec chaque cuisse (`uCui` : angle des cuisses et hauteur du short), le short s'évase puis se pose sur la cuisse quand la jambe est haute, la chemise se plaque sous une veste (`uHem.w`). `ourlet()` règle qui passe devant quand deux tissus se touchent. Plis peints : `tools/perso/plis.py` ; `Ls` rapproche la lumière du spectateur pour que le visage ne tombe jamais entièrement dans l'ombre.
- Duels : `fonce` (`src/match/gestes.js`) couche le buste et rentre la tête ; `!perce` choisit le cri de celui qui passe.
- Corps et tenues : `tools/perso/corps.sh`, `habits.sh`, puis `emballe.py` et `assemble.mjs`.
- Portraits de l'album : `D=dossier node test/vignettes.mjs [noms]`, à copier dans `assets/vignettes/`.

## Lieux (port, Criée, grève, Digues, stade de légende)

`PY=python D=dossier tools/decor/fais.sh port 2048 14`, puis `L=stade … criee|greve|legende|digues 2048 12`. Cinq à dix minutes chacun.

1. `plan.mjs` relève le plan du jeu : les collisions et les parcours restent identiques.
2. `lieu_port.py`, `lieu_stade.py` et `jeu.py` construisent les pièces détaillées. `matieres.py` peint les textures (`tex.webp`, `sols.webp`).
3. `cuit.py` calcule la lumière (Cycles) : ciel, rebonds, ombres du soleil par ambiance, réverbères et vitrines pour la nuit.
4. `exporte.py` puis `allege.mjs` écrivent `assets/lieux/<nom>.json` et ses images, avec une version légère pour le lointain et les reflets.

5. Nuages : `python tools/decor/nuages.py assets/ciel2.webp` (rouge et vert : relief, bleu : crête, alpha : nuage). `teinteNuage()` (`sky.js`) les éclaire par grandes masses, puis par bourgeons ; `merNuages()` s'en sert aussi.

Horizon relevé : `G.uPente` fait monter doucement tout ce qui est à plus de 78 m (mer, collines, bateaux, ciel) pour que la baie se voie caméra au ras du sol. `makeStadium` la règle (Criée .11, grève .05), `makePort` la remet à zéro. Tout nouvel objet lointain doit appeler `montee()` dans son ombrage.

Ambiances (`MOODS`) : `sun` dit d'où vient la lumière, `astre` où l'on voit le soleil ; les deux peuvent différer.

En jeu : `src/world/decor.js` (affichage), `port.js`, `stadium.js`, `src/gfx/sky.js` (ciel, mer, nuages).

## Techniques et objets

- `src/gfx/sculpte.js` : `sculpte()` taille, use et éclaire un volume ; `matiere()` y projette une texture peinte du port ; `loft()` balaie une forme ronde.
  Dans une technique : `c.prop(geo, { sc: { id, tailles, … }, mat: ['bois', échelle, force] })`.
- Créatures : `src/gfx/fx.js`. Le goéland a de vraies plumes (`plume()`).
- Objets à ramasser : `src/world/trouvailles.js`.

## Regarder

`node build.mjs --dev`, puis :

- `node test/studio.mjs image.png "p=malo,ysee&faces=rire,fache" 900 700` : personnages ; `obj=1` : objets à ramasser.
- `node test/studio.mjs image.png "c=menhir&a=titouan&cols=3&ts=1.2,2.4,3.3&w=380&h=560" 1140 560` : une technique à des instants précis.
- `S=dossier test/voir.sh nom "requête" pilote [colonnes] [largeur]` : planche d'une scène jouée. Pilotes utiles : `vuematch`, `fetes`, `match3`, `tuto`, `epreuve`, `film`, `dial`, `album`, `conduite`.
- `node test/studio.mjs image.png "z=1&stade=criee" 1672 941` : scène témoin (`src/dev/cible.js`), à comparer à l'illustration visée. `mood=`, `cam=`, `fov=`, `qui=` la règlent ; `tetes=a,b&tour=180` montre des têtes sous tous les angles.
- Coût d'image : pilotes `cout` (port, `"p=recrues&niv=8"`) et `coutmatch` (`"m=goelands&niv=12"`).

## Dessin des personnages : ce qui les rapproche de l'illustration visée (23/12)

- Contour de peau brun très sombre (`OFS` dans `matieres.js`), sourcils presque noirs qui descendent et s'épaississent avec la colère (`figure.js`).
- Ombre de peau brune sur les teints hâlés, pêche sur les teints pâles (`pale`). La tranche remplace ce passage : `test/ombre.test.js` prévient s'il change.
- La naissance des cheveux est en dents de scie (`lisiere` dans `coupes.js`), jamais une ligne droite. La crinière de Malo déborde du visage de face aussi.
- Bout de chaussure rond et haut (`forme()`).
- Après toute retouche du visage, des cheveux ou de la peau : refaire les portraits (`node test/vignettes.mjs`).
