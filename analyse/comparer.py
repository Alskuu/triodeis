"""Fait jouer chaque stratégie contre deux adversaires identiques.

Usage : python comparer.py [nombre de parties, 20000 par défaut]
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

from strategies import SIMPLES, coder, en_table

ICI = pathlib.Path(__file__).parent


def main():
    parties = sys.argv[1] if len(sys.argv) > 1 else "20000"
    tables = {nom: coder(en_table(f)) for nom, f in SIMPLES.items()}
    tables["equilibre"] = json.loads((ICI / "equilibre.json").read_text())
    noms = list(tables)
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        np.array(list(tables.values()), np.int32).tofile(d / "tables.bin")
        subprocess.run(["gcc", "-O3", str(ICI / "simulation.c"), "-o", str(d / "simulation")], check=True)
        r = subprocess.run([str(d / "simulation"), str(d / "tables.bin"), str(len(noms)), parties],
                           check=True, capture_output=True, text=True).stdout
    print(f"{'joueur 1':<11}{'adversaires':<13}{'points/manche':>14}{'victoires':>11}{'lancers/manche':>16}")
    for ligne in r.splitlines():
        a, b, pts, vic, lan = ligne.split()
        print(f"{noms[int(a)]:<11}{noms[int(b)]:<13}{float(pts):>14.2f}{float(vic):>10.1f}%{float(lan):>16.1f}")


if __name__ == "__main__":
    main()
