# ADR 0003 — Sources de ROMs multiples (architecture par providers)

- **Date** : 2026-12-28
- **Statut** : accepté le 2026-12-28

## Contexte

L'ADR 0002 a fait de Planet Emulation la source principale, en citant
archive.org et Myrient comme compléments possibles pour les ROMs retirées
(DMCA). Or tout le savoir-faire d'acquisition est aujourd'hui couplé à
Planet Emulation dans les scripts : URLs et catégories dans
`telecharger-jeu.py`, flux de téléchargement `quota → pass → token` et
contournement Cloudflare dans `cdp-download.mjs`, index reconstruits via
`index-via-jina.py`.

Deux événements motivent l'ouverture à d'autres sources :

- les trous DMCA assumés dans l'ADR 0002 (Zelda NES, A Link to the Past,
  Donkey Kong Country 1-3, F-Zero) restent à combler ;
- **Myrient a fermé le 31 mars 2026** (coûts de stockage) : le site ne
  sert plus qu'une page de fermeture, y compris sur ses URLs profondes.

## Décision

1. **Interface `Source`** (`scripts/sources/base.py`) : toute source
   implémente `platforms()` (plateformes canoniques → configuration propre
   à la source), `search(query, platform)` (entrées candidates ; la source
   peut ignorer `query` et renvoyer son index complet) et `download(entry,
   platform, folder)` (idempotent, dépose dans
   `~/ROMs/<plateforme>/<jeu>/`). L'identifiant d'une entrée (`Entry.id`)
   est **opaque** pour le pipeline générique : slug Planet Emu, couple
   `identifiant/fichier` archive.org…
2. **Pipeline générique inchangé** (`scripts/search_engine.py`) : recherche
   floue, regroupement par jeu, préférence de version (France > Europe >
   World > USA > Japan), choix interactif. L'organisation de la
   bibliothèque de l'ADR 0002 est inchangée.
3. **Planet Emulation encapsulé** dans `scripts/sources/planetemu.py` :
   index, cache d'ids, résolution via `r.jina.ai` et téléchargement (qui
   délègue toujours à `cdp-download.mjs`). Comportement strictement
   inchangé ; `telecharger-jeu.py` devient un CLI fin avec `--source`
   (défaut : `planetemu`).
4. **État par source** dans `scripts/data/<source>/` : les index Planet
   Emu déménagent dans `scripts/data/planetemu/` ; le cache de
   métadonnées archive.org vit dans `scripts/data/archiveorg/meta/`
   (ignoré par Git).
5. **archive.org comme deuxième source** (`scripts/sources/archiveorg.py`) :
   pas d'index statique mais une recherche à la demande via l'API
   (`advancedsearch.php` puis `metadata/<identifiant>`), filtrée par
   extension de fichier selon la plateforme ; téléchargement direct (pas
   d'anti-bot).
6. **Salves TSV existantes inchangées** : elles restent implicitement
   « Planet Emu » et continuent de passer par `telecharger-roms.sh` /
   `cdp-download.mjs`. Le jour où une salve mêlera plusieurs sources,
   elle portera sa source (colonne dédiée ou fichier par source) — à
   trancher dans un ADR remplaçant si besoin.

## Alternatives considérées

- **Myrient** : fermée le 31 mars 2026, inutilisable.
- **Dupliquer `telecharger-jeu.py` par source** : écarté, les copies
  divergeraient (scoring, préférence de version, gestion des
  multi-disques).
- **Serveur MCP d'abord** ([mcp-planetemu.md](../mcp-planetemu.md)) :
  écarté pour cette session, trop gros d'un coup ; le serveur pourra
  s'appuyer sur l'interface `Source` pour exposer plusieurs sources
  derrière des outils unifiés.

## Conséquences

- Ajouter une source = implémenter `platforms()`, `search()` et
  `download()` ; le moteur de recherche et le rangement sont partagés.
- L'interface `search(query, platform)` couvre deux styles de sources :
  index local complet (Planet Emu) et API de recherche à la demande
  (archive.org).
- Les contournements anti-bot de Planet Emulation restent confinés dans
  `sources/planetemu.py` et `cdp-download.mjs`.
- Les commandes documentées qui référencent `scripts/data/index-*.tsv`
  sont mises à jour vers `scripts/data/planetemu/index-*.tsv`.
- archive.org étant des dépôts communautaires au nommage irrégulier, le
  filtrage par extension et la validation après dézippage limitent les
  erreurs de plateforme, sans les éliminer.
