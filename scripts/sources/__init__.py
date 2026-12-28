"""Registre des sources de ROMs disponibles (voir docs/adr/0003)."""

from .base import Entry, Source  # noqa: F401  (ré-exportés pour les appelants)
from .archiveorg import ArchiveOrgSource
from .planetemu import PlanetEmuSource

_SOURCES: dict[str, Source] = {}


def _register(source: Source) -> None:
    _SOURCES[source.name] = source


_register(PlanetEmuSource())
_register(ArchiveOrgSource())


def get_source(name: str) -> Source:
    """Retourne la source désignée par son nom (ex. « planetemu »)."""
    try:
        return _SOURCES[name]
    except KeyError:
        disponibles = ", ".join(sorted(_SOURCES))
        raise ValueError(
            f"Erreur : source inconnue « {name} ».\nSources disponibles : {disponibles}"
        )


def list_sources() -> list[Source]:
    return [_SOURCES[k] for k in sorted(_SOURCES)]
