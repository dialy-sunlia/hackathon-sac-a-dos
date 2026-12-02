"""Qualités des objets et règle de choix (uniforme, glouton, softmax).

Convention : un SEUL tirage u = rng.random() par choix, pour la reproductibilité.
"""
import math


# Qualités 
def qualites(objets, critere):
    """critere = 'valeur' (q_i = v_i) ou 'densite' (q_i = v_i / w_i)."""
    if critere == "valeur":
        return [float(v) for _, v in objets]
    if critere == "densite":
        return [v / w for w, v in objets]
    raise ValueError(f"critère inconnu : {critere}")


def normaliser_minmax(scores):
    """q' = (q - min) / (max - min), une fois par instance. Scores tous égaux -> 1."""
    lo, hi = min(scores), max(scores)
    if hi == lo:
        return [1.0] * len(scores)
    return [(q - lo) / (hi - lo) for q in scores]


# Probabilités
def probabilites(candidats, scores, T):
    """Probabilités de tirage de chaque candidat.
    T = 0 : uniforme parmi les candidats de score maximal.
    T > 0 : softmax  a_i = exp((q_i - m)/T),  P_i = a_i / somme(a_j),  m = max q."""
    q = [scores[j] for j in candidats]
    m = max(q)
    if T == 0:
        nb_max = sum(1 for x in q if x == m)
        return [1.0 / nb_max if x == m else 0.0 for x in q]
    a = [math.exp((x - m) / T) for x in q]
    s = sum(a)
    return [x / s for x in a]


def tirer_selon(candidats, probas, u):
    """Premier candidat dont le cumul dépasse STRICTEMENT u ; sinon le dernier."""
    cumul = 0.0
    for j, p in zip(candidats, probas):
        cumul += p
        if cumul > u:
            return j
    return candidats[-1]


# Choix 
def choisir(candidats, rng, scores=None, T=None):
    """Tire un indice parmi `candidats`.
    - scores is None : tirage uniforme.
    - sinon : glouton (T=0) ou softmax (T>0) sur scores[j]."""
    u = rng.random()
    if scores is None:
        probas = [1.0 / len(candidats)] * len(candidats)
    else:
        probas = probabilites(candidats, scores, T)
    return tirer_selon(candidats, probas, u)
