# Fabriquer et modifier les ressources

Tout est produit par script : rien n'est acheté ni téléchargé tout fait. Python avec `numpy`, `scipy`, `scikit-image`, `Pillow` et `bpy` 5.x (Blender en module).

| Étape | Commande (dans `tools/slice/`) | Résultat dans `assets/slice/` |
|---|---|---|
| Personnages | ceux du jeu : voir `docs/rendu/fabrication.md` | rien : `a/pieces.*` et `a/plis.webp` du jeu |
| Matières du port | `python textures.py` | `port_tex.webp` |
| Port | `python port.py port.npz` puis `python cuisson.py port.npz 1024 10` | `port.json`, `port_lum.webp` |
| Feuillage, ciel, rochers | `feuilles.py`, `ciel.py`, `objets.py` | `veg.webp`, `ciel.webp`, `blocs.json` |
| Versions légères | `node tools/slice/allege.mjs` (depuis `Estran/`), **après** chaque port refait | ajoute `idr` au même fichier |

Modules : `tete.py` (visage), `corps.py` (corps et vêtements), `cheveux.py`, `geo.py` (briques du décor), `lib.py` (surfaces implicites, export).

## Code (`src/slice/`)

- `rendu.js` : image (ombres, halo, flou de profondeur, étalonnage). `acteur.js` : les personnages du jeu (`src/chars`) branchés sur la lumière, les ombres et la brume de la tranche. `visage.js` : expressions, communes aux deux.
- `port.js` : décor, eau, reflets. `effets.js` : ballon, ruban, vague, éclats, filet.
- `jeu.js` : horloge, caméra, exploration. `scenes.js` : la mise en scène, plan par plan. `habitants.js`, `ui.js`, `slice.css`.
- `src/acces.js` : bouton de l'écran titre ; le jeu et la tranche ne tournent jamais en même temps.

## Ajouter un personnage

1. Une entrée dans `DEFS` (`acteur.js`) : un joueur du jeu avec son maillot, ou une description d'habitant (tête, coiffure, habits de ville).
2. L'atelier : `slice.html?h=nom&mine=sourire`.

## Vérifier

- `node test/tranche_doigt.mjs dossier 0` et `… 2` : la partie entière au doigt, sans faute puis avec deux erreurs.
- `node test/tranche_perf.mjs` : calcul, appels de dessin et triangles de chaque moment.
- `node test/tranche.mjs dossier "de=tech&auto=1" "2,5,9"` : images à des instants précis.
- `node test/tranche_video.mjs dossier titre rencontre` : vidéo image par image.
- Trois appuis sur le titre « Estran » (ou `tranche.html?ips`) : compteur d’images par seconde, moyenne et pire image, sur le téléphone.
