"""Calcule la stratégie d'équilibre approchée et l'écrit dans equilibre.json (quelques minutes).

Chaque joueur voit ses dés et la position des pions, pas les dés des autres. À chaque tour, on
améliore la stratégie contre deux copies d'elle-même. On garde la moins exploitable, c'est-à-dire
celle contre laquelle un joueur qui voit tout gagne le moins.
"""
import json
import pathlib

import numpy as np

from modele import CHOIX, DEPART, N_MAINS, N_PIONS, PERMIS, frequentation, valeur
from strategies import coder, en_table, ratio

TOURS = 37


def moyenne_sur_adversaires(q, f):
    """Q moyen de chaque choix, pondéré par les mains adverses probables."""
    partout = f.sum(1)
    j = np.full((N_PIONS, N_MAINS, len(CHOIX)), -1e9)
    for m in range(N_MAINS):
        w = f[:, m]
        w = np.where(w.sum((1, 2))[:, None, None] > 1e-14, w, partout + 1e-15)
        w = w / w.sum((1, 2), keepdims=True)
        j[:, m][:, PERMIS[m]] = np.einsum("ckab,cab->ck", q, w)[:, PERMIS[m]]
    return j


def main():
    s = en_table(ratio)
    meilleure = None
    for tour in range(TOURS):
        _, q = valeur(s, s, s)
        f = frequentation(s, s, s)
        j = moyenne_sur_adversaires(q, f)
        gain = j.max(2) - np.take_along_axis(j, s[..., None], 2)[..., 0]
        exploit = valeur(None, s, s)[0][DEPART]
        print(f"tour {tour:2d}  meilleure réponse en voyant tout : {exploit:.4f} (2 = inexploitable)", flush=True)
        if meilleure is None or exploit < meilleure[0]:
            meilleure = (exploit, s.copy())
        nouvelle = np.where(gain > 1e-9, j.argmax(2), s)
        if tour > 8:  # on ne change qu'une partie des choix, pour éviter d'osciller
            change = np.random.default_rng(tour).random(s.shape) < 0.4
            nouvelle = np.where(change, nouvelle, s)
        s = nouvelle
    sortie = pathlib.Path(__file__).with_name("equilibre.json")
    sortie.write_text(json.dumps(coder(meilleure[1]), separators=(",", ":")) + "\n")
    print(f"Stratégie retenue ({meilleure[0]:.4f}) écrite dans {sortie.name}")


if __name__ == "__main__":
    main()
