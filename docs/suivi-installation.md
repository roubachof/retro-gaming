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
Les modules Apple Silicon Mesen, Snes9x, Genesis Plus GX, PUAE, Hatari et
hatariB ont été installés depuis les compilations nocturnes officielles de
Libretro, sans remplacer de module existant. Seul hatariB a été essayé.

La bibliothèque existante est dans `~/ROMs`. RetroArch utilise les dossiers
`~/Documents/RetroArch/system`, `~/Documents/RetroArch/saves` et
`~/Documents/RetroArch/states` pour les fichiers système et sauvegardes.
ES-DE a détecté la bibliothèque existante ; ses fichiers n'ont pas été déplacés.

Les jeux de [liste-jeux.md](liste-jeux.md) (Amiga, Atari ST, NES, Super
Nintendo, Mega Drive, Master System et Game Boy) ont été téléchargés depuis
Planet Emulation dans `~/ROMs` ; détail des versions dans
[roms-planetemu.md](roms-planetemu.md). Zelda (NES) et Metroid (NES) restent
à obtenir (DMCA sur le site) ; les lancements ne sont pas encore testés.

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
| Amiga | Alien Breed / `.m3u` (3 disques) | RetroArch + PUAE : **jeu validé visuellement** (intro Team 17, 2026-12-27) ; ES-DE non testé | Non testé | Non testé | Kickstart 1.3 `kick34005.A500` installé depuis KickSlopStart ; sans lui, PUAE annonce « aucun OS ». |
| Super Nintendo | Super Mario World / `.sfc` | RetroArch + Snes9x : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | |
| NES | Super Mario Bros. 3 / `.nes` | RetroArch + Mesen : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | |
| Mega Drive | Sonic The Hedgehog / `.md` | RetroArch + Genesis Plus GX : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | |
| Master System | Rastan / `.sms` | RetroArch + Genesis Plus GX : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | Core : Genesis Plus GX (déjà installé) ; entrée `es_systems.xml` ajoutée. |
| Game Boy | Tetris / `.gb` | RetroArch + gambatte : lancé sans erreur (smoke test 2026-12-27) ; ES-DE non testé | Non testé | Non testé | gambatte installé (nightlies Libretro) ; entrée `es_systems.xml` ajoutée. |

Smoke test = lancement en CLI (`RetroArch -L <core> <rom>`), processus vivant
15 s avec rendu Vulkan et aucune ligne d'erreur ; le jeu lui-même (image,
son, commandes, sauvegarde) n'a pas été validé visuellement, à l'exception de
l'Amiga (Alien Breed validé visuellement le 2026-12-27). ES-DE 3.5.0 se
lance en fenêtre via `open -a ES-DE --args --resolution 1280 800` (le
binaire direct `ES-DE.app/Contents/MacOS/ES-DE` abort hors LaunchServices) ;
le lancement d'un jeu *depuis* ES-DE reste à tester.

Le core PUAE exige un ROM **Kickstart** (contraire d'hatariB, qui embarque
EmuTOS) : sans lui, « Kickstart ROM "kick34005.A500" not found » et l'écran
reste vide (« aucun OS »). Corrigé le 2026-12-27 en installant
`kick34005.A500` (256 Ko, KS v1.3) dans `~/Documents/RetroArch/system`, issu
de [KickSlopStart](https://github.com/Thaolia/KickSlopStart) v0.2.73 —
réimplémentation open source du Kickstart 1.3. Les autres cores (Mesen, Snes9x,
Genesis Plus GX, gambatte, hatariB) n'exigent aucun BIOS/fichier système.

La validation ci-dessus concerne macOS. Ajouter les résultats Windows
séparément quand les essais commenceront.

## Blocages et décisions

ES-DE est installé via Homebrew. Sa définition Atari personnalisée est conservée
dans `config/es-de/macos/es_systems.xml` et installée dans
`~/ES-DE/custom_systems/es_systems.xml`. Elle sélectionne hatariB, qui inclut
EmuTOS, sans imposer le plein écran à RetroArch.

La liste locale `~/ROMs/atarist/Le Manoir de Mortevielle.m3u` lance
`MORT.PRG` automatiquement depuis l'image disque existante, sans la modifier.
Un essai direct avec une liste équivalente a atteint l'écran du jeu ; le son,
la partie et le lancement depuis ES-DE restent à vérifier.

ES-DE démarre normalement en plein écran. Pour les essais de configuration,
utiliser son option `--resolution 1280 800` pour le lancer en fenêtre, sans
modifier son application. Il n'a pas été relancé après la demande d'éviter le
plein écran. Sous macOS, le passage de la fenêtre ES-DE à RetroArch peut
nécessiter `Cmd + Tab` si RetroArch est aussi en mode fenêtré.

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
  `scripts/data/index-*.tsv` (plus besoin de les reconstruire).
- **Master System** : pipeline complet (index, sélection, ids, téléchargement,
  docs). Core : Genesis Plus GX, déjà installé (il émule aussi le SMS).
- **Game Boy** : pipeline complet. Core : gambatte, à installer.
- Chaque nouvelle machine reçoit son entrée dans `config/es-de/macos/
  es_systems.xml` et sa ligne dans le tableau « Validation par machine ».
- **Atari 2600** : écartée (décision : ne sera pas rejouée).
- Rappels : les trous DMCA (Zelda NES, A Link to the Past, Donkey Kong
  Country 1-3, F-Zero) restent à obtenir autrement ; le serveur MCP
  [mcp-planetemu.md](mcp-planetemu.md) reste une option pour la même session
  si le temps le permet.
