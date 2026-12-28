# NEXT-SESSION — reprendre le travail

Point d'entrée d'une nouvelle session. Dire : « Continue le travail, là où on
en est restés. » Ce fichier dit où on en est resté et comment reprendre.

## État au 2026-12-28

- **Architecture multi-sources en place (ADR 0003)** : `telecharger-jeu.py`
  est devenu un CLI fin avec `--source` (défaut `planetemu`) ; le moteur de
  recherche est extrait dans `scripts/search_engine.py` ; les providers
  vivent dans `scripts/sources/` (`base.py`, `planetemu.py`, `archiveorg.py`) ;
  les index Planet Emu ont déménagé dans `scripts/data/planetemu/`.
  Non-régression Planet Emu vérifiée : sorties identiques sur 6 cas de
  référence + test end-to-end (Tetris, SKIP idempotent via cdp-download).
- **archive.org ajouté comme 2e source** (recherche par API, filtrage par
  extension, validation après dézippage, cache de métadonnées ignoré par
  Git). Usage et limites : `docs/sources.md`.
- **Trous DMCA partiellement comblés via archive.org** : Zelda NES
  (version (U) Prototype) et F-Zero SNES (USA) téléchargés dans `~/ROMs`,
  smoke tests RetroArch OK (Mesen / Snes9x, processus vivants 15 s). Reste
  à obtenir : A Link to the Past, Donkey Kong Country 1-3, Metroid NES
  (candidats repérés sur archive.org pour ALttP et DKC).
- **Myrient a fermé le 31 mars 2026** (constaté en session) : ne plus la
  proposer comme source.
- **3e source ajoutée : Atari ST Public Floppy DB** (`--source flopdb`,
  `scripts/sources/flopdb.py`) — index CSV par lettre mis en cache
  (`scripts/data/flopdb/`, ignoré par Git), download direct des `.ST`,
  mono-plateforme Atari ST. **Super Off Road obtenu via cette source**
  (entrée « Ivan Stewart Ironman », `AUTOMATION/A_423.ST`, disque
  compilation 800 Ko contenant le jeu + Jupiter Masterdrive + docs,
  smoke test hatariB OK, idempotence OK) → `docs/a-telecharger.md` ne
  contient plus aucune demande en attente. Limitations flopdb documentées
  dans `docs/sources.md` (titres abrégés, disques compilation, faux
  positif « super off road » → jeu Medway différent).
- **4ᵉ source ajoutée : Amiga 500 Archive** (`--source a500a`,
  `scripts/sources/a500a.py`) — recherche `items.php?search=`, download
  `dl.php?id=` (zip), inspection **avant** extraction : `.adf` extraits
  (+ `.m3u` multi-disques, convention ADR 0002), `.scp` SuperCard Pro
  refusés proprement sans rien écrire. **Cannon Fodder 1 obtenu en preuve**
  (3 `.adf` + `.m3u`, smoke test PUAE OK sur le playlist, idempotence OK) —
  jeu absent de la bibliothèque. Limitations documentées dans
  `docs/sources.md` (formats mixtes .adf/.scp, releases homonymes
  indistinguables via le CLI, résultats variables entre requêtes).
- **Atari ST — Stunt Car Racer et Barbarian obtenus via archive.org**
  (images `.st` authentifiées, smoke tests hatariB OK ; Barbarian = réédition
  Kixx KlassiX, téléchargé via l'API de la source car le CLI ne remonte pas
  l'item — limitation « recherche sur titres / scoring sur fichiers »
  documentée dans `docs/a-telecharger.md`). Planet Emu reste en panne
  (404, « problème matériel ») : ids en cache pour Barbarian (219883) et
  Super Off Road (225235) si besoin des releases originales.
- **Correctif CLI** : le seuil de pertinence s'applique désormais au score
  brut, `score_penalty` ne jouant que sur le classement et l'auto-match
  (les candidats incertains restent visibles et sélectionnables) ;
  non-régression Planet Emu revérifiée identique sur 6 cas.
- **Neo Geo AES/MVS intégrée** : 13 ROM sets parents (dont **Windjammers**)
  présents dans `~/ROMs/neogeo/` ; taille, intégrité ZIP et CRC des fichiers
  validés contre le commit FBNeo `2eec94f` épinglé. Index filtré (376 entrées),
  providers Planet Emu + archive.org, dossiers canoniques partagés et ZIP
  conservés pour FBNeo. Core FBNeo arm64, BIOS `system/fbneo/neogeo.zip` et
  entrée ES-DE installée. Acquisition via archive.org, les fichiers Planet Emu
  étant signalés indisponibles. **Windjammers validé par test utilisateur**,
  y compris le plein écran automatique depuis ES-DE sans `Cmd + Tab`,
  **Maj droite = Insert Coin** et **Entrée = Start**.

## État au 2026-12-27 (rappel)

- Bibliothèque `~/ROMs` (hors dépôt) : amiga (21 jeux), atarist (19 jeux +
  divers), nes (16), megadrive (30), snes (28) ; atari2600 préexistante
  (2 147 fichiers, **écartée** : ne sera pas rejouée).
- Salves « emblématiques » terminées (tâches 1-3) : 10 Amiga + 10 Atari ST +
  10 NES + 12 Master System + 12 Game Boy via `scripts/selection-*.tsv` +
  `scripts/ids-*.tsv` ; `.m3u` générés automatiquement pour les
  multi-disques. **Metroid (NES) retirée par DMCA** → remplacée par Bionic
  Commando, Double Dragon III, Duck Hunt.
- Smoke test RetroArch fait (2026-12-27) : un jeu par machine (7 machines),
  lancé en CLI, processus vivant 15 s sans erreur ; ES-DE se lance en
  fenêtre. **Amiga validé visuellement** (Alien Breed, intro Team 17) après
  installation du Kickstart 1.3 *KickSlopStart* (`kick34005.A500` dans
  `~/Documents/RetroArch/system`) — le « aucun OS » du premier essai venait
  de ce ROM manquant. Reste : validation visuelle des six autres machines,
  manettes, sauvegardes, lancement depuis ES-DE.
- Core **gambatte** installé (nightlies Libretro `apple/osx/arm64`, dans
  `~/Library/Application Support/RetroArch/cores/`). Entrées `mastersystem`
  et `gameboy` ajoutées à `config/es-de/macos/es_systems.xml` (copié dans
  `~/ES-DE/custom_systems/`).
- Index persistés : `scripts/data/planetemu/index-*.tsv` (dont
  `index-mastersystem.tsv` (700) et `index-game-boy.tsv` (1 958)) ; reconstruisibles via
  `scripts/index-via-jina.py <catégorie> <sortie>`.
- Docs à jour : `liste-jeux.md` (listes complètes), `roms-planetemu.md`,
  `adr/0001` et `adr/0002`, `mcp-planetemu.md` (idée), `suivi-installation.md`.
- **Non testé** : lancements (RetroArch puis ES-DE), manettes, sauvegardes.
- Trous connus : ROMs retirées par DMCA (Zelda NES, Metroid NES, A Link to
  the Past, Donkey Kong Country 1-3, F-Zero).

## Tâches suivantes, dans l'ordre

1. ~~**Amiga, Atari ST, NES — sélection emblématique**~~ **FAIT** (2026-12-27).
2. ~~**Master System**~~ **FAIT** (2026-12-27) : index (700), sélection de 12
   jeux emblématiques téléchargés, core Genesis Plus GX déjà installé, entrée
   `es_systems.xml` ajoutée.
3. ~~**Game Boy**~~ **FAIT** (2026-12-27) : index (1 958), 12 jeux
   emblématiques téléchargés (`~/ROMs/gameboy`), core gambatte installé,
   entrée `es_systems.xml` ajoutée.
4. ~~**Neo Geo AES/MVS**~~ **FAIT** (2026-12-28) : intégration, acquisition
   des 13/13 ROM sets (CRC validés), core/BIOS/ES-DE et validation utilisateur
   de Windjammers (plein écran depuis ES-DE, Maj droite = Insert Coin,
   Entrée = Start).
5. **Tests de lancement** : smoke test RetroArch **FAIT** (2026-12-27) — un
   jeu par machine lancé en CLI, 15 s sans erreur (tableau « Validation par
   machine » rempli dans `suivi-installation.md`) ; ES-DE se lance en
   fenêtre (`open -a ES-DE --args --resolution 1280 800`) ; **Amiga validé
   visuellement** (Kickstart KickSlopStart installé) et **Windjammers validé
   par l'utilisateur** (ES-DE, plein écran, commandes). **Reste** : valider
   visuellement les autres jeux (image, son), manettes, sauvegardes et
   lancements depuis ES-DE.
6. **Si le temps le permet** : serveur MCP (voir `mcp-planetemu.md`, qui
   pourra s'appuyer sur l'interface `Source` de l'ADR 0003 pour exposer
   plusieurs sources) ; finir les trous DMCA via archive.org (A Link to the
   Past, Donkey Kong Country 1-3, Metroid NES — candidats repérés pour
   ALttP et DKC, voir `docs/sources.md`).

## Le pipeline, pour chaque machine ou salve

1. **Index** : déjà dans `scripts/data/planetemu/index-<machine>.tsv`, sinon reconstruire
   via jina : `curl -sL -H "X-Return-Format: html"
   "https://r.jina.ai/https://www.planetemu.net/roms/<catégorie>?page=A…Z"`.
   Pour la Neo Geo, catégorie FinalBurn Neo partagée avec d'autres bornes,
   utiliser `python3 scripts/index-neogeo.py` (index filtré par drivers FBNeo).
2. **Sélection** : TSV `catégorie \t slug \t plateforme \t dossier` ; éditions
   Europe/France d'abord, USA/World sinon.
3. **Ids** : TSV `slug \t id`, produit une fois via jina sur chaque page de
   ROM (`name="id"` du formulaire) ; cache dans `scripts/ids-*.tsv`.
   Automatisé : `scripts/ids-via-jina.sh <selection> <ids>`.
4. **Téléchargement** : `node scripts/cdp-download.mjs <selection> <ids>` ;
   ou `scripts/telecharger-roms.sh <selection> <ids>` si le site n'est pas
   challengé. Les deux reprennent sans doublons.
5. **Docs** : `liste-jeux.md`, `roms-planetemu.md`, `suivi-installation.md` ;
   ADR seulement pour une décision structurante.

### Téléchargement d'un jeu isolé (raccourci)

Pour un jeu seul, plus besoin de créer les TSV à la main :

```bash
python3 scripts/telecharger-jeu.py <plateforme> "<nom du jeu>" [--source <source>]
# ex : python3 scripts/telecharger-jeu.py gameboy "tetris"
#      python3 scripts/telecharger-jeu.py nes "super mario bros 3"
#      python3 scripts/telecharger-jeu.py nes "a link to the past" --source archiveorg --search-only
#      python3 scripts/telecharger-jeu.py neogeo "Windjammers" --source archiveorg
```

Source par défaut : `planetemu` ; `--source archiveorg` pour archive.org
(usage et limites dans `docs/sources.md`).

Recherche floue dans l'index, résultats groupés par jeu, choix interactif si
plusieurs correspondances, téléchargement direct si match unique. La version
préférée est choisie automatiquement (France > Europe > World > USA > Japan).
Option `--search-only` pour voir les résultats sans télécharger.
Alias de plateformes : `gb`, `sms`, `md`, `st`, `super-nintendo`, `ng`,
`neo-geo`, `aes`, `mvs`.

## Pièges connus (détail dans `roms-planetemu.md`)

- 403 « Just a moment... » sur les pages dynamiques → proxy `r.jina.ai` ;
  429 → pause et retries.
- Télécharger = `GET /download/quota` (donne `pass`) → `POST /download/rom`
  avec `id` + `pass` (redirige vers `token`) → `GET` du token (zip). Sans
  `pass` : 200 et corps vide.
- Le cookie `cf_clearance` ne sert à rien dans curl (empreinte TLS) → Chrome
  réel piloté par CDP.
- Avant de relancer le téléchargement : `pkill -f "chrome-pe-dl"` (un Chrome
  orphelin bloque le profil et le port 9400).
- bash 3.2 (pas de `declare -A`), pas de `timeout`, `sed`/`grep -P` limités,
  TSV toujours terminés par un newline.
- ROM retirée DMCA : pas de formulaire sur la page → id `FAIL`.

## Chiffres clés

- Mac : macOS 26.7.3, Apple M3 Max. ES-DE 3.5.0, RetroArch 1.19.1 ; cores
  Mesen, Snes9x, Genesis Plus GX, PUAE, Hatari, hatariB, FBNeo installés.
- Node v22.23.1 (`~/.local/bin/node`), Chrome 159
  (`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`).
- Dépôt : `/Users/roubachof/Dev/AI/retro_gaming` (dépôt Git, branche `main`).
  Bibliothèque : `~/ROMs`. ES-DE custom : `config/es-de/macos/
  es_systems.xml` (copié dans `~/ES-DE/custom_systems/`).

## Carte des fichiers

| Chemin | Rôle |
| --- | --- |
| `scripts/data/planetemu/index-*.tsv` | index des machines Planet Emu (dont SMS 700, GB 1 958, Neo Geo filtré 376) |
| `scripts/data/planetemu/ids-cache.tsv` | cache d'ids Planet Emu alimenté automatiquement |
| `scripts/data/archiveorg/meta/` | cache de métadonnées archive.org (ignoré par Git) |
| `scripts/search_engine.py` | moteur de recherche générique (flou, regroupement, version préférée, choix interactif) |
| `scripts/sources/` | providers de sources : `base.py` (interface `Source`/`Entry`), `planetemu.py`, `archiveorg.py`, `__init__.py` (registre) |
| `scripts/index-via-jina.py` | reconstruit l'index d'une catégorie via r.jina.ai |
| `scripts/index-neogeo.py` | reconstruit l'index Neo Geo en filtrant la catégorie FinalBurn Neo avec les drivers FBNeo |
| `scripts/telecharger-jeu.py` | **recherche floue + téléchargement d'un jeu par son nom, multi-sources** (`--source`, défaut `planetemu`) |
| `scripts/selection-*.tsv` | salves de téléchargement (catégorie/slug/plateforme/dossier) |
| `scripts/ids-*.tsv` | cache slug → id |
| `scripts/ids-via-jina.sh` | génère le cache d'ids d'une sélection via r.jina.ai |
| `scripts/telecharger-roms.sh` | téléchargeur curl idempotent |
| `scripts/cdp-download.mjs` | téléchargeur Chrome/CDP idempotent (+ `.m3u` multi-disques) |
| `scripts/planetemu-cookie.mjs` | diagnostic : cookies du domaine via Chrome |
| `docs/roms-planetemu.md` | résultats, anatomie du téléchargement, workarounds |
| `docs/liste-jeux.md` | les listes de jeux par machine |
| `docs/suivi-installation.md` | état réel, validation par machine, blocages |
| `docs/mcp-planetemu.md` | idée de serveur MCP Planet Emu |
| `docs/adr/` | décisions d'architecture (0001, 0002) |