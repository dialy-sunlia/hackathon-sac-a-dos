"""Approfondissement : independante_n / correlee_n, n = 12, 24, 48.
Lancer :  python -m scripts.approfondissement
Cibles : 70 %, 90 %, 100 % de l'optimum, arrondies à l'entier supérieur.
Méthodes : uniforme, glouton densité, softmax T = 0,15 (densités normalisées)."""
import math

from sacados.instances import charger
from sacados.selection import qualites, normaliser_minmax
from sacados.experiences import GRAINES, TENTATIVES, mesurer, ecrire_csv

FAMILLES = ("independante", "correlee")
TAILLES = (12, 24, 48)
FRACTIONS = (0.70, 0.90, 1.00)
T_SOFTMAX = 0.15

lignes = []
for fam in FAMILLES:
    for n in TAILLES:
        inst = charger(f"{fam}_{n}")
        O, K = inst.objets, inst.capacite
        sc = normaliser_minmax(qualites(O, "densite"))      # une fois par instance
        methodes = {"uniforme": (None, None),
                    "glouton_densite": (sc, 0),
                    f"softmax_T={T_SOFTMAX}": (sc, T_SOFTMAX)}
        for frac in FRACTIONS:
            V = math.ceil(frac * inst.optimum)               # arrondi à l'entier supérieur
            for nom, (s, T) in methodes.items():
                for g in GRAINES:
                    succes = mesurer(O, K, V, g, TENTATIVES, scores=s, T=T)
                    lignes.append({"famille": fam, "n": n, "fraction": frac,
                                   "optimum": inst.optimum, "cible": V,
                                   "reglage": nom, "graine": g,
                                   "tentatives": TENTATIVES, "succes": succes,
                                   "taux": round(succes / TENTATIVES, 4)})
print("CSV :", ecrire_csv("approfondissement.csv", lignes))


def taux(fam, n, frac, nom):
    sel = [l for l in lignes if (l["famille"], l["n"], l["fraction"], l["reglage"]) == (fam, n, frac, nom)]
    return sum(l["succes"] for l in sel) / sum(l["tentatives"] for l in sel)


noms = ["uniforme", "glouton_densite", f"softmax_T={T_SOFTMAX}"]
print(f"\n{'famille':13}{'n':>4}{'frac':>6}{'V':>5}  " + "".join(f"{x:>17}" for x in noms))
for fam in FAMILLES:
    for n in TAILLES:
        opt = charger(f"{fam}_{n}").optimum
        for frac in FRACTIONS:
            print(f"{fam:13}{n:>4}{frac:>6.2f}{math.ceil(frac * opt):>5}  "
                  + "".join(f"{taux(fam, n, frac, x):>17.4f}" for x in noms))
