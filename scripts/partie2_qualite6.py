"""Partie 2 : Q5, Q6, qualite_6.   Lancer :  python -m scripts.partie2_qualite6"""
import random
from collections import Counter

from sacados.instances import charger
from sacados.selection import qualites, probabilites, tirer_selon
from sacados.experiences import GRAINES, TENTATIVES, mesurer, ligne, ecrire_csv, taux_global

#  Q5 : cours_3, densités brutes, T = 0.10 
c3 = charger("cours_3")
dens = qualites(c3.objets, "densite")
P = probabilites([0, 1, 2], dens, 0.10)
print("=== Q5 ===")
print("densités :", [round(d, 4) for d in dens])
print("P(A,B,C) :", [round(p, 4) for p in P], " somme =", round(sum(P), 6))
print("u = 0.60 ->", "ABC"[tirer_selon([0, 1, 2], P, 0.60)])

# Q6a : le tirage pondéré respecte-t-il P ?
rng = random.Random(101)
N = 200_000
cpt = Counter(tirer_selon([0, 1, 2], P, rng.random()) for _ in range(N))
print(f"\n=== Q6a : fréquences sur {N} tirages ===")
for j, nom in enumerate("ABC"):
    print(f"{nom} : observée {cpt[j] / N:.4f}  théorique {P[j]:.4f}")

# Q6b : qualite_6 
q6 = charger("qualite_6")
O, K, V = q6.objets, q6.capacite, q6.cible
reglages = {
    "uniforme": None,
    "glouton_valeur": qualites(O, "valeur"),
    "glouton_densite": qualites(O, "densite"),
}
lignes = []
print("\n=== Q6b : qualite_6 (K=10, V=25) ===")
for nom, sc in reglages.items():
    for g in GRAINES:
        s = mesurer(O, K, V, g, TENTATIVES, scores=sc, T=None if sc is None else 0)
        lignes.append(ligne("qualite_6", nom, g, TENTATIVES, s))
    print(f"{nom:16} taux global = {taux_global(lignes, nom):.4f}")
print("CSV :", ecrire_csv("partie2_qualite6.csv", lignes))
