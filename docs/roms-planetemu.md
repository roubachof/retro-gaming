# Téléchargement des ROMs depuis Planet Emulation

Source utilisée : [Planet Emulation](https://www.planetemu.net/) (site
français, téléchargement par formulaire `POST /download/rom`).

Depuis l'[ADR 0003](adr/0003-sources-roms-multiples.md), ce document
décrit la source Planet Emu ; l'usage multi-sources (dont archive.org,
utilisé pour combler des trous DMCA) est dans [sources.md](sources.md).

Téléversement du 25 décembre 2026 (index du site daté du 25-26/03/2026).
Les fichiers sont déposés dans la bibliothèque locale `~/ROMs/<plateforme>/`
(dossier ignoré par Git, hors dépôt).

## Catégories interrogées

| Machine | Catégorie Planet Emulation |
| --- | --- |
| Amiga | Commodore Amiga - Games - [ADF] |
| Atari ST | Atari ST - Games - [ST] |
| NES | Nintendo - Nintendo Entertainment System |
| Super Nintendo | Nintendo - Super Nintendo Entertainment System |
| Mega Drive | Sega - Mega Drive - Genesis |
| Master System | Sega - Master System - Mark III |
| Game Boy | Nintendo - Game Boy (`/roms/nintendo-game-boy`) |
| Neo Geo AES/MVS | FinalBurn Neo - Arcade Games (`/roms/finalburn-neo-arcade-games`), index filtré Neo Geo |

Les index complets des catégories (slug → nom affiché) sont reconstruits via
le proxy `r.jina.ai` quand Cloudflare challenge les pages dynamiques du site
(voir « Reproduction »). Pour la Neo Geo, catégorie partagée avec d'autres
bornes, utiliser `python3 scripts/index-neogeo.py` afin de conserver uniquement
les drivers Neo Geo de FBNeo.

## Résultat du téléchargement

Chaque jeu est dans un dossier `~/ROMs/<plateforme>/<Jeu>/`. Les jeux
multi-disques ont reçu un fichier `.m3u` listant les disques dans l'ordre
(même principe que `Le Manoir de Mortevielle.m3u` existant) ; depuis la salve
« emblématiques », `cdp-download.mjs` génère ces `.m3u` automatiquement.

### Salve « emblématiques » (Amiga, Atari ST, NES — décembre 2026)

21 titres emblématiques supplémentaires (10 Amiga, 10 Atari ST, 10 NES, dont
3 doublons de titres déjà présents sur une autre machine), téléchargés via
`scripts/selection-emblematiques.tsv` + `scripts/ids-emblematiques.tsv`
(ids extraits par `scripts/ids-via-jina.sh`, puis
`node scripts/cdp-download.mjs …`). Sélection détaillée dans
[liste-jeux.md](liste-jeux.md).

Points remarquables :

- **Metroid (NES, Europe)** : retirée par DMCA → remplacée par Bionic
  Commando, Double Dragon III et Duck Hunt.
- Les multi-disques (Another World FR, Lemmings, Monkey Island FR ×4,
  Shadow of the Beast, Turrican II, Bubble and Squeak côté Amiga ;
  Another World, Prince of Persia, Lotus côté ST) ont reçu un `.m3u`.
- Deux bugs corrigés dans `cdp-download.mjs` au passage : le comptage de
  « déjà présent » ignorait les disques suivants d'un même jeu, et la clé de
  comptage entrait en collision entre plateformes pour un titre existant sur
  deux machines (Another World, Prince of Persia, Lemmings, Lotus).
- Piège renouvelé : la sélection sans newline final faisait sauter la
  dernière ligne (`read` bash) → toujours terminer les TSV par un newline.

### Amiga (31 fichiers ADF)

| Jeu | Version choisie | Disques |
| --- | --- | --- |
| Sensible World of Soccer '95-'96 | Renegade 1995 [cr QTX] | 2 |
| Alien Breed (v1.3, 1991) | Team 17 (Story Disk + Game Disks) | 3 |
| Alien Breed - Special Edition 92 | Team 17 [cr Flashtro] | 2 |
| Alien Breed II - The Horror Continues | Team 17 [cr FLT] | 3 |
| Alien Breed - Tower Assault | Team 17 [cr DLT] | 4 |
| Ruff 'n' Tumble | Renegade 1994 [cr PDX] | 2 |
| Jim Power in Mutant Planet | Loriciel 1992 [cr FLT] | 2 |
| Flashback | Delphine / U.S. Gold **FR** [cr Interpol] | 4 |
| Body Blows | Team 17 [cr CSL] | 4 |
| The Chaos Engine | Renegade 1993 [cr Flashtro] | 2 |
| MicroProse Golf v1.3 | MicroProse [cr FLT] | 3 |

Notes :

- La liste demandait « Sensible World of Soccer » sans millésime : la version
  '95-'96 (la plus répandue) a été choisie. La version originale 1994 (bêta)
  existe aussi sur le site si besoin.
- Flashback : version française préférée (quatre disques).
- Les versions 3D d'Alien Breed (exclues dans [liste-jeux.md](liste-jeux.md))
  n'ont pas été téléchargées.

### Atari ST (9 fichiers ST)

| Jeu | Version choisie | Disques |
| --- | --- | --- |
| Les Voyageurs du Temps (Future Wars) | Delphine **FR** [cr Maxi] | 3 |
| Action Fighter | Firebird [cr Replicants] | 1 |
| Eliminator | Hewson 1987 (original, non cracké) | 1 |
| Vroom | Lankhor 1991 (original, non cracké) | 1 |
| Arkanoid II - Revenge of Doh | Imagine 1988 (original, non cracké) | 1 |
| Epic | Ocean 1992 [cr Elite] | 2 |

Notes :

- **Epic (1992)(Ocean)** correspond probablement au jeu spatial recherché
  (lien MobyGames dans [liste-jeux.md](liste-jeux.md)) ; à confirmer en
  lançant le jeu.
- Éliminator, Vroom et Arkanoid II sont des disquettes unique sans crack
  nécessaire au démarrage.

### NES (6 fichiers NES, édition Europe)

| Jeu | Version |
| --- | --- |
| Castlevania | Europe |
| Super Mario Bros. | Europe |
| Super Mario Bros. 2 | Europe |
| Super Mario Bros. 3 | Europe |
| Mega Man 2 | Europe |
| Double Dragon II - The Revenge | Europe |

**Legend of Zelda manquait** : toutes les versions (1 et 2, Europe, USA,
Virtual Console, collections) sont retirées du site « à la demande des ayants
droits » (notice DMCA). **Obtenu le 2026-12-28 via archive.org** (version
(U) Prototype, smoke test RetroArch OK — voir [sources.md](sources.md)) ;
une version finale reste à chercher.

### Master System (12 fichiers SMS)

Éditions Europe / USA (aucune édition France sur le site pour ces titres).
Index complet reconstruit et persisté : `scripts/data/planetemu/index-mastersystem.tsv`
(700 entrées — la catégorie tient sur une seule page, la pagination par
lettre ne rapporte rien de plus). Sélection dans
[liste-jeux.md](liste-jeux.md#master-system) ; fichiers dans
`~/ROMs/mastersystem/<Jeu>/`.

```bash
node scripts/cdp-download.mjs scripts/selection-roms-mastersystem.tsv scripts/ids-roms-mastersystem.tsv
```

### Game Boy (12 fichiers GB)

Éditions Europe / World (Link's Awakening en version **FR**). Index complet
reconstruit et persisté : `scripts/data/planetemu/index-game-boy.tsv` (1 958 entrées).
Sélection dans [liste-jeux.md](liste-jeux.md#game-boy) ; fichiers dans
`~/ROMs/gameboy/<Jeu>/`. Core : **gambatte** (installé depuis les nightlies
Libretro `apple/osx/arm64` dans
`~/Library/Application Support/RetroArch/cores/`).

```bash
node scripts/cdp-download.mjs scripts/selection-roms-gameboy.tsv scripts/ids-roms-gameboy.tsv
```

### Neo Geo AES/MVS (13 ROM sets)

Sélection de 13 titres parents, dont **Windjammers**, détaillée dans
[liste-jeux.md](liste-jeux.md#neo-geo-aesmvs). Index filtré de 376 fiches :
`scripts/data/planetemu/index-neogeo.tsv`, reconstruit avec
`python3 scripts/index-neogeo.py` (commit FBNeo `2eec94f` épinglé, correspondant
au core installé). Salve et ids Planet Emu :
`scripts/selection-roms-neogeo.tsv` + `scripts/ids-roms-neogeo.tsv`.

```bash
node scripts/cdp-download.mjs scripts/selection-roms-neogeo.tsv scripts/ids-roms-neogeo.tsv
```

**Format particulier** : les ROM sets Neo Geo restent des `.zip` FBNeo dans
`~/ROMs/neogeo/<Jeu>/` ; les téléchargeurs les valident sans les extraire et ne
créent pas de `.m3u`. Le core est **FBNeo** et le BIOS `neogeo.zip` doit être
installé dans `~/Documents/RetroArch/system/fbneo/`, hors du dépôt.

Le 2026-12-28, Planet Emu affichait les fiches mais signalait les fichiers
« introuvables sur le serveur ». L'acquisition initiale utilise donc les mêmes
ROM sets individuels dans la collection archive.org `neogeoaesmvscomplete` ;
usage, limites et commande par nom : [sources.md](sources.md#neo-geo-aesmvs--rom-sets-et-bios).

**Résultat de l'acquisition archive.org : 13/13 ROM sets présents** dans
`~/ROMs/neogeo/` ; taille, intégrité ZIP et CRC des fichiers validés contre le
commit FBNeo `2eec94f`, sans fichier partiel restant. Windjammers a été validé
en jeu par l'utilisateur le 2026-12-28 (lancement depuis ES-DE en plein écran
sans `Cmd + Tab`, Maj droite = Insert Coin, Entrée = Start) ; les autres titres
restent à tester.

### Super Nintendo (28 fichiers SNES)

Éditions Europe / France privilégiées (Secret of Mana FR, ActRaiser FR,
Yoshi's Island et Super Metroid en FR/DE/ES) ; USA sinon (Chrono Trigger,
Illusion of Gaia, Kirby Super Star, SimAnt).

Retirées par DMCA (impossibles à télécharger) : Zelda - A Link to the Past,
Donkey Kong Country 1/2/3, F-Zero. **F-Zero obtenu le 2026-12-28 via
archive.org** (version USA, smoke test RetroArch OK — voir
[sources.md](sources.md)) ; A Link to the Past et Donkey Kong Country 1-3 :
candidats repérés sur archive.org, à télécharger.

Détail de la sélection : [liste-jeux.md](liste-jeux.md#super-nintendo).

### Mega Drive (30 fichiers MD)

Éditions Europe / France privilégiées (Comix Zone, Probotector et Landstalker
en FR/DE/ES) ; USA/World sinon.

Détail de la sélection : [liste-jeux.md](liste-jeux.md#mega-drive).

## Téléchargement d'un jeu par son nom (script `telecharger-jeu.py`)

Pour télécharger un jeu isolé sans créer de TSV à la main :

```bash
python3 scripts/telecharger-jeu.py <plateforme> "<nom du jeu>" [--source <source>] [--search-only]
# ex : python3 scripts/telecharger-jeu.py gameboy "tetris"
#      python3 scripts/telecharger-jeu.py snes "secret of mana"
#      python3 scripts/telecharger-jeu.py nes "legend of zelda" --source archiveorg
```

Source par défaut : `planetemu` (ce document) ; `--source archiveorg`
pour archive.org (voir [sources.md](sources.md)).

Le script :

1. **Recherche floue** dans l'index de la plateforme (tolère casse, accents,
   fautes de frappe, mots dans le désordre) ;
2. **Groupe les résultats par jeu** (nom de base sans suffixes région/version) ;
3. **Match unique** (score élevé + marge nette sur le 2e) → téléchargement
   direct de la version préférée ;
4. **Plusieurs jeux** → liste numérotée, choix interactif ;
5. **Version préférée** automatique : France > Europe > World > USA > Japan,
   avec pénalités pour beta/proto/pirate ;
6. Résout l'id via les caches `scripts/ids-*.tsv` et `scripts/data/planetemu/ids-cache.tsv`,
   sinon via `r.jina.ai` (ajouté au cache) ;
7. Télécharge via `cdp-download.mjs` dans `~/ROMs/<plateforme>/<jeu>/`.

Les ROMs retirées (DMCA, mention « Retirée » dans l'index) sont exclues des
résultats. Les versions pirates/hacks sont pénalisées dans le scoring.

Alias de plateformes : `gb` → gameboy, `sms` → mastersystem, `md` → megadrive,
`st` → atarist, `super-nintendo` → snes.

**Limite connue** : les jeux multi-disques (Amiga, Atari ST) apparaissent comme
plusieurs entrées distinctes (une par disque). Pour un set complet, utiliser une
salve TSV comme avant.

## Reproduction

Le site pagine ses listes par lettre (`/roms/<catégorie>?page=A` … `Z`) ;
chaque page de ROM contient un formulaire de téléchargement (identifiant
numérique). Deux protections Cloudflare compliquent le scraping :

- **HTTP 429** : limite de débit → le script met en pause et réessaie.
- **HTTP 403 « Just a moment... »** : challenge JS sur les pages dynamiques
  (`/rom/…`, `/roms/…`, `POST /download/rom`) quand le quota par IP est
  atteint ; les pages mises en cache (`/machine/…`, `/recherche/…`) passent.
  Contournement : le proxy `https://r.jina.ai/<url>` avec l'en-tête
  `X-Return-Format: html` renvoie le HTML brut, d'où le cache d'identifiants
  `scripts/ids-roms-md-snes.tsv` (slug → id), produit une fois pour toutes.

```bash
# sélection : catégorie \t slug \t plateforme \t dossier
# ids (optionnel) : slug \t id
scripts/telecharger-roms.sh scripts/selection-roms-md-snes.tsv scripts/ids-roms-md-snes.tsv

# Régénérer le cache d'ids d'une sélection via le proxy jina (idempotent) :
scripts/ids-via-jina.sh scripts/selection-emblematiques.tsv scripts/ids-emblematiques.tsv

# Première salve (Amiga, Atari ST, NES), ids générés de la même manière :
scripts/telecharger-roms.sh scripts/selection-roms.tsv scripts/ids-roms-amiga-atarist-nes.tsv

# Salve « emblématiques » (Amiga, Atari ST, NES) :
node scripts/cdp-download.mjs scripts/selection-emblematiques.tsv scripts/ids-emblematiques.tsv

# Ou, quand le challenge 403 couvre tout le site (y compris le POST) :
node scripts/cdp-download.mjs scripts/selection-roms-md-snes.tsv scripts/ids-roms-md-snes.tsv
```

Le script est idempotent (les dossiers déjà peuplés sont ignorés), gère les
429 et les 403 avec des pauses de 90 s, et vérifie chaque zip (`unzip -t`).

Quand le challenge 403 couvre tout le site (y compris `POST /download/rom`),
curl ne passe plus : on utilise alors `scripts/cdp-download.mjs`, qui pilote
un Chrome réel via le protocole CDP (le challenge se résout dans le
navigateur), reproduit le flux du site — `GET /download/quota` fournit un
`pass`, le `POST /download/rom` renvoie un `token`, le `GET` du token rend le
zip — et dézippe dans `~/ROMs`. Même principe de reprise idempotente.

Pour réobtenir un cookie de navigateur (diagnostic) :
`node scripts/planetemu-cookie.mjs <url>`.

## Anatomie d'un téléchargement

Le formulaire `downloadForm` d'une fiche ROM ne renvoie pas le zip directement :

1. `GET /download/quota` → JSON `{pass}` (ou `{blocked, retryAfter, period}`
   quand la limite à la minute / à la journée est atteinte).
2. `POST /download/rom` avec `id=<id>&pass=<pass>` → redirection vers
   `/download/rom?token=<hex>` (le lien est temporaire et propre à la
   connexion ; il reste valable plusieurs jours et accepte `Range`).
3. `GET /download/rom?token=<token>` → le zip.

Sans `pass`, le serveur répond 200 avec un corps vide : d'où un script qui
« réussit » sans rien télécharger si on saute l'étape 1.

## Workarounds connus

| Blocage | Symptôme | Contournement |
| --- | --- | --- |
| 429 rate limit | page refusée en boucle | pause + retries (dans `telecharger-roms.sh`) |
| 403 challenge sur les pages dynamiques | « Just a moment... » | proxy `r.jina.ai` + en-tête `X-Return-Format: html` |
| 403 challenge sur le POST de téléchargement | zip vide / 403 via curl | Chrome réel piloté par CDP (`cdp-download.mjs`) |
| Cookie `cf_clearance` inutile dans curl | 403 malgré le cookie | cookie lié à l'empreinte TLS du client : passer par le navigateur |
| Quota « blocked » | 200 vide ou attente demandée | lire `retryAfter` et attendre avant de réessayer |
| ROM retirée (DMCA) | notice sans formulaire | pas d'id : jeu à obtenir autrement |

Index complets reconstruits via jina et **pérennisés dans le dépôt** :
`scripts/data/planetemu/index-amiga.tsv` (34 144 entrées),
`index-atarist.tsv` (11 772), `index-nes.tsv` (4 343),
`index-megadrive.tsv` (2 804) et `index-snes.tsv` (4 074) ; format
`slug \t nom affiché`. Les reconstruire si nécessaire via le proxy jina
(cf. plus haut).

## Spécificités macOS rencontrées

- `bash` système = 3.2 : pas de `declare -A` (tableaux associatifs) → le
  script lit le cache d'ids avec `awk`.
- Pas de `timeout` GNU → utiliser le timeout de l'appelant.
- `sed` n'interprète pas `\t` dans les remplacements → extraire les TSV avec
  `python3`.
- `grep -P` absent → utiliser `awk -F'\t'`.
- Fin de fichier sans newline : `wc -l` et les boucles `while read` ratent la
  dernière ligne → toujours terminer les TSV par un newline.