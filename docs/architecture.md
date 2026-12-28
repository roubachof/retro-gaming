# Architecture

## Objectif

Parcourir une bibliothèque de jeux et lancer un titre facilement, sans devoir
reconfigurer son émulateur à chaque fois. L'utilisation quotidienne ne doit pas
dépendre d'un assistant IA ; celui-ci peut aider à préparer, documenter et
dépanner l'installation.

## Composants envisagés

```text
Joueur
  |
  v
Interface de bibliothèque : ES-DE
  | sélectionne un jeu
  v
Émulateur : RetroArch et ses modules
  | lit les fichiers nécessaires
  v
Jeux + fichiers système + sauvegardes + configuration
```

- **ES-DE** présenterait les jeux et permettrait de les lancer.
- **RetroArch** exécuterait les modules d'émulation adaptés aux machines.
- **Jeux et fichiers système** seraient fournis séparément par l'utilisateur.
- **Sauvegardes et configuration** resteraient accessibles pour faciliter les
  copies de sécurité et la migration vers une autre machine.

Cette orientation est validée, mais son fonctionnement reste à vérifier par
des essais. Un émulateur distinct pourra être envisagé si un jeu ou une machine
le nécessite. Voir
[ADR 0001](adr/0001-interface-et-emulation.md).

## Périmètre et contraintes

| Machine | Première cible | Point d'attention |
| --- | --- | --- |
| Atari ST | macOS | Versions de TOS, disquettes et commandes à vérifier. |
| Amiga | macOS | Kickstart, modèles et jeux sur plusieurs disquettes. |
| Super Nintendo | macOS | Choix du module et configuration de la manette. |
| NES | macOS | Choix du module et configuration de la manette. |
| Mega Drive | macOS | Choix du module et configuration de la manette. |
| Master System | macOS | Module Genesis Plus GX et configuration de la manette. |
| Game Boy | macOS | Module gambatte et configuration de la manette. |
| Neo Geo (AES/MVS) | macOS | ROM sets `.zip` FBNeo et BIOS `neogeo.zip` ; Windjammers validé, autres jeux à tester. |

Windows est une deuxième cible, à valider séparément : chemins, installation,
modules et périphériques peuvent différer. Une même organisation de bibliothèque
est souhaitable, sans supposer que les exécutables ou toute la configuration
seront directement interchangeables.

## Organisation visée

- Conserver les jeux par machine dans un dossier choisi lors de l'installation.
- Pour la Neo Geo, conserver chaque ROM set `.zip` FBNeo dans son dossier de jeu,
  sans l'extraire, et installer le BIOS séparément dans le dossier système.
- Distinguer les jeux, les fichiers système, les sauvegardes et la configuration.
- Documenter les chemins réellement utilisés sur chaque plateforme, sans imposer
  de chemin propre à un ordinateur dans les documents partagés.
- Garder les jeux, fichiers système et sauvegardes personnelles
  hors des fichiers distribués avec le projet.
- Prévoir la configuration des manettes et, pour les ordinateurs, l'accès au
  clavier, à la souris et au changement de disquette lorsque nécessaire.

Les formats précis, les dossiers et les modules seront choisis après un premier
essai et notés dans le [suivi](suivi-installation.md).

Un `.gitignore` exclut les dossiers personnels et les formats courants de jeux
et de sauvegardes. Vérifier également les fichiers avant publication : cette
protection ne couvre pas nécessairement tous les formats.

## Critères de réussite

1. Sur macOS, lancer au moins un jeu personnel pour chacune des huit machines
   depuis une interface commune.
2. Vérifier les commandes et une sauvegarde adaptée à chaque jeu testé.
3. Documenter les étapes et les fichiers nécessaires pour reproduire le résultat.
4. Tester ensuite le même parcours sur Windows et documenter les différences.

Ces critères sont des objectifs ; la compatibilité avec tous les jeux n'est pas
garantie.
