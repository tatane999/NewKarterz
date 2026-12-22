# Estran, chapitre 2 « Eau-mère » : les marais salants

Suite directe du chapitre 1 (conception générale : `2026-12-22-estran-design.md`). Antoine demande un travail sans interruption :
les choix ci-dessous sont ceux du constructeur, corrigeables à tout moment.

## Ce que ce chapitre apporte
- **Une vraie conséquence.** La mer recule quand les Bernicles gagnent. Un marais salant sans mer meurt. À Kerhalen, on les déteste.
- **Un deuxième lieu qui ne ressemble pas au premier.** Port : pierre, couleurs vives, hauteur. Marais : plat, blanc, miroirs d'eau,
  salicorne rouge, lavande de mer, toits de chaume, salorge noire, moulin. L'eau passe du bleu au rose.
- **Un geste de jeu propre au lieu** : conduire l'eau de bassin en bassin en levant et baissant des trappes.
- **Une réponse, et une question de plus** : à qui était le maillot numéro douze.

## Histoire
| Étape | Lieu | Ce qui se passe |
|---|---|---|
| `route` | port | Rozenn : le 3e tour est à Kerhalen, ils ne répondent pas aux lettres. La route noyée y mène. |
| `kerhalen` | marais | Arrivée. Bassins craquelés, volets fermés. Enora, capitaine des Sauniers : « Un marais sans mer, c'est un parking. » Elle refuse de jouer. |
| `trappes` | marais | Goulven, le plus vieux paludier, montre le chemin de l'eau. Le peu qui reste dans la vasière peut remplir un œillet, si on sait la conduire. |
| `nuit` | marais, nuit | Nour a suivi l'étier : il est barré par une vanne de la Compagnie, la numéro douze. Match à cinq contre l'Équipe de Nuit. Ysée est là. À deux, ils tournent la roue. |
| `aube` | marais, aube | Les œillets se remplissent un à un. Nour apprend le Miroir. Enora : « Maintenant, on peut se permettre de perdre. » |
| `sauniers` | marais | Coupe, 3e tour, à onze, au stade du Mulon. |
| `festnoz` | marais, soir | La mer recule encore, le marais tient. Au large, des troncs noirs. On danse. Dans la salorge, une caisse de 1986 et une photo : deux frères. Le grand porte le douze. Le petit s'appelle Armand Vauquelin. |
| `fin2` | libre | Recrues, revanches. La suite : la Forêt noyée. |

Vérité posée ici, à tenir ensuite : le douze est Tino Vauquelin, remplaçant en 1986, emporté par la mer (c'est « Le Passager » de l'épave).
Son petit frère Armand a bâti les digues pour que cela n'arrive plus à personne. Ysée l'ignorait.

## Joueurs, équipes, techniques
- 12 recrues : Enora, Goulven, Lénaïg, Ewen, Fañch, Nolwenn, Kenza, Mathurin, Oriane, Bastien, Maïwenn, Cassard.
- Équipes : Sauniers (11), Équipe de Nuit (5) ; défis : les Échassiers, les Gabelous, le Fest-Noz.
- Cinq techniques, chacune avec sa cinématique : Fleur de Sel (tir, terre), Mulon (défense, terre), Miroir des Œillets (dribble, vent),
  Échasse Blanche (tir, bois, au-dessus de tout le monde), Gabelle (arrêt, feu : le ballon est pesé, puis saisi).

## Technique
- Plusieurs zones : `src/world/zones.js` fabrique et garde les mondes ; chaque personne, objet, lieu, passant porte sa zone (`z`, port par défaut) ;
  une étape a sa zone. Hors de la bonne zone, l'objectif indique le passage.
- Sauvegarde compatible : `zone` ajouté, `port` par défaut ; une partie finie au chapitre 1 reprend à `route`.
- Carte de l'Estran dans l'album : zones ouvertes, zones devinées ; toucher une zone ouverte y mène.
- Reflets : vraie image renversée du décor dans les bassins, à petite taille, coupée si le téléphone peine.

## Contrôles
Robot du chapitre étendu, accès de chaque étape, au doigt, équilibre des matchs, taille et coût d'affichage (même budget que le port).
