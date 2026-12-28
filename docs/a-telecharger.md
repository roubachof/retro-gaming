# Fichiers à télécharger

File persistante des téléchargements demandés. Ajouter les nouvelles
demandes dans « En attente » et n'y cocher une entrée qu'après avoir vérifié
le fichier téléchargé ; les entrées vérifiées sont déplacées dans
« Téléchargés (vérifiés) ».

## En attente

- [ ] **Atari ST — Ivan Ironman Stewart's Super Off Road (1990)(Virgin)**
  - Fichier attendu : image disquette `.st` (releases `[cr Empire]` ou
    `[cr Klapauzius][t]` — les versions crackées démarrent de façon fiable
    sur émulateur)
  - Source principale : [Planet Emulation](https://www.planetemu.net/rom/atari-st-games-st/ivan-ironman-stewart-s-super-off-road-1990-virgin-cr-empire)
  - Slug : `ivan-ironman-stewart-s-super-off-road-1990-virgin-cr-empire`
  - ID Planet Emulation : `225235` (dans `scripts/data/planetemu/ids-cache.tsv`)
  - Destination : `~/ROMs/atarist/Ivan Ironman Stewart's Super Off Road/`
  - archive.org (demande initiale) : pas d'image disquette exploitable —
    seulement une version « installation disque dur » (item
    `atarist-hd-gemdos-gemdrive-iisor`, `IISOR.ZIP` 445 Ko, RUNME.TOS +
    données : ne se lance pas via ES-DE/hatariB qui attendent des images
    `.st`) et un dump brut SuperCard Pro de 96 Mo en `.7z` (item
    `Super_Off_Road_16_Blitz_Tronix_AtariST_DiskImage`, à convertir avec
    des outils spécialisés). Les autres items « Super Off Road » sont C64
    (`.d64`), Mega Drive (`.bin`), Game Boy, ZX Spectrum (`.tap`), Lynx
    (`.lnx`) ou PC.
  - Dernier essai : 2026-12-28 — tentative Planet Emu (choix utilisateur)
    arrêtée après 3 échecs 404 consécutifs ; le site affiche « téléchargements
    temporairement indisponibles » (problème matériel, même panne que
    Barbarian le jour même). Le quota répond pourtant (pass valide) : à
    retenter quand le site sera réparé.
  - Commande de reprise depuis la racine du dépôt :

    ```bash
    python3 scripts/telecharger-jeu.py atarist "super off road"
    ```

## Téléchargés (vérifiés)

- [x] **Atari ST — Stunt Car Racer (1989)(Micro Style)[a2]**
  - Fichier obtenu : `Stunt_Car_Racer_1989_Micro_Style_a2.st` (360 Ko,
    authentifié « Atari-ST floppy 360k » par `file`)
  - Source : [archive.org](https://archive.org/details/Stunt_Car_Racer_1989_Micro_Style_a2)
    (demande initiale honorée sur cette source)
  - Destination : `~/ROMs/atarist/Stunt Car Racer 1989 Micro Style a2/`
  - Vérifications : 2026-12-28 — smoke test RetroArch + hatariB OK
    (processus vivant 15 s, aucune ligne d'erreur) ; la release `[a2]`
    figure aussi dans l'index Planet Emu (`stunt-car-racer-1989-micro-style-a2`)
  - Commande ayant servi (requête « stunt car » qui remonte le `.st` direct ;
    « stunt car racer » ne remonte que un zip incertain de 5,8 Mo) :

    ```bash
    python3 scripts/telecharger-jeu.py atarist "stunt car" --source archiveorg
    ```

- [x] **Atari ST — Barbarian (réédition Kixx KlassiX de Barbarian: The Ultimate Warrior)**
  - Fichier obtenu : `Barbarian_KixxKlassiX_Disk1of1_Rev_Set2_AtariST_Dump1.st`
    (369 152 octets, authentifié « Atari-ST floppy 360k » par `file`)
  - Source : [archive.org](https://archive.org/details/Barbarian_Kixx_KlassiX_AtariST_DiskImage)
    (collection `ataridiskimages`, dump de mikerochip ; l'item propose aussi
    un `.stx` de preservation et des dumps bruts GreaseWeazle en `.7z`)
  - Destination : `~/ROMs/atarist/Barbarian/`
  - Vérifications : 2026-12-28 — smoke test RetroArch + hatariB OK
    (processus vivant 15 s, aucune ligne d'erreur)
  - Notes : la demande initiale visait la release Planet Emu
    « Barbarian (1987)(Palace) » (slug `barbarian-1987-palace`, id `219883`
    toujours en cache dans `scripts/data/planetemu/ids-cache.tsv`) ; sur
    archive.org, les items « Palace » sont CPC (`.dsk`) ou C64 (`.d64`) et
    seule la réédition **Kixx KlassiX** (même jeu) existe en image disquette
    ST. L'item n'est pas remonté par le CLI (la recherche API porte sur les
    titres d'items, le scoring sur les noms de fichiers — tokenisation
    différente, limitation connue) : téléchargement effectué via l'API de
    la source `archiveorg` directement (même code de download, cache et
    idempotence).
  - Reproduction : item `Barbarian_Kixx_KlassiX_AtariST_DiskImage`,
    fichier `Barbarian_KixxKlassiX_Disk1of1_Rev_Set2_AtariST_Dump1.st`,
    dossier `Barbarian`.
