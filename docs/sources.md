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
```

Source par défaut : `planetemu`. Les alias de plateformes (`gb`, `sms`,
`md`, `st`, `super-nintendo`) fonctionnent avec toutes les sources.

## Sources disponibles

| Source | `--source` | Principe | Plateformes |
| --- | --- | --- | --- |
| Planet Emulation | `planetemu` (défaut) | index local par catégorie (`scripts/data/planetemu/`), ids résolus via `r.jina.ai`, téléchargement via `cdp-download.mjs` (Chrome/CDP contre Cloudflare) | les 7 machines du projet |
| archive.org | `archiveorg` | recherche à la demande via l'API (`advancedsearch.php` puis `metadata/<id>`), filtrage par extension de fichier, téléchargement direct (pas d'anti-bot) | les 7 machines (extensions caractéristiques) |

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
