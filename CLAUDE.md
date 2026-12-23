# NewKarterz — notes de travail pour Claude

Jeu de karts arcade d'Antoine (tatane999). Version principale : **Windows, Unreal Engine 5.8, C++**.
L'ancienne version web (Three.js) sert de référence de gameplay ; elle n'est plus développée.

## Où sont les choses
- PC d'Antoine : `C:\Users\Antoine\Documents\NewKarterz_3D\` (seul dossier connecté)
  - `NewKarterzUE\` : ce dépôt (projet Unreal)
  - `Build\Windows\NewKarterz.exe` : dernière version empaquetée (raccourci sur le bureau)
  - `ue_import\` : sources glTF (karts, personnages, décor) ; `ue_import\joined\` = versions fusionnées importées dans UE
  - `pbr2k\` : textures Poly Haven 2K (CC0)
  - `tools\git\` : Git portable (MinGit + git-lfs), `tools\git\cmd\git.exe`
- Unreal : `C:\Program Files\Epic Games\UE_5.8\` ; MSVC Build Tools 2022 installés.

## Piloter le PC
- La passerelle principale est le serveur MCP de **Blender** (`execute_blender_code`) : Python avec `subprocess` pour lancer
  Build.bat, UnrealEditor(-Cmd).exe, RunUAT, git. Si Blender est fermé, l'ouvrir via computer-use (« Blender 5.3 »).
- Les appels Blender expirent vers 80 s : lancer les tâches longues avec `subprocess.Popen` et vérifier ensuite.
- `device_commit_files` met en cache par chemin de staging : toujours utiliser un **nouveau dossier** sous
  `/mnt/user-data/outputs/pN/` pour chaque envoi, sinon une ancienne version du fichier est écrite.
- Edge n'est accessible qu'en lecture (computer-use) ; utiliser le navigateur intégré pour le web interactif.

## Boucle de travail
1. Modifier le C++ (`Source/NewKarterz`) ou les scripts (`Scripts/*.py`).
2. Compiler : `Engine\Build\BatchFiles\Build.bat NewKarterzEditor Win64 Development -Project=...\NewKarterz.uproject -WaitMutex -NoHotReload`
   (fermer tout éditeur Unreal ouvert : Live Coding bloque la compilation).
3. Tester sans fenêtre de jeu interactive : `UnrealEditor.exe NewKarterz.uproject /Game/Maps/Race?track=N -game -windowed -nkauto -nkshots`
   → le joueur est piloté par l'IA, 5 captures dans `Saved\Screenshots\WindowsEditor\nk_tN_*.png`, journal dans `Saved\nkdbg.txt`, puis le jeu quitte.
4. Scripts éditeur (import, matériaux) : `UnrealEditor-Cmd.exe NKAssets.uproject -run=pythonscript -script=...`
   (`NKAssets.uproject` = copie sans module C++, pour lancer Python même si le C++ ne compile pas).
5. Empaqueter : `RunUAT.bat BuildCookRun -project=... -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -archive -archivedirectory=...\Build -unattended -nocompileeditor`
   Les assets chargés par chemin texte sont cuits grâce à `DirectoriesToAlwaysCook=/Game/NK` (DefaultGame.ini).
   Toujours vérifier une capture du **.exe empaqueté** (`%LOCALAPPDATA%\NewKarterz\Saved\Screenshots\Windows`) avant de l'annoncer.
6. Versionner : commit avec le git portable sur le PC ; pousser sur GitHub `tatane999/NewKarterz` (LFS pour uasset/umap/glb/png/jpg).

## Conventions
- Unités : 1 m du jeu web = 100 cm UE ; conversion JS (x,y,z) → UE (x·100, z·100, y·100) — identique à l'import glTF d'Unreal.
- Circuits : `Content/NKData/trackN.json` (ligne centrale, normales, limites, raccourcis, terrain), décor : `tN_inst.json` + `/Game/NK/Decor/tN_*`.
- Personnages : `/Game/NK/Chars/cN` (kart + pilote fusionnés), noms dans `NKData/chars.json`.
- Textes de l'interface et messages à Antoine : en **français**.

## ⚠ PROCHAINE SÉANCE — demandes d'Antoine (17/11, 22 h 15), à traiter AVANT les autres priorités
0. D'abord : vérifier le .exe empaqueté le 17/11 vers 22 h (son ajouté ; la connexion au PC a coupé pendant le test) :
   lancer `Build\Windows\NewKarterz.exe -nkauto -nkshots`, lire `%LOCALAPPDATA%\NewKarterz\Saved\nkdbg.txt`
   (ligne `son[musique=… moteurs=12 …]`) et une capture ; puis faire le commit local en attente (git portable).
1. **Manette** : Antoine dit que les contrôles à la manette ne marchent pas. Enquêter puis corriger :
   - vérifier la détection (journal `LogInput`, `XInput`), les correspondances Enhanced Input (`ANKKart::BuildInput`) :
     les gâchettes (`Gamepad_RightTriggerAxis` / `LeftTriggerAxis`) liées à une action booléenne ne se déclenchent
     peut-être pas → utiliser `Gamepad_RightTrigger` (bouton) ou une action Axis1D avec seuil ; zone morte du stick
     (modificateur DeadZone) ; vérifier `SetInputMode(GameOnly)` et que le contexte est bien ajouté au joueur.
   - manettes non-XInput (PlayStation, Switch, génériques) : activer le plugin **RawInput** (Windows) ou documenter
     l'usage de Steam Input / DS4Windows.
   - navigation complète des menus, de la pause et des résultats à la manette (croix + stick + A/B/Start) ;
     afficher les invites manette (A, B, LB…) quand une manette est utilisée.
   - Test automatisable : simuler des appuis via `PC->InputKey(FInputKeyEventArgs…)` en mode -nkpad, journaliser
     dans nkdbg.txt que direction/accélération/saut/objet réagissent.
2. **Revoir les sauts** : petit saut au dérapage (hop) plus net et plus réactif ; vrais sauts sur les tremplins
   (raccourcis `type=jump` de trackN.json, bords de rampes) avec temps de vol, caméra qui suit, atterrissage amorti
   (rebond de suspension) ; **figures en l'air** comme dans la version web (appui saut/dérapage pendant un saut →
   figure + mini-turbo à l'atterrissage) ; plus de « téléportation » ni de collage brutal au sol (lisser Z).
3. **Animer les personnages selon la situation** :
   - séparer le pilote du kart comme pour les roues (`tools\split_wheels.py` → nouveau découpage : matériaux `KZ_*`
     = kart, `Material_*` = pilote, à vérifier sur quelques persos) → `cN_driver.glb`, pivot au bassin ;
   - animations procédurales (pas de squelette) : penché dans les virages et dérapages, buste qui bascule à
     l'accélération/freinage, saut = bras/corps qui s'élèvent, figure = rotation/vrille du pilote, atterrissage = tassement,
     touché = tournis (tête qui tourne + étoiles), turbo = recul, **dépassement** = le pilote se retourne vers le kart
     dépassé, se fait dépasser = secoue la tête, objet lancé = geste, arrivée = célébration selon le rang
     (bras levés / saut de joie / tête baissée), menu = petit balancement d'attente.
   - Vérifier en captures (caméra de côté) et dans le .exe ; documenter ici.

## Pistes d'amélioration (par priorité)
1. Menus et objets : faits (v1). À enrichir : vrais modèles d'objets (boîte « ? » translucide, carapaces, banane),
   sons, effets d'impact, IA qui évite les bananes ; menus plus beaux (UMG/Slate, polices, vignettes des circuits),
   options (nombre de tours, difficulté, nombre de karts), écran de chargement.
2. Remplacer le décor low-poly par des modèles photoscannés CC0 (Poly Haven / ambientCG) en Nanite ; couleurs par instance.
3. Personnages animés (squelettes Melannie/Rocco) ; roues qui tournent : faites (25/27 persos) ; effets : faits (ANKFx).
4. Sons et musique : faits (v1, ANKAudio). À enrichir : commentateur, sons d'ambiance par circuit, réglages de volume.
5. Modes (Grand Prix, contre-la-montre, élimination, 2 joueurs) comme dans la version web.

## Journal / pièges (décor photoscanné)
- Sapins Poly Haven (`fir_tree_01`, CC0) : le glTF contient 3 arbres (a/b/c) côte à côte ; on n'exporte que `b_LOD0`
  sans décimation (`Scripts/blender_join_fir.py`) → `/Game/NK/PH/ph_fir2` (Nanite, 2,3 M triangles).
- Aiguilles invisibles en jeu : Nanite les élimine au loin → `shape_preservation = PRESERVE_AREA` (`nanite_area.py`).
- Matériaux feuillage : parent Interchange « Blend » (translucide) remplacé par `/Game/NK/Mat/M_Foliage`
  (masqué, deux faces, Two Sided Foliage, paramètre Tint) via `foliage_mat.py`.
- Remplacements par circuit : `NKData/tN_repl.json` (`{"i1":{"mesh":"ph_fir2","k":1.0}}`) ; `insp_decor.py` liste les groupes iN.

## Objets (NKItems.h/.cpp)
- `ANKItems` (créé par le GameMode) : boîtes = `Track->Boxes` + 2 rangées ajoutées à 1/3 et 2/3 du tour ; rendu par ISM
  reconstruits à chaque image (BasicShapes + `BasicShapeMaterial`, paramètre `Color`).
- Objets : banane, carapace verte (rebondit sur les bords), rouge (vise le kart devant), turbo, bouclier (8 s, 3 orbes).
  Tirage selon le classement (`Roll`). Kart : `Item`, `RollT` (roulette 1,1 s), `ShieldT`, `HitFlash`.
- Joueur : E / Ctrl / LB / B. L'IA utilise ses objets après 0,8–3,5 s. `nkdbg.txt` journalise objets/touches/boîtes.
- Caméra : pas de collision (une collision sur l'arche de départ plaquait la caméra dans le kart). Bras abaissé
  (720 cm, décalage Z 215, tangage −8°) pour passer sous l'arche.
- Le .exe empaqueté ignore `?track=N` sur la ligne de commande (démarre sur le circuit 0) — utiliser les menus.

## Menus (NKGameMode, ANKHUD sur Canvas)
- États : `Menu` (pages 0 titre, 1 pilote, 2 circuit) → `Countdown` → `Race` → `Finished` ; `bPaused` (pause).
- Options d'URL : `track=N?char=C?menu=M` (M=0 course directe, 1 titre, 3 choix du circuit). `-nkauto` saute les menus.
- Caméra de menu `MenuCam` en orbite ; choix du pilote = `Player->SetModel` en direct ; `StartRace()` échange le
  modèle avec l'adversaire qui avait le même pilote.
- Test : `-nkmenu` → captures `nk_menu_0_titre … 5_resultats.png` puis quitte (ne pas combiner avec -nkauto).

## Refonte graphique v2 (17/11)
- ⚠ Piège majeur : les matériaux importés (Interchange glTF) héritaient de parents du plugin sans l'usage
  « Instanced Static Meshes » → en jeu, matériau par défaut (décor gris/noir). `Scripts/fix_usage.py` copie les parents
  dans `/Game/NK/Mat/Gltf` avec les usages (ISM, Nanite) et rebranche toutes les instances (1749). À relancer après
  tout nouvel import ; vérifier `Saved/Logs/NewKarterz.log` (« missing usage flag »).
- Matériaux « Sheen » (fourrure des personnages) rendus noirs → `Scripts/fix_sheen.py` les rebranche sur MI_Default_Opaque.
- Couleurs par instance du décor : `Tools/texpcol.js` (puppeteer sur la version web, `test/build.sh`) → `NKData/tN_col.json`
  (alignées sur tN_inst.json). `M_DecorInst` = Base × couleur de sommet × PerInstanceCustomData(0..2) × aléa ;
  appliqué aux groupes sans texture (`Material_N`). Petites touffes teintées selon le biome dans `BuildDecor`.
- `M_Terrain2` (`Scripts/graphics_v2.py`) : chaque couche échantillonnée à 2 échelles selon la distance (anti-répétition),
  zones de mélange larges, variation macro ; les MI_Terrain_* y sont rebranchées.
- Éclairage : Lumen qualité 2, fuite de ciel 0,22, soleil doux (angle 1,2°), étalonnage (contraste, saturation, gain chaud),
  AO, netteté `r.Tonemapper.Sharpen=0.8`.
- Restes : palmiers/sapins web encore low-poly à certains endroits, corps de certains persos très sombres (couleurs
  d'origine ?), pas encore d'herbe dense ni de vent.

## Végétation, vent, effets (17/11 soir)
- Végétation Poly Haven : `Tools`→ PC `tools\ph_fetch.py` (Blender -b : télécharge le glTF 2k, exporte chaque variante
  `ue_import\ph\ph_<id>_<k>.glb`, centrée, base à z=0). Import : `Scripts/import_ph2.py` (Nanite PRESERVE_AREA,
  matériaux → M_Foliage + paramètre Wind) puis `fix_usage.py`.
  Modèles : grass_medium_02, fern_02, flower_gazania, wild_rooibos_bush (tailles réelles 10–90 cm → échelle ×3–10).
- Dispersion : `NKData/tN_scatter.json` → `ANKTrack::BuildScatter` (hauteur lue dans la grille du terrain, pas de trace :
  la collision est cuite en asynchrone ; exclut piste, raccourcis, eau, pentes). ~16–25 k instances / circuit.
- Vent : WPO dans M_Foliage (Wind=6 par défaut) et M_DecorInst (Wind=0, 5 pour les touffes) : sin(temps + position) × hauteur locale.
- Effets : `NKFx.h/.cpp` (ANKFx) — particules maison sur ISM + PerInstanceCustomData (rgb, alpha) :
  étincelles de dérapage (couleur du niveau de turbo), poussière hors-piste/dérapage (couleur du biome), flammes de turbo,
  anneau de poussière à l'atterrissage, étoiles quand un kart est touché. Matériaux `M_FxAdd` / `M_FxDust` (`fx_mats.py`).
- Objets : boîte en verre irisé `M_ItemBox` + cœur lumineux `M_ItemCore`, carapaces vernies avec anneau blanc,
  banane en V, orbes de bouclier lumineux (`item_mats.py`).
- Ambiances (ANKFx, autour de la caméra) : neige (Pic Givré, ~2200 flocons), lucioles clignotantes (Forêt), braises (Volcan).
- Traces de pneus pendant les dérapages (Kind 2 dans ANKFx, 7 s, max 2600).
- Teintes de la végétation Poly Haven relevées (`tint_veg.py`, paramètre Tint de M_Foliage).
- Boîtes à objets agrandies (×1,75) : elles englobent les anciennes boîtes « ? » du décor web (effet verre + « ? » dedans).
- Lignes de vitesse (HUD) pendant le turbo.
- Séance automatique : 13 h 13 et 23 h 13 (heure de Paris) ; éviter de travailler en parallèle sur le PC.
- Forêt en lumière de fin d'après-midi (soleil −17°, teinte dorée, brouillard volumétrique chaud).
- À faire : quelques éléments du décor fixe très sombres (barrières, drapeaux à contre-jour), boîtes « ? » de la version web
  qui doublent les nôtres sur certains circuits, roues qui tournent, personnages animés, buissons tropicaux sur la neige.

## Roues (17/11 nuit)
- PC `tools\split_wheels.py` (Blender -b, args `-- c0,c1,...`) : sur `ue_import\joined\cN.glb`, regroupe les faces de
  matériau *tire* par proximité (KD-tree, 12 cm), fusionne les anneaux concentriques, garde les groupes ronds (3 à 6),
  ajoute toutes les faces dans le cylindre de chaque roue (jantes, moyeux), exporte `ue_import\chars2\cN_body.glb` +
  `cN_wK.glb` (pivot au centre) et `wheels.json` (f = avant, p = position UE cm dans le repère du modèle, r = rayon).
  Repère : Blender (x,y,z) → UE (x·100, −y·100, z·100) ; avant du modèle = +Y UE (Body tourné de −90°).
- Import : `Scripts/import_chars2.py` → `/Game/NK/Chars2/` puis `fix_usage.py` + `fix_sheen.py`.
- `NKData/wheels.json` lu par `ANKKart::SetModel` (repli sur l'ancien modèle fusionné). Rotation : Roll = −spin/r,
  braquage avant Yaw = −SteerVis·24°.
- Sans roues séparées : c9 et c22 (pas de pneus).

## Son (17/11 nuit) — NKAudio.h/.cpp (ANKAudio, créé par le GameMode)
- Musiques CC0 de MintoDog (voir CREDITS.md) téléchargées sur le PC dans `audio\music` ; jingles renommés `j_*`.
  Bruitages synthétisés par `Tools/sfx_gen.py` (numpy) → `audio\sfx\*.wav`. Import : `Scripts/import_audio.py`
  → `/Game/NK/Audio` (OGG accepté par UE 5.8 ; boucles marquées `looping`).
- Musique : menu = Fever Stadium ; course = thème du circuit ; dernier tour = version Climax + jingle ; arrivée = jingle
  Best/Good/Bad puis boucle. Moteur par kart (pitch = 0,7 + vitesse·1,55, +0,3 au turbo), crissement en dérapage,
  bruitages d'événements détectés par différence d'état (atterrissage, turbo, boîte, roulette, objet, touché, bouclier,
  lancer, tour, décompte, départ) ; atténuation 3D pour l'IA. Sons d'interface dans les menus.
- Contrôle sans écouter : la ligne `son[musique=… moteurs=… pitch=…]` de `nkdbg.txt` (mode -nkshots).

# Estran — jeu mobile (dossier `Estran/`)

RPG de football web (Three.js, esbuild), portrait, iPhone 14 Plus. Indépendant du jeu de karts : ne rien partager entre les deux.
Conception : `docs/superpowers/specs/2026-12-22-estran-design.md`.
- Lien privé d'Antoine : https://claude.ai/artifact/FeHyo2vew4X6h4fqWNWdku (mettre à jour le même, ne pas en créer un autre).
- Construire : `rm -rf dist && node build.mjs` (version publiée) ; `node build.mjs --dev` (paramètres d'essai, `?p=etape&niv=…`).
  Publier uniquement un `dist/` propre. Pas de `.bin` : non servi aux visiteurs d'un lien public → converti en `.b64.json`.
- Garder les clés de sauvegarde (`src/save.js`) d'une version à l'autre : Antoine a une partie en cours.
- Vérifier : `node --test test/*.test.js` ; `test/chapitre.sh dossier` (tout le chapitre joué par un robot, 4 morceaux en parallèle) ;
  `test/equilibre.sh 32` (victoires et buts par match d'histoire) ; `node test/telephone.mjs dossier` (version publiée, au doigt).
- Au doigt pour de vrai : `node test/match.mjs dossier "p=rozenn" test/pilotes/doigt.mjs` (marcher, « Parler », remarcher). À lancer avant chaque mise à jour
  du lien : le 22/12, un robot qui contournait les boutons a laissé passer un blocage total. Un test doit prendre le même chemin que le joueur.
- Avant une mise à jour du lien aussi : `ANCIEN=ancienne_construction_dev node test/ancienne.mjs dossier étape` (sauvegarde d'Antoine reprise) et pilote `memoire` (pas de fuite entre les matchs).
  Les techniques sont répétées au chargement du match (`Director.repete`) : une nouvelle technique n'a rien à déclarer.
- Fonds sonores : toujours ≥ 10 dB sous la musique (`test/son.test.js`), jamais de souffle continu (Antoine : « insupportable »).
- Netteté automatique : `src/nettete.js` ; l'iPhone peut plafonner à 30 images/s, flouter n'aide pas alors. Mesures visibles dans Réglages.
- Histoire : `src/story/` (`ch1.js` étapes, `scripts.js` tutoriel et éveil, `ecole.js` apprentissages) ; cinématiques `src/cine/` ;
  match `src/match/` (`rules.js` chiffres, `sim.js` calcul, `view.js` image) ; équipes et force `src/data/teams.js` (`f`, `fa`).
- Son : composé par script dans `tools/son/`, sorties dans `assets/son/`, table `src/data/sons.js` générée.
- Rendu : tout le chapitre 1 utilise le rendu de la tranche depuis le 23/12. Fabrication et outils de vérification : `docs/rendu/fabrication.md`.
  Après un changement de décor : `tools/decor/fais.sh` (lumière précalculée). Horizon relevé de la baie : `G.uPente` ; cible visuelle d'Antoine et écarts : `docs/rendu/rapport.md`.
  Coiffures : `src/chars/coupes.js`, toujours vérifier de dos. Visages : `src/chars/emotions.js` (situations `!but`, `!duel`…). Fronts courts, couverts par la frange (Antoine).
- Tranche « La Lame de Fond » : code `src/slice/` (`acteur.js` y branche les personnages du jeu, `visage.js` partagé), bouton de l'écran titre `src/acces.js`, fichiers `tranche.*` séparés de
  `jeu.js`, aucune écriture dans la sauvegarde. Docs : `docs/slice/`. Avant chaque mise à jour du lien :
  `node test/tranche_doigt.mjs dossier 0` puis `… 2` (construction `--dev`) ; mesures : `node test/tranche_perf.mjs`. Trois appuis sur le titre « Estran » = compteur d'images.
- Tout est original (noms, visages, techniques) ; aucun joueur ne sait de technique au début, l'histoire les apprend.
