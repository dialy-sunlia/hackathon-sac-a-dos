"""Partie 3 : compromis_10, courbe de température.   Lancer :  python -m scripts.partie3_compromis10"""
import matplotlib
matplotlib.use("Agg")                       # pas de fenêtre (enregistre seulement le PNG)
import matplotlib.pyplot as plt

from sacados.instances import charger
from sacados.selection import qualites, normaliser_minmax, probabilites
from sacados.experiences import (GRAINES, TENTATIVES, DOSSIER_RESULTATS,
                                 mesurer, ligne, ecrire_csv, taux_global)

inst = charger("compromis_10")
O, K, V = inst.objets, inst.capacite, inst.cible
scores = normaliser_minmax(qualites(O, "densite"))      # densités normalisées dans [0, 1]
TEMPERATURES = [0.05, 0.15, 0.30, 0.70, 2.0]


def taux_exact(T):
    """Probabilité exacte de succès (uniquement pour compromis_10).
    Seule solution : {B, C} (poids 6, valeur 10). Elle exige que les DEUX premiers
    tirages soient B et C, dans un ordre quelconque. T=None -> uniforme."""
    def probas(candidats):
        if T is None:
            return [1 / len(candidats)] * len(candidats)
        return probabilites(candidats, scores, T)

    premiers = list(range(len(O)))
    p1 = dict(zip(premiers, probas(premiers)))
    total = 0.0
    for a, b in [(1, 2), (2, 1)]:
        # après a (poids 3) : admissibles = objets restants de poids <= 3 (A, poids 4, est exclu)
        cand = [j for j in range(len(O)) if j != a and O[a][0] + O[j][0] <= K]
        p2 = dict(zip(cand, probas(cand)))
        total += p1[a] * p2[b]
    return total


# Réglages : nom -> (scores, T) 
reglages = {"uniforme": (None, None), "glouton_densite": (scores, 0)}
for T in TEMPERATURES:
    reglages[f"softmax_T={T}"] = (scores, T)

# Q7 : une ligne par réglage et par graine 
lignes = []
for nom, (sc, T) in reglages.items():
    for g in GRAINES:
        lignes.append(ligne("compromis_10", nom, g, TENTATIVES,
                            mesurer(O, K, V, g, TENTATIVES, scores=sc, T=T)))
print("CSV :", ecrire_csv("partie3_compromis10.csv", lignes))

# Q8 : taux global par réglage 
print(f"\n{'réglage':18} {'taux mesuré':>12} {'taux exact':>11}")
taux = {}
for nom, (sc, T) in reglages.items():
    taux[nom] = taux_global(lignes, nom)
    exact = taux_exact(None if sc is None else T)
    print(f"{nom:18} {taux[nom]:12.4f} {exact:11.4f}")

essayes = {n: t for n, t in taux.items()}
meilleur = max(essayes, key=essayes.get)
print(f"\nMeilleur réglage essayé : {meilleur} ({essayes[meilleur]:.4f})")

#Courbe taux = f(T) 
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(TEMPERATURES, [taux[f"softmax_T={T}"] for T in TEMPERATURES],
        "o-", label="softmax (densités normalisées)")
ax.axhline(taux["uniforme"], color="gray", linestyle="--", label="référence uniforme")
ax.axhline(taux["glouton_densite"], color="red", linestyle=":", label="glouton densité (T=0)")
ax.set_xscale("log")
ax.set_xlabel("température T (échelle log)")
ax.set_ylabel("taux de succès (3 graines x 300 tentatives)")
ax.set_title("compromis_10 : taux de succès selon la température")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
chemin = DOSSIER_RESULTATS / "courbe_temperature.png"
fig.savefig(chemin, dpi=150)
print("Courbe :", chemin)
