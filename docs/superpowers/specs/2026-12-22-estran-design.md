# Estran — conception validée (22/12/2026)

## Intention
Un RPG de football jouable sur téléphone, dans l'esprit d'Inazuma Eleven : matchs à la Inazuma Eleven 3, rendu animé à la
Victory Road, longue histoire, monde qui s'ouvre, collection de joueurs. Univers, noms et techniques **originaux**.
Priorité ajoutée par Antoine : **cinématiques et animations de haute qualité, épiques, impressionnantes**.

## Cible
- iPhone 14 Plus (A15, 428×926 pt, encoche), Safari, **portrait** (demande d'Antoine), au doigt. Ouverture par un lien ; Android et PC en bonus.
- Caméra de match derrière l'équipe, vers le but adverse, comme dans Inazuma Eleven 3 (demande d'Antoine).
- 60 i/s visés en exploration et en match, résolution ajustée automatiquement.

## Univers
Il y a quarante ans, la mer a englouti la région de l'Estran le soir d'une finale jamais terminée. Elle recule à chaque
grande victoire de l'équipe : c'est ainsi que les zones se débloquent (port, marais salants, forêt noyée, ville engloutie, stade).

## Identité
Port breton : ciré jaune, rouge bouée, marinière, ardoise, bois flotté. Menus = album de vignettes de football :
recruter = coller une vignette. Musique originale : rock + accordéon / bombarde.

## Jeu
- **Match à 11** en temps réel : tracer les courses, toucher pour passer / tirer ; contact → duel à choix + technique ;
  tirs de loin, tirs enchaînés, contres, tactiques d'équipe ; mi-temps ; gardien ; PE (endurance) et PT (technique).
- **Éléments** : Vent > Terre > Feu > Bois > Vent ; bonus si technique et joueur ont le même élément.
- **Progression** : au tout début, **aucun joueur n'a de super-technique**. Le niveau rend un joueur prêt ; une scène de
  l'histoire (éveil, école, entraînement) la lui apprend. Chaque technique a 5 paliers gagnés à l'usage.
- **Recrutement** : défis, quêtes, rencontres ; **plus de 1000 joueurs à terme** (demande d'Antoine), forces et
  potentiels différents ; album rangé par zones et par pages, portraits à terme fabriqués par le jeu lui-même.
- **Histoire** : 10 chapitres d'environ 5 h à terme.

## Première livraison (ce plan)
Début du chapitre 1 : le port explorable, ~30 recrues, vrais matchs, niveaux, album, sauvegarde, cinématiques de
techniques et d'histoire.

## Non-buts de cette livraison
Chapitres suivants, multijoueur, voix enregistrées, application App Store.

## Échec même si « ça marche »
Menus génériques, visages interchangeables, techniques qui ne diffèrent que par la couleur, textes creux.

## Approches envisagées
1. **Web 3D par lien (choisie par Antoine)** : test immédiat sur iPhone, un seul code ; plafond graphique inférieur à Unreal.
2. Application Unreal : plafond plus haut ; exige le PC, un Mac pour iPhone, essais lents.

## Laissé au constructeur
Three.js, modélisation par script (Python/Blender), animations issues de la capture de mouvement libre de droits CMU
+ poses clés écrites à la main, musique composée par script et rendue avec une banque de sons libre.
