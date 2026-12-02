# Sac à dos 0–1 — compte rendu

**Groupe :** binôme · **Mention et niveau :** M1 …

| Membre (NOM, prénom) | Compte GitHub |
|RAMAHARINJATO Rianala Nekena Mbolatiana| @RianalaRMHJT |
|RAKOTOZANAMANARIVO Iharantsoa Dialy| @dialy-sunlia|

| | |
|---|---|
| **Dépôt** | https://github.com/dialy-sunlia/sac-a-dos-perso |
| **Adresse renseignée dans le [formulaire de rendu](https://docs.google.com/forms/d/e/1FAIpQLSfdw0EA7a1sWar1eDTjVG7BGPA1To9a1hycb2p0MtQXJVK3vQ/viewform)** | Oui (rianalaramaharinjato@gmail.com, dialy.sunlia@gmail.com) |
| **Date du dernier commit** | Wed Dec 2 09:26:55 2026 +0300 |

Sujet : [github.com/AndryRAB/hackathon-sac-a-dos](https://github.com/AndryRAB/hackathon-sac-a-dos) · ISPM — [www.ispm-edu.com](https://www.ispm-edu.com)

---

## 0. Reproduire nos résultats

| | |
|---|---|
| **Langage et version** | Python 3.14.3 |
| **Bibliothèques utilisées** (et pourquoi) | Bibliothèque standard (`random`, `math`, `json`, `csv`) pour le cœur du solveur ; `matplotlib` pour la courbe de température ; `pytest` pour les tests |
| **Générateur pseudo-aléatoire** | `random.Random(graine)` : un générateur neuf par série (réglage × graine), un seul appel `rng.random()` par choix |
| **Graines** | 101, 202, 303 |
| **Tentatives par graine et par réglage** | 300 |

Commandes pour relancer chaque expérience, depuis la racine du dépôt :

```
python -m venv .venv && .venv\Scripts\activate      # (Windows) puis :
pip install -r requirements.txt
python -m pytest -q                                  # 10 tests
python -m scripts.partie1_controle                   # Q1, premier contrôle, solveur à budget -> resultats/partie1_cours3.csv
python -m scripts.partie2_qualite6                   # Q5, Q6, qualite_6               -> resultats/partie2_qualite6.csv
python -m scripts.partie3_compromis10                # Q7, Q8                          -> resultats/partie3_compromis10.csv + courbe_temperature.png
python -m scripts.approfondissement                  # bonus (162 mesures)             -> resultats/approfondissement.csv
```

Les quatre scripts sont déterministes : relancés, ils réécrivent des CSV identiques.

Organisation du dépôt :

```
instances/     JSON officiels du sujet
sacados/       package Python
  instances.py     chargement des JSON
  validation.py    valider(objets, K, V, indices)
  selection.py     qualites, normaliser_minmax, probabilites, tirer_selon, choisir
  tentative.py     tentative(...) et solveur_budget(...)
  experiences.py   boucles de mesure, écriture CSV, taux global
scripts/       une commande par expérience
tests/         tests pytest
resultats/     CSV bruts + courbe_temperature.png
```

Format de nos CSV (une ligne par réglage et par graine) : `instance` (nom de l'instance), `reglage` (uniforme, glouton_valeur, glouton_densite, softmax_T=…), `graine`, `tentatives` (300), `succes` (nombre de tentatives ayant produit un témoin validé), `taux` (= succes / tentatives, arrondi à 4 décimales).

---

## 1. Partie 1 — valider et construire une tentative uniforme

### Question 1 — à la main, sur `cours_3` (K = 6, V = 10)

| Décision x | Ensemble | Poids emporté Σ wᵢxᵢ | Valeur emportée Σ vᵢxᵢ | Verdict du validateur (et raison) |
|---|---|---|---|---|
| (1, 1, 0) | {A, B} | 4 + 3 = 7 | 7 + 5 = 12 | Refusé : poids 7 > K = 6 |
| (1, 0, 0) | {A} | 4 | 7 | Refusé : valeur 7 < V = 10 |
| (0, 1, 1) | {B, C} | 3 + 3 = 6 | 5 + 5 = 10 | Accepté : 6 ≤ 6 et 10 ≥ 10 |

**Prédiction** : P(succès) = 2/3 ≈ 0,667. La seule solution est {B, C}. Au premier tirage, les trois objets tiennent (poids ≤ 6) et sont équiprobables. Si on tire A (probabilité 1/3), le poids vaut 4 et plus rien ne tient (3 + 4 > 6) : échec avec 7 < 10. Si on tire B ou C (probabilité 2/3), il reste A (4 + 3 = 7 > 6, refusé) et l'autre objet de poids 3 (admis) : le seul candidat admissible est donc l'autre, qui complète la valeur à 10 : succès.

### Questions 2 et 3 — nos choix d'implémentation

- Un objet est un couple `(poids, valeur)` et son indice est sa position dans la liste. Une décision x est représentée par la liste des indices des objets pris (ceux avec xᵢ = 1). Un témoin est cette liste, `None` en cas d'échec.
- `valider` vérifie dans l'ordre : (1) chaque indice est un entier dans [0, n−1], (2) aucun doublon, (3) poids total ≤ K et valeur totale ≥ V.
- `tentative` part du sac vide. À chaque étape elle teste d'abord `valeur ≥ V` (puis renvoie le sac après `valider`), puis liste les candidats (objets pas encore dans le sac avec `poids + wⱼ ≤ K`). Si la liste est vide elle renvoie `None`, sinon elle tire un seul objet avec `choisir` et l'ajoute. Chaque tentative repart du sac vide.

### Premier contrôle

| Instance | Graine | Tentatives | Succès | Taux |
|---|---|---|---|---|
| `cours_3` | 101 | 300 | 188 | 0,6267 |
| `cours_3` | 202 | 300 | 206 | 0,6867 |
| `cours_3` | 303 | 300 | 208 | 0,6933 |
| **Total** | | 900 | 602 | **0,6689** |

Écart avec la prédiction (0,6667) : 0,002, soit bien moins que la fluctuation d'échantillonnage attendue pour 900 tentatives (écart-type ≈ √(0,667 × 0,333 / 900) ≈ 0,016). Les taux par graine (0,627 à 0,693) restent dans cette fluctuation.

Solveur à budget (budget = 50 tentatives, graine 101) : sur `cours_3`, réponse `OUI` avec le témoin [1, 2] (= {B, C}) ; sur `impossible_3` (V = 11), réponse `INCONNU`, pas de témoin.

**Pourquoi `INCONNU` ?** Le solveur ne répond `OUI` que s'il trouve un témoin, et un témoin se vérifie avec `valider`. Si les 50 tentatives échouent, on sait seulement que ces 50 tirages n'ont pas trouvé de solution, pas qu'il n'y en a pas : une solution rare peut exister (voir `compromis_10`, où le taux uniforme n'est que de 2 %). On peut conclure : un `OUI` est une preuve (le témoin est vérifié). On ne peut pas conclure : un `INCONNU` n'est pas un `NON`. Ici `impossible_3` est réellement impossible (le meilleur sac tenant dans K = 6 vaut 10 < 11), mais ce n'est pas la recherche aléatoire qui peut le démontrer ; il faudrait une énumération complète ou un argument d'optimalité.

---

## 2. Partie 2 — du score au tirage

### `qualite_6` : prévision AVANT exécution (K = 10, V = 25 ; objets : un (9, 19), cinq (2, 5))

- Premier choix du glouton par valeur : l'objet (9, 19) (valeur 19, la plus grande). Conséquence : poids 9, il reste 1 de capacité et aucun objet (poids 2) ne tient ; valeur 19 < 25. **Échec garanti.**
- Premier choix du glouton par densité : un objet (2, 5) (densité 2,5 contre 19/9 ≈ 2,11). Conséquence : on prend cinq fois (2, 5), soit poids 10 et valeur 25. **Succès garanti.**

### Question 4 — notre tirage pondéré

`probabilites(candidats, scores, T)` prend m = max des scores des candidats admissibles, calcule aᵢ = exp((qᵢ − m)/T) puis Pᵢ = aᵢ / Σ aⱼ. Pour T = 0, la probabilité est 1/(nombre d'ex æquo) sur les objets de score maximal et 0 ailleurs. `tirer_selon` parcourt les candidats en cumulant les Pᵢ et renvoie le premier dont le cumul dépasse strictement u. Si les arrondis flottants empêchent tout dépassement, elle renvoie le dernier candidat. Un seul `u = rng.random()` est tiré par choix (aussi pour le tirage uniforme, pour garder le même flux aléatoire).

### Question 5 — calcul à la main (`cours_3`, densités brutes, T = 0,10)

| Objet | Densité qᵢ | aᵢ = exp((qᵢ − 1,75)/0,10) | Pᵢ | Cumul |
|---|---|---|---|---|
| A | 7/4 = 1,7500 | 1 | 0,5350 | 0,5350 |
| B | 5/3 ≈ 1,6667 | 0,4346 | 0,2325 | 0,7675 |
| C | 5/3 ≈ 1,6667 | 0,4346 | 0,2325 | 1,0000 |

Somme des probabilités : 1 · Objet tiré pour u = 0,60 : **B** (le cumul de A, 0,535, ne dépasse pas 0,60 ; celui de B, 0,7675, le dépasse).

### Question 6 — vérification et mesures

Vérification du tirage pondéré sur la liste fixe [A, B, C] (200 000 tirages, graine 101) :

| Objet | Probabilité attendue | Fréquence observée |
|---|---|---|
| A | 0,5350 | 0,5334 |
| B | 0,2325 | 0,2346 |
| C | 0,2325 | 0,2320 |

Mesures sur `qualite_6` (3 graines × 300 tentatives, total 900) :

| Politique | Succès / tentatives | Taux |
|---|---|---|
| Uniforme | 755 / 900 | 0,8389 |
| Glouton par valeur | 0 / 900 | 0,0000 |
| Glouton par densité | 900 / 900 | 1,0000 |

Les gloutons se sont comportés exactement comme prévu : la valeur piège le sac avec l'objet (9, 19), la densité le remplit parfaitement. Ici, la bonne qualité est la densité v/w, qui tient compte du poids consommé, alors que la valeur seule ignore le coût en capacité. À T = 0, la normalisation min-max ne change pas l'ordre des scores, donc le résultat serait identique avec des scores normalisés.

---

## 3. Partie 3 — trouver un réglage et le justifier

Avant de mesurer : si le tirage favorise presque toujours le plus grand score, il prend A (densité maximale) en premier ; A pèse 4, il ne reste plus que 2 de capacité et plus aucun objet (poids 3) ne tient : échec. Si les dix objets sont presque équiprobables, on dilue les chances parmi les sept objets inutiles (3, 1) : il faut tirer B et C en premier, ce qui est rare (probabilité exacte 2/10 × 1/8 = 0,025 en uniforme).

### Question 7 — mesures (graines 101, 202, 303 ; 300 tentatives par graine)

| Réglage | Succès / tentatives (total des 3 graines) | Taux |
|---|---|---|
| Uniforme | 20 / 900 | 0,0222 |
| Glouton par densité (T = 0) | 0 / 900 | 0,0000 |
| T = 0,05 | 341 / 900 | 0,3789 |
| T = 0,15 | 503 / 900 | 0,5589 |
| T = 0,30 | 390 / 900 | 0,4333 |
| T = 0,70 | 121 / 900 | 0,1344 |
| T = 2 | 42 / 900 | 0,0467 |

Données par graine : `resultats/partie3_compromis10.csv`.

### Question 8 — courbe et analyse

![Taux de succès en fonction de T](resultats/courbe_temperature.png)

**Meilleur réglage essayé :** softmax à T = 0,15, avec 503 / 900 = 0,5589 (taux exact calculé 0,5651), soit environ 25 fois l'uniforme (0,0222).

**Explication.** La seule solution est {B, C}, il faut donc que les deux premiers tirages soient B et C (dans un ordre quelconque). Les densités normalisées valent A = 1, B = C = 0,941, les sept objets (3, 1) = 0. Le succès s'écrit : P = 2 × P₁(B) × P₂(C | B), où P₁ est le premier tirage et P₂ le deuxième. Au deuxième tirage, A n'est plus admissible (4 + 3 > 6), il reste 8 candidats : C et les sept objets (3, 1).

| T | P₁(A) | P₁(B) | P₂(C \| B) | P exact |
|---|---|---|---|---|
| 0,05 | 0,619 | 0,191 | 1,000 | 0,3815 |
| 0,15 | 0,424 | 0,286 | 0,987 | 0,5651 |
| 0,30 | 0,346 | 0,284 | 0,767 | 0,4357 |
| 0,70 | 0,221 | 0,204 | 0,354 | 0,1441 |
| 2 | 0,139 | 0,135 | 0,186 | 0,0503 |

- T trop petit (0,05 et T = 0) : A est tiré presque trop souvent (62 % à T = 0,05, 100 % au glouton), ce qui bloque le sac ; le deuxième choix, lui, est parfait (≈ 1).
- T trop grand (0,7 et 2) : A est moins pris, mais le deuxième tirage se dilue parmi les sept objets inutiles (P₂(C | B) tombe à 0,35 puis 0,19).
- T = 0,15 réalise le meilleur compromis : P₁(A) baisse à 0,42 (B et C montent à 0,29 chacun) tandis que P₂(C | B) reste ≈ 0,99. Le compromis se situe entre ces deux effets ; la courbe a donc un maximum intérieur. C'est le meilleur réglage parmi ceux essayés, pas forcément le meilleur absolu (une grille plus fine autour de 0,1 à 0,2 pourrait faire légèrement mieux).

---

## 4. Approfondissement (facultatif)

**Protocole.** Familles `independante_n` (poids et valeurs tirés entre 1 et 30) et `correlee_n` (valeur = poids + 10), n = 12, 24, 48 ; capacité K = moitié du poids total. Cible V = ⌈f × optimum⌉ avec f = 70 %, 90 %, 100 % (l'optimum est fourni dans chaque JSON). Méthodes : uniforme, glouton par densité, softmax à T = 0,15 sur densités normalisées. Graines 101, 202, 303 ; 300 tentatives par graine, soit 900 par case. Données brutes : `resultats/approfondissement.csv` (une ligne par instance, cible, méthode et graine).

**Taux de succès** (900 tentatives par case) :

| Famille | n | Fraction | V | Uniforme | Glouton densité | Softmax T = 0,15 |
|---|---|---|---|---|---|---|
| independante | 12 | 70 % | 86 | 0,5433 | 1,0000 | 0,8089 |
| independante | 12 | 90 % | 110 | 0,0633 | 1,0000 | 0,1633 |
| independante | 12 | 100 % | 122 | 0,0200 | 1,0000 | 0,0400 |
| independante | 24 | 70 % | 211 | 0,3589 | 1,0000 | 0,9856 |
| independante | 24 | 90 % | 271 | 0,0000 | 1,0000 | 0,1322 |
| independante | 24 | 100 % | 301 | 0,0000 | 1,0000 | 0,0000 |
| independante | 48 | 70 % | 410 | 0,4478 | 1,0000 | 0,9756 |
| independante | 48 | 90 % | 527 | 0,0000 | 1,0000 | 0,0344 |
| independante | 48 | 100 % | 585 | 0,0000 | 0,0000 | 0,0000 |
| correlee | 12 | 70 % | 124 | 1,0000 | 1,0000 | 1,0000 |
| correlee | 12 | 90 % | 159 | 0,5356 | 1,0000 | 0,5967 |
| correlee | 12 | 100 % | 176 | 0,0089 | 0,0000 | 0,0200 |
| correlee | 24 | 70 % | 257 | 1,0000 | 1,0000 | 1,0000 |
| correlee | 24 | 90 % | 330 | 0,7633 | 1,0000 | 1,0000 |
| correlee | 24 | 100 % | 366 | 0,0011 | 0,0000 | 0,0567 |
| correlee | 48 | 70 % | 514 | 1,0000 | 1,0000 | 1,0000 |
| correlee | 48 | 90 % | 661 | 0,7033 | 1,0000 | 0,9900 |
| correlee | 48 | 100 % | 734 | 0,0000 | 0,0000 | 0,0000 |

**Comparaison dans l'ordre demandé.**

1. *Deux cibles sur une même instance.* Quand la cible monte, l'uniforme et le softmax s'effondrent. Sur `independante_24`, l'uniforme passe de 0,359 (70 %) à 0,000 (90 %) et le softmax de 0,986 à 0,132. Sur `correlee_12`, l'uniforme passe de 1,000 à 0,536 puis à 0,009 (100 %).
2. *Trois tailles à fraction fixée.* À 70 % sur `independante_n`, le softmax reste élevé et même s'améliore (0,809 puis 0,986 puis 0,976), alors que l'uniforme reste entre 0,36 et 0,54. À 90 %, l'uniforme tombe à 0 dès n = 24 et le softmax passe de 0,163 à 0,132 puis 0,034 : la difficulté augmente avec n. À 100 %, presque tout est à 0 pour n = 48.
3. *Comparaison des deux familles.* `correlee_n` est beaucoup plus facile aux cibles 70 % et 90 % : comme valeur = poids + 10, presque tout sac bien rempli est proche de l'optimum, l'uniforme atteint 1,000 à 70 % pour les trois tailles et le softmax 0,99 à 1,00 à 90 % pour n = 24 et 48. Dans `independante_n`, le sac doit choisir les bons objets, et l'uniforme n'atteint que 0,36 à 0,54 à 70 %.
4. *Effet de la taille.* Dans nos mesures, la taille n'a pas d'effet uniforme : elle dépend de la cible. Pour une cible exacte (100 %), la solution devient très rare parmi les sacs possibles quand n grandit, et les taux tombent à 0 pour n = 48 dans les deux familles. Pour 70 %, au contraire, un plus grand n offre plus de sacs suffisants et les méthodes guidées réussissent aussi bien ou mieux. Il faut donc conclure en fonction de la fraction visée et de la famille, pas seulement de n.

**Observations sur le glouton par densité.** Il est presque déterministe (seuls les ex æquo sont tirés au hasard), donc ses taux valent 0 ou 1. Sur `independante_12` et `independante_24`, il construit un sac de valeur égale à l'optimum (122 et 301). Sur `independante_48`, il s'arrête à 583 pour un optimum de 585, d'où son 0 à 100 %. Sur `correlee_n`, il plafonne entre 95 % et 97,5 % de l'optimum (167/176, 357/366, 712/734), d'où 1 jusqu'à 90 % et 0 à 100 %. Le softmax à 100 % y trouve parfois la solution exacte pour n = 12 et 24 (0,020 et 0,057), ce que le glouton ne fait pas.

**Interpréter un taux de 0 %.** Un taux mesuré de 0 % ne prouve pas que la cible est impossible : ici l'optimum est connu, donc la cible V ≤ optimum est atteignable. Il montre seulement que, avec cette méthode, ce budget (900 tentatives) n'a pas suffi : une solution rare peut exister sans être tirée. C'est la même idée que `INCONNU` dans le solveur à budget.

---

## 5. Lien avec l'IA

Le tirage softmax avec température (calcul des aᵢ = exp((qᵢ − m)/T), des probabilités, puis tirage par cumul avec un seul u) est réutilisable tel quel pour choisir le prochain token d'un modèle de langage. Les scores qᵢ proviendraient alors des logits produits par le réseau pour chaque token du vocabulaire, T réglant le compromis entre exploitation (T petit, token le plus probable) et diversité (T grand).

---

## 6. Conclusion

Sur `cours_3`, la tentative uniforme réussit dans 66,9 % des cas (602/900), ce qui confirme la prédiction 2/3. Sur `qualite_6`, le glouton par densité réussit à 100 % (900/900), l'uniforme à 83,9 % et le glouton par valeur à 0 %, car il tombe dans le piège de l'objet (9, 19) : la qualité à choisir est la densité, pas la valeur. Sur `compromis_10`, un glouton pur échoue (0/900) et l'uniforme est très faible (2,2 %) ; le softmax sur densités normalisées avec T = 0,15 trouve une solution dans 55,9 % des tentatives, contre 37,9 % à T = 0,05, 43,3 % à T = 0,30, 13,4 % à T = 0,7 et 4,7 % à T = 2. Autrement dit, avec un budget fixé, la meilleure stratégie est un tirage pondéré à température intermédiaire quand un bon premier choix est important mais qu'il faut aussi garder de l'aléatoire pour ne pas se bloquer. Le glouton suffit quand le score est fiable (`qualite_6`) et l'uniforme quand il y a peu d'objets inutiles (`cours_3`). Le glouton échoue dès que l'objet de score maximal n'appartient pas à la solution (`compromis_10`).

---

## 7. Transparence sur l'usage de l'IA

- [ ] Aucun membre du groupe n'a utilisé d'outil d'IA pour ce hackathon.
- [x] Un ou plusieurs membres ont utilisé des outils d'IA, détaillés ci-dessous.

### Outils utilisés

| Membre | Outil (nom, version ou modèle) | Usage | Parties concernées |
|---|---|---|---|
| Rianala (@RianalaRMHJT) | Claude (Anthropic) | Structure de la Partie 1, tests, débogage, analyse de `qualite_6` | `sacados/validation.py`, `sacados/tentative.py`, tests de la Partie 1, analyse `qualite_6` |
| Dialy (@dialy-sunlia) | Claude (Anthropic) et ChatGPT (OpenAI) | Architecture ; code généré avec l'assistant pour la sélection pondérée (softmax), le moteur d'expériences, les scripts des Parties 1 à 3 et de l'approfondissement ; tests ajoutés ; courbe et CSV ; rédaction et analyse du README | `sacados/selection.py`, `sacados/experiences.py`, `scripts/`, `resultats/`, `README.md` |

### Principales invites (prompts)

1. **Cadrage :** demande d'assistance pour l'architecture du projet.
2. **Code :** assistance pour le développement de la Partie 1 (`valider`, `choisir`, `tentative`, solveur à budget), de la Partie 2 (qualités, softmax), de la Partie 3 (`compromis_10`, courbe) et de l'approfondissement.
3. **Vérification :** relecture de l'analyse dans le README et vérification des réponses.

### Ce que nous avons fait des réponses

| Partie | Repris tel quel | Modifié (comment, pourquoi) | Rejeté (pourquoi) |
|---|---|---|---|
| Code (`sacados/`, `scripts/`, `tests/`) | L'essentiel du code de `selection.py`, `experiences.py`, des scripts et de l'approfondissement, après exécution et relecture | Noms, cas limites et commentaires ajustés pour comprendre le code | [« rien de notable »] |
| README | Structure du modèle `RENDU_README.md`, tableaux de résultats, analyses de la Q8 et de l'approfondissement | [ « rien de notable »] |

### Comment nous avons vérifié

* **Tests automatisés :** `python -m pytest -q` (10 tests, dont la Q5, `qualite_6` et les instances de l'approfondissement).
* **Reproduction :** relance de chaque script ; les CSV se reproduisent à l'identique (graines 101, 202, 303).
* **Calculs de référence :** Q1 et Q5 vérifiées par les tests et l'exécution des scripts ; comparaison des taux mesurés aux taux exacts pour `compromis_10` (uniforme : 0,0222 mesuré, 0,0250 exact), et fréquences sur 200 000 tirages comparées aux probabilités de la Q5.
-----


## 8. Répartition du travail

Répartition prévue au départ, avec le commit de chaque étape (l'historique Git fait foi : `git shortlog -sn`).

| Membre | Contributions principales |

| Rianala (@RianalaRMHJT) | `sacados/validation.py` et `sacados/tentative.py` (valider, tentative uniforme, solveur à budget) ; tests de la Partie 1 ; script de la Partie 1 ; analyse de `qualite_6` (Partie 2); README|

| Dialy (@dialy-sunlia) | Initialisation du dépôt ; `sacados/selection.py` (qualités, normalisation, softmax) et `sacados/experiences.py` ; scripts des Parties 1 à 3 ; CSV et courbe de température ; approfondissement (scripts/approfondissement.py et resultats/approfondissement.csv) ; README |


Commits : `Create README.md`, `feat: implement validation and uniform knapsack solver`, `docs: analyze greedy strategies on qualite_6`, `feat: implémentation de la sélection pondérée et du moteur d'expérimentation`, `feat: ajout des scripts pour les trois parties de l'expérimentation`, `data: ajout des instances de référence et des résultats expérimentaux`, `chore: ajout des dépendances et dela configuration du projet`, `feat: ajout des expérimentations avancées du problème du sac à dos`, `data: ajout des résultats des expérimentations avancées`.

Chaque membre doit pouvoir expliquer tout le code à l'oral, y compris les parties écrites par l'autre.

---

## 9. Autres aides

Énoncé du hackathon (ISPM) et dépôt du sujet, documentation Python et matplotlib : …

---

Nous certifions que ce compte rendu décrit fidèlement le travail du groupe, que la section 7 est complète et que chacun de nous peut expliquer tout le code rendu.

| Membre | Date |
|Rianala |Mercredi 02 décembre 2026|
|Dialy| Mercredi 02 décembre 2026|
