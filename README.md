# Ma collection de jeux rétro

Un espace pour retrouver et lancer simplement mes jeux préférés sur Atari ST,
Amiga, Super Nintendo, NES, Mega Drive, Master System, Game Boy et Neo Geo
(AES/MVS).

Le projet vise d'abord une installation sur macOS, puis une utilisation sur
Windows lorsque celle-ci aura été testée.

## Documents du projet

- [Reprendre le travail](NEXT-SESSION.md) : point d'entrée d'une nouvelle
  session ; où on en est resté et les tâches suivantes.
- [Architecture](docs/architecture.md) : composants et organisation.
- [Jeux recherchés](docs/liste-jeux.md) : liste des titres souhaités par machine.
- [Suivi de l'installation](docs/suivi-installation.md) : étapes et état réel.
- [Téléchargement des ROMs](docs/roms-planetemu.md) : source, versions
  choisies et résultat du téléchargement depuis Planet Emulation.
- [Sources de ROMs](docs/sources.md) : usage multi-sources (Planet Emu,
  archive.org, Atari ST Floppy DB, Amiga 500 Archive), limites et ajout
  d'une source (ADR 0003).
- [Serveur MCP « Planet Emu »](docs/mcp-planetemu.md) : idée de serveur
  dédié à la source, pour la prochaine session.
- [Décisions d'architecture](docs/adr/README.md) : décisions et propositions.

L'architecture est validée. ES-DE est installé et a été lancé sur le Mac ;
RetroArch était déjà présent et a été conservé. Les modules d'émulation sont
installés (dont gambatte pour la Game Boy et FBNeo pour la Neo Geo). Un
démarrage automatique d'un jeu Atari a été essayé, et un smoke test de
lancement (RetroArch en CLI) a été fait pour les sept machines historiques ;
Windjammers (Neo Geo) a ensuite été validé par un test utilisateur, y compris
son lancement depuis ES-DE en plein écran et ses commandes clavier. Les autres
jeux, les manettes et les sauvegardes restent à valider.

Le fichier `.gitignore` exclut les dossiers de jeux, fichiers système et
sauvegardes, ainsi que plusieurs formats courants. Il ne garantit pas à lui seul
qu'aucun fichier privé ne sera publié : vérifier le contenu
avant tout ajout à Git ou toute publication.
