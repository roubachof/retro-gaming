"""Moteur de recherche générique de jeux (indépendant de la source).

Recherche floue sur des noms affichés, regroupement par jeu (nom de base
sans suffixes région/version), préférence de version et choix interactif.
Extrait de scripts/telecharger-jeu.py (ADR 0003) pour être partagé par
toutes les sources (scripts/sources/).
"""

import re
import unicodedata
from difflib import SequenceMatcher

MAX_RESULTS = 20
MIN_SCORE = 50.0       # en dessous, le résultat est du bruit
AUTO_SCORE = 75.0      # score minimum pour une correspondance automatique
AUTO_MARGIN = 15.0     # écart minimum avec le 2e jeu pour un auto-match


def normalize(s):
    """Minuscules, sans accents, ponctuation remplacée par des espaces."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def base_name(display):
    """Nom affiché sans les suffixes (région, rev, crack, disque…)."""
    base = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", display)
    return base.strip()


def score(query, display):
    """Score de pertinence entre 0 et 100, basé sur des tokens entiers.
    Pénalise les versions pirates, hacks, protos et betas."""
    q = normalize(query)
    if not q:
        return 0.0
    q_tokens = q.split()
    best = 0.0
    for target in (normalize(display), normalize(base_name(display))):
        if not target:
            continue
        t_tokens = target.split()
        if q == target:
            best = max(best, 100.0)
        elif t_tokens[:len(q_tokens)] == q_tokens:
            # La requête est un préfixe du titre, à une frontière de mot
            best = max(best, 80.0)
        elif set(q_tokens).issubset(set(t_tokens)):
            # Tous les mots de la requête sont présents (dans le désordre)
            best = max(best, 55.0 + 25.0 * len(q_tokens) / len(t_tokens))
        else:
            # Repli flou pour tolérer les fautes de frappe
            ratio = SequenceMatcher(None, q, target).ratio()
            if ratio >= 0.65:
                best = max(best, ratio * 60.0)
    # Pénalité de qualité : pirate, hack, proto, beta, unlicensed
    tokens = set(normalize(display).split())
    if "pirate" in tokens:
        best -= 35
    if "hack" in tokens:
        best -= 25
    if "proto" in tokens or "prototype" in tokens:
        best -= 15
    if "beta" in tokens:
        best -= 10
    if "unl" in tokens:
        best -= 10
    return max(best, 0.0)


def version_preference(name):
    """Préférence d'une version : France > Europe > World > USA > Japan.
    Le score de région le plus élevé l'emporte ; usa départage japan.
    Pénalise beta, proto, pirate, rev. Plus haut = préféré."""
    tokens = set(normalize(name).split())
    region_scores = {
        "france": 50, "fr": 50,
        "europe": 40,
        "world": 30,
        "usa": 20,
        "japan": 10,
    }
    pref = max((region_scores.get(t, 0) for t in tokens), default=0)
    # Départage : préférer usa à japan à région égale
    if "usa" in tokens:
        pref += 2
    if "japan" in tokens:
        pref += 1
    # Pénalités
    if "beta" in tokens:
        pref -= 20
    if "proto" in tokens or "prototype" in tokens:
        pref -= 20
    if "pirate" in tokens:
        pref -= 15
    if "rev" in tokens:
        pref -= 2
    return pref


def group_by_base(scored):
    """Groupe les résultats par nom de base normalisé.
    Retourne une liste de groupes triés par meilleur score décroissant.
    Chaque groupe : {display, entries: [(id, name, score)], best_score}."""
    groups = {}
    for slug, name, sc in scored:
        key = normalize(base_name(name)) or normalize(name)
        if key not in groups:
            groups[key] = {
                "display": base_name(name) or name,
                "entries": [],
                "best_score": 0.0,
            }
        groups[key]["entries"].append((slug, name, sc))
        groups[key]["best_score"] = max(groups[key]["best_score"], sc)
    result = list(groups.values())
    result.sort(key=lambda g: -g["best_score"])
    return result


def pick_group(groups, query):
    """Affiche la liste des jeux et retourne le groupe choisi, ou None."""
    print(f"\n{len(groups)} jeu(x) trouvé(s) pour « {query} » :\n")
    for i, g in enumerate(groups, 1):
        n = len(g["entries"])
        suffix = f"  ({n} versions)" if n > 1 else ""
        print(f"  {i:2d}. {g['display']}{suffix}")
    print()
    while True:
        try:
            choice = input("Choix (numéro, ou q pour quitter) : ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if choice.lower() in ("q", "quit", "exit", ""):
            return None
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(groups):
                return groups[idx]
        except ValueError:
            pass
        print("Choix invalide.")


def select_version(group):
    """Retourne (id, name) de la version préférée d'un groupe."""
    entries = sorted(group["entries"], key=lambda e: -version_preference(e[1]))
    slug, name, _ = entries[0]
    if len(entries) > 1:
        print(f"Version retenue : {name}")
        print(f"({len(entries)} versions disponibles ; affine la recherche pour "
              f"en choisir une autre, ex: \"{group['display']} usa\")")
    return slug, name
