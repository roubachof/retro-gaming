# ADR 0002 — Acquisition des ROMs et organisation de la bibliothèque

- **Date** : 2026-12-26
- **Statut** : accepté le 2026-12-26

## Contexte

Les jeux ne sont pas fournis avec le dépôt : ils sont obtenus
dans `~/ROMs`, une bibliothèque existante qui ne doit
pas être restructurée (convention déjà en place : un dossier par jeu, avec
fichier `.m3u` pour les jeux multi-disques, cf. `Le Manoir de Mortevielle.m3u`).

Plusieurs machines sont visées (Amiga, Atari ST, NES, Super Nintendo, Mega
Drive) avec des listes de jeux évolutives
([liste-jeux.md](../liste-jeux.md)). Le téléchargement se fait à la main ou
par script depuis un annuaire ; le même travail doit pouvoir être refait sur
une autre machine (macOS puis Windows) et rejoué après un ajout de jeux.

## Décision

1. **Source principale : Planet Emulation** (site français, gratuit, annuaires
   par machine avec éditions Europe et France). Les catégories utilisées :
   `commodore-amiga-games-adf`, `atari-st-games-st`,
   `nintendo-nintendo-entertainment-system`,
   `nintendo-super-nintendo-entertainment-system`, `sega-mega-drive`.
2. **Organisation de la bibliothèque** : un dossier
   `~/ROMs/<plateforme>/<Jeu>/` par jeu ; les jeux multi-disques reçoivent un
   `.m3u` listant les disques dans l'ordre. Aucune restructuration de
   l'existant.
3. **Reproductibilité** : chaque salve de téléchargement est décrite par un
   TSV « sélection » (`catégorie \t slug \t plateforme \t dossier`) doublé
   d'un cache d'identifiants (`slug \t id`). Les scripts
   ([telecharger-roms.sh](../../scripts/telecharger-roms.sh),
   [cdp-download.mjs](../../scripts/cdp-download.mjs)) sont idempotents : un
   dossier déjà peuplé est ignoré, une interruption se reprend sans doublons.
4. **Éditions** : Europe ou France privilégiée quand elle existe, USA/World
   sinon ; versions crackées ou originales indifférentes au démarrage.
5. **Contournements de l'anti-bot** (documentés dans
   [roms-planetemu.md](../roms-planetemu.md)) : proxy `r.jina.ai` pour lire
   les pages quand Cloudflare challenge, Chrome réel piloté par CDP pour
   télécharger quand le POST est challengé.

## Alternatives considérées

- **Téléchargement manuel au navigateur** : simple mais non reproductible et
  pénible à 100+ jeux ; aucune trace écrite des choix de versions.
- **archive.org / Myrient et autres annuaires** : complètent Planet Emulation
  pour les ROMs retirées (DMCA), mais sans éditions françaises et avec une
  navigation moins lisible pour ce projet.
- **Structure par archives (.lha/.zip par jeu)** : écartée au profit des
  dossiers + `.m3u`, déjà en place dans la bibliothèque existante et mieux
  comprise par ES-DE/RetroArch.

## Conséquences

- Les salves de ROMs sont rejouables et auditables (sélection + ids en Git,
  fichiers dans `~/ROMs` hors dépôt via `.gitignore`).
- Les trous DMCA sont connus et assumés : Legend of Zelda (NES), A Link to the
  Past, Donkey Kong Country 1-3 et F-Zero (SNES) — à obtenir autrement.
- Le projet dépend de la bienveillance de Cloudflare côté Planet Emulation :
  les contournements tiennent dans des scripts, pas dans la tête ; en cas de
  durcissement du site, le serveur MCP prévu
  ([mcp-planetemu.md](../mcp-planetemu.md)) centralisera le travail.
- Le format des TSV et la convention « un dossier par jeu » engagent les
  futures salves : ne pas les casser sans ADR remplaçant.

## Addendum — Neo Geo AES/MVS (2026-12-28)

- Planet Emu range les jeux Neo Geo dans `finalburn-neo-arcade-games`, une
  catégorie partagée avec d'autres bornes. L'index `index-neogeo.tsv` est donc
  filtré avec les drivers FBNeo et reconstruit par `scripts/index-neogeo.py`.
- **Exception à l'extraction systématique** : un ROM set Neo Geo AES/MVS est
  conservé dans `~/ROMs/neogeo/<Jeu>/` sous son nom `.zip` FBNeo d'origine.
  Les téléchargeurs valident l'archive avec `unzip -tq` mais ne la dézippent
  pas et ne créent pas de `.m3u` pour ces sets.
- Le BIOS `neogeo.zip` est un fichier système séparé, installé dans
  `~/Documents/RetroArch/system/fbneo/` et exclu du dépôt. Il ne doit pas
  apparaître comme un jeu dans les résultats de recherche ou dans ES-DE.
- La collection archive.org `neogeoaesmvscomplete` fournit individuellement les
  ROM sets des 13 titres retenus dans `Neo Geo AES - MVS/Final Burn Neo romset/`
  (pas tous les clones de l'index Planet Emu). Elle applique le même filtre de
  drivers et les mêmes dossiers canoniques pour ces 13 titres ; elle sert de solution de repli
  lorsque les fichiers Planet Emu sont indisponibles.