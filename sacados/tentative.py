from .selection import choisir
from .validation import valider


def tentative(objets, K, V, rng, scores=None, T=None):
    sac = []
    poids = 0
    valeur = 0
    while True:
        if valeur >= V:                                   
            return list(sac) if valider(objets, K, V, sac) else None
        candidats = [j for j in range(len(objets))
                     if j not in sac and poids + objets[j][0] <= K]
        if not candidats:                                 
            return None
        j = choisir(candidats, rng, scores, T)
        sac.append(j)
        poids += objets[j][0]
        valeur += objets[j][1]


def solveur_budget(objets, K, V, budget, rng, scores=None, T=None):

    for _ in range(budget):
        temoin = tentative(objets, K, V, rng, scores, T)
        if temoin is not None:
            return "OUI", temoin
    return "INCONNU", None
