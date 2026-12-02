# Analyse de qualite_6 — Partie 2

Instance :
- Capacité K = 10
- Cible V = 25
- Un objet de poids 9 et valeur 19
- Cinq objets de poids 2 et valeur 5

## Glouton par valeur

Le premier choix est l'objet de valeur 19.

Son poids est de 9. Il ne reste donc qu'une capacité de 1.
Les cinq autres objets ne peuvent plus être ajoutés.

La cible de 25 n'est pas atteinte.

## Glouton par densité

- Objet (9,19) : densité = 19/9 ≈ 2,11
- Objets (2,5) : densité = 5/2 = 2,5

Les petits objets sont donc prioritaires.

En sélectionnant les cinq objets de poids 2 et de valeur 5 :
- Poids total = 10
- Valeur totale = 25

La cible est atteinte.

## Conclusion

Le glouton par densité est plus adapté à cette instance
que le glouton par valeur.