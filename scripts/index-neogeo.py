#!/usr/bin/env python3
"""Reconstruit l'index Planet Emu limité aux ROM sets Neo Geo AES/MVS.

Planet Emu range ces jeux dans la catégorie FinalBurn Neo, partagée avec
d'autres bornes. On croise donc ses fiches avec les drivers du fichier
``d_neogeo.cpp`` de FBNeo, puis on conserve le format habituel ``slug\\t nom``.

Usage : python3 scripts/index-neogeo.py [sortie.tsv]
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import html
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
CATEGORY = "finalburn-neo-arcade-games"
BASE = "https://www.planetemu.net"
DRIVER_COMMIT = "2eec94f03e083dfc961f01ad8be9dad0ce148f1e"
DRIVER_URL = (
    f"https://raw.githubusercontent.com/finalburnneo/FBNeo/{DRIVER_COMMIT}/"
    "src/burn/drv/neogeo/d_neogeo.cpp"
)
REQUIRED_SLUGS = {
    "mslug", "mslug2", "mslug3", "kof98", "kof2002", "samsho2",
    "fatfury3", "garou", "aof2", "ssideki3", "turfmast", "pbobblen",
    "wjammers",
}
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
DEFAULT_OUTPUT = ROOT / "scripts" / "data" / "planetemu" / "index-neogeo.tsv"


def fetch(url):
    """Fetch HTML with curl, with a small retry policy and jina fallback."""
    targets = [url, f"https://r.jina.ai/{url}"]
    for target in targets:
        for attempt in range(3):
            command = [
                "curl", "-sL", "--max-time", "45", "-A", "Mozilla/5.0",
            ]
            if target.startswith("https://r.jina.ai/"):
                command += ["-H", "X-Return-Format: html"]
            result = subprocess.run(
                command + [target], capture_output=True, text=True,
            )
            body = result.stdout
            if result.returncode == 0 and body and "Just a moment" not in body:
                return body
            time.sleep(attempt * 3 + 1)
    raise RuntimeError(f"Impossible de lire {url}")


def neo_geo_drivers():
    """Identifiants des drivers Neo Geo dans le source FBNeo courant."""
    source = fetch(DRIVER_URL)
    drivers = set(re.findall(
        r'struct\s+BurnDriver\s+\w+\s*=\s*\{\s*"([^"]+)"', source,
    ))
    # BIOS Neo Geo et Neo Geo CD ne sont pas des jeux AES/MVS de cette salve.
    drivers -= {"neogeo", "neocdz"}
    if not drivers:
        raise RuntimeError("Aucun driver Neo Geo trouvé dans le source FBNeo")
    return drivers


def category_page(letter):
    url = f"{BASE}/roms/{CATEGORY}?page={letter}&type=jeux"
    body = fetch(url)
    pairs = re.findall(
        r'<a href="/rom/' + re.escape(CATEGORY) + r'/([^"]+)"[^>]*>(.*?)</a>',
        body,
        re.S,
    )
    entries = {}
    for slug, fragment in pairs:
        match = re.search(r'screenshots__name">([^<]*)</span>', fragment)
        if match:
            entries[slug] = html.unescape(match.group(1)).strip()
    return entries


def build_index():
    drivers = neo_geo_drivers()
    entries = {}
    # Quatre requêtes maximum en parallèle pour ménager le site.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for page in pool.map(category_page, LETTERS):
            for slug, name in page.items():
                if slug in drivers and "bios" not in name.lower():
                    entries.setdefault(slug, name)
    if not entries:
        raise RuntimeError("Aucune fiche Neo Geo trouvée sur Planet Emu")
    missing = sorted(REQUIRED_SLUGS - entries.keys())
    if missing:
        raise RuntimeError(f"Fiches de la sélection Neo Geo manquantes : {missing}")
    print(f"{len(drivers)} drivers FBNeo analysés", file=sys.stderr)
    return entries


def main():
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    entries = build_index()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "".join(f"{slug}\t{entries[slug]}\n" for slug in sorted(entries)),
        encoding="utf-8",
    )
    print(f"{len(entries)} entrées Neo Geo -> {output}", file=sys.stderr)


if __name__ == "__main__":
    main()
