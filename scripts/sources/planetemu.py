"""Source Planet Emulation (https://www.planetemu.net).

Encapsule tout le savoir-faire propre à la source, déplacé depuis
scripts/telecharger-jeu.py (ADR 0003) : index par catégorie, cache
d'identifiants numériques, résolution via le proxy r.jina.ai, et
téléchargement (délégué à scripts/cdp-download.mjs, qui franchit le
challenge Cloudflare via Chrome/CDP). Voir docs/roms-planetemu.md pour
l'anatomie du téléchargement et les workarounds.
"""

import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .base import Entry, Source

ROOT = Path(__file__).resolve().parent.parent.parent  # racine du dépôt
SCRIPTS = ROOT / "scripts"
DATA = SCRIPTS / "data" / "planetemu"
BASE = "https://www.planetemu.net"
IDS_CACHE = DATA / "ids-cache.tsv"


class PlanetEmuSource(Source):
    name = "planetemu"
    description = "Planet Emulation (planetemu.net), index local par catégorie"

    PLATFORMS = {
        "gameboy":      {"cat": "nintendo-game-boy",                                 "index": "index-game-boy.tsv",      "label": "Game Boy"},
        "nes":          {"cat": "nintendo-nintendo-entertainment-system",            "index": "index-nes.tsv",           "label": "Nintendo NES"},
        "snes":         {"cat": "nintendo-super-nintendo-entertainment-system",      "index": "index-snes.tsv",          "label": "Super Nintendo"},
        "megadrive":    {"cat": "sega-mega-drive",                                   "index": "index-megadrive.tsv",     "label": "Sega Mega Drive"},
        "mastersystem": {"cat": "sega-master-system",                                "index": "index-mastersystem.tsv",  "label": "Sega Master System"},
        "amiga":        {"cat": "commodore-amiga-games-adf",                         "index": "index-amiga.tsv",         "label": "Commodore Amiga"},
        "atarist":      {"cat": "atari-st-games-st",                                 "index": "index-atarist.tsv",       "label": "Atari ST"},
        "neogeo":       {"cat": "finalburn-neo-arcade-games",                        "index": "index-neogeo.tsv",        "label": "SNK Neo Geo (AES/MVS)"},
    }

    def platforms(self):
        return self.PLATFORMS

    def search(self, query, platform):
        # Planet Emu expose un index complet par catégorie : on le renvoie
        # tel quel (query ignorée), le moteur générique se charge du classement.
        return self._load_index(platform)

    def _load_index(self, platform):
        cfg = self.PLATFORMS[platform]
        path = DATA / cfg["index"]
        if not path.exists():
            if platform == "neogeo":
                reconstruction = f"python3 scripts/index-neogeo.py {path}"
            else:
                reconstruction = (
                    f"python3 scripts/index-via-jina.py {cfg['cat']} {path}"
                )
            sys.exit(
                f"Erreur : index introuvable : {path}\n"
                f"Reconstruire via : {reconstruction}"
            )
        entries = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if "\t" in line:
                slug, name = line.split("\t", 1)
                # Ignorer les ROMs retirées du site (DMCA) : « Retirée » en fin de nom
                if "retir" in name.lower():
                    continue
                entries.append(Entry(
                    id=slug,
                    name=name,
                    data={"romset": slug} if platform == "neogeo" else {},
                ))
        return entries

    # --- identifiants numériques (cache + résolution via r.jina.ai) ---

    def _merge_ids_file(self, cache, path):
        if not path.exists():
            return
        for line in path.read_text(encoding="utf-8").splitlines():
            if "\t" in line:
                slug, id_ = line.split("\t", 1)
                if id_ and id_ != "FAIL" and slug not in cache:
                    cache[slug] = id_

    def _load_ids_cache(self):
        """Charge tous les caches d'ids existants (slug → id), première occurrence gagnante."""
        cache = {}
        for path in sorted(SCRIPTS.glob("ids-*.tsv")):
            self._merge_ids_file(cache, path)
        self._merge_ids_file(cache, IDS_CACHE)
        return cache

    def _fetch_id(self, cat, slug):
        """Récupère l'id numérique via r.jina.ai (même méthode que ids-via-jina.sh)."""
        url = f"https://r.jina.ai/{BASE}/rom/{cat}/{slug}"
        for attempt in range(1, 5):
            r = subprocess.run(
                ["curl", "-sL", "--max-time", "60", "-H", "X-Return-Format: html", url],
                capture_output=True, text=True,
            )
            m = re.search(r'name="id" value="(\d+)"', r.stdout)
            if m:
                return m.group(1)
            time.sleep(attempt * 5)
        return None

    def _save_id_to_cache(self, slug, id_):
        IDS_CACHE.parent.mkdir(parents=True, exist_ok=True)
        with IDS_CACHE.open("a", encoding="utf-8") as f:
            f.write(f"{slug}\t{id_}\n")

    # --- téléchargement (délègue à cdp-download.mjs) ---

    def download(self, entry, platform, folder):
        cfg = self.PLATFORMS[platform]
        cat, slug = cfg["cat"], entry.id

        # Résolution de l'id numérique Planet Emu
        cache = self._load_ids_cache()
        id_ = cache.get(slug)
        if id_:
            print(f"Id en cache : {id_}")
        else:
            print("Id absent du cache, récupération via r.jina.ai …")
            id_ = self._fetch_id(cat, slug)
            if not id_:
                sys.exit(
                    f"Erreur : id introuvable pour {slug}\n"
                    "(ROM peut-être retirée du site à la demande des ayants droits — DMCA)"
                )
            self._save_id_to_cache(slug, id_)
            print(f"Id trouvé : {id_} (ajouté à {IDS_CACHE})")

        # Sélection temporaire au format des salves, puis téléchargeur CDP
        print()
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False) as f_sel:
            f_sel.write(f"{cat}\t{slug}\t{platform}\t{folder}\n")
            sel_path = f_sel.name
        with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False) as f_ids:
            f_ids.write(f"{slug}\t{id_}\n")
            ids_path = f_ids.name
        try:
            r = subprocess.run(
                ["node", str(SCRIPTS / "cdp-download.mjs"), sel_path, ids_path],
                cwd=ROOT,
            )
            return r.returncode == 0
        finally:
            Path(sel_path).unlink(missing_ok=True)
            Path(ids_path).unlink(missing_ok=True)
