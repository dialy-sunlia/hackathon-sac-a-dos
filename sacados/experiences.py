"""Boucles de mesure et écriture des CSV (une ligne par réglage et par graine)."""
import csv
import random
from pathlib import Path

from .tentative import tentative

GRAINES = (101, 202, 303)
TENTATIVES = 300
DOSSIER_RESULTATS = Path(__file__).resolve().parent.parent / "resultats"


def mesurer(objets, K, V, graine, n_tentatives=TENTATIVES, scores=None, T=None):
    """Nombre de succès sur n_tentatives, avec un générateur initialisé par `graine`."""
    rng = random.Random(graine)
    return sum(tentative(objets, K, V, rng, scores, T) is not None
               for _ in range(n_tentatives))


def ligne(instance, reglage, graine, n_tentatives, succes):
    return {"instance": instance, "reglage": reglage, "graine": graine,
            "tentatives": n_tentatives, "succes": succes,
            "taux": round(succes / n_tentatives, 4)}


def ecrire_csv(nom_fichier, lignes):
    DOSSIER_RESULTATS.mkdir(exist_ok=True)
    chemin = DOSSIER_RESULTATS / nom_fichier
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0].keys()))
        w.writeheader()
        w.writerows(lignes)
    return chemin


def taux_global(lignes, reglage):
    """Total des succès / total des tentatives pour un réglage (toutes graines)."""
    sel = [l for l in lignes if l["reglage"] == reglage]
    return sum(l["succes"] for l in sel) / sum(l["tentatives"] for l in sel)
