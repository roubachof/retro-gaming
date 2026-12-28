# Suivi de l'installation

Ce fichier décrit l'état réel du projet. Cocher une étape uniquement après
l'avoir réalisée et vérifiée ; noter les blocages et les décisions associées.

## État actuel

**Installation en cours** : architecture validée. ES-DE 3.5.0 a été installé
et lancé sur le Mac. RetroArch 1.19.1 était déjà présent et a été conservé.
Un lancement Atari a été essayé directement dans RetroArch ; les commandes,
les sauvegardes et le lancement depuis ES-DE restent à valider.

Mac identifié : macOS 26.7.3, Apple M3 Max (Apple Silicon), environ 42 Gio
disponibles au moment de la vérification. Manettes Microsoft Xbox datant
approximativement de 2007 disponibles ; modèle et connexion à vérifier.
Les modules Apple Silicon Mesen, Snes9x, Genesis Plus GX, PUAE, Hatari,
hatariB et FBNeo ont été installés depuis les compilations nocturnes officielles
de Libretro, sans remplacer de module existant. Seul hatariB a été essayé lors
de cette première vague ; Windjammers/FBNeo a ensuite été testé par l'utilisateur.

La bibliothèque existante est dans `~/ROMs`. RetroArch utilise les dossiers
`~/Documents/RetroArch/system`, `~/Documents/RetroArch/saves` et
`~/Documents/RetroArch/states` pour les fichiers système et sauvegardes.
ES-DE a détecté la bibliothèque existante ; ses fichiers n'ont pas été déplacés.

Les jeux de [liste-jeux.md](liste-jeux.md) (Amiga, Atari ST, NES, Super
Nintendo, Mega Drive, Master System et Game Boy) ont été téléchargés depuis
Planet Emulation dans `~/ROMs` ; détail des versions dans
[roms-planetemu.md](roms-planetemu.md). Zelda (NES) a été obtenu le
2026-12-28 via archive.org (version (U) Prototype) et F-Zero (SNES) également
(version USA) ; Metroid (NES) reste à obtenir (DMCA). L'architecture
multi-sources est décrite dans [sources.md](sources.md) (ADR 0003) ; les
lancements ne sont pas encore tous testés.

La sélection **Neo Geo AES/MVS** compte **13/13 ROM sets** dans `~/ROMs/neogeo/`,
acquis via archive.org pendant l'indisponibilité des fichiers Planet Emu. Leur
taille, leur intégrité ZIP et les CRC de chaque fichier ont été validés contre
le commit FBNeo `2eec94f` ; le core et le BIOS sont installés.

## Parcours prévu

- [ ] Identifier le Mac : version de macOS, processeur Intel ou Apple Silicon,
      espace disponible et manette éventuelle.
- [x] Vérifier les versions et la disponibilité d'ES-DE, de RetroArch et des
      modules nécessaires pour ce Mac.
- [ ] Définir les dossiers des jeux, fichiers système et sauvegardes ; noter les
      chemins locaux dans la documentation d'installation qui sera créée.
- [ ] Installer et configurer les outils retenus sur macOS.
- [ ] Ajouter un jeu de test pour chaque machine et, si nécessaire,
      les fichiers système correspondants.
- [ ] Tester le lancement, les commandes et une sauvegarde pour chaque machine.
- [ ] Documenter une procédure reproductible et les éventuels problèmes.
- [ ] Tester l'installation et le même parcours sur Windows ; noter les écarts.

## Validation par machine

Renseigner les jeux, formats et résultats lors des essais ; ne pas inscrire de
chemins personnels ou de fichiers locaux dans un dépôt partagé.

| Machine | Jeu / format testé | Lancement | Commandes | Sauvegarde | Remarques |
| --- | --- | --- | --- | --- | --- |
| Atari ST | Le Manoir de Mortevielle / `.st` | Démarrage automatique direct testé ; ES-DE non testé | Non testé | Non testé | EmuTOS inclus avec hatariB ; son non testé. |
| Atari ST | Stunt Car Racer (1989)(Micro Style)[a2] / `.st` | RetroArch + hatariB : lancé sans erreur (smoke test 2026-12-28, ROM obtenue via archive.org) ; ES-DE non testé | Non testé | Non testé | Image disquette 360 Ko authentifiée par `file` (« Atari-ST floppy 360k ») ; release [a2], présente aussi dans l'index Planet Emu. |
| Atari ST | Barbarian (Kixx KlassiX) / `.st` | RetroArch + hatariB : lancé sans erreur (smoke test 2026-12-28, ROM obtenue via archive.org) ; ES-DE non testé | Non testé | Non testé | Image disquette authentifiée par `file` (« Atari-ST floppy 360k ») ; réédition budget Kixx KlassiX du Barbarian de Palace (collection `ataridiskimages`). |
| Atari ST | Super Off Road (« Ivan Stewart Ironman ») / `.ST` | RetroArch + hatariB : lancé sans erreur (smoke test 2026-12-28, ROM obtenue via Atari ST Public Floppy DB) ; ES-DE non testé | Non testé | Non testé | Disque compilation 800 Ko : le jeu (`I.PRG`, `IVAN.VAP`, `TRACK1-8.XX`) + utilitaire Jupiter Masterdrive + docs ; boot via `AUTO/423.PRG`. |
| Amiga | Cannon Fodder 1 / `.m3u` (3 `.adf`) | RetroArch + PUAE : lancé sans erreur (smoke test 2026-12-28 sur le .m3u, ROM obtenue via Amiga 500 Archive) ; ES-DE non testé | Non testé | Non testé | Provider `a500a` (4ᵉ source) ; .m3u généré automatiquement (ADR 0002) ; Kickstart `kick34005.A500`. |
| Amiga | Alien Breed / `.m3u` (3 disques) | RetroArch + PUAE : **jeu validé visuellement** (intro Team 17, 2026-12-27) ; ES-DE non testé | Non testé | Non testé | Kickstart 1.3 `kick34005.A500` installé depuis KickSlopStart ; sans lui, PUAE annonce « aucun OS ». |
| Super Nintendo | Super Mario World / `.sfc` | RetroArch + Snes9x : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | |
| Super Nintendo | U.N. Squadron (Europe) / `.sfc` | RetroArch + Snes9x depuis ES-DE : **affichage validé** (2026-12-28) | Non testé | Non testé | Transition automatique en plein écran validée sans `Cmd + Tab` après activation de *Start in Fullscreen mode*. |
| Super Nintendo | F-Zero (USA) / `.sfc` | RetroArch + Snes9x : lancé sans erreur (smoke test 2026-12-28, ROM obtenue via archive.org) ; ES-DE non testé | Non testé | Non testé | Trous DMCA comblé via archive.org (ADR 0003). |
| NES | Super Mario Bros. 3 / `.nes` | RetroArch + Mesen : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | |
| NES | Legend of Zelda, The (U) (Prototype) / `.nes` | RetroArch + Mesen : lancé sans erreur (smoke test 2026-12-28, ROM obtenue via archive.org) ; ES-DE non testé | Non testé | Non testé | Trous DMCA comblé via archive.org (ADR 0003) ; version prototype, une version finale reste à chercher. |
| Mega Drive | Sonic The Hedgehog / `.md` | RetroArch + Genesis Plus GX : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | |
| Master System | Rastan / `.sms` | RetroArch + Genesis Plus GX : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | Core : Genesis Plus GX (déjà installé) ; entrée `es_systems.xml` ajoutée. |
| Game Boy | Tetris / `.gb` | RetroArch + gambatte : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | gambatte installé (nightlies Libretro) ; entrée `es_systems.xml` ajoutée. |
| Neo Geo AES/MVS | Windjammers / `.zip` (`wjammers`) | **Validé par test utilisateur le 2026-12-28**, y compris depuis ES-DE avec plein écran automatique sans `Cmd + Tab` | **Validées le 2026-12-28** : Maj droite = Insert Coin, Entrée = Start | Non testé | Core FBNeo arm64 et BIOS `system/fbneo/neogeo.zip` installés. **13/13 ROM sets présents**, taille, ZIP et CRC validés contre le commit `2eec94f` ; aucun fichier partiel restant. |

Smoke test = lancement en CLI (`RetroArch -L <core> <rom>`), processus vivant
15 s avec rendu Vulkan et aucune ligne d'erreur ; le jeu lui-même (image,
son, commandes, sauvegarde) n'a pas été validé visuellement, à l'exception de
l'Amiga (Alien Breed validé visuellement le 2026-12-27) et de Neo Geo
(Windjammers validé par l'utilisateur le 2026-12-28, avec lancement depuis
ES-DE en plein écran et commandes Maj droite/Entrée). ES-DE 3.5.0 se
lance en fenêtre via `open -a ES-DE --args --resolution 1280 800` (le
binaire direct `ES-DE.app/Contents/MacOS/ES-DE` abort hors LaunchServices) ;
le lancement des autres jeux *depuis* ES-DE reste à tester.

Le core PUAE exige un ROM **Kickstart** (contraire d'hatariB, qui embarque
EmuTOS) : sans lui, « Kickstart ROM "kick34005.A500" not found » et l'écran
reste vide (« aucun OS »). Corrigé le 2026-12-27 en installant
`kick34005.A500` (256 Ko, KS v1.3) dans `~/Documents/RetroArch/system`, issu
de [KickSlopStart](https://github.com/Thaolia/KickSlopStart) v0.2.73 —
réimplémentation open source du Kickstart 1.3. Les autres cores (Mesen, Snes9x,
Genesis Plus GX, gambatte, hatariB) n'exigent aucun BIOS/fichier système.
**Exception Neo Geo** : FBNeo exige `neogeo.zip`, installé le 2026-12-28 dans
`~/Documents/RetroArch/system/fbneo/` (archive valide, 1 950 045 octets), et non
dans les dossiers de jeux ni dans le dépôt.

La validation ci-dessus concerne macOS. Ajouter les résultats Windows
séparément quand les essais commenceront.

## Blocages et décisions

ES-DE est installé via Homebrew. Sa définition Atari personnalisée est conservée
dans `config/es-de/macos/es_systems.xml` et installée dans
`~/ES-DE/custom_systems/es_systems.xml`. Elle sélectionne hatariB, qui inclut
EmuTOS. Le plein écran est configuré globalement dans RetroArch, comme
expliqué ci-dessous.

La liste locale `~/ROMs/atarist/Le Manoir de Mortevielle.m3u` lance
`MORT.PRG` automatiquement depuis l'image disque existante, sans la modifier.
Un essai direct avec une liste équivalente a atteint l'écran du jeu ; le son,
la partie et le lancement depuis ES-DE restent à vérifier.

ES-DE démarre normalement en plein écran. Pour les essais de configuration,
utiliser son option `--resolution 1280 800` pour le lancer en fenêtre, sans
modifier son application. Sous macOS, l'option RetroArch *Start in Fullscreen
mode* (`video_fullscreen = "true"`) est nécessaire pour qu'ES-DE bascule
automatiquement vers la fenêtre de l'émulateur. Elle a été activée le
2026-12-28 ; le lancement d'U.N. Squadron depuis ES-DE a alors été validé sans
`Cmd + Tab`. En mode fenêtré, `Cmd + Tab` reste un contournement.

Pendant les essais Neo Geo, des configurations temporaires ont été enregistrées
par RetroArch et avaient repassé ces deux options à `false`. Elles ont été
rétablies à `true` le 2026-12-28 (`video_fullscreen` et
`video_windowed_fullscreen`), sans toucher aux autres réglages. Le lancement de
Windjammers depuis ES-DE en plein écran sans `Cmd + Tab` a ensuite été validé
par l'utilisateur le 2026-12-28.

La compatibilité des autres jeux et des manettes ainsi que les fichiers système
nécessaires pour l'Amiga restent à vérifier. Les choix structurants sont
consignés dans les [ADR](adr/README.md).

## Prochaine session — périmètre validé le 2026-12-26

Briefing complet et ordonné des tâches : [NEXT-SESSION.md](../NEXT-SESSION.md).

Reprise du même pipeline (index → sélection → ids → téléchargement CDP →
docs) sur les plateformes **déjà dans le projet** :

- **Amiga, Atari ST, NES** : les 46 ROMs actuelles proviennent de la liste de
  souhaits (`liste-jeux.md`), pas d'une sélection de titres populaires /
  emblématiques. Ajouter cette sélection emblématique par machine et la
  télécharger ; les index complets sont désormais persistés dans
  `scripts/data/planetemu/index-*.tsv` (plus besoin de les reconstruire).
- **Master System** : pipeline complet (index, sélection, ids, téléchargement,
  docs). Core : Genesis Plus GX, déjà installé (il émule aussi le SMS).
- **Game Boy** : pipeline complet. Core : gambatte, à installer.
- Chaque nouvelle machine reçoit son entrée dans `config/es-de/macos/
  es_systems.xml` et sa ligne dans le tableau « Validation par machine ».
- **Atari 2600** : écartée (décision : ne sera pas rejouée).
- Rappels : les trous DMCA restants (A Link to the Past, Donkey Kong
  Country 1-3, Metroid NES) sont à obtenir via archive.org (candidats
  repérés, voir [sources.md](sources.md)) ; Zelda NES et F-Zero y ont été
  obtenus le 2026-12-28 ; le serveur MCP
  [mcp-planetemu.md](mcp-planetemu.md) reste une option pour la même session
  si le temps le permet.
