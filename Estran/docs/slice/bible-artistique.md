# Estran — bible artistique

Établie sur la tranche « La Lame de Fond ». Elle sert de règle pour refaire le reste du jeu : si une image s'en écarte, c'est l'image qu'on corrige.

## L'intention

Un dessin animé de vacances au bord de la mer : chaud, net, coloré, jamais photoréaliste. Le port est lumineux et accueillant ; la technique spéciale le plonge dans un bleu profond, puis la lumière revient. Ce contraste fait le spectacle, pas l'accumulation d'effets.

Ce qui est à nous et ne change pas : les noms, les visages, les maillots, le granit breton, la mer qui recule et qui revient.

## Couleurs

| Rôle | Couleur | Emploi |
|---|---|---|
| Marine | `#132250` | textes, contours d'interface, maillot de Malo |
| Nuit | `#0b1433` | bandes de cinéma, fond de chargement |
| Écume | `#fbf6e8` | panneaux, blanc du jeu (jamais `#ffffff` pur) |
| Ciré | `#ffc81f` | action principale, bas du maillot de Malo |
| Bouée | `#e8412c` | alerte, brassard, choix de gauche |
| Mer | `#1fa9c9` | eau, techniques de Malo |
| Orange de digue | liseré d'Ysée | techniques et effets d'Ysée |

Soleil `#fff3da`, ombres bleu-violet. Une ombre n'est jamais grise ni noire. Un seul personnage porte le jaune à l'écran : l'œil doit trouver Malo sans chercher.

## Personnages

- **Proportions** : environ 6,5 têtes. Yeux au milieu du visage, front court et couvert par la frange (remarque d'Antoine), cou court dans le col.
- **Silhouette d'abord** : on doit reconnaître chacun en noir. Malo : épis courts et col large. Ysée : cheveux longs et droits, col montant. Gildas : bonnet et bottes. Nolwenn : foulard et tablier. Perig : vareuse.
- **Visage** : dessiné par calcul à chaque pixel (yeux, sourcils, bouche), donc net en très gros plan. L'ombre du visage est contrôlée : une forme simple, jamais de tache.
- **Peau** : deux tons et une chaleur à la limite de l'ombre. Aucune brillance.
- **Cheveux** : mèches modelées, reflet en bandeau, mouvement à ressorts.
- **Tissu** : plis sculptés aux coudes, à la taille, aux genoux ; coutures et numéros peints.
- **Contour** : coloré selon la matière (brun sur la peau, marine sur le tissu), épaisseur stable à l'écran.
- **Lumière d'appoint** : intensité ≤ 0,3 sur la peau. Au-delà, le visage devient blanc.

## Port

- Matières peintes à la main par script (12 couches) : pierre, ardoise, enduit, bois, dalles. Pas de photo.
- Lumière précalculée pour les rebonds, soleil et ombres en direct.
- Pas de répétition visible : chaque façade a ses teintes, ses volets, son commerce. Vitrines avec un intérieur en profondeur.
- Toujours quelque chose qui bouge : fanions, bateaux, mouettes, feuillage, eau, habitants.

## Eau et effets

- L'eau est dessinée : aplats, lignes d'écume, trois tons. Aucune transparence laiteuse.
- Un effet a une forme avant d'avoir une lumière : crête, goutte, éclat, anneau. Pas de boule floue seule.
- Quand le ciel s'assombrit, les effets s'éclaircissent d'autant.
- Image d'impact en deux tons : deux ou trois images au plus, une fois par temps fort.

## Technique spéciale : les huit temps

1. **Annonce** : gros plan, yeux fermés, le son baisse.
2. **Préparation** : l'eau couvre le sol, les appuis se posent.
3. **Montée** : l'eau s'enroule, le ballon quitte le sol.
4. **Déclenchement** : la vague se dresse, le titre s'écrit.
5. **Frappe** : image à deux tons, puis le ballon part.
6. **Impact** : ralenti, choc, éclatement du mur.
7. **Dissipation** : la mer redescend, pluie fine, arc-en-ciel.
8. **Retour** : la caméra revient à hauteur des joueurs, sans coupure brutale.

Durée : 12 à 16 s, passable. Une technique raconte la personnalité de son auteur : Malo laisse venir la mer, Ysée construit un mur.

## Caméra (téléphone tenu droit)

Le cadre est très étroit (environ ±10° en largeur). Trois règles en découlent :

- aligner les sujets presque dans l'axe de la caméra, l'un derrière l'autre ;
- viser l'os de la tête **pendant** l'animation, pas une position fixe ;
- garder le tiers bas libre pour l'interface et le pouce.

Exploration : champ 52°, épaule haute. Dialogue : 24 à 36°, flou léger derrière. Duel : 46 à 54°, l'adversaire entier et lisible.

## Interface

- Formes de pavillons et de fanions, coins coupés. Pas de carte arrondie, pas d'ombre portée floue.
- Titres en Dela Gothic One, textes en Barlow Condensed 600 à 800.
- Cibles tactiles d'au moins 44 px. Une seule action jaune à la fois.
- Aucun texte sur un visage.

## Liste de refus

Primitive visible, métal sur la peau, ombre sale, texte générique, effet flou sans forme, foule de clones, personnage immobile, plan vide.
