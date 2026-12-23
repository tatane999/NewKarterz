# Tranche verticale « La Lame de Fond » — rapport

23 décembre 2026. Branche `claude/keen-wright-3d33il`. Point de retour avant travaux : commit `5ac340b`.

## Ce qui a été fait

La tranche se joue seule, depuis l'écran titre du jeu (bouton « La Lame de Fond »). Un robot qui ne lit pas et court droit au but met 1 min 10 à 1 min 17, sans compter l'ouverture. En lisant les répliques et en parlant aux trois habitants, deux à trois minutes sont vraisemblables, mais je n'ai chronométré aucune vraie personne.

1. **Ouverture** : le port vu du large, la caméra descend jusqu'à Malo.
2. **Exploration** : 40 m de quai, ballon au pied, trois habitants à qui parler (Nolwenn, Gildas, Perig).
3. **Dialogue** avec Ysée : champ et contrechamp, visages animés.
4. **Face-à-face** : lire les appuis d'Ysée et choisir gauche, petit pont ou droite. Une erreur se rejoue.
5. **Brise-Lames** : la technique d'Ysée arrête le tir.
6. **Lame de Fond** : la technique de Malo, en huit temps.
7. **Fin** : dialogue, résultat, revoir ou rejouer.

Le jeu existant n'est pas modifié : quatre fichiers seulement changent hors de `src/slice/` (page d'accueil, porte d'entrée, construction, atelier d'essai). La tranche n'écrit rien dans la sauvegarde.

## Avant / après

- `avant-apres-personnages.jpg` : mêmes cadrages.
- `avant-apres-port.jpg` : le port a été reconstruit, les vues sont donc équivalentes et non superposables.
- `avant-apres-technique.jpg` : la technique du jeu actuel et la Lame de Fond.

## Mesures

Faites ici avec Chromium, sans carte graphique (`node test/tranche_perf.mjs`).

| Moment | Calcul par image (médiane / 95 %) | Appels de dessin | Triangles au plus | Avant allègement |
|---|---|---|---|---|
| Exploration | 0,3 / 1,0 ms | 118 | 0,70 M | 2,00 M |
| Dialogue | 0,1 / 0,5 ms | 82 | 0,85 M | 2,11 M |
| Écran partagé | 0,2 / 2,6 ms | 165 | 1,20 M | 3,25 M |
| Dribble | 0,3 / 0,7 ms | 95 | 0,97 M | 2,12 M |
| Montée de l'eau | 0,1 / 0,7 ms | 128 | 0,87 M | 2,09 M |
| Lame dressée | 0,2 / 0,5 ms | 146 | 0,89 M | 2,01 M |
| Vol du ballon | 0,4 / 0,8 ms | 146 | 0,66 M | 1,50 M |
| Éclatement du mur | 0,1 / 0,4 ms | 239 | 0,93 M | 2,17 M |
| Dissipation | 0,3 / 1,2 ms | 153 | 0,84 M | 2,07 M |

Triangles comptés toutes passes comprises : image, contours, ombres, reflet dans la mer.

Chaque personnage a trois finesses, celles du jeu ; la plus légère sert au lointain, aux ombres et aux reflets. L'allègement (`tools/slice/allege.mjs`) donne au port une version à 27 % pour le reflet. Le port est aussi découpé en carrés de 9 m : ceux qui sont hors champ ne sont pas dessinés. À instants identiques, l'écart est de 0,4 % des pixels au plus. En échange, il y a plus d'appels de dessin.

Téléchargement propre à la tranche : environ 8 Mo, plus les personnages déjà chargés par le jeu. Mémoire JavaScript : 97 à 157 Mo selon le moment (relevé brut, avant nettoyage automatique). Relevé du 23/12 au soir avec les personnages du jeu : de 0,58 à 1,35 million de triangles, 86 à 243 appels, soit autant ou moins qu'avant, sauf l'écran partagé (1,35 au lieu de 1,20 million).

**Non mesuré : la fluidité sur l'iPhone 14 Plus.** Le calcul laisse de la marge sur les 16,7 ms d'une image à 60 par seconde, mais le coût du dessin dépend de la puce graphique et ne peut pas être mesuré ici. La netteté baisse seule si le téléphone ralentit pendant l'exploration. Trois appuis sur le titre « Estran » affichent le compteur d'images.

## Vérifications

| Contrôle | Résultat |
|---|---|
| Tranche entière au doigt, sans faute | passe |
| Tranche entière au doigt, deux erreurs volontaires | passe |
| Jeu existant au doigt | passe |
| Tests unitaires | 38 sur 38 |
| Page publiée : titre → tranche → retour, sauvegarde identique | passe |
| Horloge réelle (sans avance pas à pas) | aucune erreur |

## Notes

Notes que je donne à mon propre travail, face aux références citées (10 = leur niveau). Elles n'engagent que ces observations.

| Critère | Note | Ce que j'observe |
|---|---|---|
| Personnages | 7,5 | Silhouettes et visages solides, même en très gros plan. Les mains restent simples, les plis ne bougent pas. |
| Rendu anime | 8 | Ombres propres, contours stables, cheveux réussis. Le nez disparaît parfois de face. |
| Port | 8 | Riche, chaleureux, sans répétition visible. Le sol du quai reste un peu nu au milieu. |
| Mer | 7,5 | Belle couleur, reflets et écume. Peu de vagues dans le bassin. |
| Ciel et lumière | 8 | Cumulus et lumière d'été convaincants. |
| Animation | 6,5 | Course et tirs crédibles (capture de mouvement). Les gestes posés à la main sont plus raides. |
| Mise en scène | 8 | Plans variés, sujets lisibles dans un cadre étroit. |
| Technique spéciale | 8,5 | Le meilleur moment : vague, tunnel d'eau, éclatement, retour de la lumière. |
| Interface | 7,5 | Identité nette, lisible au pouce. Pas encore étendue au reste du jeu. |
| Performances | non noté | À mesurer sur le téléphone. |

## Limites connues

- Les vêtements ont des plis sculptés, **pas** de simulation de tissu. Seuls les cheveux et l'ourlet bougent par le calcul.
- Il n'y a que trois habitants (Nolwenn, Lanig, Perig).
- Depuis le 23/12 au soir, Malo, Ysée et les habitants sont les personnages du jeu (`src/slice/acteur.js`). Les captures plus anciennes de ce dossier montrent les premiers modèles.
- Le duel se joue contre une seule adversaire, dans un seul lieu.
- Les voix sont des sons brefs, pas du doublage.
- Une seule heure du jour.
- La tranche est à part. Depuis le 23/12, le chapitre 1 utilise le même rendu : voir `docs/rendu/`.
- Les images de référence annoncées dans la demande n'ont pas été reçues. Les captures « avant » viennent du jeu lui-même.

## Provenance

Aucun achat, aucune ressource 3D ou image téléchargée. Modèles, matières, lumière et ciel sont produits par les scripts de `tools/slice/` avec Blender. Animations en partie issues de la base Carnegie Mellon, polices SIL OFL, Three.js MIT, meshoptimizer MIT (outil de fabrication, absent du jeu) : voir `CREDITS.md`.

## Suite proposée

1. Jouer la tranche sur l'iPhone avec le compteur affiché, et noter ce qui gêne.
2. Une fois validée : passer Rozenn, Erwan et l'équipe au nouveau rendu, puis le port du chapitre 1.
3. Ensuite seulement : le match à onze, qui demande des modèles allégés.
