"""Source Atari ST Public Floppy Database (ataristpublicfloppydb.sidecartridge.com).

Troisième source du projet (ADR 0003), mono-plateforme (Atari ST uniquement).
L'index est exposé par le site en CSV statiques par lettre
(`https://ataristdb.sidecartridge.com/db/<lettre>.csv`, colonnes
« titre;0;timestamp;;groupe;chemin »), mis en cache dans
`scripts/data/flopdb/index.tsv` (ignoré par Git, reconstruit automatiquement).
Téléchargement direct des images `.ST`
(`https://ataristdb.sidecartridge.com/<chemin>`), sans anti-bot.

Limites assumées :
- les titres sont ceux de la base, parfois abrégés (ex. « Ivan Stewart
  Ironman » pour Ivan 'Ironman' Stewart's Super Off Road) : la recherche
  floue du moteur commun s'applique à ces titres ;
- un jeu multi-disques apparaît comme plusieurs entrées distinctes ;
- la taille n'est pas connue avant téléchargement : elle est vérifiée
  après coup (une image disquette ST ne dépasse jamais 10 Mo).
"""

import csv
import shutil
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

from .base import Entry, Source

ROOT = Path(__file__).resolve().parent.parent.parent  # racine du dépôt
DATA = ROOT / "scripts" / "data" / "flopdb"
INDEX = DATA / "index.tsv"
ROMS = Path.home() / "ROMs"
BASE = "https://ataristdb.sidecartridge.com"

USER_AGENT = "retro-gaming-scripts/1.0 (bibliothèque personnelle de jeux rétro)"
LETTRES = "abcdefghijklmnopqrstuvwxyz0123456789"
MAX_SIZE = 10 * 1024 * 1024  # 10 Mo : une image disquette ST ne dépasse jamais ça


class FlopDbSource(Source):
    name = "flopdb"
    description = "Atari ST Public Floppy DB (sidecartridge.com), .ST directs"

    def platforms(self):
        return {"atarist": {"label": "Atari ST", "extensions": [".st"]}}

    def search(self, query, platform):
        # Comme Planet Emu : index complet renvoyé tel quel (query ignorée),
        # le moteur générique se charge du classement.
        return self._load_index()

    def download(self, entry, platform, folder):
        dest = ROMS / platform / folder
        # Idempotence : destination déjà peuplée → on ignore.
        if dest.exists() and any(p.suffix != ".m3u" for p in dest.iterdir()):
            print(f"SKIP  [{platform}/{folder}] déjà présent")
            return True

        path = entry.data["path"]
        filename = path.rsplit("/", 1)[-1]
        url = f"{BASE}/{urllib.parse.quote(path)}"
        print(f"Téléchargement : {url}")
        dest.mkdir(parents=True, exist_ok=True)

        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        tmp_path = None
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                with tempfile.NamedTemporaryFile(delete=False) as tmp:
                    shutil.copyfileobj(r, tmp)
                    tmp_path = Path(tmp.name)
        except Exception as e:
            print(f"ERREUR téléchargement : {e}")
            return False

        size = tmp_path.stat().st_size
        if size == 0 or size > MAX_SIZE:
            print(f"ERREUR : taille inattendue ({size} octets) — téléchargement annulé.")
            tmp_path.unlink(missing_ok=True)
            return False

        try:
            shutil.move(str(tmp_path), dest / filename)
            (dest / filename).chmod(0o644)  # le fichier temporaire est en 0600
            print(f"OK  [{platform}/{folder}] {filename} ({size // 1024} Ko)")
            return True
        finally:
            tmp_path.unlink(missing_ok=True)

    # --- index (CSV par lettre, cache disque) ---

    def _load_index(self):
        if not INDEX.exists():
            self._build_index()
        entries = []
        for line in INDEX.read_text(encoding="utf-8").splitlines():
            if "\t" in line:
                path, title, *reste = line.split("\t")
                group = reste[0] if reste else ""
                entries.append(Entry(id=path, name=title,
                                     data={"path": path, "group": group}))
        return entries

    def _build_index(self):
        print("Index flopdb absent, construction via les CSV du site…", file=sys.stderr)
        rows = []
        for lettre in LETTRES:
            url = f"{BASE}/db/{lettre}.csv"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(req, timeout=30) as r:
                    texte = r.read().decode("utf-8", errors="replace")
            except Exception as e:
                print(f"  {lettre}.csv ignoré ({e})", file=sys.stderr)
                continue
            for row in csv.reader(texte.splitlines(), delimiter=";", quotechar='"'):
                if len(row) >= 6 and row[0] and row[5]:
                    rows.append((row[5], row[0], row[4]))
            time.sleep(0.1)  # politesse : 36 petites requêtes espacées
        DATA.mkdir(parents=True, exist_ok=True)
        with INDEX.open("w", encoding="utf-8") as f:
            for path, title, group in sorted(rows):
                f.write(f"{path}\t{title}\t{group}\n")
        print(f"  {len(rows)} entrées -> {INDEX}", file=sys.stderr)
