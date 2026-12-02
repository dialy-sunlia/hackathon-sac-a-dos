"""Partie 1 + premier contrôle.   Lancer :  python -m scripts.partie1_controle"""
import random

from sacados.instances import charger, avec_cible
from sacados.validation import valider
from sacados.experiences import GRAINES, TENTATIVES, mesurer, ligne, ecrire_csv, taux_global
from sacados.tentative import solveur_budget

inst = charger("cours_3")
O, K, V = inst.objets, inst.capacite, inst.cible

print("=== Q1 : vérification des décisions à la main (cours_3, K=6, V=10) ===")
for nom, idx in [("{A,B}", [0, 1]), ("{A}", [0]), ("{B,C}", [1, 2])]:
    p = sum(O[i][0] for i in idx)
    v = sum(O[i][1] for i in idx)
    print(f"{nom:6} poids={p} valeur={v} -> validateur : {valider(O, K, V, idx)}")
print("Prédiction (tirage uniforme) : P(succès) = 2/3 = 0.6667")

print("\n=== Premier contrôle : taux mesuré sur cours_3 ===")
lignes = []
for g in GRAINES:
    s = mesurer(O, K, V, g)
    lignes.append(ligne("cours_3", "uniforme", g, TENTATIVES, s))
    print(f"graine {g} : {s}/{TENTATIVES} = {s / TENTATIVES:.3f}")
print(f"Taux global : {taux_global(lignes, 'uniforme'):.4f}  (prédiction 0.6667)")
print("CSV :", ecrire_csv("partie1_cours3.csv", lignes))

print("\n=== Solveur à budget ===")
BUDGET = 50
for nom, instance in [("cours_3", inst), ("impossible_3", avec_cible(inst, 11))]:
    rep, temoin = solveur_budget(instance.objets, instance.capacite,
                                 instance.cible, BUDGET, random.Random(101))
    print(f"{nom} (V={instance.cible}) : {rep}  témoin={temoin}")
print("INCONNU : toutes les tentatives ont échoué, mais cela ne prouve pas l'absence "
      "de solution ; on ne peut rien conclure (ici V=11 est réellement impossible, "
      "le poids max 6 ne donne qu'une valeur max de 10).")
