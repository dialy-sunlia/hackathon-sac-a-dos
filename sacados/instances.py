"""Chargement des instances JSON du sujet."""
import json
from dataclasses import dataclass
from pathlib import Path

DOSSIER_INSTANCES = Path(__file__).resolve().parent.parent / "instances"


@dataclass(frozen=True)
class Instance:
    nom: str
    capacite: int          # K
    cible: int             # V
    optimum: int
    objets: list           # liste de (poids, valeur), indice = position


def charger(nom):
    """Charge instances/<nom>.json et renvoie une Instance."""
    chemin = DOSSIER_INSTANCES / f"{nom}.json"
    with open(chemin, encoding="utf-8") as f:
        d = json.load(f)
    objets = [(int(w), int(v)) for w, v in d["objets"]]
    return Instance(d["nom"], int(d["capacite"]), int(d["cible"]),
                    int(d.get("optimum", d["cible"])), objets)


def avec_cible(inst, cible):
    """Copie de l'instance avec une autre cible V (ex. impossible_3 = cours_3 avec V=11)."""
    return Instance(inst.nom, inst.capacite, cible, inst.optimum, inst.objets)
