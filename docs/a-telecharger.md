# Fichiers à télécharger

File persistante des téléchargements demandés. Ajouter les nouvelles
demandes dans « En attente » et n'y cocher une entrée qu'après avoir vérifié
le fichier téléchargé ; les entrées vérifiées sont déplacées dans
« Téléchargés (vérifiés) ».

## En attente

_(aucune demande en attente)_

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

- [x] **Atari ST — Ivan Ironman Stewart's Super Off Road (1990)(Virgin)**
  - Fichier obtenu : `A_423.ST` (819 200 octets, format 800 Ko
    10 secteurs/piste) dans `~/ROMs/atarist/Super Off Road/`
  - Source : [Atari ST Public Floppy DB](https://ataristpublicfloppydb.sidecartridge.com/)
    (`--source flopdb`), entrée « Ivan Stewart Ironman »
    (`AUTOMATION/A_423.ST`)
  - Contenu du disque (parse FAT12) : **le jeu** (`I.PRG` 163 Ko, `IVAN.VAP`,
    `TITLES.XX`, `TRACK1-8.XX`) + utilitaire `JUPITER.DRV/` (Jupiter
    Masterdrive) + docs (`JUDGE.DOC`, `RUN.DOC`, `TIGER.DOC`) ; boot via
    `AUTO/423.PRG`
  - Vérifications : 2026-12-28 — smoke test RetroArch + hatariB OK
    (processus vivant 15 s, aucune erreur) ; idempotence OK (re-jeu → SKIP)
  - Historique : Planet Emu en panne le 2026-12-28 (404 ×3, « problème
    matériel » — id `225235` en cache dans `scripts/data/planetemu/ids-cache.tsv`
    pour retenter la release `[cr Empire]` plus tard) ; archive.org sans
    image disquette exploitable (version HD + dump brut uniquement).
    Résolu via la Floppy DB.
  - Pièges documentés dans [sources.md](sources.md) : la base liste le jeu
    sous le titre abrégé « Ivan Stewart Ironman » (commande :
    `python3 scripts/telecharger-jeu.py atarist "ivan stewart" --source flopdb`) ;
    la requête « super off road » matche un **autre** jeu (« Super Off-Road
    Racer », Medway) et l'auto-match le téléchargerait sans confirmation.
    Le dossier a été **renommé en « Super Off Road »** le 2026-12-28 (le CLI
    en dérive « Ivan Stewart Ironman » depuis le titre de la base) :
    attention, un re-lancement de la commande re-téléchargerait dans
    « Ivan Stewart Ironman » (l'idempotence repose sur le nom du dossier) ;
    smoke test re-validé depuis le nouveau chemin.

- [x] **Amiga — Cannon Fodder 1 (Sensible + Virgin)** *(download de preuve du provider `a500a`)*
  - Fichiers obtenus : `Cannon Fodder 1 (Sensible + Virgin) A/B/C.adf`
    (3 × 901 120 octets, format ADF 880 Ko standard) + `Cannon Fodder.m3u`
    généré automatiquement (convention ADR 0002, disques dans l'ordre A/B/C)
  - Source : [Amiga 500 Archive](https://amiga500archive.com/) (`--source a500a`),
    release `dl.php?id=EHLKFFJFG`
  - Destination : `~/ROMs/amiga/Cannon Fodder/`
  - Vérifications : 2026-12-28 — smoke test RetroArch + PUAE OK **sur le
    .m3u** (processus vivant 15 s, Kickstart `kick34005.A500`, aucune
    erreur) ; idempotence OK (re-jeu → SKIP)
  - Notes : la 1ʳᵉ release du site (autre id) est en `.scp` SuperCard Pro →
    refusée proprement par le provider via le CLI (rien écrit, message
    explicite) ; la release ADF a été téléchargée via l'API de la source
    directement, les releases homonymes étant indistinguables via le CLI
    avant téléchargement. Jeu absent de la bibliothèque, ajouté à titre de
    preuve du provider (4ᵉ source).
