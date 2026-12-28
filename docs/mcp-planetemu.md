# Serveur MCP « Planet Emu » — idée

- **Statut** : idée, à construire dans une prochaine session.
- **Note (2026-12-28)** : l'[ADR 0003](adr/0003-sources-roms-multiples.md)
  a depuis introduit une interface `Source` multi-providers
  (`scripts/sources/`, avec Planet Emu et archive.org) ; le serveur
  pourrait exposer plusieurs sources derrière des outils unifiés plutôt
  que Planet Emu seul.
- **Liens** : [roms-planetemu.md](roms-planetemu.md) (résultats et
  workarounds), [ADR 0002](adr/0002-acquisition-roms-bibliotheque.md)
  (pourquoi cette source et cette organisation).

## Pourquoi

Aujourd'hui, tout le savoir-faire « Planet Emulation » est dispersé :

- deux scripts de téléchargement (`scripts/telecharger-roms.sh`,
  `scripts/cdp-download.mjs`) et un helper de cookie
  (`scripts/planetemu-cookie.mjs`) ;
- deux caches d'identifiants et deux sélections dans `scripts/` ;
- des index de catégories reconstruits à la main dans `/tmp/pe_index`
  (perdus entre les sessions) ;
- une cascade de contournements (429, 403 Cloudflare, quota `pass`/`token`,
  jina, CDP) connue seulement des commentaires de code et de la doc.

Un serveur MCP exposerait ce savoir-faire comme des **outils appelables** par
n'importe quelle session ou agent, sans réécrire le scraping ni les
contournements, et le rendrait réutilisable sur Windows comme sur macOS.

## Outils proposés

| Outil | Rôle |
| --- | --- |
| `planetemu_categories()` | liste les catégories et machines du site |
| `planetemu_index(machine)` | renvoie l'index `slug → nom` d'une catégorie (depuis le cache disque, reconstruit via jina si absent) |
| `planetemu_search(query, machine?)` | recherche sur `/recherche` du site, filtrée par machine |
| `planetemu_rom(slug)` | fiche d'une ROM : nom, taille, éditeur, notice DMCA le cas échéant |
| `planetemu_quota()` | quota restant (`/download/quota`) : pass disponible ou attente |
| `planetemu_download(slug, dossier)` | télécharge dans `~/ROMs/<plateforme>/<jeu>/` et dézippe, sauf les ROM sets Neo Geo conservés `.zip` pour FBNeo (flux quota → pass → token → zip, repli CDP si 403) |
| `planetemu_salve(selection, ids)` | rejoue une sélection TSV complète, de façon idempotente |

## Esquisse d'implémentation

- **Runtime** : Node + `@modelcontextprotocol/sdk`, transport stdio (même
  famille que `scripts/cdp-download.mjs`, donc réutilisation directe du code
  CDP existant).
- **Cache disque** : index de catégories et cache d'ids sous
  `scripts/data/` (ou `~/ROMs/.cache/`, à trancher) ; les TSV de sélection
  restent la source de vérité des salves.
- **Deux backends HTTP** : fetch direct (site sans challenge) et Chrome piloté
  par CDP (challenge actif) ; le serveur choisit selon le code renvoyé et
  documente le backend utilisé.
- **Politesse** : limiter les appels à la minute (le site compte), exposer
  `planetemu_quota()` pour que l'appelant sache quand insérer une pause.

## Questions ouvertes

- Où poser les caches : dans le dépôt (versionné, mais bruit) ou hors dépôt
  (`~/ROMs/.cache`, mais spécifique à une machine) ?
- Chrome visible ou headless sur Windows : le headless ne franchit pas le
  challenge Cloudflare constaté sur macOS ; vérifier côté Windows.
- `planetemu_download` renvoie-t-il le zip (base64 via CDP, lourd) ou
  uniquement l'URL du `token` que l'appelant récupère ?
- Faut-il exposer les index SNES/Mega Drive/Amiga/Atari ST d'emblée, ou
  seulement les machines déjà indexées ?

## Étapes pour la prochaine session

1. Initialiser un petit paquet (`package.json`, deps : SDK MCP uniquement).
2. Porter `cdp-download.mjs` et `telecharger-roms.sh` en fonctions du serveur.
3. Reconstruire et mettre en cache les index des cinq machines.
4. Tester sur une sélection existante (reprise idempotente, zéro doublon).
5. Documenter l'usage dans `roms-planetemu.md` et passer ce doc en statut
   « construit » si tout passe.