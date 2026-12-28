"""Source Amiga 500 Archive (amiga500archive.com).

Quatrième source du projet (ADR 0003), mono-plateforme (Amiga uniquement).
Recherche : GET items.php?search=<requête> (insensible à la casse, par
sous-chaîne, multi-mots en ET) → blocs item (titre + lien dl.php?id=…).
Téléchargement : GET dl.php?id=… → zip dont le nom réel est dans l'en-tête
Content-Disposition. Pas d'anti-bot constaté.

Limites assumées :
- le site mélange deux formats : certains items sont des .adf prêts à
  jouer, d'autres des dumps .scp (SuperCard Pro) non jouables directement ;
  le download inspecte le zip AVANT extraction et refuse proprement les
  .scp (conversion requise), sans rien écrire dans la bibliothèque ;
- plusieurs releases peuvent partager le même titre (ex. Cannon Fodder
  existe en .scp et en .adf) : indistinguables avant téléchargement, le
  moteur commun les groupe par titre ;
- la recherche du site plafonne à ~50 résultats ;
- multi-disques : les .adf extraits reçoivent un .m3u listant les disques
  dans l'ordre (convention ADR 0002).
"""

import html
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from .base import Entry, Source

ROOT = Path(__file__).resolve().parent.parent.parent  # racine du dépôt
ROMS = Path.home() / "ROMs"
BASE = "https://amiga500archive.com"

USER_AGENT = "retro-gaming-scripts/1.0 (bibliothèque personnelle de jeux rétro)"
MAX_SIZE = 500 * 1024 * 1024  # 500 Mo
ADF_EXT = (".adf", ".adz", ".ipf")


class A500ArchiveSource(Source):
    name = "a500a"
    description = "Amiga 500 Archive (amiga500archive.com), ADF A500 testés"

    def platforms(self):
        return {"amiga": {"label": "Commodore Amiga", "extensions": list(ADF_EXT)}}

    def search(self, query, platform):
        url = f"{BASE}/items.php?search={urllib.parse.quote_plus(query)}"
        try:
            texte = self._get(url).decode("utf-8", errors="replace")
        except Exception as e:
            print(f"ERREUR recherche a500a : {e}", file=sys.stderr)
            return []
        entries = []
        for bloc in re.split(r"item-line", texte)[1:]:
            t = re.search(r'<div class="title">(.*?)</div>', bloc, re.S)
            dl = re.search(r"dl\.php\?id=([A-Za-z0-9]+)", bloc)
            if not t or not dl:
                continue
            titre = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip()
            firms = [urllib.parse.unquote_plus(f)
                     for f in re.findall(r'items\.php\?search=([^"]+)"', bloc)]
            entries.append(Entry(
                id=dl.group(1),
                name=titre,
                data={"dl_id": dl.group(1), "firms": firms},
            ))
        return entries

    def download(self, entry, platform, folder):
        dest = ROMS / platform / folder
        # Idempotence : destination déjà peuplée → on ignore.
        if dest.exists() and any(p.suffix != ".m3u" for p in dest.iterdir()):
            print(f"SKIP  [{platform}/{folder}] déjà présent")
            return True

        url = f"{BASE}/dl.php?id={entry.data['dl_id']}"
        print(f"Téléchargement : {url}")
        dest.mkdir(parents=True, exist_ok=True)

        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        tmp_path = None
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                disposition = r.headers.get("Content-Disposition", "")
                m = re.search(r'filename="?([^";]+)"?', disposition)
                zip_name = m.group(1) if m else f"{entry.name}.zip"
                with tempfile.NamedTemporaryFile(delete=False) as tmp:
                    shutil.copyfileobj(r, tmp)
                    tmp_path = Path(tmp.name)
        except Exception as e:
            print(f"ERREUR téléchargement : {e}")
            self._nettoyer_dest(dest)
            return False

        size = tmp_path.stat().st_size
        if size == 0 or size > MAX_SIZE:
            print(f"ERREUR : taille inattendue ({size} octets) — annulé.")
            tmp_path.unlink(missing_ok=True)
            self._nettoyer_dest(dest)
            return False

        try:
            return self._extraire(tmp_path, dest, platform, folder, zip_name)
        finally:
            tmp_path.unlink(missing_ok=True)

    def _get(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()

    @staticmethod
    def _nettoyer_dest(dest):
        """Supprime le dossier destination s'il est vide (échec avant extraction)."""
        try:
            dest.rmdir()
        except OSError:
            pass

    def _extraire(self, zip_path, dest, platform, folder, zip_name):
        """Inspecte le zip AVANT extraction : .adf → extraction (+ .m3u si
        multi-disques) ; .scp ou autre → refus propre, rien n'est écrit."""
        try:
            with zipfile.ZipFile(zip_path) as z:
                noms = z.namelist()
        except zipfile.BadZipFile:
            print(f"ERREUR : zip invalide ({zip_name})")
            self._nettoyer_dest(dest)
            return False
        adfs = [n for n in noms if n.lower().endswith(ADF_EXT) and not n.endswith("/")]
        if not adfs:
            formats = sorted({n.rsplit(".", 1)[-1].lower() for n in noms if "." in n})
            print(f"ERREUR : {zip_name} ne contient pas d'image disque jouable "
                  f"(formats : {', '.join(formats) or '?'}) — un .scp SuperCard Pro "
                  f"nécessite une conversion, téléchargement annulé.")
            self._nettoyer_dest(dest)
            return False
        r = subprocess.run(["unzip", "-o", "-q", str(zip_path), "-d", str(dest)],
                           capture_output=True)
        if r.returncode != 0:
            print(f"ERREUR dézippage : {r.stderr.decode('utf-8', 'replace').strip()[:140]}")
            return False
        extraits = sorted(p for p in dest.rglob("*") if p.is_file()
                          and p.name.lower().endswith(ADF_EXT))
        if not extraits:
            print("ERREUR : aucune image disque extraite — annulé.")
            return False
        # .m3u multi-disques (convention ADR 0002), chemins relatifs à dest
        if len(extraits) > 1:
            m3u = dest / f"{folder}.m3u"
            m3u.write_text("".join(f"{p.relative_to(dest)}\n" for p in extraits),
                           encoding="utf-8")
            print(f"M3U [{platform}/{folder}] ({len(extraits)} disques)")
        print(f"OK  [{platform}/{folder}] {zip_name} ({len(extraits)} disque(s) .adf)")
        return True
