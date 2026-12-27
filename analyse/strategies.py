"""Stratégies simples. Chacune renvoie la couleur visée selon les pions et la main."""
import numpy as np

from modele import CHOIX, I_CHOIX, MAINS, N_MAINS, N_PIONS, NEUVE, P, PIONS, POINTS, attente

TURQUOISE, VIOLET, JAUNE = 0, 1, 2


def _libres(pions):
    return [c for c in range(3) if pions[c] != 1]


def _temps(main, c):
    return attente(5 - min(main[c], 4), P[c])


def rapide(pions, main):
    """La couleur la plus rapide à finir."""
    return min(_libres(pions), key=lambda c: _temps(main, c))


def ratio(pions, main):
    """Points divisés par temps moyen."""
    return max(_libres(pions), key=lambda c: POINTS[c] / _temps(main, c))


def violet(pions, main):
    return next(c for c in (VIOLET, JAUNE, TURQUOISE) if pions[c] != 1)


def jaune(pions, main):
    return next(c for c in (JAUNE, VIOLET, TURQUOISE) if pions[c] != 1)


def regle(pions, main):
    """Au moins 2 jaunes : jaune. Sinon 3 violets : violet. Sinon 4 turquoises : turquoise. Sinon violet."""
    if pions[VIOLET] == 1 or pions[JAUNE] == 1:
        if pions[JAUNE] != 1 and main[JAUNE] >= (0 if pions[TURQUOISE] == 1 else 2):
            return JAUNE
        return rapide(pions, main)
    if main[JAUNE] >= 2:
        return JAUNE
    if main[VIOLET] >= 3:
        return VIOLET
    if pions[TURQUOISE] != 1 and main[TURQUOISE] >= 4:
        return TURQUOISE
    return VIOLET


def en_table(strategie):
    """Transforme une stratégie en tableau [pions, main] -> indice de CHOIX."""
    t = np.zeros((N_PIONS, N_MAINS), int)
    for ci, pions in enumerate(PIONS):
        for m in range(N_MAINS):
            main = (0, 0, 0) if m == NEUVE else MAINS[m]
            c = strategie(pions, main)
            garde = [0, 0, 0]
            garde[c] = min(main[c], 4)
            t[ci, m] = I_CHOIX[tuple(garde)]
    return t


def coder(table):
    """Format lisible par le jeu et le simulateur : turquoises*25 + violets*5 + jaunes."""
    return [[int(CHOIX[k][0] * 25 + CHOIX[k][1] * 5 + CHOIX[k][2]) for k in ligne] for ligne in table]


def decoder(codes):
    return np.array([[I_CHOIX[k // 25, k // 5 % 5, k % 5] for k in ligne] for ligne in codes])


SIMPLES = {"regle": regle, "ratio": ratio, "rapide": rapide, "violet": violet, "jaune": jaune}
