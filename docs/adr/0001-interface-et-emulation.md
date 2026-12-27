# ADR 0001 — Interface et émulation multiplateformes

- **Date** : 2026-12-25
- **Statut** : accepté le 2026-12-25

## Contexte

Le projet doit simplifier l'accès aux jeux Atari ST, Amiga, Super Nintendo, NES
et Mega Drive. La première plateforme visée est macOS ; Windows est une cible
ultérieure. L'objectif est de réutiliser les outils existants plutôt que de
développer un émulateur ou une interface sans nécessité démontrée.

## Décision

Évaluer ES-DE comme interface de bibliothèque et RetroArch avec ses modules
d'émulation comme moteur principal. Commencer les essais sur macOS, puis
vérifier le fonctionnement et documenter les différences sur Windows. Utiliser
un émulateur distinct si les essais montrent qu'il répond mieux à un besoin.

Cette orientation a été validée. Les essais restent nécessaires pour confirmer
les modules et le parcours de lancement, et pourront conduire à la réviser.

## Alternatives considérées

- **OpenEmu sur Mac** : interface simple, mais limitée à macOS et ne couvrant
  pas à elle seule toutes les machines recherchées.
- **Émulateurs distincts sans interface commune** : permet des choix par
  machine, mais risque de compliquer le lancement et la configuration.
- **Windows dans Parallels dès le départ** : ajoute une couche à gérer alors
  qu'une solution native macOS est envisageable ; reste une option si un besoin
  précis le justifie.
- **Développer une interface ou un émulateur** : effort supplémentaire à éviter
  tant que les solutions existantes n'ont pas été évaluées.

## Conséquences

- Une bibliothèque commune peut offrir une expérience cohérente sur les deux
  plateformes, mais l'installation et certains réglages resteront spécifiques.
- Les fichiers de jeux et certains fichiers système ne sont pas inclus dans
  le projet.
- La compatibilité des modules, des jeux, des manettes et des sauvegardes doit
  être vérifiée en pratique, notamment pour l'Atari ST et l'Amiga.
- Le suivi des essais et les instructions d'installation devront être maintenus
  à mesure que les choix seront confirmés.

## Références

- [ES-DE](https://www.es-de.org/) et son
  [guide utilisateur](https://docs.es-de.org/userguide/)
- [RetroArch](https://www.retroarch.com/)
- [OpenEmu](https://openemu.org/)
