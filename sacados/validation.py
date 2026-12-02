def valider(objets, K, V, indices):
    n = len(objets)
    for i in indices:
        if not isinstance(i, int) or i < 0 or i >= n:
            return False                       
    if len(set(indices)) != len(indices):
        return False                           
    poids = sum(objets[i][0] for i in indices)
    valeur = sum(objets[i][1] for i in indices)
    return poids <= K and valeur >= V
