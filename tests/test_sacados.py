import random

from sacados.instances import charger
from sacados.validation import valider
from sacados.selection import qualites, probabilites, tirer_selon, normaliser_minmax, choisir
from sacados.tentative import tentative, solveur_budget

C3 = charger("cours_3")
O, K, V = C3.objets, C3.capacite, C3.cible


def test_valider_cours3():
    assert valider(O, K, V, [1, 2])          # {B,C}
    assert not valider(O, K, V, [0, 1])      # poids 7 > 6
    assert not valider(O, K, V, [0])         # valeur 7 < 10


def test_valider_indices_invalides_et_doublons():
    assert not valider(O, K, V, [1, 1])
    assert not valider(O, K, V, [3])
    assert not valider(O, K, V, [-1])


def test_q5():
    P = probabilites([0, 1, 2], qualites(O, "densite"), 0.10)
    assert abs(sum(P) - 1) < 1e-12
    assert abs(P[0] - 0.535) < 1e-3 and abs(P[1] - 0.2325) < 1e-3
    assert tirer_selon([0, 1, 2], P, 0.60) == 1       # objet B

def test_frequences_tirage_pondere():
    candidats = [0, 1, 2]
    scores = qualites(O, "densite")
    P = probabilites(candidats, scores, 0.10)

    rng = random.Random(123)
    repetitions = 10000
    comptes = [0, 0, 0]

    for _ in range(repetitions):
        j = choisir(candidats, rng, scores, 0.10)
        comptes[j] += 1

    frequences = [c / repetitions for c in comptes]

    assert all(abs(f - p) < 0.02 for f, p in zip(frequences, P))

def test_glouton_uniforme_sur_ex_aequo():
    assert probabilites([0, 1], [5.0, 5.0], 0) == [0.5, 0.5]


def test_normalisation():
    assert normaliser_minmax([2, 4, 6]) == [0.0, 0.5, 1.0]
    assert normaliser_minmax([3, 3]) == [1.0, 1.0]


def test_qualite6_gloutons():
    q6 = charger("qualite_6")
    rng = random.Random(1)
    assert tentative(q6.objets, 10, 25, rng, qualites(q6.objets, "valeur"), 0) is None
    assert tentative(q6.objets, 10, 25, rng, qualites(q6.objets, "densite"), 0) is not None


def test_solveur_budget_impossible():
    assert solveur_budget(O, K, 11, 50, random.Random(1))[0] == "INCONNU"

def test_solveur_budget_oui():
    q6 = charger("qualite_6")
    scores = qualites(q6.objets, "densite")

    statut, temoin = solveur_budget(
        q6.objets,
        10,
        25,
        1,
        random.Random(1),
        scores,
        0
    )

    assert statut == "OUI"
    assert temoin is not None
    assert valider(q6.objets, 10, 25, temoin)

def test_compromis10_structure():
    c = charger("compromis_10")
    assert c.capacite == 6 and c.cible == 10 and len(c.objets) == 10
    assert c.objets[:3] == [(4, 7), (3, 5), (3, 5)]
    assert all(o == (3, 1) for o in c.objets[3:])
