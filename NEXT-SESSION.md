# NEXT-SESSION — reprendre le travail

Point d'entrée d'une nouvelle session. Dire : « Continue le travail, là où on
en est restés. » Ce fichier dit où on en est resté et comment reprendre.

## État au 2026-12-27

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
- Index persistés : `scripts/data/index-*.tsv` + `index-mastersystem.tsv`
  (700) et `index-game-boy.tsv` (1 958) ; reconstruisibles via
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
4. **Tests de lancement** : smoke test RetroArch **FAIT** (2026-12-27) — un
   jeu par machine lancé en CLI, 15 s sans erreur (tableau « Validation par
   machine » rempli dans `suivi-installation.md`) ; ES-DE se lance en
   fenêtre (`open -a ES-DE --args --resolution 1280 800`) ; **Amiga validé
   visuellement** (Kickstart KickSlopStart installé). **Reste** : valider
   visuellement un jeu par machine restante (image, son), manettes,
   sauvegardes, et le lancement d'un jeu *depuis* ES-DE.
5. **Si le temps le permet** : serveur MCP (voir `mcp-planetemu.md`) ; trous
   DMCA cherchés sur une autre source.

## Le pipeline, pour chaque machine ou salve

1. **Index** : déjà dans `scripts/data/index-<machine>.tsv`, sinon reconstruire
   via jina : `curl -sL -H "X-Return-Format: html"
   "https://r.jina.ai/https://www.planetemu.net/roms/<catégorie>?page=A…Z"`.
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
  Mesen, Snes9x, Genesis Plus GX, PUAE, Hatari, hatariB installés.
- Node v22.23.1 (`~/.local/bin/node`), Chrome 159
  (`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`).
- Dépôt : `/Users/roubachof/Dev/AI/retro_gaming` (pas encore un dépôt Git).
  Bibliothèque : `~/ROMs`. ES-DE custom : `config/es-de/macos/
  es_systems.xml` (copié dans `~/ES-DE/custom_systems/`).

## Carte des fichiers

| Chemin | Rôle |
| --- | --- |
| `scripts/data/index-*.tsv` | index complets des machines (dont SMS 700, GB 1 958) |
| `scripts/index-via-jina.py` | reconstruit l'index d'une catégorie via r.jina.ai |
| `scripts/selection-*.tsv` | salves de téléchargement (catégorie/slug/plateforme/dossier) |
| `scripts/ids-*.tsv` | cache slug → id |
| `scripts/ids-via-jina.sh` | génère le cache d'ids d'une sélection via r.jina.ai |
| `scripts/telecharger-roms.sh` | téléchargeur curl idempotent |
| `scripts/cdp-download.mjs` | téléchargeur Chrome/CDP idempotent (+ `.m3u` multi-disques) |
| `scripts/planetemu-cookie.mjs` | diagnostic : cookies du domaine via Chrome |
| `docs/roms-planetemu.md` | résultats, anatomie du téléchargement, workarounds |
| `docs/liste-jeux.md` | les cinq listes de jeux |
| `docs/suivi-installation.md` | état réel, validation par machine, blocages |
| `docs/mcp-planetemu.md` | idée de serveur MCP Planet Emu |
| `docs/adr/` | décisions d'architecture (0001, 0002) |