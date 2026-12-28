# Sources de ROMs

Le téléchargement de jeux est multi-sources depuis l'[ADR 0003](adr/0003-sources-roms-multiples.md) :
le pipeline (recherche floue, choix de la version, rangement dans
`~/ROMs/<plateforme>/<jeu>/`) est commun à toutes les sources ; chaque
source ne fournit que l'acquisition.

## Usage

```bash
python3 scripts/telecharger-jeu.py <plateforme> "<nom du jeu>" [--source <source>] [--search-only]
# ex : python3 scripts/telecharger-jeu.py gameboy "tetris"
#      python3 scripts/telecharger-jeu.py nes "legend of zelda" --source archiveorg
#      python3 scripts/telecharger-jeu.py snes "f-zero" --source archiveorg --search-only
#      python3 scripts/telecharger-jeu.py neogeo "Windjammers" --source archiveorg
```

Source par défaut : `planetemu`. Les alias de plateformes (`gb`, `sms`, `md`,
`st`, `super-nintendo`, `ng`, `neo-geo`, `aes`, `mvs`) sont résolus par le CLI
lorsque la plateforme est supportée par la source choisie.

## Sources disponibles

| Source | `--source` | Principe | Plateformes |
| --- | --- | --- | --- |
| Planet Emulation | `planetemu` (défaut) | index local par catégorie (`scripts/data/planetemu/`), ids résolus via `r.jina.ai`, téléchargement via `cdp-download.mjs` (Chrome/CDP contre Cloudflare) | les 8 machines du projet, dont l'index Neo Geo filtré |
| archive.org | `archiveorg` | recherche à la demande via l'API (`advancedsearch.php` puis `metadata/<id>`), filtrage par extension, collections de ROM sets pour la Neo Geo, téléchargement direct avec 3 tentatives | les 8 machines (extensions caractéristiques et collection Neo Geo) |
| Atari ST Public Floppy DB | `flopdb` | index CSV par lettre (`ataristdb.sidecartridge.com/db/<lettre>.csv`) mis en cache (`scripts/data/flopdb/`, ignoré par Git), téléchargement direct des `.ST` | Atari ST uniquement |
| Amiga 500 Archive | `a500a` | recherche `items.php?search=…` (HTML), download `dl.php?id=…` → zip inspecté avant extraction (`.adf` extraits, `.scp` refusés) | Amiga uniquement |

Le détail de la source Planet Emulation (versions choisies, anatomie du
téléchargement, workarounds) reste dans [roms-planetemu.md](roms-planetemu.md).

## archive.org : fonctionnement et limites

- Recherche sur les titres d'items (`mediatype:software`), puis inspection
  des fichiers de chaque item ; les métadonnées sont mises en cache dans
  `scripts/data/archiveorg/meta/` (ignoré par Git, reconstruit
  automatiquement).
- Filtrage par extension selon la plateforme ; pour les `.zip`,
  l'extension interne (« X.nes.zip ») sert de signal : un « X.gba.zip »
  est écarté d'une recherche « nes ».
- Les zips au contenu incertain sont rétrogradés dans les résultats
  (`score_penalty`) ; après dézippage, le contenu est vérifié et le
  téléchargement est annulé (avec nettoyage du dossier) si aucun fichier
  de la plateforme n'est trouvé.
- Taille maximale acceptée : 500 Mo (au-delà, téléchargement refusé).
- Dépôts communautaires au nommage irrégulier, items parfois trompeurs :
  le choix interactif et la validation après dézippage limitent les
  erreurs sans les éliminer. Un jeu multi-disques apparaît comme
  plusieurs entrées distinctes.

Trous DMCA comblés via archive.org le 2026-12-28 : **Zelda NES**
(version (U) Prototype) et **F-Zero SNES** (USA), tous deux validés par
smoke test RetroArch. Candidats repérés pour *A Link to the Past*
((U) [!]) et *Donkey Kong Country*.

## Neo Geo AES/MVS : ROM sets et BIOS

- **Planet Emu** range ces jeux dans `finalburn-neo-arcade-games`, catégorie
  partagée avec d'autres bornes. `scripts/index-neogeo.py` croise les fiches du
  site avec les drivers `d_neogeo.cpp` de FBNeo pour produire l'index filtré
  `scripts/data/planetemu/index-neogeo.tsv` (376 entrées au 2026-12-28).
  Le générateur épingle le commit FBNeo `2eec94f` (celui du core installé) et
  échoue si l'un des 13 ROM sets de la sélection manque.
- **archive.org** interroge directement la collection `neogeoaesmvscomplete`
  et son répertoire `Neo Geo AES - MVS/Final Burn Neo romset/`, sans télécharger
  la collection complète. Il applique le même index de drivers (167 ROM sets
  exposés) et partage les titres canoniques avec le CLI : les 13 jeux de la
  sélection aboutissent au même dossier avec les deux sources. Les autres titres restent recherchables
  par leur slug FBNeo (par exemple `mslug4`).
- Les ROM sets `.zip` sont **conservés sous leur nom d'origine**, validés avec
  `unzip -tq`, puis déposés dans `~/ROMs/neogeo/<Jeu>/`. Ils ne sont ni extraits
  ni transformés en `.m3u`. Cette exception vaut pour les deux providers et les
  deux téléchargeurs Planet Emu.
- Le BIOS `neogeo.zip` est exclu des résultats de jeux. Pour FBNeo, l'installer
  dans `~/Documents/RetroArch/system/fbneo/neogeo.zip` ; il reste hors du dépôt.
- Les téléchargements archive.org sont limités à 500 Mo par fichier et font
  trois tentatives avec suppression du fichier partiel en cas de coupure.
- Le 2026-12-28, les fiches Planet Emu répondaient mais les fichiers étaient
  signalés « introuvables sur le serveur » : archive.org a été utilisé pour
  l'acquisition. La salve Planet Emu reste rejouable quand le site sera rétabli.

## Atari ST Public Floppy DB : fonctionnement et limites

- Index construit automatiquement au premier usage (36 CSV, ~3 400
  entrées), cache dans `scripts/data/flopdb/index.tsv` (ignoré par Git) ;
  pour le reconstruire, supprimer ce fichier.
- Téléchargement direct des images `.ST`, sans anti-bot ; taille vérifiée
  après téléchargement (10 Mo max).
- **Titres parfois abrégés** : ex. Super Off Road y est listé
  « Ivan Stewart Ironman » — le chercher avec `ivan stewart`. Attention :
  la requête « super off road » matche un **autre** jeu de la base
  (« Super Off-Road Racer », Medway) et l'auto-match le téléchargerait
  sans confirmation.
- **Disques compilation** : un même `.ST` peut contenir plusieurs jeux
  (ex. `AUTOMATION/A_423.ST` = Super Off Road + utilitaire Jupiter
  Masterdrive + docs) ; la base mappe chaque titre au disque qui le
  contient. Inspecter le contenu du disque après téléchargement si besoin.
- Mono-plateforme : Atari ST uniquement.

## Amiga 500 Archive : fonctionnement et limites

- Recherche via `items.php?search=<requête>` (insensible à la casse, par
  sous-chaîne, multi-mots en ET) ; téléchargement via `dl.php?id=…` → zip
  dont le nom réel est dans l'en-tête Content-Disposition. Pas d'anti-bot
  constaté, pas de cache d'index (recherche à la demande).
- **Formats mixtes** : certains items sont des `.adf` prêts à jouer
  (ex. Flashback 4 disques, Alien Breed 1/2), d'autres des dumps `.scp`
  SuperCard Pro non jouables directement (ex. Cannon Fodder 1ʳᵉ release,
  Lemmings 1/2). Le provider inspecte le zip **avant** extraction et
  refuse proprement les `.scp` (conversion requise), sans rien écrire
  dans la bibliothèque.
- **Releases homonymes** : plusieurs items peuvent partager le même titre
  avec des formats différents (Cannon Fodder existe en .scp et en .adf) —
  indistinguables avant téléchargement ; en cas de refus .scp, retenter
  via l'API de la source avec l'id de l'autre release.
- Les résultats du site varient parfois entre requêtes identiques.
- Multi-disques : les `.adf` extraits reçoivent un `.m3u` listant les
  disques dans l'ordre (convention ADR 0002), validé par smoke test PUAE.
- Mono-plateforme : Amiga uniquement. Collection A500 « testée », non
  exhaustive (recherche plafonnée à ~50 résultats).

## Ajouter une source

Implémenter `scripts/sources/<ma-source>.py` (classe héritant de `Source`,
définie dans `scripts/sources/base.py`) :

- `platforms()` : plateformes canoniques → configuration propre à la source ;
- `search(query, platform)` : entrées candidates (`Entry(id, name, data)`) —
  index complet ou API de recherche, au choix ; la clé optionnelle
  `data["score_penalty"]` rétrograde des candidats incertains ;
- `download(entry, platform, folder)` : dépose les fichiers dans
  `~/ROMs/<plateforme>/<folder>/`, de façon idempotente.

Puis enregistrer la source dans `scripts/sources/__init__.py`. Le moteur
de recherche (`scripts/search_engine.py`) et le CLI n'ont pas à changer.
