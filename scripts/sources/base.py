"""Interface commune des sources de ROMs (voir docs/adr/0003-sources-roms-multiples.md)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class Entry:
    """Une entrée candidate renvoyée par une source.

    id   : identifiant opaque pour la source (slug Planet Emu,
           « identifiant/fichier » archive.org…) ; le pipeline générique
           ne l'interprète pas.
    name : nom affiché, utilisé par la recherche floue et le regroupement.
    data : données propres à la source (ex. identifiant et nom de fichier
           archive.org, taille…) ; la clé optionnelle « score_penalty »
           (nombre) est soustraite au score pour le classement et l'auto-match
           (le seuil minimal de pertinence s'applique au score brut), pour
           rétrograder des candidats incertains sans les masquer.
    """

    id: str
    name: str
    data: dict = field(default_factory=dict)


class Source(ABC):
    """Une source de ROMs (Planet Emu, archive.org…).

    Les plateformes sont canoniques (nes, snes, gameboy…) : chaque source
    les traduit dans son propre vocabulaire. Les fichiers sont toujours
    déposés dans ~/ROMs/<plateforme>/<jeu>/ (ADR 0002).
    """

    name: str = ""          # identifiant court, utilisé par --source
    description: str = ""   # une ligne, affichée dans l'aide

    @abstractmethod
    def platforms(self) -> dict[str, dict]:
        """Plateformes supportées : canonique → configuration de la source."""

    @abstractmethod
    def search(self, query: str, platform: str) -> list[Entry]:
        """Entrées candidates pour la requête sur la plateforme.

        La source peut ignorer `query` et renvoyer son index complet :
        le moteur de recherche générique (search_engine.py) se charge du
        classement.
        """

    @abstractmethod
    def download(self, entry: Entry, platform: str, folder: str) -> bool:
        """Dépose les fichiers du jeu dans ~/ROMs/<platform>/<folder>/.

        Doit être idempotent : ignorer si la destination est déjà peuplée.
        Retourne True en cas de succès (ou de skip), False sinon.
        """
