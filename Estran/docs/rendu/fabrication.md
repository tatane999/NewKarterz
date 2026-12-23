# Le nouveau rendu dans tout le jeu — fabriquer et modifier

Le rendu de la tranche « La Lame de Fond » sert maintenant à tout le chapitre 1. Le moteur (Three.js), les règles, l'histoire et la sauvegarde n'ont pas changé.

## Personnages (40)

- Modèles : `tools/perso/` (Blender en module Python), sorties `assets/pieces.json` et `pieces.b64.json` ou `.bin`. Chaque personnage est assemblé en jeu : corps, tenue, tête, coiffure, accessoires.
- `src/chars/character.js` : animation, course, regard, cheveux à ressorts. `matieres.js` : ombrage. `kit.js` : maillots et tenues de ville.
- `src/slice/visage.js` : visage dessiné par le calcul (yeux, sourcils, bouche, rougeur, sueur, larmes), partagé avec la tranche.
- `src/chars/emotions.js` : ce que chacun ressent. Une situation s'écrit `!but`, `!duel`, `!perdu`… et `ressent(def, …)` choisit l'expression selon le caractère. Ordre : ordre de scène, réaction, humeur, course, fatigue.
- Portraits de l'album : `D=dossier node test/vignettes.mjs [noms]`, à copier dans `assets/vignettes/`.

## Lieux (port, Criée, grève, Digues, stade de légende)

`PY=python D=dossier tools/decor/fais.sh port 2048 14`, puis `L=stade … criee|greve|legende|digues 2048 12`. Cinq à dix minutes chacun.

1. `plan.mjs` relève le plan du jeu : les collisions et les parcours restent identiques.
2. `lieu_port.py`, `lieu_stade.py` et `jeu.py` construisent les pièces détaillées. `matieres.py` peint les textures (`tex.webp`, `sols.webp`).
3. `cuit.py` calcule la lumière (Cycles) : ciel, rebonds, ombres du soleil par ambiance, réverbères et vitrines pour la nuit.
4. `exporte.py` puis `allege.mjs` écrivent `assets/lieux/<nom>.json` et ses images, avec une version légère pour le lointain et les reflets.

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
- Coût d'image : pilotes `cout` (port, `"p=recrues&niv=8"`) et `coutmatch` (`"m=goelands&niv=12"`).
