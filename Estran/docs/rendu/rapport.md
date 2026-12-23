# Passage du chapitre 1 au nouveau rendu — rapport du 23/12

## Ce qui a changé

| Partie | Avant | Maintenant |
|---|---|---|
| Personnages | corps simples, visage plaqué | 40 personnages remodelés : têtes, coiffures à ressorts, tenues, chaussures, portraits d'album |
| Visages | quelques poses fixes | expressions selon la situation (duel, but, arrêt, défaite, fatigue, dialogue) et selon le caractère |
| Course | un seul cycle | foulée réglée sur la vitesse, appuis, inclinaison, départs, arrêts, conduite de balle |
| Port | volumes simples | pièces détaillées, textures peintes, lumière précalculée de jour, de soir et de nuit |
| Terrains | décors simples | Criée, grève, stade de légende et Digues refaits de la même façon |
| Marée basse | sol uni | chenaux, flaques qui reflètent le ciel, herbiers, roches |
| Techniques | formes de base | accessoires taillés et texturés ; goéland, baleine, crabe et serpent remodelés |
| Objets à ramasser | formes lumineuses | bouteille à message, ballon, navette, pot, algue, verre poli |

Le moteur, les règles des matchs, l'histoire et le format de sauvegarde sont identiques.

![Avant et après](avant-apres.jpg)

## Vérifications du 23/12

| Contrôle | Résultat |
|---|---|
| Tests unitaires | 38 sur 38 |
| Chapitre 1 joué par un robot, en trois morceaux, du titre à la fin | aucun blocage, aucune erreur |
| Version publiée au doigt : titre, prologue, port, dialogue | aucune erreur, aucun fichier manquant |
| Marcher, « Parler », remarcher, album | tout passe |
| Partie enregistrée avec l'ancienne version (étapes « recrues » et « digues ») | reprise sans différence |
| Tranche « La Lame de Fond » au doigt, avec 0 puis 2 erreurs | tout passe |
| Mémoire : port, match, port, quatre fois | stable |

Coût d'une image, toutes passes comprises :

| Lieu | Appels d'affichage | Triangles |
|---|---|---|
| Port, selon l'endroit | 102 à 200 | 276 000 à 823 000 |
| Match à onze | 174 à 206 | 443 000 à 1 149 000 (gros plan d'un but) |

Premier lancement d'une technique (calcul du processeur, sur la machine de test) : l'Enclume Ardente passe de 458 à 3 ms et le Goéland de 373 à 9 ms, car les techniques des deux équipes sont maintenant préparées pendant le chargement du match.

## Vers l'illustration visée (soir du 23/12)

Référence donnée par Antoine : une illustration d'animation, un dribbleur lancé vers la caméra devant une baie au soleil bas.

| Dans l'illustration | Dans le jeu maintenant | Écart restant |
|---|---|---|
| Course penchée, cri, bras lancés | buste couché, menton rentré devant le col, épaule haute, cri, sueur | poses calculées, moins libres qu'un dessin |
| Grosse chevelure en mèches | coiffures refaites en grandes masses, reflets peints, mèche claire entre les yeux | contours un peu plus mécaniques qu'au pinceau |
| Regard en biais, sourcils épais, cri, sueur | paupière et sourcil suivent la colère, nez avec arête et ombre, ombre du menton sur le cou | |
| Maillot et short amples, grands plis francs | tissu qui flotte et se soulève avec la jambe, plis en triangle, col en V, poings dessinés | plis moins variés que dessinés à la main |
| Baie, collines, voiliers, soleil bas | baie, phare et reflet du soleil visibles au ras du sol | collines plus simples, village moins détaillé |
| Cumulus blancs à ventre lavande | nuages éclairés par grandes masses | |
| Herbe dorée, brins qui volent | herbe dorée au loin, brins et terre au tacle | touffes plus régulières au premier plan |
| Tribune à l'ombre, public dessiné | tribune couverte, public à l'ombre | public en silhouettes planes |

## Note, sur 10

| Critère | Note | Pourquoi |
|---|---|---|
| Personnages et visages | 9 | 37 visages reconnaissables, expressions fortes, tissu vivant ; de très près, certains bords restent un peu durs |
| Animation | 7,5 | course et conduite de balle crédibles ; certains enchaînements de duel sont secs |
| Lieux et lumière | 8,5 | riches et cohérents ; le grand mur de la digue reste nu |
| Techniques | 8 | créatures et accessoires sculptés ; le public disparaît sur certains plans |
| Fluidité sur téléphone | non notée | pas mesurable ici |

## Provisoire ou non vérifié

- **Fluidité sur iPhone** : non mesurée. Ici, l'image est calculée sans carte graphique. Trois appuis sur le titre « Estran » affichent le compteur d'images.
- **Marais** : ce lieu est hors du chapitre jouable et garde son ancien décor.
- **Public des tribunes** : silhouettes planes animées, détaillées de loin seulement.
- **Voix** : aucune, comme avant.

## Origine des ressources

Modèles, textures et décors sont fabriqués par les scripts du dépôt. Une partie des mouvements vient de la base de capture de l'université Carnegie Mellon ; les instruments, les polices et le moteur 3D sont sous licence libre. Détail dans `CREDITS.md`. Aucun achat.
