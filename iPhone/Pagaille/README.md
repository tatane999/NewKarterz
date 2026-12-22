# PAGAILLE ! Les îles volantes

Jeu d'action cartoon en 3D pour iPhone (navigateur, au pouce). Quatre héros, quatre îles, un boss géant par île, puis mode infini.
Tout est fabriqué par le code : modèles, animations, musique et bruitages. Aucun compte, aucun serveur ; la sauvegarde reste sur l'appareil.

## Jouer
- Glisser le pouce : courir. L'attaque est automatique.
- Toucher avec un 2e doigt ou le bouton botte : sprint (invincible).
- Bouton de l'arme : super pouvoir quand l'anneau est plein.
- Clavier : flèches ou ZQSD, Espace (sprint), E (super pouvoir), P (pause). Manette acceptée.

En local : `python3 -m http.server` dans ce dossier, puis ouvrir `index.html` (les modules JS ne se chargent pas en `file://`).

## Fichiers
- `index.html`, `css/`, `fonts/`, `lib/` (Three.js r170) : la page.
- `js/main.js` boucle et commandes · `game.js` règles · `boss.js` boss · `data.js` héros, pouvoirs, monstres, îles
- `js/world.js` îles et décor · `gfx.js` rendu toon, ombres, effets d'écran · `anim.js` animations · `fx.js` particules · `audio.js` son · `ui.js` interface
- `js/models.js` est généré : `node tools/build_models.mjs` (sources dans `tools/persos.mjs` et `tools/decor.mjs`).

## Tests
- `node tools/essai.mjs 'index.html?dpr=1&q=2' <préfixe> 390 844 <script.mjs>` ouvre le jeu dans Chromium et lance un script `(page, shot)`.
- `tools/robot.js` : joueurs automatiques `bot` et `botMaladroit` pour jauger la difficulté.
- Paramètres d'URL : `dpr` (netteté), `q` (0 rapide, 1 beau, 2 superbe).

## Licences
Three.js et meshoptimizer : MIT (voir `lib/` et `tools/`). Polices Lilita One et Nunito : SIL Open Font License.
