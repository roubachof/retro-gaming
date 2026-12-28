"""Source archive.org (https://archive.org).

Deuxième source du projet (ADR 0003), retenue pour combler les trous DMCA
de Planet Emulation. Contrairement à Planet Emu, archive.org n'expose pas
d'index statique par plateforme : la recherche interroge l'API du site
(`advancedsearch.php` puis `metadata/<identifiant>`) et filtre les fichiers
par extension selon la plateforme visée. Téléchargement direct, sans
anti-bot ; les métadonnées des items sont mises en cache disque
(scripts/data/archiveorg/meta/, ignoré par Git).

Limites assumées (dépôts communautaires, nommage irrégulier) :
- la plateforme d'un .zip est déduite de son nom (extension interne
  « X.nes.zip ») ou reste incertaine : dans ce cas l'entrée est rétrogradée
  (score_penalty) et le contenu est vérifié après dézippage, le
  téléchargement étant annulé si rien ne correspond ;
- un jeu multi-disques apparaît comme plusieurs entrées distinctes ;
- la recherche ne porte que sur les titres d'items (mediatype:software), sauf
  pour la Neo Geo qui utilise une collection de ROM sets et conserve les `.zip`.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

from .base import Entry, Source
from .neogeo_data import NEOGEO_ROMSET_TITLES

ROOT = Path(__file__).resolve().parent.parent.parent  # racine du dépôt
META_CACHE = ROOT / "scripts" / "data" / "archiveorg" / "meta"
ROMS = Path.home() / "ROMs"
BASE = "https://archive.org"

USER_AGENT = "retro-gaming-scripts/1.0 (bibliothèque personnelle de jeux rétro)"

MAX_ITEMS = 12                 # items inspectés par recherche (métadonnées)
MAX_SIZE = 500 * 1024 * 1024   # 500 Mo : au-delà, on s'abstient (ISO, vidéo…)

# Neo Geo AES/MVS : les ROM sets FBNeo sont des archives à conserver telles
# quelles. La collection est interrogée directement car son titre ne contient
# pas le nom de chaque jeu (contrairement à une recherche archive.org classique).
NEOGEO_COLLECTION = "neogeoaesmvscomplete"
NEOGEO_ROMSET_DIR = "Neo Geo AES - MVS/Final Burn Neo romset/"
NEOGEO_INDEX = ROOT / "scripts" / "data" / "planetemu" / "index-neogeo.tsv"

# Extensions caractéristiques de chaque plateforme. « .zip » est accepté
# partout : l'extension interne (« X.nes.zip ») ou le contenu après
# extraction sert alors de signal (voir search et _extract_zip).
PLATFORMS = {
    "gameboy":      {"label": "Game Boy",           "extensions": [".gb", ".zip"]},
    "nes":          {"label": "Nintendo NES",       "extensions": [".nes", ".zip"]},
    "snes":         {"label": "Super Nintendo",     "extensions": [".sfc", ".smc", ".zip"]},
    "megadrive":    {"label": "Sega Mega Drive",    "extensions": [".gen", ".smd", ".md", ".zip"]},
    "mastersystem": {"label": "Sega Master System", "extensions": [".sms", ".zip"]},
    "amiga":        {"label": "Commodore Amiga",    "extensions": [".adf", ".adz", ".ipf", ".zip"]},
    "atarist":      {"label": "Atari ST",           "extensions": [".st", ".stx", ".msa", ".dim", ".zip"]},
    "neogeo": {
        "label": "SNK Neo Geo (AES/MVS)",
        "extensions": [".zip"],
        "keep_zip": True,
        "romset_collection": NEOGEO_COLLECTION,
        "romset_dir": NEOGEO_ROMSET_DIR,
        "romset_index": NEOGEO_INDEX,
        "romset_titles": NEOGEO_ROMSET_TITLES,
    },
}

# Extensions ROM non ambiguës, y compris hors plateformes du projet : sert
# de signal sur l'extension interne des zips (« X.gba.zip » est écarté d'une
# recherche « nes »). Les extensions ambiguës (.bin, .rom) en sont exclues :
# un zip « X.bin.zip » reste candidat, simplement rétrogradé.
KNOWN_ROM_EXTENSIONS = {
    ".gb", ".gbc", ".nes", ".fds", ".nsf", ".sfc", ".smc",
    ".gen", ".smd", ".md", ".sms", ".gg", ".sg",
    ".adf", ".adz", ".ipf", ".st", ".stx", ".msa", ".dim",
    ".gba", ".nds", ".n64", ".z64", ".v64", ".pce", ".col", ".int",
    ".a26", ".a52", ".a78", ".lnx", ".ws", ".wsc", ".vb",
    ".d64", ".tap", ".crt", ".prg", ".xex", ".atr",
    ".iso", ".cue", ".chd",
}


class ArchiveOrgSource(Source):
    name = "archiveorg"
    description = "archive.org, recherche par API (dépôts communautaires)"

    def platforms(self):
        return PLATFORMS

    def search(self, query, platform):
        cfg = PLATFORMS[platform]
        if cfg.get("romset_collection"):
            # Comme Planet Emu pour cette plateforme, on fournit un catalogue
            # complet : le moteur générique se charge du scoring de `query`.
            return self._search_romset_collection(cfg)
        rom_extensions = tuple(e for e in cfg["extensions"] if e != ".zip")
        entries = []
        for identifier in self._search_items(query):
            for f in self._item_files(identifier):
                filename = f.get("name", "")
                lower = filename.lower()
                penalty = 0.0
                if lower.endswith(".zip"):
                    inner = self._inner_extension(filename)
                    if inner:
                        if inner not in rom_extensions:
                            # Signal fort : mauvaise plateforme (ex. « .gba.zip »
                            # pour une recherche « nes »).
                            continue
                    else:
                        # Contenu inconnu : candidat rétrogradé, la validation
                        # après dézippage tranchera (voir _extract_zip).
                        penalty = 30.0
                elif not lower.endswith(rom_extensions):
                    continue  # extension directe non caractéristique de la plateforme
                entries.append(Entry(
                    id=f"{identifier}/{filename}",
                    name=self._display_name(filename),
                    data={
                        "identifier": identifier,
                        "filename": filename,
                        "size": int(f.get("size") or 0),
                        "score_penalty": penalty,
                    },
                ))
        return entries

    def _search_romset_collection(self, cfg):
        """Entrées d'une collection de ROM sets, sans dézipper les archives.

        Utilisé pour la Neo Geo : les noms de fichiers sont des identifiants
        FBNeo (``mslug.zip``), tandis que les titres lisibles sont fournis par
        ``romset_titles`` pour les jeux de la sélection du projet.
        """
        identifier = cfg["romset_collection"]
        prefix = cfg["romset_dir"]
        titles = cfg.get("romset_titles", {})
        allowed = None
        index_path = cfg.get("romset_index")
        if index_path:
            if not index_path.exists():
                sys.exit(
                    f"Erreur : index Neo Geo introuvable : {index_path}\n"
                    "Reconstruire via : python3 scripts/index-neogeo.py"
                )
            # Même filtre de drivers que Planet Emu : ne pas exposer les
            # archives étrangères à la Neo Geo présentes dans la collection.
            allowed = {
                line.split("\t", 1)[0]
                for line in index_path.read_text(encoding="utf-8").splitlines()
                if "\t" in line
            }
        entries = []
        for f in self._item_files(identifier):
            filename = f.get("name", "")
            if not filename.startswith(prefix) or not filename.lower().endswith(".zip"):
                continue
            slug = Path(filename).name[:-4]
            if slug.lower() == "neogeo":
                continue  # BIOS système, pas un jeu à afficher dans ES-DE
            if allowed is not None and slug not in allowed:
                continue
            entries.append(Entry(
                id=f"{identifier}/{filename}",
                name=titles.get(slug, slug),
                data={
                    "identifier": identifier,
                    "filename": filename,
                    "size": int(f.get("size") or 0),
                    "romset": slug,
                },
            ))
        return entries

    @staticmethod
    def _inner_extension(filename):
        """Extension interne d'un zip (« X.nes.zip » → « .nes »), sinon « »."""
        suffix = Path(filename[:-4]).suffix.lower()
        return suffix if suffix in KNOWN_ROM_EXTENSIONS else ""

    @staticmethod
    def _display_name(filename):
        """Nom affiché : sans extension(s), underscores remplacés par des espaces."""
        stem = filename
        if stem.lower().endswith(".zip"):
            stem = stem[:-4]
            inner = ArchiveOrgSource._inner_extension(filename)
            if inner:
                stem = stem[:-len(inner)]
        else:
            stem = stem.rsplit(".", 1)[0]
        return stem.replace("_", " ").strip()

    def download(self, entry, platform, folder):
        dest = ROMS / platform / folder
        identifier = entry.data["identifier"]
        filename = entry.data["filename"]
        size = entry.data.get("size", 0)
        keep_zip = PLATFORMS[platform].get("keep_zip", False)
        target = dest / (Path(filename).name if keep_zip else filename)

        # Idempotence : pour un ROM set, seul le fichier attendu compte ; pour
        # les autres plateformes, conserver le comportement « dossier peuplé ».
        if keep_zip:
            if target.exists():
                print(f"SKIP  [{platform}/{folder}] déjà présent")
                return True
        elif dest.exists() and any(p.suffix != ".m3u" for p in dest.iterdir()):
            print(f"SKIP  [{platform}/{folder}] déjà présent")
            return True

        if size > MAX_SIZE:
            print(f"ERREUR : {filename} fait {size / 1048576:.0f} Mo "
                  f"(> {MAX_SIZE // 1048576} Mo), téléchargement annulé.")
            return False

        url = f"{BASE}/download/{identifier}/{urllib.parse.quote(filename)}"
        print(f"Téléchargement : {url}")
        dest.mkdir(parents=True, exist_ok=True)

        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        tmp_path = None
        for attempt in range(1, 4):
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    with tempfile.NamedTemporaryFile(delete=False) as tmp:
                        tmp_path = Path(tmp.name)
                        shutil.copyfileobj(r, tmp)
                break
            except Exception as e:
                # Une connexion archive.org peut être réinitialisée en cours
                # de flux. Ne jamais conserver le fichier partiel et réessayer
                # avec un nouveau fichier temporaire.
                if tmp_path is not None:
                    tmp_path.unlink(missing_ok=True)
                    tmp_path = None
                if attempt == 3:
                    print(f"ERREUR téléchargement après 3 tentatives : {e}")
                    return False
                print(f"ERREUR téléchargement (tentative {attempt}/3) : {e} ; nouvel essai…")
                time.sleep(attempt * 2)
        downloaded_size = tmp_path.stat().st_size
        if downloaded_size == 0:
            print("ERREUR téléchargement : fichier vide.")
            tmp_path.unlink(missing_ok=True)
            return False
        if keep_zip and size and downloaded_size != size:
            print(f"ERREUR : taille inattendue pour {filename} "
                  f"({downloaded_size} octets au lieu de {size}).")
            tmp_path.unlink(missing_ok=True)
            try:
                dest.rmdir()
            except OSError:
                pass
            return False

        try:
            if filename.lower().endswith(".zip") and not keep_zip:
                return self._extract_zip(tmp_path, dest, platform, folder, filename)
            if keep_zip:
                if not filename.lower().endswith(".zip"):
                    print(f"ERREUR : {filename} n'est pas une archive ROM set.")
                    return False
                # FBNeo attend le ROM set zippé et son nom d'origine : ne pas
                # l'extraire comme les ROMs des autres plateformes.
                t = subprocess.run(["unzip", "-tq", str(tmp_path)], capture_output=True)
                if t.returncode != 0:
                    print(f"ERREUR : archive invalide ({filename})")
                    try:
                        dest.rmdir()
                    except OSError:
                        pass
                    return False
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(tmp_path), target)
            target.chmod(0o644)  # le fichier temporaire est en 0600
            suffix = " (archive conservée)" if keep_zip else ""
            print(f"OK  [{platform}/{folder}] {target.name}{suffix}")
            return True
        finally:
            tmp_path.unlink(missing_ok=True)

    # --- API archive.org ---

    def _search_items(self, query):
        """Identifiants d'items logiciels dont le titre contient les mots de la requête."""
        termes = re.sub(r"[^\w\s-]", " ", query)
        termes = " ".join(termes.split())
        if not termes:
            return []
        params = urllib.parse.urlencode({
            "q": f"title:({termes}) AND mediatype:software",
            "fl[]": ["identifier"],
            "rows": str(MAX_ITEMS),
            "output": "json",
        }, doseq=True)
        try:
            data = self._get_json(f"{BASE}/advancedsearch.php?{params}")
        except Exception as e:
            print(f"ERREUR recherche archive.org : {e}", file=sys.stderr)
            return []
        docs = data.get("response", {}).get("docs", [])
        return [d["identifier"] for d in docs if d.get("identifier")]

    def _item_files(self, identifier):
        """Fichiers d'un item (métadonnées mises en cache disque)."""
        cache = META_CACHE / f"{identifier}.json"
        hit = cache.exists()
        try:
            data = self._get_json(f"{BASE}/metadata/{identifier}", cache_path=cache)
        except Exception as e:
            print(f"ERREUR métadonnées {identifier} : {e}", file=sys.stderr)
            return []
        if not hit:
            time.sleep(0.3)  # politesse : ne pas hammer l'API
        return data.get("files", [])

    def _get_json(self, url, cache_path=None):
        if cache_path is not None and cache_path.exists():
            try:
                return json.loads(cache_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass  # cache illisible : on recharge
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read().decode("utf-8"))
        if cache_path is not None:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(data), encoding="utf-8")
        return data

    # --- extraction et validation ---

    def _extract_zip(self, zip_path, dest, platform, folder, filename):
        """Dézippe dans dest et vérifie que le contenu correspond à la plateforme."""
        t = subprocess.run(["unzip", "-tq", str(zip_path)], capture_output=True)
        if t.returncode != 0:
            print(f"ERREUR : zip invalide ({filename})")
            return False
        avant = {p for p in dest.rglob("*") if p.is_file()}
        r = subprocess.run(["unzip", "-o", "-q", str(zip_path), "-d", str(dest)],
                           capture_output=True)
        if r.returncode != 0:
            print(f"ERREUR dézippage : {r.stderr.decode('utf-8', 'replace').strip()[:140]}")
            return False
        nouveaux = [p for p in dest.rglob("*") if p.is_file() and p not in avant]
        extensions = tuple(e for e in PLATFORMS[platform]["extensions"] if e != ".zip")
        if extensions and not any(p.name.lower().endswith(extensions) for p in nouveaux):
            # Contenu inattendu pour la plateforme : on annule proprement.
            for p in nouveaux:
                p.unlink()
            dossiers = sorted((p for p in dest.rglob("*") if p.is_dir()),
                              key=lambda p: -len(p.parts))
            for d in dossiers:
                try:
                    d.rmdir()  # ne supprime que les dossiers vides
                except OSError:
                    pass
            try:
                dest.rmdir()
            except OSError:
                pass
            print(f"ERREUR : {filename} ne contient aucun fichier "
                  f"{' / '.join(extensions)} — téléchargement annulé.")
            return False
        print(f"OK  [{platform}/{folder}] {filename} ({len(nouveaux)} fichier(s) extrait(s))")
        return True
