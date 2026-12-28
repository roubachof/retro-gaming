#!/usr/bin/env python3
# Télécharge un jeu depuis une source de ROMs (Planet Emu par défaut,
# archive.org…) à partir de son nom (recherche floue).
#
# Usage :
#   python3 scripts/telecharger-jeu.py <plateforme> "<nom du jeu>" [--source <source>] [--search-only]
#
# Exemples :
#   python3 scripts/telecharger-jeu.py gameboy "tetris"
#   python3 scripts/telecharger-jeu.py nes "super mario bros 3"
#   python3 scripts/telecharger-jeu.py nes "legend of zelda" --source archiveorg
#   python3 scripts/telecharger-jeu.py snes "secret of mana" --search-only
#   python3 scripts/telecharger-jeu.py neogeo "Windjammers" --source archiveorg
#
# Fonctionnement :
#   1. La source fournit des entrées candidates (index local pour Planet
#      Emu, API de recherche pour archive.org — voir scripts/sources/) ;
#   2. Recherche floue et regroupement par jeu (moteur générique
#      scripts/search_engine.py) ;
#   3. Un net vainqueur → téléchargement direct de la version préférée
#      (France > Europe > World > USA > Japan) ;
#   4. Sinon → liste numérotée des jeux, l'utilisateur choisit ;
#   5. Téléchargement via la source, dans ~/ROMs/<plateforme>/<jeu>/.
#
# Limite connue : un jeu multi-disques (Amiga, Atari ST) apparaît comme
# plusieurs entrées distinctes (une par disque) ; choisir chaque disque
# séparément, ou utiliser une salve TSV pour un set complet.

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import search_engine as se
from sources import get_source, list_sources
from sources.neogeo_data import NEOGEO_ROMSET_TITLES

ROMS = Path.home() / "ROMs"
DEFAULT_SOURCE = "planetemu"

ALIASES = {
    "gb": "gameboy", "game-boy": "gameboy",
    "sms": "mastersystem", "master-system": "mastersystem",
    "md": "megadrive", "mega-drive": "megadrive", "genesis": "megadrive",
    "super-nintendo": "snes",
    "atari-st": "atarist", "st": "atarist",
    "neo-geo": "neogeo", "neo geo": "neogeo", "ng": "neogeo",
    "aes": "neogeo", "mvs": "neogeo",
}


def safe_folder_name(display, platform=None, entry=None):
    """Dossier canonique et sans séparateurs de chemin."""
    if platform == "neogeo" and entry is not None:
        canonical = NEOGEO_ROMSET_TITLES.get(entry.data.get("romset"))
        if canonical:
            return canonical
    folder = (se.base_name(display) or display).replace("/", "-").replace("\\", "-").strip()
    return folder if folder not in ("", ".", "..") else "Jeu"


def print_help(source):
    """Affiche l'aide complète : usage, sources, plateformes, options, exemples."""
    lignes_sources = []
    for s in list_sources():
        defaut = " (défaut)" if s.name == DEFAULT_SOURCE else ""
        lignes_sources.append(f"  {s.name:<12} {s.description}{defaut}")
    alias_par_plateforme = {}
    for alias, canonique in ALIASES.items():
        alias_par_plateforme.setdefault(canonique, []).append(alias)
    lignes_plateformes = []
    for plateforme, cfg in source.platforms().items():
        label = cfg.get("label", plateforme)
        alias = alias_par_plateforme.get(plateforme, [])
        suffixe = f"  (alias : {', '.join(alias)})" if alias else ""
        lignes_plateformes.append(f"  {plateforme:<13} {label:<19}{suffixe}".rstrip())
    sources_txt = "\n".join(lignes_sources)
    plateformes_txt = "\n".join(lignes_plateformes)
    print(f"""
╔══════════════════════════════════════════════════════════════════╗
║  telecharger-jeu.py — Télécharger un jeu par son nom             ║
╚══════════════════════════════════════════════════════════════════╝

USAGE
  python3 scripts/telecharger-jeu.py <plateforme> "<nom du jeu>" [options]

SOURCES
{sources_txt}

PLATEFORMES (source {source.name})
{plateformes_txt}

OPTIONS
  --source <nom>   Source à utiliser (défaut : {DEFAULT_SOURCE})
  --search-only    Affiche les résultats sans télécharger
  --help, -h       Affiche cette aide

EXEMPLES
  python3 scripts/telecharger-jeu.py gameboy "tetris"
  python3 scripts/telecharger-jeu.py nes "super mario bros 3"
  python3 scripts/telecharger-jeu.py nes "legend of zelda" --source archiveorg
  python3 scripts/telecharger-jeu.py snes "secret of mana" --search-only
  python3 scripts/telecharger-jeu.py neogeo "Windjammers" --source archiveorg

FONCTIONNEMENT
  • Recherche floue (casse, accents, typos tolérés)
  • Match unique → téléchargement direct
  • Plusieurs résultats → liste numérotée, choix interactif
  • Version préférée auto : France > Europe > World > USA > Japan
  • Pirates, hacks, protos et betas pénalisés dans le scoring

  Les jeux sont déposés dans ~/ROMs/<plateforme>/<jeu>/
""")


def main():
    # Sortie ligne par ligne (évite le buffering quand la sortie est pipée)
    sys.stdout.reconfigure(line_buffering=True)

    argv = sys.argv[1:]

    # --source <nom> (valeur séparée ou --source=<nom>) ; défaut : planetemu
    source_name = DEFAULT_SOURCE
    rest = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--source":
            if i + 1 >= len(argv):
                sys.exit("Erreur : --source attend un nom de source.")
            source_name = argv[i + 1]
            i += 2
        elif a.startswith("--source="):
            source_name = a.split("=", 1)[1]
            i += 1
        else:
            rest.append(a)
            i += 1
    argv = rest

    try:
        source = get_source(source_name)
    except ValueError as e:
        sys.exit(str(e))

    # Aide demandée explicitement ou aucun argument
    if not argv or "--help" in argv or "-h" in argv:
        print_help(source)
        sys.exit(0)

    args = [a for a in argv if not a.startswith("--")]
    search_only = "--search-only" in argv

    if len(args) < 2:
        print_help(source)
        sys.exit(1)

    platform_raw = args[0].lower()
    query = args[1]

    platform = ALIASES.get(platform_raw, platform_raw)
    if platform not in source.platforms():
        print(f"Erreur : plateforme inconnue « {platform_raw} ».\n")
        print_help(source)
        sys.exit(1)

    # Entrées candidates fournies par la source
    entries = source.search(query, platform)

    # Score tous les titres candidats. Le seuil de pertinence s'applique au
    # score brut ; une source peut ensuite rétrograder certains candidats via
    # Entry.data["score_penalty"] (classement et auto-match seulement), pour
    # garder les candidats incertains visibles et sélectionnables.
    scored = []
    for e in entries:
        brut = se.score(query, e.name)
        if brut >= se.MIN_SCORE:
            scored.append((e.id, e.name, brut - e.data.get("score_penalty", 0)))

    if not scored:
        sys.exit(f"Aucun résultat pour « {query} » sur {platform}.")

    # Grouper par jeu (nom de base)
    groups = se.group_by_base(scored)

    # Correspondance automatique : un net vainqueur (score élevé, marge
    # confortable sur le 2e jeu) → pas besoin de demander.
    top = groups[0]
    second_score = groups[1]["best_score"] if len(groups) > 1 else 0.0
    if top["best_score"] >= se.AUTO_SCORE and top["best_score"] - second_score >= se.AUTO_MARGIN:
        print(f"Correspondance unique : {top['display']}")
        group = top
    else:
        result = se.pick_group(groups[:se.MAX_RESULTS], query)
        if result is None:
            sys.exit("Annulé.")
        group = result

    entry_id, name = se.select_version(group)

    if search_only:
        print(f"\nSlug : {entry_id}")
        return

    entry = next(e for e in entries if e.id == entry_id)
    folder = safe_folder_name(name, platform, entry)
    dest = ROMS / platform / folder
    print(f"Destination : {dest}")

    ok = source.download(entry, platform, folder)
    if ok:
        print(f"\nTerminé : {dest}")
        print("Pensez à mettre à jour docs/liste-jeux.md si ce jeu y figure.")
    else:
        sys.exit("\nÉchec du téléchargement (voir messages ci-dessus).")


if __name__ == "__main__":
    main()
