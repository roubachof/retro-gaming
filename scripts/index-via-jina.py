#!/usr/bin/env python3
# Reconstruit l'index d'une catégorie Planet Emulation (slug \t nom affiché)
# via le proxy r.jina.ai, page par lettre (A…Z).
#
# Usage : python3 scripts/index-via-jina.py <catégorie> <sortie.tsv>
import re
import subprocess
import sys
import html as htmlmod
import time

cat, out = sys.argv[1], sys.argv[2]
seen = {}
for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
    url = f"https://r.jina.ai/https://www.planetemu.net/roms/{cat}?page={letter}"
    for attempt in range(3):
        r = subprocess.run(["curl", "-sL", "--max-time", "90",
                            "-H", "X-Return-Format: html", url],
                           capture_output=True, text=True)
        h = r.stdout
        if h and "Just a moment" not in h:
            break
        time.sleep(10)
    pairs = re.findall(
        r'<a href="/rom/' + re.escape(cat) + r'/([^"]+)"[^>]*>(.*?)</a>', h, re.S)
    n = 0
    for slug, body in pairs:
        m = re.search(r'screenshots__name">([^<]*)</span>', body)
        if not m:
            continue
        name = htmlmod.unescape(m.group(1)).strip()
        if slug not in seen:
            seen[slug] = name
            n += 1
    print(f"{letter}: +{n} (total {len(seen)})", file=sys.stderr)
    time.sleep(2)

with open(out, "w") as f:
    for slug in sorted(seen):
        f.write(f"{slug}\t{seen[slug]}\n")
print(f"{len(seen)} entrées -> {out}", file=sys.stderr)