"""Modèle exact d'une manche à 3 joueurs qui lancent au même rythme.

Une situation = (position des 3 pions, ma main, main du joueur 2, main du joueur 3).
Couleurs : 0 turquoise, 1 violet, 2 jaune. Propriétaires : 0 centre, 1 moi, 2 et 3 les autres.
"""
import itertools
from math import comb, factorial

import numpy as np
import scipy.sparse as sp

P = np.array([3, 2, 1]) / 6          # probabilité de chaque couleur sur un dé
POINTS = np.array([1, 2, 3])

# Les 21 mains possibles (turquoises, violets, jaunes) et la main « neuve » (5 dés à lancer).
MAINS = [(a, b, 5 - a - b) for a in range(5, -1, -1) for b in range(5 - a, -1, -1)]
I_MAIN = {m: i for i, m in enumerate(MAINS)}
NEUVE = len(MAINS)
N_MAINS = len(MAINS) + 1

# Les choix de dés gardés : on relance toujours au moins un dé.
CHOIX = [k for k in itertools.product(range(5), repeat=3) if sum(k) <= 4]
I_CHOIX = {k: i for i, k in enumerate(CHOIX)}

# LANCER[k, m] = probabilité d'obtenir la main m quand on garde k (loi multinomiale).
LANCER = np.zeros((len(CHOIX), len(MAINS)))
for i, k in enumerate(CHOIX):
    n = 5 - sum(k)
    for j, m in enumerate(MAINS):
        x = [m[c] - k[c] for c in range(3)]
        if min(x) >= 0:
            LANCER[i, j] = factorial(n) / np.prod([factorial(y) for y in x]) * np.prod(P ** np.array(x))

# PERMIS[m, k] : peut-on garder k quand on a la main m ?
PERMIS = np.zeros((N_MAINS, len(CHOIX)), bool)
for j, m in enumerate(MAINS):
    for i, k in enumerate(CHOIX):
        PERMIS[j, i] = all(k[c] <= m[c] for c in range(3))
PERMIS[NEUVE, I_CHOIX[0, 0, 0]] = True

# Positions des pions tant que la manche continue (au moins un pion au centre).
PIONS = [c for c in itertools.product(range(4), repeat=3) if 0 in c]
I_PIONS = {c: i for i, c in enumerate(PIONS)}
N_PIONS = len(PIONS)


def vue(pions, joueur):
    """Position des pions vue par un joueur : 1 = lui, 2 et 3 = les suivants."""
    return tuple(0 if o == 0 else (o - joueur) % 3 + 1 for o in pions)


VUE2 = [I_PIONS[vue(c, 2)] for c in PIONS]
VUE3 = [I_PIONS[vue(c, 3)] for c in PIONS]

FORME = (N_PIONS, N_MAINS, N_MAINS, N_MAINS)
DEPART = (I_PIONS[0, 0, 0], NEUVE, NEUVE, NEUVE)


def _prises():
    """Effet des trois lancers simultanés : prises de pions, égalités tirées au sort, fin de manche."""
    unies = {I_MAIN[5, 0, 0]: 0, I_MAIN[0, 5, 0]: 1, I_MAIN[0, 0, 5]: 2}
    n = len(MAINS)
    lignes, colonnes, valeurs = [], [], []
    gains = np.zeros((N_PIONS, n, n, n))
    for ci, c in enumerate(PIONS):
        for o in itertools.product(range(n), repeat=3):
            ligne = np.ravel_multi_index((ci,) + o, (N_PIONS, n, n, n))
            g = [unies.get(x, -1) for x in o]
            g = [-1 if a >= 0 and c[a] == i + 1 else a for i, a in enumerate(g)]
            candidats = {a: [i for i in range(3) if g[i] == a] for a in set(g) if a >= 0}
            mains = tuple(NEUVE if g[i] >= 0 else o[i] for i in range(3))
            proba = 1 / np.prod([len(x) for x in candidats.values()]) if candidats else 1
            for gagnants in itertools.product(*candidats.values()):
                pions = list(c)
                for a, i in zip(candidats, gagnants):
                    pions[a] = i + 1
                if 0 in pions:
                    lignes.append(ligne)
                    colonnes.append(np.ravel_multi_index((I_PIONS[tuple(pions)],) + mains, FORME))
                    valeurs.append(proba)
                else:
                    gains[(ci,) + o] += proba * sum(POINTS[a] for a in range(3) if pions[a] == 1)
    m = sp.csr_matrix((valeurs, (lignes, colonnes)), shape=(N_PIONS * n**3, int(np.prod(FORME))))
    return m, gains


SUITE, GAINS = _prises()
SUITE_T = SUITE.T.tocsr()


def valeur(s1, s2, s3, tolerance=1e-9, max_iter=4000):
    """Points espérés du joueur 1. s1=None : meilleure réponse en voyant toutes les mains.

    Une stratégie est un tableau [pions vus par le joueur, sa main] -> indice de CHOIX.
    Renvoie V[situation] et Q[pions, choix, main 2, main 3].
    """
    a = None if s1 is None else LANCER[s1]
    b, e = LANCER[s2][VUE2], LANCER[s3][VUE3]
    v = np.zeros(FORME)
    n = len(MAINS)
    for _ in range(max_iter):
        u = (SUITE @ v.ravel()).reshape(N_PIONS, n, n, n) + GAINS
        w = np.einsum("cxyz,cbz->cxyb", u, e, optimize=True)
        w = np.einsum("cxyb,cay->cxab", w, b, optimize=True)
        if a is None:
            q = np.einsum("kx,cxab->ckab", LANCER, w, optimize=True)
            suivant = np.stack([q[:, PERMIS[m]].max(1) for m in range(N_MAINS)], 1)
        else:
            suivant = np.einsum("csx,cxab->csab", a, w, optimize=True)
        ecart = abs(suivant - v).max()
        v = suivant
        if ecart < tolerance:
            break
    return v, np.einsum("kx,cxab->ckab", LANCER, w, optimize=True)


def frequentation(s1, s2, s3, max_iter=3000):
    """Nombre moyen de passages dans chaque situation pendant une manche."""
    a, b, e = LANCER[s1], LANCER[s2][VUE2], LANCER[s3][VUE3]
    m = np.zeros(FORME)
    m[DEPART] = 1
    total = np.zeros(FORME)
    for _ in range(max_iter):
        total += m
        if m.sum() < 1e-10:
            break
        x = np.einsum("csab,csx->cxab", m, a, optimize=True)
        x = np.einsum("cxab,cay->cxyb", x, b, optimize=True)
        x = np.einsum("cxyb,cbz->cxyz", x, e, optimize=True)
        m = (SUITE_T @ x.ravel()).reshape(FORME)
    return total


def attente(k, p):
    """E[T | k] : nombre moyen de lancers quand il manque k dés de probabilité p."""
    return sum((-1) ** (j + 1) * comb(k, j) / (1 - (1 - p) ** j) for j in range(1, k + 1))
